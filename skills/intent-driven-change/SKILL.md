---
name: intent-driven-change
description: >
  Deliver a product change from a short intent through a right-sized spec,
  implementation, evidence, release gate, and amendments. Use when a change
  comes from user or customer feedback, touches more than one file or system
  (schema, API, integration, UI), or must be promoted through shared
  environments. Picks the amount of up-front writing by risk, so UI tweaks
  stay light and contract or data changes stay strict.
user-invocable: true
---

# Intent-Driven Change

A change is a chain of small, checkable artifacts. Each artifact answers one question and stays short enough to be read in one sitting. Write less for reversible changes, more for changes that touch data, contracts, or other teams.

```mermaid
flowchart LR
  F[Feedback / request] --> I[Intent]
  I --> T{Tier}
  T -->|UI / wording| P[Prototype + go]
  T -->|logic / contract| S[Spec]
  T -->|data / integration| S2[Spec + rollback note]
  P --> B[Build + evidence]
  S --> B
  S2 --> B
  B --> R{Release gate}
  R -->|approved| D[Promote + docs]
  R -->|held| H[Stay on dev]
  D --> A[Amendments]
```

## 1. Intent (always, ≤ 1 page)

One folder per change: `intent/<slug>/intent.md`. Sections, in this order:

| Section | Content |
| --- | --- |
| Problem | What the user saw, with the date and the evidence (report, ticket, screenshot path). |
| Outcome | What the user will be able to do afterwards. Behaviour, not layout. |
| Affected | Users, screens, tables, integrations, environments. |
| Constraints | Things that cannot change (contracts, data, customer systems). |
| Open questions | Each with an owner and the date asked. |
| Release | Target environment and **who approves promotion**. |
| Tier | 1, 2, or 3 from §2, with one line of reasoning. |

An intent is accepted when the requester says so. Record acceptance as a commit, not a status field that drifts.

## 2. Tier: how much to write before code

| Tier | Change | Write before code | Review |
| --- | --- | --- | --- |
| 1 | UI, wording, layout, formatting, ordering | `prototype.html` or an annotated screenshot | Review on the running dev build, not the prototype |
| 2 | Business logic, validation rules, API shape, parsing rules | `spec.md`: rules as tables, acceptance list, test list | Accept spec before code |
| 3 | Schema, migrations, persisted data, external integrations, anything two teams depend on | Tier 2 plus a **Compatibility** section: behaviour when code is rolled back but data is not, and when the other side is older | Accept spec; keep one owner for sequencing |

Rules:

- A spec describes behaviour and contracts. It names fields, states, messages, and limits. It does not describe pixel layout; layout lives in the prototype and changes freely until review.
- Cross-cutting choices (terminology, column language, date and number formats) go in one shared `intent/GLOSSARY.md`, referenced, never repeated per spec.
- Quick fixes with no tier-2 or tier-3 surface need no intent. They need a one-line entry in the relevant log or the PR description, stating the rule that changed.
- Mixing tiers in one change pulls the whole change up to the highest tier.

## 3. Spec shape (tier 2 and 3)

Keep to these sections; cut any that would be empty:

1. **Summary** — three sentences.
2. **Rules** — tables of input → outcome. Every row is testable.
3. **Acceptance** — numbered, observable, each mapped to a test or a manual check.
4. **Tests** — files or scenarios; unit for rules, one end-to-end per acceptance path.
5. **Compatibility** (tier 3) — old code with new data, new code with old data, rollback path, migration direction.
6. **Out of scope** — explicit, with the follow-up intent name when known.
7. **Deploy** — environments, order, env vars, publications, and what the docs update after release.
8. **Amendments** — appended later; see §6.

Target length: a tier-2 spec fits in 150 lines. Past that, split the intent.

## 4. Build and evidence

- One branch and one PR per intent. Independent intents may run in parallel with separate owners; shared files have one integrator.
- The PR description links the intent and lists which acceptance items are covered by which check.
- Evidence per PR: the focused tests, plus one screen capture or log per acceptance path that only a running system can show. Store it next to the intent or in a dated report folder; the PR links it.
- Test data: use labelled fixtures (`TEST-*`) that can be deleted, never the customer's live records, on any shared environment. Record any paid resource (OCR pages, API credits, emails) spent, and ask before exceeding the amount the intent budgeted.
- Dirty or unfamiliar checkout: work in a fresh worktree from the integration branch.

## 5. Release gate (before any promotion)

Promotion to a shared environment beyond dev is a decision, not a step. Before promoting:

1. Read the intent's **Release** line. If the approver is not recorded as having approved for this round, stop and ask. "Deployed to dev" is not approval.
2. State the current release id of the target and the one about to be deployed.
3. Confirm every intent in the batch is at the same gate; one held intent holds the batch unless it can be excluded cleanly.
4. After deploy: health check, one smoke per intent on the target, release id recorded in the PR or report.

User-facing docs (manuals, change notes) follow approval, not deploy. Draft them on dev; publish them with the promotion.

## 6. Amendments

When code diverges from an accepted spec, do not rewrite history:

- Append `## Amendments` to the spec: date, branch or PR, what changed, why, and what the user sees differently.
- One amendment per decision; a cross-cutting decision gets one glossary entry and a one-line pointer in each affected spec.
- If amendments exceed roughly a third of the spec, the tier was wrong or the intent was too wide; note that in the intent's next round.

## 7. Round close

At the end of a feedback round, produce one short page:

| Intent | Tier | PR | Evidence | Release | Open questions |
| --- | --- | --- | --- | --- | --- |

and a list of decisions still waiting on someone else, each with owner and date. This page is the input to the next round and the source for release notes.

## Anti-patterns this skill exists to stop

- Deploying to a shared environment because the build passed, without the named approver.
- Writing a 500-line spec for a formatting change, then amending it five times after seeing the screen.
- Deciding a shared term or format inside one spec and re-deciding it in the next.
- Testing on customer records because fixtures were not prepared.
- Writing the manual before the release decision.
- A migration whose rollback story is "we won't roll back".
