"""Expose the reviewed Jira Cloud ticket workflow over MCP stdio."""

import argparse
import base64
import http.client
import json
import os
from pathlib import Path
import subprocess
import sys
import urllib.error
import urllib.request

from mcp.server import MCPServer
from mcp.types import CallToolResult, TextContent, ToolAnnotations

if __package__:
    from . import JiraTicketCreation as jira
else:
    import JiraTicketCreation as jira


ROOT = Path(__file__).resolve().parent.parent


def configuration() -> tuple[str, str, str]:
    site = jira.jira_url(os.environ.get("JIRA_BASE_URL", ""))
    email = os.environ.get("JIRA_EMAIL", "").strip()
    token = os.environ.get("JIRA_API_TOKEN", "").strip()
    if not email or not token:
        raise jira.InputError("JIRA_EMAIL and JIRA_API_TOKEN must be set")
    return site, email, token


def result(text: str, *, error: bool = False) -> CallToolResult:
    return CallToolResult(
        content=[TextContent(type="text", text=text)],
        is_error=error,
    )


def build_server(database: Path) -> MCPServer:
    if not database.is_absolute() or database.name == ":memory:":
        raise jira.InputError("database must be an absolute persistent SQLite file path")
    database = database.resolve()
    server = MCPServer(
        "jira-ticket-creation",
        instructions=(
            "Check the Jira connection before creating tickets. Only create explicitly "
            "reviewed action items after the user authorizes the specified tickets. "
            "Never ask for credentials in chat. Reuse the configured ledger; never "
            "automatically retry unknown outcomes. Duplicate review is external to "
            "this server; assignee names are free text, not Jira assignments."
        ),
    )

    @server.tool(
        annotations=ToolAnnotations(read_only_hint=True, open_world_hint=True),
        structured_output=False,
    )
    def check_jira_connection() -> CallToolResult:
        """Check configured Jira Cloud credentials using GET /rest/api/3/myself.

        Does not create tickets or prove create permissions for a project.
        """
        try:
            site, email, token = configuration()
            credentials = base64.b64encode(f"{email}:{token}".encode()).decode("ascii")
            request = urllib.request.Request(
                f"{site}/rest/api/3/myself",
                headers={"Authorization": f"Basic {credentials}", "Accept": "application/json"},
            )
            with urllib.request.build_opener(jira.NoRedirect()).open(request, timeout=30) as response:
                if response.status != 200:
                    return result(f"Jira connection check returned HTTP {response.status}.", error=True)
                account = json.loads(response.read().decode("utf-8"))
            if not isinstance(account, dict) or not account.get("accountId"):
                return result("Jira returned an invalid account response.", error=True)
            return result(f"Authenticated to Jira Cloud at {site}. No tickets were created.")
        except jira.InputError as error:
            return result(str(error), error=True)
        except urllib.error.HTTPError as error:
            return result(
                f"Jira connection check failed (HTTP {error.code}). "
                "Check the site URL, account email, API token, and account access.",
                error=True,
            )
        except (urllib.error.URLError, OSError, http.client.HTTPException):
            return result("Jira connection failed. Check network access and TLS configuration.", error=True)
        except (UnicodeError, json.JSONDecodeError):
            return result("Jira returned an invalid JSON account response.", error=True)

    @server.tool(
        annotations=ToolAnnotations(
            read_only_hint=False,
            destructive_hint=False,
            idempotent_hint=False,
            open_world_hint=True,
        ),
        structured_output=False,
    )
    def create_jira_tasks(input_path: str, confirm_creation: bool = False) -> CallToolResult:
        """Create Jira Cloud Tasks from a reviewed UTF-8 JSON array file.

        input_path must be absolute. Set confirm_creation=true ONLY after the
        user authorizes these specific tickets. Items require stable unique id,
        task, confirmed project_key, free-text assignee, meeting_reference,
        numeric priority_id, reviewed=true, and duplicate_decision
        (create/create_anyway/skip). create_anyway needs duplicate_context.
        due_date is optional (YYYY-MM-DD or null).

        Uses the server's persistent ledger, not a caller-selected database.
        Report created, already_created, skipped, invalid, failed, and blocked
        separately. Pending means outcome unknown: inspect Jira manually and
        do not delete the ledger or automatically retry.
        """
        if not confirm_creation:
            return result("Explicit user authorization is required; set confirm_creation=true.", error=True)
        try:
            configuration()
            source = Path(input_path)
            if not source.is_absolute() or not source.is_file():
                raise jira.InputError("input_path must be an absolute path to an existing reviewed JSON file")
            database.parent.mkdir(parents=True, exist_ok=True)
            completed = subprocess.run(
                [
                    sys.executable, str(ROOT / "tools" / "JiraTicketCreation.py"),
                    "Create Jira", "--input", str(source), "--database", str(database),
                ],
                cwd=ROOT,
                capture_output=True,
                text=True,
                encoding="utf-8",
                env={**os.environ, "PYTHONIOENCODING": "utf-8"},
                check=False,
            )
        except (jira.InputError, OSError) as error:
            return result(f"Cannot run Jira ticket creation: {error}", error=True)
        output = "\n".join(part.strip() for part in (completed.stdout, completed.stderr) if part.strip())
        if completed.returncode != 0:
            return result(
                f"Jira ticket creation exited with code {completed.returncode}.\n{output}\n"
                "Some tickets may have been created. Preserve the ledger and inspect "
                "pending/unknown outcomes in Jira before any retry.",
                error=True,
            )
        if not output:
            return result("Jira ticket creation returned no outcomes; inspect the ledger and Jira.", error=True)
        return result(output)

    return server


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", required=True, type=Path, help="absolute persistent SQLite ledger path")
    args = parser.parse_args(argv)
    try:
        server = build_server(args.database)
    except jira.InputError as error:
        parser.error(str(error))
    server.run(transport="stdio")
    return 0


if __name__ == "__main__":
    sys.exit(main())
