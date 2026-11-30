# Playbook: correct

Agents keep making the same mistake here. Change the repo so the next agent cannot. Assume every contributor sees only the files it opened, copies the nearest example, and takes the shortest path that compiles.

1. **Find mistake classes.** Read recent commits, reverts, review comments and findings, the agent instructions file, and comments that explain workarounds. Group mistakes into classes; a class counts once it has happened twice. List each with its evidence.
2. **Pick the highest level that works**, per class:
   1. **Architecture or API shape**: one owner per piece of state, one supported way per task, internals hidden so the wrong import fails, old ways deleted.
   2. **Types**: make the bad state unrepresentable.
   3. **Lint or CI check** whose error names the file, type, or function to use instead. If the pattern is already common, fail only on new occurrences.
   4. **Behaviour test** (principle `test-behavior`).
   5. **Agent instructions** last, for judgment calls only: nothing fails when an agent skips prose.
3. **Prove each check.** Show it fails on a real past instance of the mistake, then passes on the fix. Run the same command locally and in CI.
4. **Rule table.** In the agent instructions file, keep one table pairing each rule with what enforces it. Drop a rule once its mistake cannot happen. A rule already in the table with nothing enforcing it is a repeat: enforce it now.
5. **Ship** each class as its own commit in a PR, through the normal gates. Changes to shared CI or lint configuration need their owner's approval.
6. **Reply**: each class, its evidence, the level chosen, and why a higher level did not work.
