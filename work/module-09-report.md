# Module 09 Completion Report

## Tracked Files
.vscode/settings.json
Module 4
Module 5
Module 6
Module 8
PROJECT_IDEAS.md
REQUIREMENTS.md
TODO.md
backlog.md
calculator/main.py
calculator/operations.py
hello.txt
notes.md
project_spec.md
reports/2026-09-25-jira-dashboard.md
reports/example.md
reports/instructions.md
reports/template.md
work/module-03-report.md
work/module-08-report.md
work/module-09-report.md
work/module03-task

## Backlog Commit History
adfafbd Add module completion artifacts

## backlog.md Contents
# Meeting Notes Action Item Processor — Implementation Backlog

## Delivery approach

- [ ] Follow strict phase gates: complete each phase before starting the next.
- [ ] Keep the end-to-end critical path visible: upload transcript → extract items → review/edit → duplicate check → create Jira tasks → persist/report results.
- [ ] Treat all v1 requirements as single-user, local-only functionality; do not expand into hosted, multi-user, or automatic-assignment features.

## Setup

- [ ] Confirm the target Teams transcript export format with a representative sample file; record whether v1 must support `.docx`, `.vtt`, `.txt`, or multiple formats.
- [ ] Confirm the Jira workstream/project mapping, including project keys and any board identifiers required by the chosen Jira API workflow.
- [ ] Confirm the allowed Jira priority values and their exact API representations.
- [ ] Confirm duplicate-search scope: open issues versus all issues, and all workstream projects versus only the suggested project.
- [ ] Confirm meeting identification behavior: parse title/date from filename or content, collect them manually in the UI, or support a fallback combination.
- [ ] Create the Python project structure with separate modules for UI, application services, transcript parsers, integrations, persistence, and domain models.
- [ ] Pin and install the required runtime dependencies: Streamlit, Anthropic SDK, Jira HTTP client, database layer, transcript parsers, and test tooling.
- [ ] Add environment-based configuration for Anthropic credentials, Jira base URL, Jira credentials/token, project mappings, and database path.
- [ ] Add a safe configuration template such as `.env.example`; ensure real secrets and local database files are excluded from version control.
- [ ] Add a simple local start command (`streamlit run app.py`) and verify the application can launch with configuration validation errors shown clearly.
- [ ] Define shared domain types/enums for meetings, action items, priorities, workflow statuses, duplicate decisions, and Jira creation outcomes.
- [ ] Establish the SQLite schema and migration/initialization strategy for `meetings`, `action_items`, and `jira_tickets`.

## Core Features

### Transcript ingestion and parsing

- [ ] Implement a pluggable transcript parser interface so Teams, Zoom, and other future formats can be added without changing the application workflow.
- [ ] Implement the confirmed Teams parser(s) for the selected `.docx`, `.vtt`, and/or `.txt` export formats.
- [ ] Preserve speaker names and timestamps when the source format provides them.
- [ ] Normalize transcript text while retaining the original uploaded content for history and troubleshooting.
- [ ] Validate upload type, file size, empty files, malformed files, and unreadable content with user-visible errors.
- [ ] Build the upload flow that stores transcript metadata and raw content/reference as a meeting record.
- [ ] Add meeting title/date inputs or parsed values according to the confirmed meeting-identification decision.

### LLM action-item extraction

- [ ] Define the Claude extraction prompt and JSON schema for `task`, `assignee`, `suggested_project`, and `confidence`.
- [ ] Implement the Anthropic client wrapper with timeout handling, structured-response parsing, and explicit configuration errors.
- [ ] Validate and normalize Claude responses before creating local action-item records.
- [ ] Handle malformed or incomplete LLM JSON with a clear failure state and retry path.
- [ ] Implement transcript chunking for large transcripts, including chunk boundaries, context preservation, and result merging.
- [ ] Deduplicate or reconcile overlapping action items returned from adjacent chunks.
- [ ] Handle transcripts with zero action items by showing a clear “no action items found” state.
- [ ] Persist extracted candidates and their initial LLM suggestions against the source meeting.

### Review and enrichment

- [ ] Build the Streamlit review screen showing all extracted candidates in an editable table/list.
- [ ] Allow editing task text and free-text assignee name.
- [ ] Pre-fill the suggested project/workstream and allow the user to confirm or change the final Jira project/board.
- [ ] Add due-date input with validation and nullable/unspecified support.
- [ ] Add priority selection using the confirmed Jira priority scheme.
- [ ] Add item selection controls so users can skip candidates without deleting the source extraction.
- [ ] Add a manual “new action item” workflow for items missed by the LLM.
- [ ] Persist edits, selections, and review status before ticket creation.
- [ ] Prevent ticket creation for incomplete items and identify exactly which fields need attention.

### Duplicate detection

- [ ] Implement Jira search using the confirmed project and issue-status scope.
- [ ] Define the candidate search query and result limit to avoid unnecessary Jira API load.
- [ ] Implement text similarity matching for candidate task text against Jira issue summaries/descriptions.
- [ ] Add the selected duplicate strategy (LLM-assisted, embedding-based, or deterministic similarity) behind a replaceable service interface.
- [ ] Store duplicate matches, confidence/relevance information, and linked Jira keys locally.
- [ ] Display flagged duplicates and links next to each candidate in the review flow.
- [ ] Support the user decisions to skip creation, create anyway, or add a comment to an existing issue if that option is approved for v1.

## Integration

### Jira ticket creation

- [ ] Implement a Jira Cloud REST client with authenticated requests, request timeouts, and response validation.
- [ ] Resolve the final workstream/project to the correct Jira project key using the confirmed mapping.
- [ ] Create Jira issues with type `Task`.
- [ ] Populate summary, description, due date, priority, and project fields according to the confirmed Jira schema.
- [ ] Include the free-text assignee name and source meeting reference in the description or agreed label field; do not populate a Jira user assignee field.
- [ ] Include duplicate-review context when useful for auditability without changing the selected creation decision.
- [ ] Persist the returned Jira issue key and URL in the local database after successful creation.
- [ ] Make creation idempotent from the user’s perspective by detecting already-created local items before retrying.
- [ ] Show per-item success and failure results, including partial failures, without silently continuing.
- [ ] Provide a retry action for failed items without recreating successfully created tickets.
- [ ] If approved, implement the “comment existing ticket instead” duplicate action and persist the resulting Jira action.

### Persistence and history

- [ ] Implement database initialization and schema creation for meetings, action items, Jira tickets, edits, statuses, duplicate decisions, and timestamps.
- [ ] Store the raw transcript or a durable local reference according to the selected data-retention approach.
- [ ] Record every workflow transition: extracted, edited, approved, skipped, duplicate-reviewed, created, and failed.
- [ ] Build a history view listing prior meetings with upload date, item counts, statuses, and created Jira keys.
- [ ] Build a meeting-detail view showing the original transcript metadata, extracted items, final decisions, duplicate links, and Jira outcomes.
- [ ] Add database access helpers that keep UI code independent from SQLite implementation details.

### Reporting dashboard

- [ ] Build dashboard totals for action items created.
- [ ] Add breakdowns by meeting/date, workstream/project, and free-text assignee name.
- [ ] Add date-range filtering.
- [ ] Add assignee filtering.
- [ ] Ensure skipped, failed, and successfully created items are distinguishable in reporting.

## Testing

### Unit and contract tests

- [ ] Add parser tests for every supported Teams format, including speaker/timestamp extraction and malformed input.
- [ ] Add tests for upload validation and meeting metadata handling.
- [ ] Add extraction-schema tests for valid Claude responses, zero-item responses, malformed responses, and missing fields.
- [ ] Add chunking tests covering boundary overlap, merge behavior, and large transcript handling.
- [ ] Add review-model tests for edits, manual items, deselection, required fields, and status transitions.
- [ ] Add duplicate-detection tests for matching, non-matching, scoped Jira results, and user decisions.
- [ ] Add Jira client contract tests with mocked HTTP responses for success, authentication errors, validation errors, timeouts, and rate limits.
- [ ] Add idempotency and retry tests proving successful items are not recreated after a partial failure.
- [ ] Add SQLite persistence tests for schema initialization, relationships, updates, history queries, and reporting aggregates.
- [ ] Add configuration tests proving missing secrets are reported without exposing credential values.

### Integration and end-to-end tests

- [ ] Add mocked end-to-end coverage for upload → parse → extract → review → duplicate review → Jira creation → persistence.
- [ ] Verify the zero-action-item path in the Streamlit workflow.
- [ ] Verify a mixed batch where some items are skipped, some are created, and some fail and are retried.
- [ ] Verify history and dashboard data after multiple meetings with overlapping projects and assignee names.
- [ ] Run the application against Jira/Anthropic sandbox or recorded responses, if available, without using production credentials.
- [ ] Run formatting, linting, type checking, and the targeted test suite before release.
- [ ] Manually test the local start command and the primary Streamlit user journey on a clean environment.

## Documentation

- [ ] Document installation, supported Python version, dependency setup, and the local start command.
- [ ] Document all required environment variables and provide a safe `.env.example`.
- [ ] Document how to obtain/export a supported Teams transcript and how meeting metadata is supplied.
- [ ] Document the confirmed Jira project/board mapping and priority values.
- [ ] Document the duplicate-search scope, similarity behavior, and available user decisions.
- [ ] Document the local SQLite database location, stored data, retention expectations, and backup considerations.
- [ ] Document Claude and Jira API setup, required permissions, rate-limit considerations, and troubleshooting guidance.
- [ ] Document the end-to-end workflow, including partial failures and retry behavior.
- [ ] Document known v1 limitations and explicitly list future enhancements that remain out of scope.
- [ ] Add operator guidance for handling malformed transcripts, no extracted items, duplicate matches, and Jira failures.
- [ ] Review documentation against the implemented behavior and confirm that no secrets or production credentials are included.
