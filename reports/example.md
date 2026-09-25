# Status Report: Customer Portal Accessibility

**Reporting period:** 2026-09-18 to 2026-09-25  
**Report owner:** Jordan Lee  
**Overall status:** Amber

## Summary

Keyboard navigation and screen-reader support are on track for the core customer portal flows. The checkout audit found one high-impact focus-order issue that requires a design decision before the final release candidate. The team expects to remain within the release window if that decision is made by 2026-09-28.

## Accomplishments

- Completed accessibility testing for sign-in, account settings, and order history.
- Resolved 14 of 18 issues identified in the previous audit.
- Added automated keyboard-navigation checks to the portal end-to-end test suite.

## In Progress

- **Checkout focus order:** Engineering has prepared a fix; UX is reviewing the revised interaction and will confirm the approach by 2026-09-28.
- **Screen-reader announcements:** QA is retesting validation and error messages on mobile layouts, with completion expected by 2026-09-30.

## Risks and Blockers

| Risk or blocker | Impact | Owner | Mitigation or decision needed | Due date |
|---|---|---|---|---|
| Checkout focus order is inconsistent after applying a discount code. | High | Priya Shah | Approve the proposed interaction pattern so engineering can merge the fix. | 2026-09-28 |

## Metrics

| Metric | Current | Target | Trend | Notes |
|---|---:|---:|---|---|
| Critical accessibility issues open | 1 | 0 | Down | Five critical issues were open at the start of the period. |
| Core flows passing keyboard checks | 8/9 | 9/9 | Up | Checkout remains the only failing flow. |
| Automated accessibility checks | 32 | 35 | Up | Three checks were added this period. |

## Next Period

- Merge and verify the checkout focus-order fix.
- Complete the mobile screen-reader retest.
- Publish the updated accessibility conformance summary.

## Decisions and Support Needed

- UX approval of the checkout interaction pattern is needed by 2026-09-28 from Priya Shah.

## Links and References

- [Accessibility audit results](https://example.com/accessibility-audit)
- [Portal end-to-end test report](https://example.com/portal-e2e-report)
