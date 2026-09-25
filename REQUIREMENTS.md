# Jira Sprint Dashboard Requirements

## 1. Overview

Build a Jira dashboard that gives the delivery team a fast, glanceable view of sprint progress during daily stand-ups. The dashboard will be added to the existing application and deployed locally or on the internal company network.

## 2. Goals

- Make current sprint health easy to understand at a glance.
- Show how much work is complete versus remaining.
- Support quick stand-up conversations without requiring users to inspect individual Jira issues.
- Use live data from Jira Cloud.

## 3. Target Users

The primary audience is the whole delivery team, including team members who need a shared view during stand-ups.

## 4. Functional Requirements

### 4.1 Jira integration

- Connect to Jira Cloud through the Jira API.
- Use a server-side shared Jira credential.
- Store the credential securely using an environment variable or deployment secret store.
- Do not expose the credential to browser clients.
- Make the Jira board or project configurable through environment settings.

### 4.2 Sprint selection

- Show the active sprint by default.
- Provide a selector for recent sprints.
- The first version targets one configured board.

### 4.3 Sprint progress

- Display a sprint burndown chart.
- Display a completion summary.
- Count an issue as complete when its Jira status category is `Done`.
- Use the Jira data available for the selected sprint.

### 4.4 Data refresh

- Load or refresh data when the dashboard is opened or reloaded.
- Provide a manual refresh control if supported by the existing application pattern.
- Real-time updates and periodic background refresh are not required for the first version.

## 5. User Interface Requirements

- Prioritize desktop monitors used in a team room or office.
- Use a clean, Jira-like light theme.
- Optimize for quick comprehension rather than detailed issue investigation.
- Present summary cards and charts as the primary content.
- An issue-level table with filtering and sorting is not required for the first version.

## 6. Non-Functional Requirements

- Keep Jira credentials on the server side.
- Surface Jira connection, authentication, and data-loading errors clearly to users.
- Preserve the existing application's conventions for routing, styling, configuration, and error handling.
- Avoid requiring users to configure a board or credential through the client UI when environment configuration is available.

## 7. First-Version Scope

The first usable version includes:

1. A Jira Cloud API connection.
2. Secure server-side credential configuration.
3. One environment-configured board or project.
4. Active-sprint default selection.
5. Recent-sprint selector.
6. Burndown chart.
7. Completion summary based on status category `Done`.
8. Page-load/reload refresh behavior.
9. Desktop-focused Jira-like light UI.

## 8. Out of Scope for the First Version

- Multiple selectable boards.
- Jira Server or Data Center support.
- Jira OAuth 2.0 user sign-in.
- Real-time Jira updates.
- Periodic automatic refresh.
- Mobile and tablet optimization.
- Detailed issue table, filtering, and sorting.
- Velocity and sprint-over-sprint trend reporting.
- Team workload reporting.
- Public internet deployment.

## 9. Acceptance Criteria

- A user can open the dashboard and see the configured board's active sprint without selecting it manually.
- A user can select a recent sprint and view its corresponding progress.
- The dashboard displays a burndown chart for the selected sprint.
- The dashboard displays a completion summary distinguishing `Done` work from remaining work.
- Issues in Jira's `Done` status category are treated as complete regardless of the specific status name.
- Reloading the page retrieves current data from Jira.
- Jira credentials are not present in client-side code or browser-delivered configuration.
- Missing or invalid Jira configuration produces a clear, actionable error.
- The layout is readable on a desktop monitor and supports quick stand-up discussions.

## 10. Configuration Inputs

The implementation should define environment settings for at least:

- Jira base URL.
- Server-side Jira credential.
- Configured Jira board or project identifier.

Exact variable names and whether the credential uses a username/API-token pair or another Jira Cloud server credential format should follow the existing application's deployment conventions.

## 11. Open Implementation Decisions

These details were not selected during requirements discovery and should be resolved during implementation:

- The existing application's framework and route where the dashboard will live.
- The exact Jira API authentication format supported by the deployment.
- Whether the configured target is identified by board ID, project key, or both.
- The charting library and visual details of the burndown chart.
- The exact recent-sprint window shown in the selector.
- Whether a manual refresh button is included in addition to page-load refresh.
