# Jira ticket creation

Use this command only after action items have been reviewed and the duplicate
decision made. It creates Jira Cloud **Tasks**; it does not search for duplicates,
map workstreams, add comments to existing issues, or assign Jira users.

Set `JIRA_BASE_URL` to the HTTPS site origin (for example,
`https://example.atlassian.net`), `JIRA_EMAIL` to the Jira account email, and
`JIRA_API_TOKEN` to its API token in the process environment. Never include
credentials in the JSON file or commit them. The Jira account must have permission
to create Tasks in the specified projects.

Prepare a UTF-8 JSON array with a stable, unique `id` per local action item.
Use confirmed Jira project keys and numeric priority IDs from the target Jira
configuration; the tool does not guess them. Dates are `YYYY-MM-DD` or `null`.
The free-text assignee and meeting reference go into the issue description, not
the Jira assignee field.

```json
[
  {
    "id": "meeting-2026-01-item-1",
    "task": "Prepare the migration checklist",
    "project_key": "TEAM",
    "assignee": "Alex",
    "meeting_reference": "Migration meeting 2026-01-15",
    "due_date": "2026-02-01",
    "priority_id": "3",
    "reviewed": true,
    "duplicate_decision": "create",
    "duplicate_context": ""
  }
]
```

`duplicate_decision` must be `create`, `create_anyway`, or `skip`.
`create_anyway` requires a nonempty `duplicate_context` describing the review;
`skip` creates nothing. `duplicate_context` is otherwise optional. Required fields
still need to be present for skipped items.

From the repository root, run:

```powershell
python .\tools\JiraTicketCreation.py "Create Jira" --input .\reviewed-items.json --database .\jira-creation.sqlite3
```

`Create Jira` as two separate arguments also works. Protect the JSON file and
database as they can contain sensitive meeting details. Keep and back up the
same database: its ledger prevents repeat creation for the same site and item
ID. Do not reuse IDs for different reviewed items. Existing IDs with changed
details are blocked rather than silently updated.

The command reports each item's result and returns a nonzero exit code for
invalid, blocked, or failed items. To retry a request explicitly rejected by Jira
(for example, HTTP 401, 400, or 429), fix the problem and run the same command
again. Already-created items are not recreated. Correct invalid items before
retrying; if Jira rejected an item and its reviewed details must change, use a
new unique item ID after confirming the old request created no ticket.

Network errors, timeouts, server errors, malformed success responses, and
interrupted runs can leave a creation outcome **unknown**. These entries are
blocked on subsequent runs: check Jira manually before taking any corrective
action. Do not delete the ledger or blindly retry, as Jira may already have
created the issue. This local ledger cannot guarantee exactly-once creation
across different database files or Jira installations.

## Connect through MCP in VS Code

The [MCP server](jira_mcp.py) wraps the existing command without changing its
review validation, creation behavior, or retry protections. It requires Python
3.11+ and the official MCP Python SDK 2.x.

Install the declared dependencies from the repository root:

```powershell
.\.venv\Scripts\python.exe -m pip install -r .\requirements.txt
```

The [VS Code MCP configuration](../.vscode/mcp.json) preserves the echo server
and adds `jira-ticket-creation`. It uses the workspace virtual environment;
adjust `command` if your interpreter is elsewhere.

1. If you already used the command-line tool, **first change `--database` in
   the MCP configuration to the absolute path of that same ledger**. Using a
   fresh ledger for previously processed items can create duplicate tickets.
2. Run **MCP: List Servers** in the VS Code Command Palette, select
   `jira-ticket-creation`, and start it.
3. Enter your Jira Cloud HTTPS site origin, account email, and API token in
   VS Code's input prompts. The token prompt is masked; credentials are passed
   through the server environment, not tool arguments or source files.
   Create an **unscoped Jira Cloud API token** at
   <https://id.atlassian.com/manage-profile/security/api-tokens>.
   Scoped tokens using the Atlassian API gateway are not supported by this
   site-origin/email/token workflow. Do not paste credentials into chat.
4. Enable the server's tools in chat and ask it to call
   `check_jira_connection`. This authenticates through `GET /rest/api/3/myself`;
   it does not create tickets or verify project-specific create permissions.
5. Prepare and review a JSON file using the format above, do the duplicate
   review, and explicitly authorize the specified tickets. Then call
   `create_jira_tasks` with its absolute `input_path` and
   `confirm_creation: true`. Without confirmation, creation is refused.
   Keep VS Code's tool approvals enabled for write operations.

By default the persistent ledger is `.jira-mcp\creation.sqlite3` inside this
workspace. The directory is created on first authorized creation and is ignored
by Git. Keep it private, preserve it, and back it up. Store reviewed input files
outside source control too; they can contain sensitive meeting details.
The MCP caller cannot choose a different ledger per call.

The creation result includes the command's per-item outcomes. A partial failure
is an MCP tool error, not success; already-created tickets are still reported.
The same unknown-outcome restrictions described above apply. A cancelled tool
call does not prove that Jira did not create an issue; inspect Jira and reuse
the ledger. The server does not search for duplicates, list projects or
priorities, assign Jira users, or create tickets without reviewed input.

To run it with another MCP host, use stdio and supply the three `JIRA_*`
environment variables securely:

```powershell
.\.venv\Scripts\python.exe .\tools\jira_mcp.py --database C:\private\jira-creation.sqlite3
```

Server stdout is reserved for MCP; the child command's output is captured and
returned as tool content. No real Jira credentials or ticket creation are
required to run the automated tests.
