---
name: write-intent
description: >
  Turn what a stakeholder asked for (a conversation, chat message, ticket,
  customer feedback, incident, alert, or scan finding) into a one-page
  intent.md: what is wanted and why, with each point marked as confirmed by
  its owner or assumed. Use when someone describes a problem, request, or
  wish and wants it written up before work starts, or when an automated
  finding must enter the delivery pipeline. Captures what and why, never how.
user-invocable: true
---

# Write Intent

An intent records what is wanted, why, and under which constraints. In practice an engineer writes it from what a product owner, customer, or colleague asked for; the person in this session (the operator) is usually that engineer, not the stakeholder. The intent keeps the stakeholder's words and marks what they confirmed apart from what the operator assumed, so nobody mistakes a guess for a decision.

## 1. Gather

Work from what the operator gives you: their own words, a pasted chat or ticket, notes from a meeting. Ask the operator only for what is missing, a few questions at a time, in their language:

- What can the user not do today, and what evidence exists (ticket, screenshot, report, log)?
- Who is affected, and how often?
- What does better look like? What the user does, not what the screen looks like.
- What must not change (contracts, data, other systems or teams)?
- What is out of scope?
- Who asked for this, and who decides business questions about it?

When the operator does not know an answer, do not guess: record it as an open question for the person who decides, or, if the operator chooses to proceed anyway, as an assumption they made.

## 2. Write

Use `templates/intent.md`. One page at most.

- **Outcome is behaviour.** "Handlers see claim status and next step", not "add a status panel".
- **No solution design.** Tables, endpoints, components, and risk tier come later. A solution the stakeholder suggested goes under Open questions; its underlying need goes under Outcome.
- **Confirmed or assumed.** Every decision in Outcome, Constraints, and Out of scope that did not come straight from the stakeholder is marked `(assumed: <operator>)`. When the stakeholder later confirms it, change the mark to `(confirmed: <name>, <date>)`.
- **Open questions** name who can answer each one.
- **Evidence is a path or link**, not a summary.
- **Release** names who approves using it beyond the test environment; unknown is an open question.
- **Record** links the external ticket ID when one exists.
- One intent per outcome.

Show the draft and apply the operator's corrections.

## 3. Accept

Save it at `intent/<slug>/intent.md` (`<slug>`: short kebab-case naming the outcome). When the operator accepts it, commit it; the commit records the acceptance, so do not add a status field. Do not commit a draft the operator has not accepted. If `intent/` is not in a git repository, write `Accepted: <date>` under the title instead of committing.

Open questions do not block acceptance. The operator decides whether to start with them open; they stay visible in the file until answered.

## 4. Intents from automated sources

When the source is an incident, alert, scan, or monitoring breach:

- **Source** names the system and its event ID; the triggering data (metric, window, threshold, finding) goes under Problem.
- The anomaly and its impact are the problem. A suspected cause or fix goes under Open questions, never under Outcome.
- Leave acceptance to the operator or the service owner; an agent never accepts an intent it wrote from an automated source.
- A fix small enough to review on its own needs no intent; link the finding in the change instead.

## Anti-patterns

- An intent that is a spec: field lists, endpoints, layouts.
- "Make it better" outcomes with no observable user action.
- An operator's guess written as if the stakeholder decided it.
- Two features bundled so one can't ship without the other.
- Status fields (`Status: approved`) that drift from what git records.
