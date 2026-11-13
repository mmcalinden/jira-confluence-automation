# Use the Jira ticket creation tool

- Use [JiraTicketCreation.py](../tools/JiraTicketCreation.py) to create Jira Cloud Tasks from explicitly reviewed action items when the user requests ticket creation. Do not run it for a preview, duplicate search, or an instruction-file request.
- Before running, confirm that the user authorizes creating the specified tickets, and obtain the reviewed JSON input and persistent SQLite ledger paths. Ask for missing information rather than inventing project keys, priority IDs, review outcomes, or item details.
- Follow the [tool usage guide](../tools/JiraTicketCreation.md) for the JSON format, configuration, and retry procedure. Each item must have a stable unique ID, task, confirmed project key, free-text assignee, meeting reference, numeric Jira priority ID, `reviewed: true`, and an explicit `duplicate_decision`. The due date is optional and must be `YYYY-MM-DD` or `null` when supplied. For `create_anyway`, provide nonempty duplicate review context. All required fields also apply to skipped items.
- Perform duplicate review before creation. The tool does not search for duplicates, map workstreams, comment on existing tickets, or assign Jira users; the assignee name is included as free text in the description.
- Require `JIRA_BASE_URL` as an HTTPS Jira site origin and `JIRA_EMAIL` and `JIRA_API_TOKEN` in the process environment. Never request that the user paste credentials into chat or put secrets in command arguments, input files, or source control. Protect the JSON and ledger because they can contain sensitive data.
- From the repository root, use the configured Python interpreter and the confirmed paths:

  ```powershell
  python .\tools\JiraTicketCreation.py "Create Jira" --input <reviewed-items.json> --database <ledger.sqlite3>
  ```

- Reuse and preserve the same ledger for the Jira site and item IDs. Inspect each item outcome and the command exit status; report created and already-created issue keys and URLs, skipped items, and failures or blocked items separately. Do not claim a ticket was created unless the tool reports it.
- Correct explicit Jira rejections before retrying. If creation is pending or the outcome is unknown, do not delete the ledger or automatically retry: ask the user to check Jira manually first. Changed details for an existing ID are blocked; follow the guide before using a new ID.
