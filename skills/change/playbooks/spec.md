# Playbook: spec

Record what the change does and under which rules, so the product owner accepts behaviour before anyone decides how to build it. Write as little as the risk allows.

1. Read `intent/<slug>/intent.md`. Restate its goal in two sentences of your own. Carry every open question forward with its owner; answer none.
2. Decide the tier from the intent and the codebase. A mixed change takes the highest tier.

   | Tier | Change | Before code |
   | --- | --- | --- |
   | 1 | UI, wording, layout, formatting, ordering | nothing; continue with `playbooks/implement.md` |
   | 2 | business logic, validation, API shape, parsing | `spec.md` accepted by the product owner |
   | 3 | schema, migrations, persisted data, external integrations, anything two teams depend on | tier 2 plus a filled Compatibility section |

3. Write `intent/<slug>/spec.md` from `templates/spec.md`. Name fields, states, messages, and limits; leave out layout and files. Cut empty sections. Write only business rules and departures from the project's policy skills (for example a UI baseline): anything the spec does not state follows them, so restating them adds length and hides what is specific to this change.
   - **Summary**: tier with one line of reasoning, then three sentences.
   - **Rules**: input → outcome tables; every row testable.
   - **Acceptance**: numbered observable results, each with the check that will prove it.
   - **Concerns**: conflicts with a policy (security, privacy, brand, compliance, UX) or between policies, each with its owner. Apply any policy skills loaded in the session.
   - **Compatibility** (tier 3): old code with new data, new code with old data, rollback path, migration direction. "We won't roll back" is not a path.
   - **Out of scope**, **Deploy**, and an empty **Amendments**.
4. Keep it under 150 lines. Longer means the intent is too wide; propose a split.
5. Commit on a branch named after the slug and write the PR description.
6. **Gate**: stop and ask the product owner to accept the spec by merging it, after each Concern is resolved with its owner. Do not write the plan or any code in this session: review often changes rules, and a plan against an unaccepted spec is rework.
