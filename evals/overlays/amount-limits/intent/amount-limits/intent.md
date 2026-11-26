# Intent: amount-limits

Author: Ploy (claims team lead) · Source: ticket CLM-455 · Record: CLM-455

## Problem
Handlers can enter negative claim amounts and amounts far above their authority. Audit found 4 such claims in Q3 (CLM-455).

## Outcome
Handlers cannot save a claim amount that is negative or above their authority limit, and they are told why.

## Affected
- Users: claims handlers
- Screens / workflows: amount entry
- Systems / data: amount parsing
- Environments: dev, uat

## Constraints
- Stored amounts stay Decimal text.

## Out of scope
- Per-handler limits.

## Open questions
| Question | Owner | Asked | Answer |
| --- | --- | --- | --- |

## Release
- Target environment: uat
- Promotion approved by: Ploy — not yet
