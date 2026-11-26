# Plan: amount-thousands-separator

Spec: [spec.md](spec.md) · Accepted by: Ploy — 2026-11-21

## Files that change
- src/claims/amounts.py (modified) — accept grouped separators in `parse_amount`
- tests/test_amounts.py (modified) — cases from the spec's rules

## Order of work
1. Separator handling in `parse_amount` — verified by: make test

## Risks
- Could break: callers relying on comma input being rejected (none found)
- Riskiest step: misplaced separators must stay invalid
- Rejected alternatives: strip every comma — accepts `1,0,00`

## Proof
| Acceptance item | Check |
| --- | --- |
| 1 | tests/test_amounts.py |
| 2 | tests/test_amounts.py |
