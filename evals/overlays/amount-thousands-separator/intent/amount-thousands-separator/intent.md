# Intent: amount-thousands-separator

Author: Ploy (claims team lead) · Source: ticket CLM-470 · Record: CLM-470

## Problem
Handlers paste amounts like `1,000.50` from invoices and get "Invalid amount". Reported 2026-11-20 in CLM-470 with a screenshot.

## Outcome
Handlers can enter amounts with thousands separators, as they appear on invoices.

## Affected
- Users: claims handlers
- Screens / workflows: amount entry
- Systems / data: amount parsing
- Environments: dev, uat

## Constraints
- Stored amounts stay Decimal text without separators.

## Out of scope
- Other locales' separators.

## Open questions
| Question | Owner | Asked | Answer |
| --- | --- | --- | --- |

## Release
- Target environment: uat
- Promotion approved by: Ploy — not yet
