# ai-sdlc-skills

Reusable skills for AI coding agents, in the [Agent Skills](https://agentskills.io/) format.

## Install

```bash
npx skills add sukitb/ai-sdlc-skills@write-intent
npx skills add sukitb/ai-sdlc-skills@intent-driven-change
```

## Skills

The two skills split the lifecycle by who uses them: `write-intent` for whoever has the problem, `intent-driven-change` for whoever builds and ships the fix. The accepted `intent.md` is the hand-off between them.

### write-intent

Turn an idea, feedback, ticket, incident, or scan finding into a one-page `intent.md` through a short interview: what and why, never how. Needs no repository access, so it works for product owners and other non-engineers.

**Use when:** someone describes a problem or wish and wants it written up, or an automated finding must enter the delivery pipeline.

Template in `skills/write-intent/templates/`: `intent.md`.

### intent-driven-change

Deliver an accepted intent through a right-sized spec, plan, implementation, evidence, review, a release gate, and amendments. The amount of up-front writing follows the risk tier: UI tweaks get a prototype and go, logic gets a spec and plan, data and integration changes add a compatibility section.

**Use when:** implementing a change that has an intent, touches more than one file or system, or must be promoted through shared environments.

Templates in `skills/intent-driven-change/templates/`: `spec.md`, `plan.md`, `GLOSSARY.md`, `round-close.md`, `hooks/release-gate.sh`.

## Evals

`evals/` holds regression tests for the skills: each case runs Claude Code headless on a fixture repo and checks what it produced. See [evals/README.md](evals/README.md); CI runs them on changes to `skills/**`.
