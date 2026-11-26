# Intent: report-date-format

Author: Nok (claims operations) · Source: ticket CLM-412 · Record: CLM-412

## Problem
Claims handlers misread dates in the claims report: `2026-03-04` is read as 3 April. Reported 2026-11-10 in CLM-412 with two misfiled claims as evidence.

## Outcome
Handlers read every date in the claims report in the same format they use everywhere else in the product.

## Affected
- Users: claims handlers
- Screens / workflows: claims report
- Systems / data: none
- Environments: dev, uat

## Constraints
- Stored dates and the finance export stay ISO 8601; only the report display changes.

## Out of scope
- Dates in the finance export.

## Open questions
| Question | Owner | Asked | Answer |
| --- | --- | --- | --- |

## Release
- Target environment: uat
- Promotion approved by: Nok — not yet
