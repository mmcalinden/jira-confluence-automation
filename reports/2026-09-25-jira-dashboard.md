# Status Report: Jira Sprint Dashboard

**Reporting period:** 2026-09-23 to 2026-09-25  
**Report owner:** Micheal McAlinden  
**Overall status:** Amber

## Summary

The first-version Jira sprint dashboard has a documented scope, acceptance criteria, configuration inputs, and technical direction. Reporting assets are also in place and have been reviewed against the project requirements. Implementation has not started yet; six implementation decisions remain open, so the project is at risk of schedule drift until the application framework, Jira authentication approach, target identifier, charting approach, sprint-selector window, and manual-refresh behavior are confirmed.

## Accomplishments

- Defined the dashboard goals, target users, first-version scope, and out-of-scope features in the [Jira sprint dashboard requirements](../REQUIREMENTS.md).
- Documented acceptance criteria for active-sprint defaults, recent-sprint selection, burndown data, `Done` status-category handling, refresh behavior, credential protection, and actionable errors.
- Created and reviewed the reusable reporting template, instructions, and example in the [reports folder](.).

## In Progress

- **Implementation decisions:** Resolve the framework and route, Jira Cloud authentication format, board/project identifier, charting library, recent-sprint window, and manual-refresh behavior before implementation begins. Target completion: 2026-10-02.
- **Dashboard implementation:** No code has been started. After the implementation decisions are confirmed, build the server-side Jira integration and desktop-focused dashboard against the documented acceptance criteria. Expected completion date: to be established after the decisions are resolved.

## Risks and Blockers

| Risk or blocker | Impact | Owner | Mitigation or decision needed | Due date |
|---|---|---|---|---|
| The application framework and route are not selected. | High | Micheal McAlinden | Confirm the existing application entry point and the route where the dashboard will live. | 2026-10-02 |
| Jira authentication format and board/project configuration are not selected. | High | Micheal McAlinden | Confirm the deployment credential format and whether the configured target uses a board ID, project key, or both; keep all credentials server-side. | 2026-10-02 |

## Metrics

| Metric | Current | Target | Trend | Notes |
|---|---:|---:|---|---|
| First-version capability areas specified | 9/9 | 9/9 | Flat | Requirements cover Jira connection, secure configuration, one target, sprint selection, burndown, completion summary, refresh, and desktop UI. |
| Open implementation decisions | 6 | 0 | Flat | Decisions are listed in the requirements document and must be resolved before implementation. |
| Dashboard implementation started | No | Yes | Flat | Implementation is the next delivery phase after decisions are confirmed. |

## Next Period

- Confirm the application framework, route, and Jira credential/configuration conventions.
- Decide the charting library, recent-sprint window, and whether a manual refresh control is needed.
- Create the initial dashboard implementation plan and establish an implementation delivery date.

## Decisions and Support Needed

- Confirm the six open implementation decisions by 2026-10-02: framework/route, Jira authentication format, board/project identifier, charting library, recent-sprint window, and manual-refresh behavior.
- Confirm whether manual refresh is required in addition to page-load/reload refresh by 2026-10-02.

## Links and References

- [Jira sprint dashboard requirements](../REQUIREMENTS.md)
- [Meeting Notes Action Item Processor technical specification](../project_spec.md)
- [Report template](./template.md)
- [Report instructions](./instructions.md)
