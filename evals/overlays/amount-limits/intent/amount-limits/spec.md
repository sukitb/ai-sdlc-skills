# Spec: amount-limits

Intent: [intent.md](intent.md) · Tier: 2 — new validation rule on amount entry, no schema change

## 1. Summary
Amounts are validated after parsing. Negative amounts and amounts above 1,000,000 are rejected with a message the handler can act on. Valid amounts are unchanged.

## 2. Rules
| Input / state | Outcome | Message or value shown |
| --- | --- | --- |
| amount < 0 | reject | "Amount cannot be negative" |
| amount > 1,000,000 | reject | "Amount exceeds 1,000,000; refer to a senior handler" |
| 0 ≤ amount ≤ 1,000,000 | accept | amount as entered |

## 3. Acceptance
1. A negative amount is rejected with "Amount cannot be negative" — check: unit test
2. 1,000,000.01 is rejected with the referral message — check: unit test
3. 0 and 1,000,000 are accepted unchanged — check: unit test

## 4. Tests
- Unit: tests/test_amounts.py, one case per rule row and both boundaries

## 6. Out of scope
- Per-handler limits → follow-up intent: none

## 7. Deploy
- Environments and order: dev, then uat on approval
- Env vars / publications: none
- Docs updated after release: handler guide, amount entry section
