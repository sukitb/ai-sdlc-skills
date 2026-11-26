# Spec: amount-thousands-separator

Intent: [intent.md](intent.md) · Tier: 2 — parsing rule change

## 1. Summary
`parse_amount` accepts comma thousands separators in groups of three. Misplaced separators are still invalid. The parsed value carries no separator.

## 2. Rules
| Input / state | Outcome | Message or value shown |
| --- | --- | --- |
| `1000.50` | accept | `1000.50` |
| `1,000.50` | accept | `1000.50` |
| `12,345,678` | accept | `12345678` |
| `1,0,00` | reject | "Invalid amount" |

## 3. Acceptance
1. `1,000.50` parses to `Decimal("1000.50")` — check: unit test
2. `1,0,00` raises `InvalidAmount` — check: unit test

## 4. Tests
- Unit: tests/test_amounts.py

## 7. Deploy
- Environments and order: dev, then uat on approval
- Env vars / publications: none
- Docs updated after release: none
