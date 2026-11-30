# Playbook: implement

Turn an accepted spec (or a tier 1 intent) into a PR whose evidence lets a reviewer judge intent and risk without reading every line.

1. **Entry check.** Proceed with an accepted `spec.md`, or an accepted intent whose change is UI, wording, layout, formatting, or ordering only (tier 1). Otherwise stop and use `playbooks/spec.md`.
2. **Plan** (tier 2–3; tier 1: n/a). Read the code without editing it, then write `intent/<slug>/plan.md` from `templates/plan.md`:
   1. **Goal** in your own words, one or two sentences.
   2. **Data shape and interfaces** that change: types, signatures, stored fields, events.
   3. **Files and order of work**, each step ending in a state you can verify.
   4. **UI states** (changes with a user interface; otherwise n/a). Every state the screen can be in, taken from the project's UI baseline plus the spec's departures: loading, empty, error, success, submitting, validation, unsaved changes, destructive confirmation, keyboard and focus, narrow screens. For each, the component or existing pattern that provides it. Name the existing screen you copy the pattern from. Without a prototype, a screen whose pattern already exists in the app copies that screen; a new pattern gets a small throwaway prototype first (principle `prototype-forks`).
   5. **Risks and rejected alternatives.** A fork that a run can settle gets a small throwaway prototype and its result (principle `prototype-forks`).
   6. **Proof**: the check for each acceptance item and each UI state.

   Sections 1, 2, and 4 are what the reviewer reads first to catch a wrong direction; keep them short and concrete.
3. **Gate.** The engineer accepts the plan; tier 3 also needs a tech lead. A new UI pattern with no prototype also needs the designer or product owner to see the prototype. If they are not in this session, commit the plan and stop. Tier 1 work that introduces a new UI pattern stops here the same way.
4. **Build** on one branch for the intent, in the plan's order. When the code departs from the plan, update `plan.md` in the same commit.
5. **Amendments.** When a decision changes after the spec was accepted, append to the spec's `## Amendments` (date, PR, what changed, why, who decided, what the user sees differently) and leave the original rule in place. A shared decision gets one glossary entry and a pointer.
6. **Prove it works** (principles `prove-it-works`, `test-behavior`).
   - Run the project's build, test, and lint commands; keep their output.
   - Each acceptance item gets evidence: a test that exercises it, or for behaviour only a running system shows, output from the running app. If the repo has a `verify-<app>` skill, use it; if not, note in the PR that one would help (pstack `create-verification-skill`).
   - UI changes: a screenshot or recording of every state in the plan, not only the happy path. Force the states (slow or failing network, empty data, double submit) rather than waiting for them.
   - Bug fix with a cheap local test path: write the test, run it, see it fail for the expected reason, then fix without editing it. Without such a path, use the closest executable check and say why. Prefer no new test over a bad one.
   - Never weaken a check to pass it.
   - Shared environments: labelled, deletable fixtures (`TEST-*`), never live customer records.
7. **PR.** State the tier; link intent, spec, and plan; map each acceptance item to its evidence; list amendments. Do not approve or merge it. Review happens with `/change verify` in another session.
8. **Corrections.** If you were corrected for the same thing twice during this change, propose the check that prevents it (principle `encode-lessons`) in the PR.
