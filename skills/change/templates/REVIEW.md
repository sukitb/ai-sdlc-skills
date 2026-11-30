# Review rules

Judgment rules that `/change verify` checks by hand. Every rule has an owner and says what enforces it. Once a lint, type, test, or CI check enforces a rule, update "Enforced by" and stop checking it by hand.

| Rule | Owner | Enforced by |
| --- | --- | --- |
| <e.g. every state-changing endpoint emits an audit event> | <name> | review (no check yet) |

Not reviewed: anything CI enforces, generated files (<paths>), style and naming without a rule above.
