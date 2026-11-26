# agent-skills

Reusable skills for AI coding agents, in the [Agent Skills](https://agentskills.io/) format.

## Install

```bash
npx skills add sukitb/agent-skills@intent-driven-change
```

## Skills

### intent-driven-change

Deliver a product change from a short intent through a right-sized spec, implementation, evidence, a release gate, and amendments. The amount of up-front writing follows the risk tier: UI tweaks get a prototype and go, logic gets a spec, data and integration changes get a spec plus a compatibility note.

**Use when:** a change comes from user or customer feedback, touches more than one file or system, or must be promoted through shared environments.

Templates in `skills/intent-driven-change/templates/`: `intent.md`, `spec.md`, `GLOSSARY.md`, `round-close.md`.
