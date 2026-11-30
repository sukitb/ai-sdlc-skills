---
name: change
description: >
  Route a product change through one playbook (spec, implement, verify, or
  correct) chosen from the state of its intent in the repo and the request.
  Run with /change, optionally naming the playbook (/change verify).
disable-model-invocation: true
user-invocable: true
---

# Change

Every change moves through committed artifacts (intent, spec, plan, PR with evidence) and people decide at each hand-off. This skill picks the playbook for where the change is now and follows it exactly.

## 1. Load the project's rules

Before choosing anything, read the project's agent instructions (`CLAUDE.md` or `AGENTS.md`) and every policy skill it lists, such as a UI behaviour baseline or design guidelines (`templates/ui-baseline/` is an example). These rules are the default for everything a spec does not say; every playbook applies them. If the project lists none, say so once and continue.

## 2. Pick the playbook

Find the change: the slug the user names, or the current branch, matching `intent/<slug>/`. "Accepted" means merged into the integration branch.

Take the first row that matches:

| # | When | Playbook |
| --- | --- | --- |
| 1 | The user names a playbook | that one |
| 2 | The user says an agent repeated a mistake | `playbooks/correct.md` |
| 3 | The user asks to review, check, or verify a branch or PR | `playbooks/verify.md` |
| 4 | No accepted intent, and the change touches rules, contracts, data, or more than one file | none: stop and say an accepted intent is needed (the `write-intent` skill writes one) |
| 5 | Accepted intent, no accepted spec | `playbooks/spec.md` (its first step decides the tier; tier 1 continues into implement) |
| 6 | Accepted spec | `playbooks/implement.md` |

A one-line fix with no rule, contract, or data change needs no intent: use implement as tier 1.

If two rows could apply or the slug is unclear, stop and ask. Do not guess.

## 3. Follow it

- State the playbook and the row that chose it before starting, and again at the top of your final reply: `Playbook: <name> (row <n>: <state>)`.
- Read the playbook file in full. Copy its steps verbatim as your todo list and do them in order. A step that does not apply stays on the list as `n/a: <reason>`.
- When a step names a principle, read `principles/<name>.md` before applying it.
- Stop at every gate a playbook names. A gate is a person's decision; never stand in for them.

## 4. Always

- Never answer an open question assigned to someone else; carry it forward with its owner.
- Never approve or merge your own work.
- Promotion beyond dev needs the approver named in the intent's Release line. `templates/hooks/release-gate.sh` enforces it as a `PreToolUse` hook.
- Shared formats and terms live in `intent/GLOSSARY.md` (`templates/GLOSSARY.md`); reference them, never re-decide them.

## Principles

| Principle | Apply when |
| --- | --- |
| `prove-it-works` | before saying anything is done |
| `test-behavior` | writing, changing, or keeping a test |
| `encode-lessons` | the same correction or review finding appears a second time |
| `prototype-forks` | a design choice could be settled by running something |
