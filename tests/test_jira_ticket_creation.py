import contextlib
import io
import json
import os
import sqlite3
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import patch

from tools import JiraTicketCreation as jira


def item(**overrides):
    result = {
        "id": "meeting-1",
        "task": "Review migration",
        "project_key": "TEAM",
        "assignee": "Alex",
        "meeting_reference": "Weekly meeting",
        "due_date": "2026-01-10",
        "priority_id": "3",
        "reviewed": True,
        "duplicate_decision": "create",
    }
    result.update(overrides)
    return result


class FakeResponse:
    status = 201

    def __init__(self, value):
        self.value = value

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return self.value


class JiraTicketCreationTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        jira.initialize_db(self.db)
        self.addCleanup(self.db.close)
        self.output = io.StringIO()
        self.stderr = io.StringIO()
        self.output_context = contextlib.redirect_stdout(self.output)
        self.error_context = contextlib.redirect_stderr(self.stderr)
        self.output_context.__enter__()
        self.error_context.__enter__()
        self.addCleanup(self.output_context.__exit__, None, None, None)
        self.addCleanup(self.error_context.__exit__, None, None, None)

    def batch(self, items):
        return jira.run_batch(items, self.db, "https://example.atlassian.net", "user", "token")

    def test_payload_contains_expected_fields_without_jira_assignee(self):
        reviewed = jira.validate_item(item(
            duplicate_decision="create_anyway", duplicate_context="Related to TEAM-2"
        ))
        fields = jira.issue_payload(reviewed)["fields"]
        self.assertEqual(fields["project"], {"key": "TEAM"})
        self.assertEqual(fields["issuetype"], {"name": "Task"})
        self.assertEqual(fields["priority"], {"id": "3"})
        self.assertEqual(fields["duedate"], "2026-01-10")
        self.assertNotIn("assignee", fields)
        text = json.dumps(fields["description"])
        for expected in ("Review migration", "Alex", "Weekly meeting", "TEAM-2"):
            self.assertIn(expected, text)
        self.assertNotIn("duedate", jira.issue_payload(jira.validate_item(item(due_date=None)))["fields"])

    def test_success_is_persisted_and_never_resent(self):
        with patch.object(jira, "create_issue", return_value=("created", "created", "TEAM-42")) as create:
            self.assertTrue(self.batch([item()]))
            self.assertTrue(self.batch([item()]))
        self.assertEqual(create.call_count, 1)
        self.assertIn("already_created: TEAM-42 https://example.atlassian.net/browse/TEAM-42", self.output.getvalue())
        self.assertEqual(self.db.execute("SELECT state, issue_key FROM jira_creation_ledger").fetchone(),
                         ("created", "TEAM-42"))

    def test_explicit_rejection_retries_but_success_does_not(self):
        with patch.object(jira, "create_issue", side_effect=[
            ("failed", "Jira rejected the request (HTTP 429)", None),
            ("created", "created", "TEAM-42"),
        ]) as create:
            self.assertFalse(self.batch([item()]))
            self.assertTrue(self.batch([item()]))
            self.assertTrue(self.batch([item()]))
        self.assertEqual(create.call_count, 2)

    def test_unknown_and_interrupted_requests_are_not_retried(self):
        with patch.object(jira, "create_issue", return_value=("pending", "outcome unknown", None)) as create:
            self.assertFalse(self.batch([item()]))
            self.assertFalse(self.batch([item()]))
        self.assertEqual(create.call_count, 1)
        self.assertIn("previous creation outcome is unknown", self.output.getvalue())
        self.db.execute("DELETE FROM jira_creation_ledger")
        self.db.commit()
        with patch.object(jira, "create_issue", side_effect=RuntimeError("crash")):
            with self.assertRaises(RuntimeError):
                self.batch([item()])
        with patch.object(jira, "create_issue") as create:
            self.assertFalse(self.batch([item()]))
            create.assert_not_called()

    def test_changed_details_and_duplicate_ids_are_blocked(self):
        with patch.object(jira, "create_issue", return_value=("created", "created", "TEAM-42")) as create:
            self.assertTrue(self.batch([item()]))
            self.assertFalse(self.batch([item(task="Changed task")]))
            with self.assertRaises(jira.InputError):
                self.batch([item(), item()])
        self.assertEqual(create.call_count, 1)

    def test_partial_failure_skip_and_invalid_review(self):
        with patch.object(jira, "create_issue", return_value=("created", "created", "TEAM-42")) as create:
            self.assertFalse(self.batch([
                item(id="valid"),
                item(id="skip", duplicate_decision="skip"),
                item(id="invalid", reviewed=False),
            ]))
        self.assertEqual(create.call_count, 1)
        self.assertIn("skip: skipped", self.output.getvalue())
        self.assertIn("reviewed must be true", self.stderr.getvalue())

    def test_validate_rejects_bad_fields(self):
        for overrides in (
            {"project_key": "bad key"},
            {"due_date": "2026-02-30"},
            {"priority_id": "High"},
            {"reviewed": False},
            {"duplicate_decision": "create_anyway"},
            {"duplicate_decision": "comment"},
        ):
            with self.subTest(overrides=overrides), self.assertRaises(jira.InputError):
                jira.validate_item(item(**overrides))

    def test_http_success_and_failure_classification(self):
        payload = jira.issue_payload(jira.validate_item(item()))
        with patch.object(jira.urllib.request, "build_opener") as opener:
            opener.return_value.open.return_value = FakeResponse(b'{"key":"TEAM-9"}')
            self.assertEqual(jira.create_issue("https://example.atlassian.net", "u", "t", payload, "TEAM"),
                             ("created", "created", "TEAM-9"))
            request = opener.return_value.open.call_args.args[0]
            self.assertEqual(request.method, "POST")
            self.assertEqual(opener.return_value.open.call_args.kwargs["timeout"], 30)
            for code, state in ((400, "failed"), (429, "failed"), (408, "pending"), (500, "pending")):
                opener.return_value.open.side_effect = urllib.error.HTTPError(
                    request.full_url, code, "error", {}, None
                )
                self.assertEqual(jira.create_issue("https://example.atlassian.net", "u", "t", payload, "TEAM")[0], state)
            opener.return_value.open.side_effect = TimeoutError()
            self.assertEqual(jira.create_issue("https://example.atlassian.net", "u", "t", payload, "TEAM")[0], "pending")
            opener.return_value.open.side_effect = None
            for response in (b"not json", b'{"key":"OTHER-1"}', b'{}'):
                opener.return_value.open.return_value = FakeResponse(response)
                self.assertEqual(jira.create_issue("https://example.atlassian.net", "u", "t", payload, "TEAM")[0], "pending")

    def test_site_validation_and_no_redirects(self):
        self.assertEqual(jira.jira_url("https://EXAMPLE.atlassian.net/"),
                         "https://example.atlassian.net")
        for url in ("http://example.com", "https://user:pass@example.com",
                    "https://example.com/path", "https://example.com?x=1", ""):
            with self.subTest(url=url), self.assertRaises(jira.InputError):
                jira.jira_url(url)
        self.assertIsNone(jira.NoRedirect().redirect_request(None, None, 302, "", {}, "https://other.example"))

    def test_cli_loads_json_and_persistent_database_for_both_command_forms(self):
        with tempfile.TemporaryDirectory() as directory:
            input_path = Path(directory) / "items.json"
            db_path = Path(directory) / "ledger.sqlite3"
            input_path.write_text(json.dumps([item()]), encoding="utf-8")
            options = ["--input", str(input_path), "--database", str(db_path)]
            env = {
                "JIRA_BASE_URL": "https://example.atlassian.net",
                "JIRA_EMAIL": "user@example.com",
                "JIRA_API_TOKEN": "test-token",
            }
            with patch.dict(os.environ, env, clear=True), patch.object(
                jira, "create_issue", return_value=("created", "created", "TEAM-42")
            ) as create:
                self.assertEqual(jira.main(["Create Jira", *options]), 0)
                self.assertEqual(jira.main(["Create", "Jira", *options]), 0)
                self.assertEqual(create.call_count, 1)

    def test_cli_missing_configuration_fails_without_sending(self):
        with patch.dict(os.environ, {}, clear=True), patch.object(jira, "create_issue") as create:
            self.assertEqual(jira.main(["Create Jira", "--input", "missing.json", "--database", "db.sqlite"]), 1)
            create.assert_not_called()
        self.assertIn("JIRA_BASE_URL", self.stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
