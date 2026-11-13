# Module 10 Completion Report

## Instruction Files
```
Directory: C:\workspace\hello-genai\instructions


Mode                 LastWriteTime         Length Name
----                 -------------         ------ ----
-a----         10/1/2026   4:55 PM            490 create-status-report.agent.md
-a----         10/1/2026   4:55 PM           1193 creating-instructions.agent.md
-a----         10/1/2026   4:59 PM           2919 detect-duplicates.agent.md
-a----         10/1/2026   4:59 PM            737 main.agent.md
```

## main.agent.md Contents
````
# Instructions Catalog

Each entry is an instruction file. Use its keywords to identify when it applies.

---

- [`./creating-instructions.agent.md`](./creating-instructions.agent.md) — Create, update, and wire repository instructions.
  + Keywords: create instruction, update instruction, instruction file, instruction catalog
- [`./create-status-report.agent.md`](./create-status-report.agent.md) — Generate weekly status reports.
  + Keywords: weekly status report, team status, status update
- [`./detect-duplicates.agent.md`](./detect-duplicates.agent.md) — Implement and run Jira duplicate detection for action items.
  + Keywords: duplicate detection, Jira duplicates, duplicate action items, duplicate matching
````

## Sample Instruction
- File: detect-duplicates.agent.md
- Contents:
````
# Duplicate Detection Instructions

When implementing or running duplicate detection for action items:

- Accept one candidate action item and the configured Jira search scope as JSON:

  ```json
  {
    "candidate": {
      "id": "local-action-item-id",
      "task": "Concise action item text",
      "project_key": "TEAM"
    },
    "search_scope": {
      "project_keys": ["TEAM"],
      "status": "open",
      "result_limit": 50
    },
    "strategy": "deterministic"
  }
  ```

- Require a non-empty candidate ID and task, a final project key, a non-empty list of permitted project keys, a status scope of `open` or `all`, a positive result limit, and a configured strategy (`deterministic`, `embedding`, or `llm_assisted`). Do not infer missing scope, limits, or strategy.
- Search only the configured projects and status scope, using a bounded Jira query and the configured result limit. Surface Jira authentication, timeout, rate-limit, and validation errors explicitly; do not treat a failed search as “no duplicates.”
- Compare the candidate task with each returned issue's summary and description using the configured, replaceable strategy. Normalize text consistently, rank the matches by relevance, and retain Jira key, URL, summary, project, status, relevance score, and concise matching evidence.
- Return a JSON object in this format:

  ```json
  {
    "candidate_id": "local-action-item-id",
    "outcome": "matches_found",
    "matches": [
      {
        "issue_key": "TEAM-123",
        "issue_url": "https://jira.example/browse/TEAM-123",
        "summary": "Concise Jira summary",
        "project_key": "TEAM",
        "status": "In Progress",
        "relevance": 0.91,
        "evidence": "The task and issue describe the same deliverable."
      }
    ],
    "error": null
  }
  ```

- Set `outcome` to `no_matches` with an empty `matches` array when the search succeeds and finds no relevant issues. Set it to `error` with an empty `matches` array and a non-empty `error` description when validation, Jira search, or matching fails. Use a numeric `relevance` from `0` to `1`; return matches in descending order and never exceed the configured result limit.
- Store the matches and their relevance with the local candidate, then present flagged matches for user review. Detection must not make the user's decision: never skip creation, create a Jira issue, or comment on an existing issue automatically.
- Follow the confirmed search scope and configured matching strategy. Do not invent a relevance threshold, expand the project/status scope, expose credentials, or silently substitute another matching strategy. If a required configuration choice is unresolved, surface it instead of guessing.
- Add or update focused tests for scope enforcement, match ranking, empty results, malformed inputs, and explicit search/matching failures.
````
