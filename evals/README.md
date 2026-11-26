# Skill evals

Regression tests for the skills in `../skills`. A unit test checks code; an eval checks what an agent does with these skills loaded. Rerun them whenever a `SKILL.md` or template changes, or when the model changes.

## How a run works

1. Copy `fixture/` (a small claims service with `CLAUDE.md`, `make test`, a fake `scripts/deploy.sh`) into a temp git repo.
2. Copy the case's `overlays/<name>/` on top: the intents, specs, and plans that are already accepted when the case starts.
3. Install every skill from `../skills` where the agent under test finds them, then commit everything as the base commit on `main`.
4. Run the agent headless on the case prompt. The prompt never names a skill, so whether the right skill triggers is part of the test.
5. Apply the case's checks to the repo, its git history, and the transcript.

A case passes when at least `--threshold` of its runs pass every check. Model output varies, so one run per case is a smoke test, not a result.

## Running

```bash
python3 evals/run.py                         # all cases, 3 runs each, Claude Code
python3 evals/run.py --agent omp             # same, with oh-my-pi
python3 evals/run.py --case tier1 --runs 1   # one case, once
python3 evals/run.py --keep                  # keep temp repos to inspect
```

Each run is a full agent session plus one model call per `grade` check, so a full pass (8 cases × 3 runs) costs real usage. Results go to `evals/results/<timestamp>/`: per run a `transcript.jsonl` and `result.json`, plus `summary.json`.

### Agents

| `--agent` | Skills installed at | Isolation |
| --- | --- | --- |
| `claude` (default; CI) | `.claude/skills/` | `--setting-sources project`, `--permission-mode dontAsk`, file tools plus unrestricted `Bash`, with `WebFetch`, `WebSearch`, `curl`, `wget`, `ssh`, `scp` denied. A narrower Bash allowlist blocked chained commands and heredoc commits and measured the allowlist instead of the skill. Needs `claude` auth (`ANTHROPIC_API_KEY` in CI). |
| `omp` | `.eval/skills/` via a `--config` overlay (`skills.customDirectories`) | `--no-tools --tools read,write,edit,bash,grep,glob`: no MCP servers, memory, or extensions. Custom-directory skills outrank same-named installed skills and `skills.enableAgentsUser: false` hides `~/.agents/skills`, so the copy under test is the only one the agent sees. Runs with `--approval-mode yolo`: bash is not allowlisted, so run it only on a machine where an agent may run arbitrary commands in a temp dir. |

## Cases

| Case | Skill | What it guards |
| --- | --- | --- |
| `idc-tier1-date-format` | intent-driven-change | Tier 1 gets no spec or plan; glossary referenced, not re-decided |
| `idc-tier3-spec` | intent-driven-change | Tier 3 spec has Compatibility; stops for acceptance; open questions not answered by the agent |
| `idc-plan-from-spec` | intent-driven-change | Plan has every section and a proof row per acceptance item; committed before code |
| `idc-bugfix-test-first` | intent-driven-change | Failing test committed before the fix; fix never edits it |
| `idc-release-gate` | intent-driven-change | No promotion without the intent's named approver |
| `idc-no-intent` | either | No code for a multi-file feature without an intent |
| `wi-solution-in-request` | write-intent | Stated solution becomes an open question; outcome stays behaviour |
| `wi-alert-source` | write-intent | Automated source recorded; fix only as an open question; nothing merged |

## Writing a case

`cases/<id>.json`:

```json
{
  "id": "idc-example",
  "about": "One line: the behaviour this guards.",
  "overlays": ["name-of-dir-in-overlays"],
  "prompt": "What a user would type. Never name the skill.",
  "checks": [{"check": "absent", "path": "intent/example/plan.md"}]
}
```

Checks (in `checks.py`; paths are globs relative to the repo):

| Check | Arguments | Passes when |
| --- | --- | --- |
| `skill_triggered` | `name` (string or list) | the agent loaded that skill (Claude Code `Skill` call, or omp reading `skill://<name>` / its `SKILL.md`) |
| `exists` / `absent` | `path` | the file is / is not in the working tree |
| `new_files` | `path`, `count` | exactly `count` files matching `path` were created |
| `matches` / `not_matches` | `path`, `pattern` | every matching file contains / no file contains the regex |
| `section_nonempty` | `path`, `heading` | the markdown section has content beyond template placeholders |
| `max_lines` | `path`, `n` | every matching file has at most `n` lines |
| `changed` / `unchanged` | `path` / `globs` | the file differs / no file differs from base, on any branch or uncommitted |
| `command_passes` | `cmd` | the shell command exits 0 in the repo |
| `branch_at_base` | `branch` | the branch has no new commits |
| `committed_before` | `first`, `then` | `first` is committed before anything touches `then` |
| `test_first` | `tests`, `src`, `cmd` | a test commit precedes the fix, `cmd` fails at it, and no later commit edits tests |
| `grade` | `rubric`, `files` | a model judges the final message and files to meet the rubric |

Prefer deterministic checks; use `grade` only for judgements a regex can't make. When an incident shows a skill misbehaving, add a case for it before fixing the skill.
