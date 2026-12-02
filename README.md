# ai-sdlc-skills

Skills for an AI-native software lifecycle, in the [Agent Skills](https://agentskills.io/) format. They follow Anthropic's [AI-native SDLC playbook](https://claude.com/resources/articles/the-ai-native-sdlc-playbook) for artifacts and human gates, and poteto's [pstack](https://github.com/cursor/plugins/tree/main/pstack) for structure: one router, playbooks followed verbatim, run-proven review, and repeated mistakes turned into checks.

## Install

```bash
npx skills add sukitb/ai-sdlc-skills --skill write-intent --skill change --agent '*'
```

`--agent '*'` links the skills for every supported agent. Check that your agent can see them: Claude Code reads `.claude/skills/`; omp reads `.agents/skills/` and also `.claude/skills/` unless `skills.enableClaudeProject` is off. A skill your agent cannot see is silently replaced by whatever similar skill it does see, so remove older copies (for example a previously installed `intent-driven-change` in `~/.agents/skills/`).

## Skills

The **operator** is whoever runs the session, usually the engineer doing the work. Stakeholders (product owner, customer, colleague) answer business questions; they do not need to use the skills. Every checkpoint asks the operator; a short "accept" is enough. Nothing requires branches or pull requests; use whatever the project already does.

**`write-intent`** turns what a stakeholder asked for (a conversation, chat, ticket, alert, or scan finding) into a one-page `intent/<slug>/intent.md`: what and why, never how. Each decision is marked as confirmed by its owner or assumed by the operator, so a guess is never mistaken for a decision. It triggers from plain language and commits the intent when the operator accepts it.

**`change`** runs only when the operator types `/change` (optionally `/change setup|spec|implement|verify|correct`). It reads the state of the intent in the repo, picks one playbook, says which and why, and follows its steps verbatim:

| Playbook | When | Produces | Checkpoint |
| --- | --- | --- | --- |
| `setup` | `/change setup` in an existing repo | an agent instructions file under 60 lines (proven commands, where to look, each rule with what enforces it), `REVIEW.md` and `GLOSSARY.md` mined from review history and the code; offers a `verify-<app>` skill and `/change correct` | operator accepts the diff |
| `spec` | accepted intent, no spec | the risk tier; for logic, contract, or data changes a `spec.md` with rules, acceptance, concerns, compatibility | operator accepts the spec |
| `implement` | accepted spec, or a UI/wording (tier 1) intent | `plan.md` (goal, data shape, UI states, files, risks, proof), then code, tests, evidence per acceptance item, amendments, a hand-over summary | operator accepts the plan |
| `verify` | a change to review | three independent adversaries try to break the change against the spec and intent; only findings a rerun proves survive, each with the check that would catch it next time | operator decides what to do with the findings |
| `correct` | the same mistake happened twice | the mistake made impossible at the highest level that works: architecture, types, a lint or CI check, a test, prose last | operator reviews the commits |

Tiers decide how much is written before code: tier 1 (UI, wording, format) nothing; tier 2 (logic, API, new data stores including a new project) spec and plan; tier 3 (changing data, schemas, or contracts that already exist and are relied on) adds compatibility and rollback.

If the project's agent instructions name reviewers (a tech lead for tier 3, a designer for new UI patterns), `change` reminds the operator to get their view at the checkpoint; the operator still decides.

Skills are advisory. Rules that must always hold belong in code, types, lint, CI, or hooks: `change/templates/hooks/release-gate.sh` blocks deploys beyond test without the approval named in the intent.

## Where your project's rules go

These skills hold **how to work**. Your project's rules (design guidelines, API conventions, security rules) live **in your project repo**, never in these skills. Knowledge sits in three layers:

| Layer | Where | Read | Example |
| --- | --- | --- | --- |
| How to work, same everywhere | these skills | when invoked | intent before spec; prove with a run; stop at checkpoints |
| This project's agreements | `CLAUDE.md` / `AGENTS.md`, under 60 lines | every session | the one-file test command; no DB access outside `src/repo/`; copy `ClaimList.tsx` for list pages |
| How the system works | code, docs, code maps | only when a change needs it | how login works; the claim flow |

A line belongs in the agent instructions file only if nearly every task needs it and the code does not show it. "Uses React" is in `package.json`; the seven-step claim flow goes in a doc the file links to; "intent before spec" is already in these skills.

```mermaid
flowchart LR
  subgraph A["① ai-sdlc-skills: how to work, same for every project"]
    A1[write-intent]
    A2["change<br/>spec · implement · verify · correct"]
  end
  subgraph B["② your project repo: the rules of this project"]
    B1["CLAUDE.md / AGENTS.md<br/>index: which rules exist"]
    B2[".claude/skills/&lt;name&gt;/<br/>rules that need judgment"]
    B3["code · lint · tests<br/>rules a machine enforces"]
  end
  A2 -- "read on every /change" --> B1
  B1 --> B2
  A2 -. "runs during implement and verify" .-> B3
```

`/change` knows nothing about your project until it reads ②. It reads the agent instructions file first and loads every skill listed there, then picks a playbook. Adding a guideline never touches ①.

### Deciding where a rule goes

```mermaid
flowchart TD
  Q1{"Can a component, API, or type<br/>make it impossible to break?"} -->|yes| X1["code"]
  Q1 -->|no| Q2{"Can lint or a test<br/>catch it?"}
  Q2 -->|yes| X2["lint / test"]
  Q2 -->|no| X3[".claude/skills/&lt;name&gt;/SKILL.md<br/>+ one line in CLAUDE.md"]
```

Prefer the top: code and checks cannot be skipped; a skill can. When a rule in a skill later gets a component, lint rule, or test, write that in the skill's "Enforced by" column and stop reviewing it by hand. `/change correct` does this for mistakes that repeat.

### Example: design guidelines

```
my-web-app/
├── CLAUDE.md                          + "Policy skills: design-guidelines (UI changes)"
├── .claude/skills/design-guidelines/
│   └── SKILL.md                       judgment rules
├── src/components/                    Button, Form, Dialog that behave correctly by default
└── eslint.config.js                   rules that forbid the wrong way
```

| Rule | Goes in |
| --- | --- |
| When to use a modal and when a new page | `design-guidelines/SKILL.md` |
| Loading shows a skeleton | `design-guidelines/SKILL.md`, or the shared `<Skeleton>` once every screen uses it |
| No raw hex colours | `eslint.config.js` |
| Submit cannot be sent twice | built into `<Form>` |

`change/templates/ui-baseline/` is a starting point: default behaviour for loading, empty, error, submit, validation, destructive actions, unsaved changes, keyboard, and narrow screens, with links to GOV.UK patterns, WAI-ARIA practices, and Apple HIG. Keep only your team's choices and exceptions; link to the external guideline for the rest.

### Example: API conventions

```
my-api/
├── CLAUDE.md                          + "Policy skills: api-guidelines (endpoint changes)"
├── .claude/skills/api-guidelines/
│   └── SKILL.md                       judgment rules
├── src/middleware/                    auth, validation, error format shared by every route
└── tests/contract/                    responses checked against the OpenAPI document
```

| Rule | Goes in |
| --- | --- |
| Plural resource names; PATCH versus PUT | `api-guidelines/SKILL.md` |
| One error format for every endpoint | the shared error handler in `src/middleware/` |
| Every route requires auth | `src/middleware/`, plus a test that fails on a route without it |
| Responses match the OpenAPI document | `tests/contract/` |

### What each playbook does with them

A project's rules are the default for everything a spec does not say, so a spec lists only business rules and departures; basics like loading and error states are not rewritten in every spec.

- **spec** writes only departures from the project's rules.
- **implement** plans with them; for UI, the plan lists every screen state and the existing screen it copies. Without a prototype, a known pattern copies the closest screen; a new pattern gets a throwaway prototype the operator sees first. Evidence covers every state.
- **verify** checks the change against them and tries to break the states they require.
- **correct** moves a rule that keeps being missed into code, lint, or a test.

Two more files hold shared decisions: `intent/GLOSSARY.md` for terms and formats decided once for all specs, and `REVIEW.md` for rules checked by hand at review, each with an owner.

Design notes: [docs/workflow-concept.md](docs/workflow-concept.md). Round summary template: `docs/templates/round-close.md`.

## Setting up an existing project

1. Install the skills (above).
2. Optional: understand the project yourself first (ask the agent, or a code-map tool). You decide every checkpoint, so you need the picture; the agent does not need it written down.
3. Run `/change setup`. It runs the project's commands, reads commit and review history, checks the docs against the code, and drafts the agent instructions file, `intent/REVIEW.md`, `intent/GLOSSARY.md`, `intent/SYSTEM.md` (each product surface, who uses it, and what data and endpoints it touches), and, for client work with its own proposal or epics, `intent/PROJECT.md` (where the documents are, who decides what, milestones, releases), plus a list of questions (stale docs, conflicting terms, failures that already exist).
4. Answer what you can, pass the rest to whoever knows, and accept; it commits what you accept.
5. Recommended: a `verify-<app>` skill that launches the app and drives one user journey, so agents can prove their work.

Then work as usual: describe a change in plain words (`write-intent`), then `/change`. When an agent repeats a mistake, `/change correct` makes it impossible next time. The instructions file grows from real mistakes; it does not need to be complete on day one. A folder holding several repos gets one workspace-level file (what each repo does, how they connect) and `intent/` at the top, plus a short file per repo. If the files stay on your machine instead of in git, acceptance is an `Accepted: <date>` line in the intent or spec.

## Evals

`evals/` runs the skills headless on a fixture repo, with and without the skill, and checks what the agent produced. Run them by hand after changing a skill; see [evals/README.md](evals/README.md).
