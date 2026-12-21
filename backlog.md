# Meeting Notes Action Item Processor — Implementation Backlog

## Delivery approach

- [ ] Follow strict phase gates: complete each phase before starting the next. (#1)
- [ ] Keep the end-to-end critical path visible: upload transcript → extract items → review/edit → duplicate check → create Jira tasks → persist/report results. (#2)
- [ ] Treat all v1 requirements as single-user, local-only functionality; do not expand into hosted, multi-user, or automatic-assignment features. (#3)

## Setup

- [ ] Confirm the target Teams transcript export format with a representative sample file; record whether v1 must support `.docx`, `.vtt`, `.txt`, or multiple formats. (#4)
- [ ] Confirm the Jira workstream/project mapping, including project keys and any board identifiers required by the chosen Jira API workflow. (#5)
- [ ] Confirm the allowed Jira priority values and their exact API representations. (#6)
- [ ] Confirm duplicate-search scope: open issues versus all issues, and all workstream projects versus only the suggested project. (#7)
- [ ] Confirm meeting identification behavior: parse title/date from filename or content, collect them manually in the UI, or support a fallback combination. (#8)
- [ ] Create the Python project structure with separate modules for UI, application services, transcript parsers, integrations, persistence, and domain models. (#9)
- [ ] Pin and install the required runtime dependencies: Streamlit, Anthropic SDK, Jira HTTP client, database layer, transcript parsers, and test tooling. (#10)
- [ ] Add environment-based configuration for Anthropic credentials, Jira base URL, Jira credentials/token, project mappings, and database path. (#11)
- [ ] Add a safe configuration template such as `.env.example`; ensure real secrets and local database files are excluded from version control. (#12)
- [ ] Add a simple local start command (`streamlit run app.py`) and verify the application can launch with configuration validation errors shown clearly. (#13)
- [ ] Define shared domain types/enums for meetings, action items, priorities, workflow statuses, duplicate decisions, and Jira creation outcomes. (#14)
- [ ] Establish the SQLite schema and migration/initialization strategy for `meetings`, `action_items`, and `jira_tickets`. (#15)

## Core Features

### Transcript ingestion and parsing

- [ ] Implement a pluggable transcript parser interface so Teams, Zoom, and other future formats can be added without changing the application workflow. (#16)
- [ ] Implement the confirmed Teams parser(s) for the selected `.docx`, `.vtt`, and/or `.txt` export formats. (#17)
- [ ] Preserve speaker names and timestamps when the source format provides them. (#18)
- [ ] Normalize transcript text while retaining the original uploaded content for history and troubleshooting. (#19)
- [ ] Validate upload type, file size, empty files, malformed files, and unreadable content with user-visible errors. (#20)
- [ ] Build the upload flow that stores transcript metadata and raw content/reference as a meeting record. (#21)
- [ ] Add meeting title/date inputs or parsed values according to the confirmed meeting-identification decision. (#22)

### LLM action-item extraction

- [ ] Define the Claude extraction prompt and JSON schema for `task`, `assignee`, `suggested_project`, and `confidence`. (#23)
- [ ] Implement the Anthropic client wrapper with timeout handling, structured-response parsing, and explicit configuration errors. (#24)
- [ ] Validate and normalize Claude responses before creating local action-item records. (#25)
- [ ] Handle malformed or incomplete LLM JSON with a clear failure state and retry path. (#26)
- [ ] Implement transcript chunking for large transcripts, including chunk boundaries, context preservation, and result merging. (#27)
- [ ] Deduplicate or reconcile overlapping action items returned from adjacent chunks. (#28)
- [ ] Handle transcripts with zero action items by showing a clear “no action items found” state. (#29)
- [ ] Persist extracted candidates and their initial LLM suggestions against the source meeting. (#30)

### Review and enrichment

- [ ] Build the Streamlit review screen showing all extracted candidates in an editable table/list. (#31)
- [ ] Allow editing task text and free-text assignee name. (#32)
- [ ] Pre-fill the suggested project/workstream and allow the user to confirm or change the final Jira project/board. (#33)
- [ ] Add due-date input with validation and nullable/unspecified support. (#34)
- [ ] Add priority selection using the confirmed Jira priority scheme. (#35)
- [ ] Add item selection controls so users can skip candidates without deleting the source extraction. (#36)
- [ ] Add a manual “new action item” workflow for items missed by the LLM. (#37)
- [ ] Persist edits, selections, and review status before ticket creation. (#38)
- [ ] Prevent ticket creation for incomplete items and identify exactly which fields need attention. (#39)

### Duplicate detection

- [ ] Implement Jira search using the confirmed project and issue-status scope. (#40)
- [ ] Define the candidate search query and result limit to avoid unnecessary Jira API load. (#41)
- [ ] Implement text similarity matching for candidate task text against Jira issue summaries/descriptions. (#42)
- [ ] Add the selected duplicate strategy (LLM-assisted, embedding-based, or deterministic similarity) behind a replaceable service interface. (#43)
- [ ] Store duplicate matches, confidence/relevance information, and linked Jira keys locally. (#44)
- [ ] Display flagged duplicates and links next to each candidate in the review flow. (#45)
- [ ] Support the user decisions to skip creation, create anyway, or add a comment to an existing issue if that option is approved for v1. (#46)

## Integration

### Jira ticket creation

- [ ] Implement a Jira Cloud REST client with authenticated requests, request timeouts, and response validation. (#47)
- [ ] Resolve the final workstream/project to the correct Jira project key using the confirmed mapping. (#48)
- [ ] Create Jira issues with type `Task`. (#49)
- [ ] Populate summary, description, due date, priority, and project fields according to the confirmed Jira schema. (#50)
- [ ] Include the free-text assignee name and source meeting reference in the description or agreed label field; do not populate a Jira user assignee field. (#51)
- [ ] Include duplicate-review context when useful for auditability without changing the selected creation decision. (#52)
- [ ] Persist the returned Jira issue key and URL in the local database after successful creation. (#53)
- [ ] Make creation idempotent from the user’s perspective by detecting already-created local items before retrying. (#54)
- [ ] Show per-item success and failure results, including partial failures, without silently continuing. (#55)
- [ ] Provide a retry action for failed items without recreating successfully created tickets. (#56)
- [ ] If approved, implement the “comment existing ticket instead” duplicate action and persist the resulting Jira action. (#57)

### Persistence and history

- [ ] Implement database initialization and schema creation for meetings, action items, Jira tickets, edits, statuses, duplicate decisions, and timestamps. (#58)
- [ ] Store the raw transcript or a durable local reference according to the selected data-retention approach. (#59)
- [ ] Record every workflow transition: extracted, edited, approved, skipped, duplicate-reviewed, created, and failed. (#60)
- [ ] Build a history view listing prior meetings with upload date, item counts, statuses, and created Jira keys. (#61)
- [ ] Build a meeting-detail view showing the original transcript metadata, extracted items, final decisions, duplicate links, and Jira outcomes. (#62)
- [ ] Add database access helpers that keep UI code independent from SQLite implementation details. (#63)

### Reporting dashboard

- [ ] Build dashboard totals for action items created. (#64)
- [ ] Add breakdowns by meeting/date, workstream/project, and free-text assignee name. (#65)
- [ ] Add date-range filtering. (#66)
- [ ] Add assignee filtering. (#67)
- [ ] Ensure skipped, failed, and successfully created items are distinguishable in reporting. (#68)

## Testing

### Unit and contract tests

- [ ] Add parser tests for every supported Teams format, including speaker/timestamp extraction and malformed input. (#69)
- [ ] Add tests for upload validation and meeting metadata handling. (#70)
- [ ] Add extraction-schema tests for valid Claude responses, zero-item responses, malformed responses, and missing fields. (#71)
- [ ] Add chunking tests covering boundary overlap, merge behavior, and large transcript handling. (#72)
- [ ] Add review-model tests for edits, manual items, deselection, required fields, and status transitions. (#73)
- [ ] Add duplicate-detection tests for matching, non-matching, scoped Jira results, and user decisions. (#74)
- [ ] Add Jira client contract tests with mocked HTTP responses for success, authentication errors, validation errors, timeouts, and rate limits. (#75)
- [ ] Add idempotency and retry tests proving successful items are not recreated after a partial failure. (#76)
- [ ] Add SQLite persistence tests for schema initialization, relationships, updates, history queries, and reporting aggregates. (#77)
- [ ] Add configuration tests proving missing secrets are reported without exposing credential values. (#78)

### Integration and end-to-end tests

- [ ] Add mocked end-to-end coverage for upload → parse → extract → review → duplicate review → Jira creation → persistence. (#79)
- [ ] Verify the zero-action-item path in the Streamlit workflow. (#80)
- [ ] Verify a mixed batch where some items are skipped, some are created, and some fail and are retried. (#81)
- [ ] Verify history and dashboard data after multiple meetings with overlapping projects and assignee names. (#82)
- [ ] Run the application against Jira/Anthropic sandbox or recorded responses, if available, without using production credentials. (#83)
- [ ] Run formatting, linting, type checking, and the targeted test suite before release. (#84)
- [ ] Manually test the local start command and the primary Streamlit user journey on a clean environment. (#85)

## Documentation

- [ ] Document installation, supported Python version, dependency setup, and the local start command. (#86)
- [ ] Document all required environment variables and provide a safe `.env.example`. (#87)
- [ ] Document how to obtain/export a supported Teams transcript and how meeting metadata is supplied. (#88)
- [ ] Document the confirmed Jira project/board mapping and priority values. (#89)
- [ ] Document the duplicate-search scope, similarity behavior, and available user decisions. (#90)
- [ ] Document the local SQLite database location, stored data, retention expectations, and backup considerations. (#91)
- [ ] Document Claude and Jira API setup, required permissions, rate-limit considerations, and troubleshooting guidance. (#92)
- [ ] Document the end-to-end workflow, including partial failures and retry behavior. (#93)
- [ ] Document known v1 limitations and explicitly list future enhancements that remain out of scope. (#94)
- [ ] Add operator guidance for handling malformed transcripts, no extracted items, duplicate matches, and Jira failures. (#95)
- [ ] Review documentation against the implemented behavior and confirm that no secrets or production credentials are included. (#96)
