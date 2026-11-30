# Playbook: verify

Try to break the change against what was asked, and keep only what a run proves. Report; never fix.

1. **Scope.** What the user names; otherwise the current branch from its merge base with the integration branch, or the uncommitted changes. Do not edit, commit, or push anything in scope.
2. **Intent.** Restate in a short paragraph what the change must do, from `intent/<slug>/intent.md`, the spec's rules and acceptance items, the plan (including its UI states), and the project's policy skills (such as a UI baseline) for everything the spec does not state. Without an intent or spec, use what the user says the change is for and say the standard is weaker. Also read judgment rules in `REVIEW.md` if the repo has one (`templates/REVIEW.md`).
3. **Fresh context.** If this session wrote the change, say so and suggest a new session: the author's assumptions colour the verdict. Continue if the operator asks.
4. **Adversaries.** Start three independent adversaries in parallel (subagents or separate sessions), using different models where you can, each with its own copy of the code in scope outside the repository directory (a scratch clone or a worktree under a temp path). Give each the scope, the restated intent, and this brief:

   > Break this change. For every spec rule and acceptance item, for every state the project's UI baseline requires (double submit, slow or failing network, empty data, leaving with unsaved changes, keyboard only, narrow screen) when the change has a user interface, and for inputs a real user could send that the spec does not mention, try to make the code do something the intent or baseline does not allow. Prove each finding with a run against the real code: a failing test, a script, command output, or a screenshot from a scripted browser run. Report the exact command, the output it printed, and the output the intent requires. Leave out anything you did not run: style, naming, structure, and risks that need a future change to matter. No findings is a valid result.

   If you cannot start other agents, act as the adversary yourself under the same brief, and say so in the report.
5. **Verify findings.** Rerun every reported command yourself. Keep a finding when its output shows behaviour the spec, intent, or a project policy skill does not allow; a crash or unhandled error a user can reach breaks the intent even when the spec is silent. Merge findings with one root cause. Drop the rest and count them per adversary.
6. **Written rules.** A breach of a `REVIEW.md` rule or a policy skill counts as a finding when cited by location. Ignore anything CI already enforces.
7. **Push down** (principle `encode-lessons`). For each kept finding, name the check that would catch it next time: an API or type change that removes it, a lint or CI rule whose error names the fix, or a behaviour test.
8. **Report**, then stop. What to do about the findings is the operator's decision.
   - **Intent**: the restatement.
   - **Findings**: for each, the command, its output, and what the spec or intent requires. Say "no verified findings" when none survive.
   - **Dropped**: count and reason per adversary.
   - **Proposed checks**.
   - **Not covered**: what could not be run.
