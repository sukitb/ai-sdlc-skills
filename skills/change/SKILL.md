---
name: change
description: >
  Route a product change through one playbook (spec, implement, verify, or
  correct) chosen from the state of its intent in the repo and the request;
  /change setup prepares an existing repo for this workflow. Run with
  /change, optionally naming the playbook (/change verify).
disable-model-invocation: true
user-invocable: true
---

# Change

Every change moves through written artifacts (intent, spec, plan, evidence) with a checkpoint between them where a person decides whether to go on. This skill picks the playbook for where the change is now and follows it exactly.

**The operator** is the person running this session, usually the engineer doing the work. Every checkpoint asks the operator, and a short "accept", "ok", or "go on" is enough. Never ask who holds a role. If the project's agent instructions name reviewers (for example a tech lead for tier 3, a designer for new UI patterns), remind the operator to get their view at that checkpoint; the operator still decides. Business questions belong to whoever the intent says decides them: list them for the operator to ask, and never answer them yourself.

## 1. Load the project's rules

Before choosing anything, read the project's agent instructions (`CLAUDE.md` or `AGENTS.md`), and `intent/PROJECT.md` if it exists (documents, people, milestones, releases; specs and intents state only what differs from it). It lists policy skills, such as a UI behaviour baseline or design guidelines (`templates/ui-baseline/` is an example), each with when it applies; load only those that apply to this change, when the change reaches them. These rules are the default for everything a spec does not say; every playbook applies them. If the project lists no commands or rules, say so once, suggest `/change setup`, and continue.

## 2. Pick the playbook

Find the change: the slug the user names, or the only active directory under `intent/` (ignoring `intent/archive/`, which holds completed or dropped changes). "Accepted" means committed: these playbooks commit an intent or spec only once the operator accepts it, so an uncommitted draft is not accepted. Where `intent/` is not in a git repository (a local workspace folder), acceptance is instead an `Accepted: <date>` line under the title, written when the operator accepts; a file without it is a draft.

Take the first row that matches:

| # | When | Playbook |
| --- | --- | --- |
| 1 | The user names a playbook | that one |
| 2 | The user says an agent repeated a mistake | `playbooks/correct.md` |
| 3 | The user asks to review, check, or verify a change | `playbooks/verify.md` |
| 4 | No accepted intent, and the change touches rules, contracts, data, or more than one file | none: say an accepted intent is needed (the `write-intent` skill writes one) and offer to write it |
| 5 | Accepted intent, no accepted spec | `playbooks/spec.md` (its first step decides the tier; tier 1 continues into implement) |
| 6 | Accepted spec | `playbooks/implement.md` |

A one-line fix with no rule, contract, or data change needs no intent: use implement as tier 1.

If two rows could apply or the slug is unclear, ask the operator which. Do not guess.

## 3. Follow it

- State the playbook and the row that chose it before starting, and again at the top of your final reply: `Playbook: <name> (row <n>: <state>)`.
- Read the playbook file in full. Copy its steps verbatim as your todo list, up to and including the next checkpoint, and do them in order; add the steps after a checkpoint once the operator accepts, so no step sits open while you wait. A step that does not apply stays on the list as `n/a: <reason>`.
- When a step names a principle, read `principles/<name>.md` before applying it.
- Stop at every checkpoint and wait for the operator. When they accept, continue in the same session.

## 4. Always

- Never answer an open question that belongs to someone else; keep it visible with who can answer it. If the operator chooses to proceed on an assumption, record it as theirs.
- Use the project's own way of integrating work (branches, pull requests, or none); these playbooks do not require one.
- Use beyond the test environment needs the approval named in the intent's Release line, relayed by the operator. `templates/hooks/release-gate.sh` enforces it as a `PreToolUse` hook.
- Shared formats and terms live in `intent/GLOSSARY.md` (`templates/GLOSSARY.md`); reference them, never re-decide them.

## Principles

| Principle | Apply when |
| --- | --- |
| `prove-it-works` | before saying anything is done |
| `test-behavior` | writing, changing, or keeping a test |
| `encode-lessons` | the same correction or review finding appears a second time |
| `prototype-forks` | a design choice could be settled by running something |
