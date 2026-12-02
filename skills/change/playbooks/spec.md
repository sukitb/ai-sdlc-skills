# Playbook: spec

Record what the change does and under which rules, so the operator can check the behaviour before anyone decides how to build it. Write as little as the risk allows.

1. Read `intent/<slug>/intent.md`. Restate its goal in two sentences of your own. Carry every open question and assumption forward with who can answer it; answer none.
2. **Map what the change touches.** List every existing screen, endpoint, entity, and setting the change would reuse or alter. For each, name who uses it today: start from `intent/SYSTEM.md` if it exists, then confirm by searching for its callers across every repo in the workspace. Something nothing in the workspace calls is used from outside (another app, a partner, a report): find out by whom before building on it. Reusing or changing something another surface or user group relies on is a Concern, and may raise the tier. Add what you learned to `intent/SYSTEM.md`.
3. Decide the tier from the intent and the codebase. A mixed change takes the highest tier.

   | Tier | Change | Before code |
   | --- | --- | --- |
   | 1 | UI, wording, layout, formatting, ordering | nothing; continue with `playbooks/implement.md` |
   | 2 | business logic, validation, API shape, parsing, and new data stores nobody uses yet (including a new project) | `spec.md` |
   | 3 | changes to data, schemas, or contracts that already exist and that people or systems rely on: migrations, external integrations, anything two teams depend on | tier 2 plus a filled Compatibility section |

4. Write `intent/<slug>/spec.md` from `templates/spec.md`. Name fields, states, messages, and limits; leave out layout and files. Cut empty sections. Write only business rules and departures from the project's policy skills (for example a UI baseline): anything the spec does not state follows them, so restating them adds length and hides what is specific to this change.
   - **Summary**: tier with one line of reasoning, then three sentences.
   - **Rules**: input → outcome tables; every row testable.
   - **Acceptance**: numbered observable results, each with the check that will prove it.
   - **Concerns**: conflicts with a policy (security, privacy, brand, compliance, UX) or between policies, and choices you had to make that the intent did not settle, each with who can decide it. Apply any policy skills loaded in the session.
   - **Compatibility** (tier 3): old code with new data, new code with old data, rollback path, migration direction. "We won't roll back" is not a path.
   - **Out of scope**, **Deploy**, and an empty **Amendments**.
5. Number rules (R1…) and acceptance items (AC1…); plans and evidence refer to these IDs. Keep the spec readable with care in about 15 minutes, since the operator must read it at the checkpoint (roughly 150 lines; inspections find fewer defects when reviewers read faster). Longer than that, more than 10 acceptance items, or more than one separate user flow means the intent is too wide: propose a split and let the operator decide.
6. **Prototype** when the change adds or changes what a user sees (a new screen, a new pattern, a layout change): people accept screens by seeing them, so the spec is not ready for acceptance without one. Build it per principle `prototype-forks` (section "For a person to decide"), link it from the spec's header, and tie its states to rule IDs. Changes with no user-visible screen: n/a.
7. **Checkpoint.** Show the operator the restated goal, the tier, the prototype, and the Concerns that need a decision, then stop. Do not plan or write code until they accept: review often changes rules, and a plan against an unaccepted spec is rework.
8. When the operator accepts, record their decisions on the Concerns, record the acceptance (commit, or the `Accepted:` line outside git), and continue with `playbooks/implement.md` if they ask to.
