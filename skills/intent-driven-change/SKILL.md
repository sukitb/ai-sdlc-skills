---
name: intent-driven-change
description: >
  Deliver an accepted intent.md through a right-sized spec, plan,
  implementation, evidence, release gate, and amendments. Use when
  implementing a change that has an intent, touches more than one file or
  system (schema, API, integration, UI), or must be promoted through shared
  environments. Picks the amount of up-front writing by risk tier, so UI
  tweaks stay light and contract or data changes stay strict.
user-invocable: true
---

# Intent-Driven Change

A change is a chain of small, checkable artifacts committed to the repo. Each answers one question, is short enough to read in one sitting, and is read by the next step. Write less for reversible changes, more for changes that touch data, contracts, or other teams.

```mermaid
flowchart LR
  I[Accepted intent] --> T{Tier}
  T -->|1 UI / wording| P[Prototype]
  T -->|2 logic / contract| S[Spec]
  T -->|3 data / integration| S3[Spec + compatibility]
  S --> PL[Plan]
  S3 --> PL
  P --> B[Build + evidence]
  PL --> B
  B --> RV[Review]
  RV --> R{Release gate}
  R -->|approved| D[Promote + docs]
  R -->|held| H[Stay on dev]
  D --> A[Amendments]
```

## 1. Input: an accepted intent

Start from `intent/<slug>/intent.md` merged to the integration branch. It must have Problem, Outcome, Affected, Constraints, Open questions, and Release. If there is no intent, or a section is missing, write or complete it with the `write-intent` skill (or its template) and get it accepted first. Do not fill the gaps with guesses.

Open questions that block the outcome stay open; carry them into the spec or ask their owner. Do not answer them yourself.

## 2. Tier: how much to write before code

Decide the tier from the intent and the codebase. Record it with one line of reasoning at the top of `spec.md` (tier 2–3) or in the PR description (tier 1).

| Tier | Change | Write before code | Review before code |
| --- | --- | --- | --- |
| 1 | UI, wording, layout, formatting, ordering | `prototype.html` or an annotated screenshot | None; review on the running dev build |
| 2 | Business logic, validation rules, API shape, parsing rules | `spec.md`, then `plan.md` | Product owner accepts spec; engineer accepts plan |
| 3 | Schema, migrations, persisted data, external integrations, anything two teams depend on | Tier 2 with the spec's **Compatibility** section | As tier 2, plus a tech lead on the plan; one owner for sequencing |

- Mixing tiers pulls the whole change to the highest tier.
- Quick fixes with no tier-2 or tier-3 surface need no intent. State the rule that changed in one line in the PR description.
- Cross-cutting choices (terminology, column language, date and number formats) go once in `intent/GLOSSARY.md` and are referenced, never re-decided per spec.

## 3. Spec (tier 2 and 3): what and under which rules

`intent/<slug>/spec.md` from `templates/spec.md`. It describes behaviour and contracts: fields, states, messages, limits. Not pixel layout (that lives in the prototype) and not file-level implementation (that lives in the plan).

Sections, cutting any that would be empty:

1. **Summary** — tier line, then three sentences.
2. **Rules** — tables of input → outcome; every row testable.
3. **Acceptance** — numbered, observable, each mapped to a test or manual check.
4. **Concerns** — where the intent conflicts with a policy (security, privacy, brand, compliance, UX standard) or two policies conflict. Each with the policy, the conflict, and the named policy owner. Apply any policy skills available in the session while writing the spec; flag what they cannot reconcile.
5. **Compatibility** (tier 3) — old code with new data, new code with old data, rollback path, migration direction.
6. **Out of scope** — with the follow-up intent slug when known.
7. **Deploy** — environments, order, env vars, publications, docs updated after release.
8. **Amendments** — appended later; see §8.

The product owner accepts the spec by merging it, after every Concern is resolved with its owner. Target length: 150 lines; past that, split the intent.

After writing the spec, stop and ask the product owner to accept it. Do not draft the plan in the same session: review often changes rules, and a plan written against an unaccepted spec is rework the reviewer then has to read twice.

## 4. Plan (tier 2 and 3): how

`intent/<slug>/plan.md` from `templates/plan.md`, written after the spec is accepted and before any code changes. Read the codebase in plan mode or read-only; do not edit files while planning.

- **Files that change**, new and modified.
- **Order of work**, each step small enough to verify on its own.
- **Risks**: what this could break, the riskiest step, and alternatives rejected with the reason.
- **Proof**: which check proves each acceptance item from the spec.

Iterate until an engineer who never saw the conversation could implement from the plan alone. The engineer (and for tier 3 a tech lead) accepts it; commit it before implementation starts. If implementation departs from the plan, update `plan.md` in the same commit as the code.

## 5. Build and evidence

- One branch and one PR per intent. Independent intents may run in parallel in separate worktrees with separate owners; shared files have one integrator.
- The PR links the intent, spec, and plan, and maps each acceptance item to the check that covers it.
- Verify before reporting done: run the project's build, tests, and lint and include their output. For UI, compare a screenshot of the running build with the prototype.
- Bug fixes: first write a test that reproduces the bug, confirm it fails for the expected reason, and commit it. Then fix the code without editing that test.
- Never weaken a check to pass it: no skipped, deleted, or loosened tests in a change that fixes the code they test.
- Evidence per PR: the focused tests, plus one screen capture or log per acceptance path that only a running system can show. Store it next to the intent or in a dated report folder; the PR links it.
- Test data: labelled fixtures (`TEST-*`) that can be deleted, never live customer records, on any shared environment. Record any paid resource spent (OCR pages, API credits, emails) and ask before exceeding the intent's budget.
- Dirty or unfamiliar checkout: work in a fresh worktree from the integration branch.

## 6. Review

- The diff is reviewed against the spec and the plan, not only for bugs. A divergence is either fixed or recorded as an amendment (§8) and a plan update.
- The agent that wrote the change never approves or merges it. A human code owner approves.
- When review flags the same mistake twice, add the correction to the repo's agent instructions (`CLAUDE.md` or `AGENTS.md`).

## 7. Release gate (before any promotion)

Promotion to a shared environment beyond dev is a decision, not a step. Before promoting:

1. Read the intent's **Release** line. If the approver has not approved this round, stop and ask. "Deployed to dev" is not approval.
2. State the target's current release id and the one about to be deployed.
3. Confirm every intent in the batch is at the same gate; one held intent holds the batch unless it can be excluded cleanly.
4. After deploy: health check, one smoke per intent on the target, release id recorded in the PR or report.

User-facing docs (manuals, change notes) follow approval, not deploy. Draft them on dev; publish them with the promotion.

This section is advisory: an agent can skip it. Where promotion must never happen without approval, back it with a hook that blocks the deploy command; `templates/hooks/release-gate.sh` is a starting point, registered as a `PreToolUse` hook on `Bash` in the project's `.claude/settings.json`.

## 8. Amendments

When code diverges from an accepted spec, do not rewrite history:

- Append to the spec's `## Amendments`: date, PR, what changed, why, and what the user sees differently. Update `plan.md` in the same commit.
- One amendment per decision; a cross-cutting decision gets one glossary entry and a one-line pointer in each affected spec.
- If amendments exceed roughly a third of the spec, the tier was wrong or the intent was too wide; note it in the round close.

## 9. Round close

At the end of a feedback round, fill `templates/round-close.md`: one row per intent with tier, PR, evidence, release, open questions, and days from intent accepted to merged (from git timestamps), then the decisions still waiting on someone else, each with owner and date. This page is the input to the next round and the source for release notes.

## Anti-patterns this skill exists to stop

- Deploying to a shared environment because the build passed, without the named approver.
- A 500-line spec for a formatting change, then five amendments after seeing the screen.
- Code started before anyone could read how it would be built.
- A plan that no longer matches the merged diff.
- A bug "fixed" by editing the test that caught it.
- Deciding a shared term or format inside one spec and re-deciding it in the next.
- Testing on customer records because fixtures were not prepared.
- Writing the manual before the release decision.
- A migration whose rollback story is "we won't roll back".
