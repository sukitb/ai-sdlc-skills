# Workflow concept

Status: v2. Combines Anthropic's [AI-native SDLC playbook](https://claude.com/resources/articles/the-ai-native-sdlc-playbook) (artifacts and human gates) with Lauren Tan's (poteto) [pstack](https://github.com/cursor/plugins/tree/main/pstack) structure (router, playbooks, principles, run-proven review, corrections encoded as checks).

## Shape

| Skill | Invoked | Role |
| --- | --- | --- |
| `write-intent` | by the model from plain language | The operator (usually the engineer) relays what a stakeholder asked; the skill writes `intent.md`, marking confirmed and assumed decisions. |
| `change` | only by a person typing `/change` (`disable-model-invocation: true`) | Router. Picks one playbook from the repo state and the request, then follows its steps verbatim. |

Playbooks inside `change`: `spec`, `implement`, `verify`, `correct`. Principles inside `change/principles/` are short single-rule files the playbooks cite by name.

```mermaid
flowchart TD
  SRC[idea / ticket / alert / scan] --> WI["write-intent"]
  WI --> G1{operator accepts intent}
  G1 --> R["/change: router"]
  R -->|accepted intent, no spec| PS[spec]
  R -->|accepted spec, or tier 1| PI[implement]
  R -->|review an open PR| PV[verify]
  R -->|same mistake again| PC[correct]
  PS --> G2{operator accepts spec}
  PI --> G3{operator accepts plan}
  G3 --> B[build + prove it works]
  B --> CI[CI: lint, types, tests, hooks]
  CI --> PV
  PV --> EV[run-proven findings + evidence]
  EV --> G4{operator}
  G4 -->|repeated finding| PC
  PC --> CI
  G4 --> G5{release approver, enforced by hook}
```

## Decisions

### 1. Router: free to choose, bound to follow
The agent does not improvise a process. Selection follows a fixed table over repo state and the user's request; the user can name a playbook (`/change verify`); ambiguous state means stop and ask. The chosen playbook and the reason are stated up front and in the final reply. Once chosen, the playbook's steps become the todo list verbatim; a step that does not apply is kept as `n/a: <reason>`.

### 2. Verify is adversarial and run-proven (from pstack `/interrogate`)
Restate the intent (intent + spec rules + acceptance + plan). Spawn several independent adversaries, different models where available, each in its own copy of the code, with one brief: break this change against the intent; prove each finding with a run; leave out anything not run. The lead reruns every finding and keeps those whose output shows a break of the spec or intent (a user-reachable crash breaks the intent even when the spec is silent). Judgment rules from `REVIEW.md` count when cited by location. Style, naming, and CI-enforced issues are not reported. Each kept finding names the check that would catch it next time. Verify never edits, approves, merges, or fixes. Cost: one session per adversary, so tier 2–3 by default.

### 3. Plan stays, shaped to catch a wrong direction early
poteto does not plan ("the best spec is code"); his codebase constrains agents enough that review is mostly evidence. Our environment still needs people to see what the agent will do before tokens go into implementation, and a plan is the baseline the diff is checked against. The plan borrows pstack's tools to stay short:

1. **Goal** in the agent's own words (pstack `in-your-own-words`): a reader spots a misunderstanding in seconds.
2. **Data shape and interfaces** that change (pstack `architect`): where a wrong direction is most expensive.
3. **Files and order of work.**
4. **Risks and rejected alternatives**; a fork that a run can settle gets a small prototype and its result.
5. **Proof** per acceptance item; verify's adversaries aim at the same items.

Reading 1–2 tells a person in minutes whether the direction is right. Tier 1 has no plan.

### 4. Policy moves into structure (from pstack `/correct`)
A mistake corrected twice is fixed at the highest level that works: architecture or API shape, then types, then a lint or CI check whose error names the fix, then a behaviour test, and prose last, for judgment calls only. Each new check is proven to fail on a real past mistake. The agent instructions file keeps a rule → enforcer table. `REVIEW.md` holds only judgment rules, each with an owner and what enforces it.

### 5. Kept from the playbook
Every stage ends in a committed artifact the next stage reads (intent, spec, plan, evidence). The operator decides at each checkpoint. The author never approves its own change. Promotion beyond dev needs the approver named in the intent, enforced by a hook. Tiers decide how much is written before code: tier 1 (UI, wording, format) none; tier 2 (logic, API, new data stores) spec and plan; tier 3 (changing existing data, schemas, or contracts that are relied on) adds compatibility and rollback.

### 6. Automation last
Don't automate a bad loop. CI-triggered stages (spec on intent merge, scheduled verification) come after verify and correct work by hand.

### 7. Project baseline: the default when a spec is silent
Agents fill gaps in a spec with guesses, especially in frontend behaviour, but writing basics into every spec buries the business rules. Each project keeps policy skills (e.g. `ui-baseline`) listed in its agent instructions; `/change` reads them before routing. Specs state only departures. Implement plans list every UI state and the screen whose pattern they copy; without a prototype, a known pattern copies the closest screen and a new pattern gets a prototype the operator sees first. Verify attacks the baseline states. Rules move from the baseline into components, lint, or tests as they get enforced. Not evaluated yet: needs a web fixture.

### 8. The operator decides; roles are optional
The first greenfield trial (solo engineer, omp) stalled on role gates: the agent asked who the engineer and tech lead were, and treated "merged into main by the PO" as acceptance. In practice the engineer runs everything and relays business answers. Now the person running the session (the operator) decides every checkpoint with a short "accept". Stakeholders own business answers; the intent marks each decision confirmed (by whom) or assumed (by the operator), and the agent never answers for them. Reviewers named in the project's agent instructions are reminders, not gates. No branch or pull-request mechanics are required: an intent or spec is committed once the operator accepts it, so committed means accepted. Tier 3 covers changes to existing data or contracts others rely on; a new store, including a new project, is tier 2.

### 9. Brownfield setup writes an index, not a description
An existing repo already holds its context in code; agents read code when a change needs it. `/change setup` writes only what code cannot tell: commands proven by running them, where to look first, rules paired with what enforces them, conflicting terms. The instructions file stays under 60 lines and points to anything longer (policy skills, `REVIEW.md`, `GLOSSARY.md`), loaded on demand. History and docs are mined by subagents that return at most ten findings with evidence each, never the material; only findings seen twice or already enforced are kept. No intents are back-filled for existing features: the next change writes one for itself, and its spec's Compatibility section records the behaviour that must stay. Borrowed from pstack: `create-verification-skill` (interview the repo, prove before handing over), `correct` (twice = a class), `automate-me` (parallel slice mining), `guard-the-context-window`. pstack has no single setup skill. Not evaluated yet: needs a brownfield fixture with history.

### 10. Spec length is for the reader; spec loading is for the agent
The spec has two readers with different limits. The operator's limit is attention: NASA's analysis of 2,528 inspections found that reading requirements faster than about 15 pages an hour cuts the defects found per page by 28-75% ([NASA](http://hdl.handle.net/2060/20180000092)), so a spec should be readable with care in about 15 minutes (about 150 lines), and anything bigger is split. The agent's limit is what is in context when it acts: a 150-line spec is a few thousand tokens, but it is read once and then buried under build output, and similar-but-wrong text hurts recall most ([Chroma, Context Rot](https://www.trychroma.com/research/context-rot); [Anthropic, Effective context engineering](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents)). So rules and acceptance items carry IDs, plans refer to IDs instead of copying text, each build step and each proof re-reads its items from disk, amendments strike the replaced rule where it stands, subagents get only their step's items, and policy skills load only when the change reaches them. A study of context files ([Evaluating AGENTS.md, ETH Zürich](https://arxiv.org/abs/2602.11988)) found repository overviews do not help and add over 20% cost, while specific instructions are followed; setup keeps the instructions file to non-obvious agreements for that reason.

### 11. Understand who uses what before reusing it; show screens with the spec
In the-mall trial the spec was rewritten three times because the agent took an existing banner table for the LIFF app's, when it served a public web shop outside the workspace. Reading more code per task did not prevent it; what was missing was the map of product surfaces: who uses each screen, endpoint, and entity. Setup now builds `intent/SYSTEM.md` once (one subagent per app, every row with evidence, including endpoints nothing in the workspace calls), and the spec playbook maps every existing thing a change reuses to its current users before writing rules. This is not the repository overview the ETH study found useless: it is read on demand at spec time, and it answers one question, who relies on this. The same trial showed screens must be seen to be accepted, so a change with a user-visible screen gets its prototype before the spec checkpoint, built from the real code with current next to proposed.

## Tests (principles)

- Assert observable behaviour. Check each test against two edits: break the behaviour, it must fail; change only internals, it must pass.
- Expected values come from the spec, not from the code under test.
- Bug fixes: failing test first when a cheap local path exists; otherwise the closest executable check. Prefer no new test over a bad one.
- Prove it works on the real artifact; a project-local `verify-<app>` skill (pstack `create-verification-skill`) gives agents a scripted way to drive the app.

## Evals

- Measure with and without the skill; drop assertions that pass in both.
- Blind the candidate: no meta words in paths, commits, or prompts.
- Routing is checked from transcripts (which playbook files were read), not self-report.

## History

v1 split the old `intent-driven-change` into `write-spec`, `implement-change`, and `review-change`, triggered by description. Evals showed `review-change` added nothing measurable over the base model (both review cases passed without it) and once rated a user-reachable crash as a suggestion. v2 replaces stage skills with the router and makes review run-proven.
