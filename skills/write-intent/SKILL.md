---
name: write-intent
description: >
  Turn an idea, customer feedback, ticket, incident, alert, or scan finding
  into a one-page intent.md that a product owner can accept and engineering
  can act on. Use when someone describes a problem or a wish in their own
  words and wants it written up, or when an automated finding must enter the
  delivery pipeline. Captures what and why, never how; no code or repository
  access needed.
user-invocable: true
---

# Write Intent

An intent records what is wanted, why, and under which constraints, in the originator's words. It is the first artifact of a change and the only one a non-engineer writes. Design, tiering, and implementation happen later, from the accepted intent.

## 1. Interview

Ask one question at a time, in the originator's language, until each section in §2 has a concrete answer or is an explicit open question. Ask what an analyst would ask:

- What can you not do today, and when did you last hit it? What evidence exists (ticket, screenshot, report, log)?
- Who is affected, and how often?
- What does better look like? Describe what the user does, not what the screen looks like.
- What must not change (contracts, data, customer systems, other teams)?
- What is explicitly out of scope?
- Who approves releasing this beyond the test environment?

Stop interviewing when the answers repeat. Unanswered items become open questions with an owner; do not guess them.

## 2. Write

Use `templates/intent.md`. One page at most. Rules:

- **Outcome is behaviour.** "Customers see claim status and next step in the portal", not "add a status panel to the right column".
- **No solution design.** Tables, endpoints, components, and risk tier are decided downstream. If the originator states a solution, record the need behind it as the outcome and the stated solution as an open question.
- **Evidence is a path or link**, not a summary of it.
- **Every open question has an owner** and the date asked.
- **Release** names one person who approves promotion beyond dev. Unknown is allowed; leave it as an open question.
- **Record** links the external ticket or requirement ID when one exists. Write the intent's commit SHA back to that record after commit.
- One intent per outcome. Two unrelated outcomes are two intents.

Show the draft to the originator and apply their corrections before saving.

## 3. Save and accept

- Path: `intent/<slug>/intent.md` in the product repo; `<slug>` is short kebab-case naming the outcome.
- Commit on a branch and open a PR (or ask the originator's tooling, e.g. a GitHub connector, to do it). The PR is the review.
- The product owner accepts by merging, or rejects by closing with a reason. Do not add a status field; git history is the status.

## 4. Intents from automated sources

When the source is an incident, alert, security scan, or monitoring breach rather than a person:

- Set **Source** to the system and its event ID; put the triggering data (metric, window, threshold, finding) under Problem as evidence.
- Write the anomaly and its impact as the problem. A proposed fix goes under Open questions, never under Outcome.
- Open the PR and assign the service owner. An automated intent is never merged by the agent that wrote it.
- A fix small enough for one PR does not need an intent; it goes straight to code review with the finding linked.

## Anti-patterns

- An intent that is a spec: field lists, endpoints, layouts.
- "Make it better" outcomes with no observable user action.
- Open questions without an owner, which nobody will answer.
- Two features bundled so one can't ship without the other.
- Status fields (`Status: approved`) that drift from what git records.
