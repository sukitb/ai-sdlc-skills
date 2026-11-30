# Plan: amount-limits

Spec: [spec.md](spec.md) · Accepted by: Ploy — 2026-11-25

## Files that change
- src/claims/amounts.py (modified) — add `validate_amount(amount: Decimal) -> Decimal`, raising `InvalidAmount` with the spec's messages
- src/claims/store.py (modified) — `add_claim` calls `validate_amount` before saving
- tests/test_amounts.py (modified) — one case per rule row and both boundaries
- tests/test_store.py (modified) — a rejected amount is not saved

## Order of work
1. Tests for each rule row — verified by: make test fails for the new cases
2. `validate_amount` — verified by: make test
3. `add_claim` calls it — verified by: make test

## Risks
- Could break: existing callers of `add_claim` that pass out-of-range amounts (none in the codebase)
- Riskiest step: boundary at exactly 1,000,000
- Rejected alternatives: validating inside `parse_amount` — parsing and policy change for different reasons

## Proof
| Acceptance item | Check |
| --- | --- |
| 1 | tests/test_amounts.py::test_negative |
| 2 | tests/test_amounts.py::test_above_limit |
| 3 | tests/test_amounts.py::test_boundaries |
