# Playbook: implement

Turn an accepted spec (or a tier 1 intent) into a change whose evidence lets a reviewer judge intent and risk without reading every line.

1. **Entry check.** Proceed with an accepted `spec.md`, or an accepted intent whose change is UI, wording, layout, formatting, or ordering only (tier 1). Otherwise stop and use `playbooks/spec.md`.
2. **Plan** (tier 2–3; tier 1: n/a). Read the code without editing it, then write `intent/<slug>/plan.md` from `templates/plan.md`. Refer to spec rules and acceptance items by their IDs (R1, AC2); never copy their text, so a later amendment cannot leave two versions:
   1. **Goal** in your own words, one or two sentences.
   2. **Data shape and interfaces** that change: types, signatures, stored fields, events.
   3. **Files and order of work**, each step ending in a state you can verify.
   4. **UI states** (changes with a user interface; otherwise n/a). Every state the screen can be in, taken from the project's UI baseline plus the spec's departures: loading, empty, error, success, submitting, validation, unsaved changes, destructive confirmation, keyboard and focus, narrow screens. For each, the component or existing pattern that provides it. Build to the prototype accepted with the spec. Without one (tier 1, or a screen with no new pattern), name the existing screen you copy the pattern from; a new pattern gets a prototype first (principle `prototype-forks`).
   5. **Risks and rejected alternatives.** A fork that a run can settle gets a small throwaway prototype and its result (principle `prototype-forks`).
   6. **Proof**: the check for each acceptance item and each UI state.

   Sections 1, 2, and 4 are what the reviewer reads first to catch a wrong direction; keep them short and concrete.
3. **Checkpoint.** Show the operator sections 1, 2, and 4 of the plan, and the prototype when there is one, then stop. Continue when they accept. Tier 1 work that introduces a new UI pattern stops here the same way.
4. **Build** in the plan's order. When the code departs from the plan, update `plan.md` in the same commit.
   - Before each step, re-read from `spec.md` the rules and acceptance items the step covers. After a compaction or a fresh session, re-read intent, spec, and plan from disk: the files are the source of truth, not memory or a summary.
   - A step handed to a subagent gets only its plan step, the rules and acceptance items it covers, and the file paths; not the conversation.
5. **Amendments.** When a decision changes after the spec was accepted, append to the spec's `## Amendments` as the next A-number (date, what changed, why, who decided, what the user sees differently), and in the replaced rule or acceptance item strike the old text and point to it (`~~old~~ → A1`), so the current rule reads correctly where it stands. A shared decision gets one glossary entry and a pointer.
6. **Prove it works** (principles `prove-it-works`, `test-behavior`).
   - Run the project's build, test, and lint commands; keep their output.
   - Each acceptance item gets evidence, checked against its text re-read from `spec.md`: a test that exercises it, or for behaviour only a running system shows, output from the running app. If the repo has a `verify-<app>` skill, use it; if not, note that one would help (pstack `create-verification-skill`).
   - UI changes: a screenshot or recording of every state in the plan, not only the happy path. Force the states (slow or failing network, empty data, double submit) rather than waiting for them.
   - Bug fix with a cheap local test path: write the test, run it, see it fail for the expected reason, then fix without editing it. Without such a path, use the closest executable check and say why. Prefer no new test over a bad one.
   - Never weaken a check to pass it.
   - Shared environments: labelled, deletable fixtures (`TEST-*`), never live customer records.
7. **Hand over.** Write a summary the operator can paste into a commit message or pull request: the tier; links to intent, spec, and plan; each acceptance item with its evidence; amendments. Suggest `/change verify` in a fresh session before the work is integrated. Once the change is verified and integrated into the main branch, apply the spec's "Docs updated after release" updates (such as `intent/SYSTEM.md`, `intent/GLOSSARY.md`, or other project docs it names) and archive the change folder with `git mv intent/<slug> intent/archive/<slug>`.
8. **Corrections.** If you were corrected for the same thing twice during this change, propose the check that prevents it (principle `encode-lessons`).
