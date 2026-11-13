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
