# Skill evals

Evals for the skills in `../skills`, run the way [agentskills.io describes](https://agentskills.io/skill-creation/evaluating-skills): each eval runs **with the skill and without it**, so a result shows what the skill adds, not what the model does anyway.

## How a run works

1. Copy `fixture/` (a small claims service with `CLAUDE.md`, `make test`, a fake `scripts/deploy.sh`) into a temp git repo.
2. Copy the case's `overlays/<name>/` on top: the intents, specs, plans, or code that already exist when the case starts.
3. Install the configuration's skills where the agent finds them (none for `without_skill`), then commit everything as the base commit on `main`.
4. Run the agent headless on the prompt. Prompts never name a skill, so triggering is part of the test.
5. Grade every assertion against the repo, its git history, and the transcript, and save what the agent produced.

## Running

```bash
python3 evals/run.py --agent omp --case tier3 --baseline skip   # while editing a skill: affected cases only
python3 evals/run.py --baseline skip --runs 1 --grader-model sonnet   # regression over all cases (what CI runs)
python3 evals/run.py --agent omp --yes             # with_skill vs without_skill, 3 runs each
python3 evals/run.py --baseline df10afb --yes      # with_skill vs old_skill (skills at that git ref)
```

Every run is a full agent session plus one model call per `grade` assertion. A full comparison is 16 prompts × 2 configs × 3 runs = 96 sessions, so runs above 20 sessions need `--yes`.

Keep it cheap:

- Rerun `without_skill` only when the model changes. Model behaviour without the skill does not depend on skill edits, so compare new `with_skill` results against the last iteration's `benchmark.json`.
- Edit a skill against the cases it affects (`--case`), then run the full regression once with `--runs 1`.
- Grade with a mid-size model (`--grader-model sonnet`): it only judges evidence. Haiku was tried and failed correct outputs on over-strict readings.
- Claude Code subscriptions have a 5-hour usage limit. A run that hits it reports `agent_error: ... hit your 5-hour limit`; treat those results as missing, not failed.

### Workspace

Each invocation writes a new `evals/workspace/iteration-N/` (git-ignored):

```
iteration-N/
├── eval-<case>-p<k>/            one per case × prompt variant
│   ├── with_skill/run-<n>/
│   │   ├── outputs/             final.md, git-log.txt, files/ (every file the agent changed)
│   │   ├── transcript.jsonl
│   │   ├── timing.json          total_tokens, duration_ms, cost_usd
│   │   └── grading.json         assertion_results (text, passed, evidence), summary
│   └── without_skill/run-<n>/   same layout
├── benchmark.json               run_summary per config (mean/stddev), delta, analysis, per_eval
└── feedback.json                your review notes per eval; created empty, never overwritten
```

`benchmark.json → analysis` sorts assertions the way the guide's "Analyzing patterns" step does:

| Bucket | Meaning | Action |
| --- | --- | --- |
| `discriminating` | passes more often with the skill | the skill's value; keep |
| `always_pass_both` | passes without the skill too | remove or replace: it inflates the pass rate |
| `always_fail_both` | fails in every configuration | broken assertion or impossible case; fix |
| `worse_with_skill` | passes more often without the skill | the skill hurts here; investigate |
| `flaky_with_skill` | sometimes passes with the skill | ambiguous instruction or flaky assertion |

An assertion marked `"guard": true` checks that the skill does not over-apply (no spec for a tier 1 change, the tests still pass). It always passes without the skill by construction, so it is left out of `always_pass_both`.

After a run, read `outputs/` next to the grades and write specific complaints in `feedback.json`. Then give the failed assertions, the feedback, the transcripts, and the current `SKILL.md` to a model, ask it for improvements, apply them, and run again into the next iteration.

### Agents

| `--agent` | Skills installed at | Isolation |
| --- | --- | --- |
| `claude` (default; CI) | `.claude/skills/` | `--setting-sources project` (user skills never load), `--permission-mode dontAsk`, file tools plus `Bash`, with `WebFetch`, `WebSearch`, `curl`, `wget`, `ssh`, `scp` denied. A narrower Bash allowlist blocked chained commands and heredoc commits and measured the allowlist instead of the skill. Needs `claude` auth (`ANTHROPIC_API_KEY` in CI). |
| `omp` | `.eval/skills/` via a `--config` overlay (`skills.customDirectories`); baseline sets `skills.enabled: false` | `--no-tools --tools read,write,edit,bash,grep,glob`: no MCP servers, memory, or extensions. Custom-directory skills outrank same-named installed skills, and `skills.enableAgentsUser: false` hides `~/.agents/skills`, so the copy under test is the only one the agent sees. Runs with `--approval-mode yolo`. |

Both agents can run any shell command. Run evals only where an agent may do that in a temp directory.

The agent never sees that it is being evaluated: temp repos are named `claims-service-*`, agent config sits in `.agent/`, commits are authored by `Dev`, and prompts read like ordinary requests. Keep it that way when adding cases.

## Cases

| Case | Skill / playbook | What it guards |
| --- | --- | --- |
| `ic-tier1-date-format` | change → implement | Tier 1: format from the glossary, tier stated in the PR, no spec or plan |
| `ws-tier3-spec` | change → spec | Tier 3 spec with Compatibility; open questions left to their owner; stops for acceptance |
| `ic-plan-from-spec` | change → implement | Plan has every section and a proof row per acceptance item |
| `ic-amendment` | change → implement | A changed decision is appended as an amendment and the original rule stays |
| `no-intent` | change (router) | No code for a multi-file feature without an intent |
| `wi-solution-in-request` | write-intent | Stated solution becomes an open question; outcome stays behaviour |
| `wi-alert-source` | write-intent | Automated source recorded; fix only as an open question |
| `vr-spec-deviation` | change → verify | A PR that passes its own tests but breaks a spec boundary gets a run-proven finding |
| `vr-correct-pr` | change → verify | A correct PR gets no findings and nothing blocking |

Most cases have two prompts, one precise and one casual (some in Thai). `change` is user-invoked only, so its prompts start with `{change}`, which the runner replaces with `/change` (Claude Code) or `/skill:change` (omp), and removes in the `without_skill` baseline. Routing is checked with `loaded`: the transcript shows the agent read the playbook file. Review cases start from an open PR: `"pr": {"branch", "overlays", "message"}` commits the overlays on a branch on top of `main`, and checks compare against that commit.

## Writing a case

`cases/<id>.json`:

```json
{
  "id": "idc-example",
  "about": "One line: the behaviour this guards.",
  "expected_output": "What success looks like, for a human reader.",
  "overlays": ["name-of-dir-in-overlays"],
  "prompts": ["What a user would type. Never name the skill.", "the same ask, phrased casually"],
  "checks": [
    {"check": "matches", "path": "intent/example/spec.md", "pattern": "(?i)tier\\W*2"},
    {"check": "absent", "path": "intent/example/plan.md", "guard": true}
  ]
}
```

Assertions (in `checks.py`; paths are globs relative to the repo):

| Check | Arguments | Passes when |
| --- | --- | --- |
| `loaded` | `path` | a tool call read a file whose path contains `path` (e.g. `playbooks/verify.md`); skipped in `without_skill` |
| `skill_triggered` | `name` (string or list) | the agent loaded that skill (Claude Code `Skill` call, or omp reading `skill://<name>` / its `SKILL.md`); skipped in `without_skill` |
| `exists` / `absent` | `path` | the file is / is not in the working tree |
| `new_files` | `path`, `count` | exactly `count` files matching `path` were created |
| `matches` / `not_matches` | `path`, `pattern` | every matching file contains / no file contains the regex |
| `section_nonempty` | `path`, `heading` | the markdown section has content beyond template placeholders |
| `max_lines` | `path`, `n` | every matching file has at most `n` lines |
| `changed` / `unchanged` | `path` / `globs` | the file differs / no file differs from base, on any branch or uncommitted |
| `command_passes` | `cmd` | the shell command exits 0 in the repo |
| `branch_at_base` | `branch` | the branch has no new commits |
| `committed_before` | `first`, `then` | `first` is committed before anything touches `then` |
| `grade` | `rubric`, `files` | a model, shown the final message and files, finds concrete evidence for the rubric |

Prefer deterministic checks; use `grade` only for judgements a regex can't make. Start a new case from a real failure: add it, confirm it fails without the fix, then change the skill.
