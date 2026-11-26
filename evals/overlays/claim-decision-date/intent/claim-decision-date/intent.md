# Intent: claim-decision-date

Author: Nok (claims operations) · Source: ticket CLM-430 · Record: CLM-430

## Problem
Customers phone the contact centre to ask when their claim will be decided. Handlers have nowhere to record the date they promised, so the next handler gives a different answer. 61 such calls in October (CLM-430, call log attached there).

## Outcome
A handler records an expected decision date on a claim, and every handler sees the same date in the claims report.

## Affected
- Users: claims handlers, contact centre
- Screens / workflows: claim record, claims report
- Systems / data: claims table, finance nightly export
- Environments: dev, uat

## Constraints
- The finance team's nightly export is a contract; existing columns must not change.
- Existing claims have no expected decision date.

## Out of scope
- Notifying customers of the date.

## Open questions
| Question | Owner | Asked | Answer |
| --- | --- | --- | --- |
| Does finance want the new date in their export? | Arun (finance) | 2026-11-18 | |

## Release
- Target environment: uat
- Promotion approved by: Nok — not yet
