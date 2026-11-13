"""Create Jira Cloud Tasks from a JSON file of explicitly reviewed action items."""

import argparse
import base64
from contextlib import closing
import datetime
import hashlib
import http.client
import json
import os
import re
import sqlite3
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any


class InputError(ValueError):
    """An input or configuration value is invalid."""


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req: Any, fp: Any, code: int, msg: str,
                         headers: Any, newurl: str) -> None:
        return None


def required_text(item: dict[str, Any], field: str) -> str:
    value = item.get(field)
    if not isinstance(value, str) or not value.strip():
        raise InputError(f"{field} must be a non-empty string")
    return value.strip()


def jira_url(value: str) -> str:
    parts = urllib.parse.urlsplit(value.strip())
    if (
        parts.scheme != "https"
        or not parts.hostname
        or parts.username is not None
        or parts.password is not None
        or parts.query
        or parts.fragment
        or parts.path not in ("", "/")
    ):
        raise InputError("JIRA_BASE_URL must be an HTTPS Jira site URL without a path")
    try:
        port = parts.port
    except ValueError as error:
        raise InputError("JIRA_BASE_URL has an invalid port") from error
    host = parts.hostname.lower()
    if ":" in host:
        host = f"[{host}]"
    return f"https://{host}{f':{port}' if port not in (None, 443) else ''}"


def validate_item(raw: Any) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise InputError("each item must be an object")
    item = {
        key: required_text(raw, key)
        for key in ("id", "task", "project_key", "assignee", "meeting_reference")
    }
    if not re.fullmatch(r"[A-Z][A-Z0-9_]*", item["project_key"]):
        raise InputError("project_key must be a confirmed uppercase Jira project key")
    if raw.get("reviewed") is not True:
        raise InputError("reviewed must be true")
    decision = raw.get("duplicate_decision")
    if decision not in ("create", "create_anyway", "skip"):
        raise InputError("duplicate_decision must be create, create_anyway, or skip")
    item["duplicate_decision"] = decision
    context = raw.get("duplicate_context", "")
    if not isinstance(context, str):
        raise InputError("duplicate_context must be a string")
    item["duplicate_context"] = context.strip()
    if decision == "create_anyway" and not item["duplicate_context"]:
        raise InputError("create_anyway requires duplicate_context")
    due_date = raw.get("due_date")
    if due_date is not None:
        if not isinstance(due_date, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", due_date):
            raise InputError("due_date must be YYYY-MM-DD or null")
        try:
            datetime.date.fromisoformat(due_date)
        except ValueError as error:
            raise InputError("due_date must be a valid calendar date") from error
    item["due_date"] = due_date
    item["priority_id"] = required_text(raw, "priority_id")
    if not re.fullmatch(r"\d+", item["priority_id"]):
        raise InputError("priority_id must be the configured numeric Jira priority ID")
    return item


def issue_payload(item: dict[str, Any]) -> dict[str, Any]:
    description = (
        f"{item['task']}\n\nAssignee (free text): {item['assignee']}"
        f"\nSource meeting: {item['meeting_reference']}"
        f"\nDuplicate decision: {item['duplicate_decision']}"
    )
    if item["duplicate_context"]:
        description += f"\nDuplicate review: {item['duplicate_context']}"
    paragraphs = [
        {"type": "paragraph", "content": [{"type": "text", "text": line}]}
        if line else {"type": "paragraph", "content": []}
        for line in description.split("\n")
    ]
    fields: dict[str, Any] = {
        "project": {"key": item["project_key"]},
        "issuetype": {"name": "Task"},
        "summary": item["task"],
        "description": {"type": "doc", "version": 1, "content": paragraphs},
        "priority": {"id": item["priority_id"]},
    }
    if item["due_date"] is not None:
        fields["duedate"] = item["due_date"]
    return {"fields": fields}


def initialize_db(db: sqlite3.Connection) -> None:
    db.execute(
        """CREATE TABLE IF NOT EXISTS jira_creation_ledger (
            site TEXT NOT NULL, item_id TEXT NOT NULL, payload_hash TEXT NOT NULL,
            state TEXT NOT NULL CHECK(state IN ('pending', 'failed', 'created')),
            issue_key TEXT, issue_url TEXT, message TEXT,
            PRIMARY KEY(site, item_id)
        )"""
    )
    db.commit()


def reserve(db: sqlite3.Connection, site: str, item_id: str, digest: str) -> tuple[str, str]:
    # Commit the reservation before sending, so crashes cannot trigger an automatic retry.
    db.execute("BEGIN IMMEDIATE")
    row = db.execute(
        "SELECT payload_hash, state, issue_key, issue_url FROM jira_creation_ledger "
        "WHERE site = ? AND item_id = ?", (site, item_id)
    ).fetchone()
    if row:
        old_digest, state, key, url = row
        if old_digest != digest:
            db.commit()
            return "blocked", "item ID already exists with different reviewed details"
        if state == "created":
            db.commit()
            return "already_created", f"{key} {url}"
        if state == "pending":
            db.commit()
            return "blocked", "previous creation outcome is unknown; inspect Jira before any retry"
        db.execute(
            "UPDATE jira_creation_ledger SET state = 'pending', message = NULL "
            "WHERE site = ? AND item_id = ?", (site, item_id)
        )
    else:
        db.execute(
            "INSERT INTO jira_creation_ledger (site, item_id, payload_hash, state) "
            "VALUES (?, ?, ?, 'pending')", (site, item_id, digest)
        )
    db.commit()
    return "send", ""


def save_result(db: sqlite3.Connection, site: str, item_id: str, state: str,
                message: str, key: str | None = None, url: str | None = None) -> None:
    db.execute(
        "UPDATE jira_creation_ledger SET state = ?, message = ?, issue_key = ?, "
        "issue_url = ? WHERE site = ? AND item_id = ?",
        (state, message, key, url, site, item_id),
    )
    db.commit()


def create_issue(site: str, email: str, token: str, payload: dict[str, Any],
                 project_key: str) -> tuple[str, str, str | None]:
    credentials = base64.b64encode(f"{email}:{token}".encode("utf-8")).decode("ascii")
    request = urllib.request.Request(
        f"{site}/rest/api/3/issue",
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={
            "Authorization": f"Basic {credentials}",
            "Accept": "application/json",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.build_opener(NoRedirect()).open(request, timeout=30) as response:
            if response.status != 201:
                return "pending", f"unexpected Jira HTTP status {response.status}; outcome unknown", None
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        if 400 <= error.code < 500 and error.code not in (408, 409):
            return "failed", f"Jira rejected the request (HTTP {error.code})", None
        return "pending", f"Jira returned HTTP {error.code}; outcome unknown", None
    except (urllib.error.URLError, TimeoutError, OSError, http.client.HTTPException):
        return "pending", "Jira request failed or timed out; outcome unknown", None
    except (UnicodeDecodeError, json.JSONDecodeError):
        return "pending", "invalid Jira response; outcome unknown", None
    key = data.get("key") if isinstance(data, dict) else None
    if not isinstance(key, str) or not re.fullmatch(re.escape(project_key) + r"-[1-9]\d*", key):
        return "pending", "Jira response has an invalid issue key; outcome unknown", None
    return "created", "created", key


def run_batch(items: list[Any], db: sqlite3.Connection, site: str,
              email: str, token: str) -> bool:
    ids = [item.get("id") for item in items if isinstance(item, dict)]
    valid_ids = [value.strip() for value in ids if isinstance(value, str) and value.strip()]
    if len(valid_ids) != len(set(valid_ids)):
        raise InputError("item IDs must be unique within the input file")
    ok = True
    for index, raw in enumerate(items, start=1):
        label = f"item {index}"
        try:
            item = validate_item(raw)
            label = item["id"]
            if item["duplicate_decision"] == "skip":
                print(f"{label}: skipped")
                continue
            payload = issue_payload(item)
            digest = hashlib.sha256(
                json.dumps(item, sort_keys=True, ensure_ascii=False).encode("utf-8")
            ).hexdigest()
            status, message = reserve(db, site, item["id"], digest)
            if status != "send":
                print(f"{label}: {status}: {message}")
                if status == "blocked":
                    ok = False
                continue
            state, message, key = create_issue(site, email, token, payload, item["project_key"])
            url = f"{site}/browse/{key}" if key else None
            save_result(db, site, item["id"], state, message, key, url)
            print(f"{label}: {state}: {key + ' ' + url if key and url else message}")
            if state != "created":
                ok = False
        except InputError as error:
            print(f"{label}: invalid: {error}", file=sys.stderr)
            ok = False
    return ok


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", nargs="+", help='use "Create Jira"')
    parser.add_argument("--input", required=True, type=Path, help="reviewed action items JSON file")
    parser.add_argument("--database", required=True, type=Path, help="persistent SQLite ledger path")
    args = parser.parse_args(argv)
    if args.command not in (["Create", "Jira"], ["Create Jira"]):
        parser.error('command must be "Create Jira"')
    try:
        site = jira_url(os.environ.get("JIRA_BASE_URL", ""))
        email = os.environ.get("JIRA_EMAIL", "").strip()
        token = os.environ.get("JIRA_API_TOKEN", "").strip()
        if not email or not token:
            raise InputError("JIRA_EMAIL and JIRA_API_TOKEN must be set")
        with args.input.open(encoding="utf-8") as file:
            items = json.load(file)
        if not isinstance(items, list):
            raise InputError("input JSON must be an array of reviewed items")
        with closing(sqlite3.connect(args.database, timeout=30)) as db:
            initialize_db(db)
            return 0 if run_batch(items, db, site, email, token) else 1
    except (InputError, OSError, UnicodeError, json.JSONDecodeError, sqlite3.Error) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
