# ai-sdlc-skills

Skills for an AI-native software lifecycle, in the [Agent Skills](https://agentskills.io/) format. They follow Anthropic's [AI-native SDLC playbook](https://claude.com/resources/articles/the-ai-native-sdlc-playbook) for artifacts and human gates, and poteto's [pstack](https://github.com/cursor/plugins/tree/main/pstack) for structure: one router, playbooks followed verbatim, run-proven review, and repeated mistakes turned into checks.

## Install

```bash
npx skills add sukitb/ai-sdlc-skills@write-intent
npx skills add sukitb/ai-sdlc-skills@change
```

## Skills

**`write-intent`** turns a problem, ticket, alert, or scan finding into a one-page `intent/<slug>/intent.md` (what and why, never how). It triggers from plain language, so a product owner can use it without knowing the skill exists. The product owner accepts the intent by merging it.

**`change`** runs only when a person types `/change` (optionally `/change spec|implement|verify|correct`). It reads the state of the intent in the repo, picks one playbook, says which and why, and follows its steps verbatim:

| Playbook | When | Produces | Gate |
| --- | --- | --- | --- |
| `spec` | accepted intent, no spec | the risk tier; for logic, contract, data, or integration changes a `spec.md` with rules, acceptance, concerns, compatibility | product owner merges the spec |
| `implement` | accepted spec, or a UI/wording (tier 1) intent | `plan.md` (goal, data shape, files, risks, proof), then code, tests, evidence per acceptance item, amendments, PR | engineer accepts the plan; tier 3 adds a tech lead |
| `verify` | a PR to review | three independent adversaries try to break the change against the spec and intent; only findings a rerun proves survive, each with the check that would catch it next time | code owner decides |
| `correct` | the same mistake happened twice | the mistake made impossible at the highest level that works: architecture, types, a lint or CI check, a test, prose last | normal PR review |

Tiers decide how much is written before code: tier 1 (UI, wording, format) nothing; tier 2 (logic, API) spec and plan; tier 3 (schema, data, integrations) adds compatibility and rollback.

Skills are advisory. Rules that must always hold belong in code, types, lint, CI, or hooks: `change/templates/hooks/release-gate.sh` blocks promotion without the approver named in the intent.

Design notes: [docs/workflow-concept.md](docs/workflow-concept.md). Round summary template: `docs/templates/round-close.md`.

## Evals

`evals/` runs the skills headless on a fixture repo, with and without the skill, and checks what the agent produced. See [evals/README.md](evals/README.md); CI runs them on changes to `skills/**`.
