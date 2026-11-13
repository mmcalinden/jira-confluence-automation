# Meeting Notes Action Item Processor — Documentation Draft

> **Draft, not verified operational documentation.** The backlog and
> specification describe requirements and plans, not proof of implementation.
> Verify all details against the current code and configuration before use.
> Review for secrets and production credentials before sharing or publishing.

## Documentation topics requiring verification

### Installation and startup

**Unverified / to complete:** Confirm supported Python versions, dependencies, installation, and the actual local start command.

### Configuration and credentials

**Unverified / to complete:** List required environment variable names, safe setup, and the configuration template; never include secret values.

### Teams transcripts and meeting metadata

**Unverified / to complete:** Confirm supported export formats, export instructions, metadata inputs, and malformed or empty transcript handling.

### Jira projects and priorities

**Unverified / to complete:** Document confirmed project/board mappings and permitted Jira priority values.

### Duplicate review

**Unverified / to complete:** Confirm search scope, similarity strategy, match presentation, and available user decisions.

### Local persistence

**Unverified / to complete:** Document database location, stored data, retention, access protection, and backup and restore.

### Claude and Jira integration

**Unverified / to complete:** Document credentials, permissions, rate limits, setup, and troubleshooting for the implemented integrations.

### Workflow and recovery

**Unverified / to complete:** Document the implemented end-to-end workflow, zero-item results, partial failures, retries, and uncertain outcomes.

### Limitations and future enhancements

**Unverified / to complete:** Separate current limitations from planned work and future enhancements.

### Review before publishing

**Unverified / to complete:** Verify every statement against implementation and configuration, and remove secrets and production credentials.

## Documentation backlog

Source checklist, copied for review. A checked item is not independent proof
that the corresponding documentation or behavior is current.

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

## Specification reference material

The following is copied from the project specification. It describes intended
behavior, decisions, or open questions; it must not be treated as verified
current functionality. Reconcile it with the implementation before publishing.

### 2. Goals

- Reduce manual effort in turning meeting discussions into tracked Jira tasks.
- Ensure action items aren't lost or forgotten across weekly/recurring meetings.
- Route tickets to the correct workstream project automatically (with human confirmation).
- Avoid duplicate tickets for recurring/follow-up items across meetings.
- Provide lightweight visibility into action item volume across the 20-person team.

### 3. Non-Goals (v1)

- No automatic transcription of live audio (transcripts are pre-exported from Teams).
- No automatic mapping of names to Jira user accounts / auto-assignment in Jira.
- No multi-user hosted deployment — single-user local tool only.
- No support for Zoom/Otter.ai transcript formats (may be added later).

---

### 4. User Workflow

1. **Meeting happens** in Microsoft Teams; native transcript is exported (`.docx`/`.vtt`/`.txt` — see §9.1).
2. **Upload:** User manually uploads the transcript file into the local web app.
3. **Extraction:** The app sends the transcript to Claude (Anthropic) to extract candidate action items, each with:
   - Task description
   - Assignee (free text name, as spoken/written in transcript)
   - Inferred workstream/Jira project (best guess)
4. **Duplicate check:** Each candidate item is compared against existing open Jira tickets (via Jira search) for likely duplicates/related follow-ups; matches are flagged and linked for review.
5. **Review screen (Streamlit UI):** User sees a table/list of extracted items and, for each one, can:
   - Edit the task description and assignee (free text)
   - Set/confirm the target Jira project/board (LLM suggestion pre-filled)
   - Set due date
   - Set priority
   - Review flagged duplicates and choose to link/skip/create anyway
   - Deselect items that shouldn't become tickets
6. **Ticket creation:** On confirmation, the app creates a Jira **Task** in the selected project for each approved item, with assignee name and due date/priority included (assignee as free text in description/label — not a Jira user field, since account mapping is out of scope).
7. **Persistence:** Transcript, extracted items, edits, and resulting Jira ticket keys are stored in a local database for history/reporting.
8. **Reporting:** A dashboard view shows counts of action items by meeting, workstream/project, and assignee (name).

---

### 5. Functional Requirements

### 5.1 Transcript Ingestion
- FR1: User can upload a Teams transcript file via the web UI.
- FR2: Support Teams' native export format(s) — confirm exact format during implementation (see Open Questions).
- FR3: Parse transcript into speaker-attributed text where possible (Teams transcripts include speaker names + timestamps), to aid extraction accuracy.

### 5.2 Action Item Extraction (LLM-based)
- FR4: Send transcript text to Claude API with a prompt engineered to extract action items as structured JSON: `{task, assignee, suggested_project, confidence}`.
- FR5: Handle transcripts that produce zero action items gracefully (show "no action items found").
- FR6: Handle large transcripts that may exceed context/token limits (chunking strategy).

### 5.3 Review & Enrichment
- FR7: Display extracted items in an editable table/list.
- FR8: For each item, user can edit: task text, assignee (free text), Jira project/board, due date, priority.
- FR9: User can remove/deselect items they don't want turned into tickets.
- FR10: User can manually add an item that the LLM missed.

### 5.4 Duplicate Detection
- FR11: Before ticket creation, query Jira for open issues in relevant project(s) and use text similarity (LLM-assisted or embedding-based) to flag likely duplicates/related items.
- FR12: Display flagged duplicates next to the candidate item with a link to the existing ticket; user chooses: skip, create anyway, or (optionally) add a comment to the existing ticket instead of creating a new one.

### 5.5 Jira Ticket Creation
- FR13: Create Jira issues of type **Task** via Jira Cloud REST API.
- FR14: Ticket fields populated: Summary (task text), Description (task text + assignee name + source meeting reference), Due Date, Priority, Project/Board.
- FR15: Assignee name is captured as free text only (in description or a custom/label field) — no automatic Jira user assignment in v1.
- FR16: On success, store the returned Jira issue key against the local record; on failure, show error and allow retry.

### 5.6 History & Persistence
- FR17: Store each processed meeting: transcript metadata, upload date, raw transcript (or reference/path), extracted items, user edits, final decisions, and created Jira ticket keys.
- FR18: Allow viewing past meetings and their resulting tickets.

### 5.7 Reporting Dashboard
- FR19: Show counts of action items created: total, by workstream/project, by assignee (name), by meeting/date.
- FR20: Basic filtering (e.g. by date range, by assignee).

---

### 6. Non-Functional Requirements

- **NFR1 — Usability:** Single-user local web app, runs with a simple start command (e.g. `streamlit run app.py`).
- **NFR2 — Data storage:** Local database (SQLite recommended) — no external hosting required.
- **NFR3 — Security/Config:** Jira API token and Anthropic API key stored via environment variables / local `.env` file (never committed to source control).
- **NFR4 — Data sensitivity:** Sending transcript content to Anthropic's Claude API is acceptable per user confirmation — no redaction/anonymization required in v1.
- **NFR5 — Reliability:** Jira ticket creation must be idempotent-safe from the user's perspective — clear success/failure feedback per item, no silent partial failures.
- **NFR6 — Extensibility:** Architecture should allow adding Zoom/Otter.ai transcript parsers later without major rework (i.e., transcript parsing should be a pluggable module).

---

### 9. Open Questions / Assumptions to Confirm

These were flagged during the interview and should be confirmed before/during build:

1. **9.1 Exact Teams transcript export format** — Teams can export as `.docx` (transcript pane), `.vtt` (closed captions), or via Stream/OneDrive as `.txt`. Need to confirm which one you'll actually be exporting so the parser targets it correctly. *(Recommendation: confirm with a sample file.)*
2. **9.2 Jira project/board key mapping** — Need the list of workstream projects/boards (e.g. Infra, Data Validation, Cutover, Defects) and their Jira project keys so the LLM's inferred workstream can map to a real project.
3. **9.3 Priority scheme** — Confirm your Jira priority field's allowed values (e.g. Highest/High/Medium/Low/Lowest) so the review UI offers matching options.
4. **9.4 Duplicate detection scope** — Confirm whether duplicate checking should search only "open" issues or all issues, and within which project(s) (all workstreams vs. just the suggested one).
5. **9.5 Meeting identification** — Should meeting title/date be parsed automatically from the transcript filename/content, or entered manually per upload?

---

### 10. Future Enhancements (out of scope for v1)

- Support additional transcript sources (Zoom, Otter.ai).
- Automatic name-to-Jira-user mapping/assignment using a team roster.
- Automatic transcript pickup from a SharePoint/Teams folder (no manual upload).
- Multi-user hosted version for other coordinators.
- Slack/Teams notification when tickets are created.

---

### 11. Summary of Key Decisions (from requirements interview)

| Topic | Decision |
|---|---|
| Input source | Microsoft Teams native transcript export, manually uploaded |
| Extraction method | LLM-based (Anthropic Claude) |
| Captured fields | Task + assignee (free text), with due date & priority added during manual review |
| Workflow | Review/edit screen before ticket creation (not auto-create) |
| Jira structure | Multiple projects/boards per workstream; LLM infers, user confirms |
| Assignee handling | Free text only, no Jira user auto-assignment |
| Ticket type | Jira Task |
| Interface | Local Streamlit web app |
| History | Persisted locally (SQLite) |
| Duplicate handling | Flag/link likely duplicates before creating new tickets |
| Jira type | Jira Cloud |
| Data sensitivity | No redaction needed; transcripts may be sent to Claude API |
| Tech stack | Python + Streamlit + Anthropic SDK + Jira REST API + SQLite |
| Reporting | Lightweight dashboard: counts by meeting, workstream, assignee |
