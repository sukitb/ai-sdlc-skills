# Playbook: setup

Prepare an existing repo so the other playbooks work in it. The code already holds most of the context, and agents read code when a change needs it. Setup writes down only what the code cannot tell an agent: which commands prove things, which rules hold and what enforces them, which terms mean what, and where to look first.

**Budget.** The agent instructions file stays under 60 lines and works as an index: everything longer lives in a file it points to, loaded only when a change needs it. Every line must pass one test: without it, would an agent get something wrong that reading the nearby code would not fix? Code descriptions, architecture tours, and rules a tool already enforces fail that test.

1. **Scope.** Find the shape:
   - **One app:** one instructions file at the root.
   - **Several apps in one repo, or a folder holding several repos:** one workspace-level instructions file at the top (what each app or repo does, how they talk to each other, which ones a typical change touches, where shared terms live) plus a short file per app or repo (its commands and its own rules). `intent/`, `GLOSSARY.md`, and `REVIEW.md` sit at the top, since one change can span several repos. Mine each repo's history separately.
   - Ask the operator whether these files are shared with the team (committed) or kept on their machine. Kept local: add the per-repo files to that repo's `.git/info/exclude`, not `.gitignore`, so they never show up as changes to commit.
2. **Inventory** without reading source bodies: top-level layout, manifests and their scripts, CI workflows, lint, format, type, and hook configuration, existing agent instructions (`CLAUDE.md`, `AGENTS.md`, `.cursor/rules`, `.github/copilot-instructions.md`), `README`, `CONTRIBUTING`, and `docs/`. Note what exists; do not summarise it. Never open secrets (`.env`, key files, credential folders); note where they are expected and whether they are tracked by git, and tell the operator if one is.
3. **Prove the commands.** Find how to install, build, run, lint, type-check, and test, preferring the commands CI runs. Run each once and record whether it works and how long it takes. For a slow suite, find the command that runs one test file. Write down failures that already exist; do not fix them here. Ask the operator before running anything that deploys, migrates a shared database, or sends messages.
4. **Mine in parallel.** Give each question below to its own subagent. Each returns at most ten findings, each with its evidence (file and line, commit, or pull request link) and none of the material it read. Keep only findings seen at least twice or already enforced.
   - **Enforced rules:** what CI, lint, types, and hooks already enforce. Record the command, not the rule.
   - **Review history:** the last 50 merged pull requests or, without them, the last 200 commits, with reverts, fix-ups, and review comments. Repeated judgment calls become review rules; repeated mistakes become candidates for `correct`.
   - **Existing docs:** each claim in the existing instructions and docs that an agent would act on, checked against the code: current, stale, or contradicted.
   - **Terms:** words that mean the same thing under different names in the UI, the code, and the data, and formats (dates, money, IDs) handled in more than one way.
   - **UI** (only if the app has one): the screens most often copied, how they handle loading, empty, error, and permission states, and where they differ.
5. **Write**, using what step 4 kept:
   - **Agent instructions.** Extend the file the repo already uses; if it has both `CLAUDE.md` and `AGENTS.md`, one points to the other. Sections: *Commands* (only the ones step 3 proved), *Where to look* (a directory or file per line, only where a newcomer would look in the wrong place), *Rules* (rule, then what enforces it), *Policy skills* (each with one line on when it applies), *More* (links to longer docs). Do not rewrite the team's existing text; propose moving long sections out to a policy skill or doc, and leave the choice to the operator.
   - `intent/REVIEW.md` from `templates/REVIEW.md`: the judgment rules from review history, each with its evidence.
   - `intent/GLOSSARY.md` from `templates/GLOSSARY.md`: only the terms and formats that conflict, each marked with the variant the code uses most. Which one is right is a business question: list it for the operator.
   - `intent/PROJECT.md` from `templates/PROJECT.md` only when the work is an engagement with its own documents (a proposal, contract, epics, estimates, a client contact): where each document is, who decides what, milestones, and how releases work. Index, not summary: point to the document and its section.
   - A UI policy skill from `templates/ui-baseline/` only if the UI findings show a pattern used on most screens; otherwise name the two or three screens to copy under *Where to look*.
6. **Check what you wrote.** Every command in it ran in step 3; every path in it exists; every rule names an enforcing check or the evidence it came from.
7. **Checkpoint.** Show the operator the diff and, separately: stale or contradicted docs, conflicting terms, rules left out because they were seen only once, and mistake classes found. The operator decides each; commit what they accept, or leave it in place if they keep the files local.
8. **Offer the next steps**, without doing them:
   - no scripted way to drive the app and capture evidence: a project-local `verify-<app>` skill (launch, readiness check, drive one user journey, capture evidence, clean up), proven on one journey before it is committed;
   - mistake classes from step 4: `/change correct`;
   - stale docs: fix or delete them in their own change.

Do not write intents for features that already exist, and do not convert in-flight work. The next change to an existing feature gets an intent for that change only; its spec's Compatibility section records the current behaviour that must stay. Setup is a first pass: `correct` and later checkpoints add rules as mistakes repeat.
