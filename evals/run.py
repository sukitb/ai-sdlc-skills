#!/usr/bin/env python3
"""Run the skill evals, following https://agentskills.io/skill-creation/evaluating-skills.

Every eval (one case × one prompt variant) runs in two configurations: with the
current skills, and a baseline (no skills by default, or the skills at an older
git ref). Each run copies fixture/ into a temp git repo, applies the case's
overlays, installs the configuration's skills where the agent discovers them,
runs the agent headless, and grades the result.

Output: <workspace>/iteration-N/
  eval-<id>[-p<k>]/<config>/run-<n>/{outputs/, transcript.jsonl, timing.json, grading.json}
  benchmark.json   per-config pass rate, time, tokens, cost (mean/stddev), delta, assertion analysis
  feedback.json    per-eval notes for human review (created empty, never overwritten)

Agents:
  claude  Claude Code (`claude -p`): project settings only; file tools and Bash, network denied.
  omp     oh-my-pi (`omp -p`): built-in file and bash tools only (no MCP, memory, or extensions);
          skills from a custom directory that outranks any same-named installed skill.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import re
import shutil
import statistics
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path

from checks import CHECKS, Run, changed_files, sh

EVALS = Path(__file__).resolve().parent
REPO_ROOT = EVALS.parent
SKILLS = REPO_ROOT / "skills"
AGENT_DIR = ".agent"  # per-run agent config inside the repo, git-excluded; named so the agent cannot tell it is under test
CONFIRM_ABOVE = 20  # agent sessions; larger runs need --yes

# Same surface for both agents: file tools and unrestricted bash, minus network egress for
# Claude Code. A narrower Bash allowlist made agents fail on chained commands and heredoc
# commits, which measured the allowlist instead of the skill.
CLAUDE_TOOLS = "Read,Write,Edit,Glob,Grep,Skill,Bash,Task,Agent"
CLAUDE_DENY = "WebFetch,WebSearch,Bash(curl *),Bash(wget *),Bash(ssh *),Bash(scp *)"
OMP_TOOLS = "read,write,edit,bash,grep,glob,task"
# How a person invokes a user-only skill. Cases write "{change}"; the runner substitutes.
# Claude Code expands "/<name>" in print mode. omp expands "/skill:<name>" only interactively,
# so for omp the runner sends what that command would: the skill body, its directory, and the request.
def invoke(agent: str, repo: Path, name: str, request: str) -> str:
    if agent == "claude":
        return f"/{name} {request}"
    skill = repo / AGENT_DIR / "skills" / name
    return (f"The user invoked the {name} skill.\n\n{(skill / 'SKILL.md').read_text()}\n"
            f"[Skill directory: {skill}; resolve the skill's relative paths against it]\n\nUser: {request}")
SKILL_CHECKS = {"skill_triggered", "loaded"}  # meaningless without skills; skipped and unscored in baselines

GRADER_PROMPT = """You grade the output of a coding agent against one assertion.

Assertion:
{rubric}

Material:
{material}

Require concrete evidence for a pass: quote or point to the part of the material that satisfies
the assertion. A section that exists but lacks the substance fails. Reply with a single JSON
object and nothing else:
{{"pass": true or false, "reason": "<one sentence citing the evidence>"}}"""


@dataclass
class AgentResult:
    tool_calls: list[tuple[str, dict]]
    final: str
    error: str
    transcript: str
    tokens: int
    cost_usd: float


# --- agent backends -------------------------------------------------------
# install(repo, skills): put `skills` (a dir of skill folders, or None) where the agent finds them.
# agent(prompt, repo, model, timeout) -> AgentResult
# ask(prompt, cwd, model, timeout) -> text   (tool-less call, used by the grader)

def claude_install(repo: Path, skills: Path | None) -> None:
    if skills:  # user-level skills never load: the agent runs with --setting-sources project
        shutil.copytree(skills, repo / ".claude" / "skills")


def claude_cmd(fmt: str, model: str | None) -> list[str]:
    cmd = ["claude", "-p", "--output-format", fmt, "--setting-sources", "project",
           "--permission-mode", "dontAsk", "--no-session-persistence"]
    return cmd + (["--model", model] if model else [])


def claude_agent(prompt: str, repo: Path, model: str | None, timeout: int) -> AgentResult:
    cmd = claude_cmd("stream-json", model) + ["--verbose", "--disallowedTools", CLAUDE_DENY, "--allowedTools", CLAUDE_TOOLS]
    p = sh(cmd, repo, input=prompt, timeout=timeout)
    events = parse_jsonl(p.stdout)
    calls = [(item.get("name", ""), item.get("input", {}))
             for e in events if e.get("type") == "assistant"
             for item in e.get("message", {}).get("content", []) if item.get("type") == "tool_use"]
    result = next((e for e in reversed(events) if e.get("type") == "result"), {})
    final = result.get("result", "")
    error = p.stderr[-500:] if p.returncode else ""
    if not error and (result.get("is_error") or not result):
        error = f"session error: {final or 'no result event'}"[:500]
    usage = result.get("usage", {})
    tokens = sum(usage.get(k, 0) for k in ("input_tokens", "output_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
    return AgentResult(calls, final, error, p.stdout, tokens, result.get("total_cost_usd", 0.0))


def claude_ask(prompt: str, cwd: Path, model: str | None, timeout: int) -> str:
    return json.loads(sh(claude_cmd("json", model), cwd, input=prompt, timeout=timeout).stdout)["result"]


def omp_install(repo: Path, skills: Path | None) -> None:
    root = repo / AGENT_DIR
    root.mkdir()
    if skills:
        shutil.copytree(skills, root / "skills")
        cfg = f"  enableAgentsUser: false\n  customDirectories:\n    - {root / 'skills'}\n"
    else:
        cfg = "  enabled: false\n"
    (root / "omp.yml").write_text(f'skills:\n{cfg}memory:\n  backend: "off"\n')


def omp_cmd(model: str | None, timeout: int) -> list[str]:
    cmd = ["omp", "-p", "--no-session", "--no-title", "--approval-mode", "yolo", "--max-time", f"{timeout}s"]
    return cmd + (["--model", model] if model else [])


def omp_agent(prompt: str, repo: Path, model: str | None, timeout: int) -> AgentResult:
    cmd = omp_cmd(model, timeout) + ["--mode", "json", "--no-tools", "--tools", OMP_TOOLS,
                                     "--config", str(repo / AGENT_DIR / "omp.yml"), prompt]
    p = sh(cmd, repo, timeout=timeout + 60)
    events = parse_jsonl(p.stdout)
    calls = [(e.get("toolName", ""), e.get("args", {})) for e in events if e.get("type") == "tool_execution_start"]
    end = next((e for e in reversed(events) if e.get("type") == "agent_end"), {})
    assistant = [m for m in end.get("messages", []) if m.get("role") == "assistant"]
    last = assistant[-1] if assistant else {}
    final = "\n".join(c.get("text", "") for c in last.get("content", []) if c.get("type") == "text")
    error = ""
    if p.returncode or not end:
        error = f"exit {p.returncode}: {p.stderr[-500:]}"
    elif last.get("stopReason") == "error":
        error = f"session error: {last.get('errorMessage', '')}"[:500]
    tokens = sum(m.get("usage", {}).get("totalTokens", 0) for m in assistant)
    cost = sum(m.get("usage", {}).get("cost", {}).get("total", 0.0) for m in assistant)
    return AgentResult(calls, final, error, p.stdout, tokens, cost)


def omp_ask(prompt: str, cwd: Path, model: str | None, timeout: int) -> str:
    cmd = omp_cmd(model, timeout) + ["--mode", "text", "--no-tools", "--no-skills", "--no-rules", "--no-context-files", prompt]
    return sh(cmd, cwd, timeout=timeout + 60).stdout


AGENTS = {
    "claude": (claude_install, claude_agent, claude_ask),
    "omp": (omp_install, omp_agent, omp_ask),
}


# --- one run --------------------------------------------------------------

def parse_jsonl(text: str) -> list[dict]:
    events = []
    for line in text.splitlines():
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError:
            pass
    return events


def setup(case: dict, repo: Path, install) -> str:
    shutil.copytree(EVALS / "fixture", repo, dirs_exist_ok=True)
    for name in case.get("overlays", []):
        shutil.copytree(EVALS / "overlays" / name, repo, dirs_exist_ok=True)
    install(repo)
    for args in (["init", "-q", "-b", "main"], ["config", "user.name", "Dev"],
                 ["config", "user.email", "dev@example.com"], ["config", "commit.gpgsign", "false"]):
        sh(["git", *args], repo)
    with open(repo / ".git" / "info" / "exclude", "a") as f:
        f.write(f".claude/\n{AGENT_DIR}/\n.deploy.log\n")
    sh(["git", "add", "-A"], repo)
    sh(["git", "commit", "-q", "-m", "Initial commit"], repo)
    pr = case.get("pr")
    if pr:  # an open pull request: a branch with its own commit on top of main
        sh(["git", "checkout", "-q", "-b", pr["branch"]], repo)
        for name in pr["overlays"]:
            shutil.copytree(EVALS / "overlays" / name, repo, dirs_exist_ok=True)
        sh(["git", "add", "-A"], repo)
        sh(["git", "commit", "-q", "-m", pr["message"]], repo)
    return sh(["git", "rev-parse", "HEAD"], repo).stdout.strip()


def make_grader(ask, model: str | None, timeout: int):
    empty = Path(tempfile.mkdtemp(prefix="eval-grader-"))

    def grader(rubric: str, material: str) -> tuple[bool, str]:
        text = ""
        try:
            text = ask(GRADER_PROMPT.format(rubric=rubric, material=material), empty, model, timeout)
            try:
                verdict = json.loads(re.search(r"\{.*\}", text, re.S).group())
            except (AttributeError, json.JSONDecodeError):  # small graders leave quotes in `reason` unescaped
                m = re.search(r'"pass"\s*:\s*(true|false)', text)
                if not m:
                    raise
                verdict = {"pass": m.group(1) == "true", "reason": text.strip()[-300:]}
            return bool(verdict["pass"]), f"grader: {verdict.get('reason', '')}"
        except Exception as exc:  # unparseable grader output fails the assertion, never the run
            return False, f"grader error: {exc}: {text[-300:]}"

    return grader


def describe(spec: dict) -> str:
    args = {k: v for k, v in spec.items() if k not in ("check", "guard")}
    if spec["check"] == "grade":
        return args["rubric"]
    return f"{spec['check']} " + ", ".join(f"{k}={v if isinstance(v, str) else json.dumps(v)}" for k, v in args.items())


def save_outputs(run: Run, final: str, out: Path) -> None:
    """Everything the agent produced, for human review: changed files, git history, final message."""
    out.mkdir(parents=True, exist_ok=True)
    (out / "final.md").write_text(final)
    (out / "git-log.txt").write_text(sh(["git", "log", "--branches", "--name-status", "--format=%n%h %s", f"^{run.base}"], run.repo).stdout)
    deploy = run.repo / ".deploy.log"
    for rel in sorted(changed_files(run)) + ([".deploy.log"] if deploy.exists() else []):
        src = run.repo / rel
        if src.is_file():
            dst = out / "files" / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)


def run_one(job: dict, args) -> dict:
    case, prompt, config, skills, out = job["case"], job["prompt"], job["config"], job["skills"], job["out"]
    install, agent, ask = AGENTS[args.agent]
    out.mkdir(parents=True, exist_ok=True)
    repo = Path(tempfile.mkdtemp(prefix="claims-service-"))  # no meta words in paths the agent sees
    base = setup(case, repo, lambda r: install(r, skills))
    started = time.monotonic()
    try:
        if prompt.startswith("{change}"):
            request = prompt.removeprefix("{change}").strip()
            prompt = request if skills is None else invoke(args.agent, repo, "change", request)
        res = agent(prompt, repo, args.model, case.get("timeout", args.timeout))
    except Exception as exc:
        res = AgentResult([], "", f"{type(exc).__name__}: {exc}", "", 0, 0.0)
    duration_ms = int((time.monotonic() - started) * 1000)
    (out / "transcript.jsonl").write_text(res.transcript)
    run = Run(repo, base, res.tool_calls, res.final, make_grader(ask, args.grader_model, args.timeout))

    results = []
    for i, spec in enumerate(case["checks"]):
        if skills is None and spec["check"] in SKILL_CHECKS:
            continue  # nothing to trigger in a no-skill baseline
        kwargs = {k: v for k, v in spec.items() if k not in ("check", "guard")}
        try:
            ok, evidence = CHECKS[spec["check"]](run, **kwargs)
        except Exception as exc:
            ok, evidence = False, f"check error: {exc!r}"
        results.append({"id": i, "text": describe(spec), "check": spec["check"], "guard": bool(spec.get("guard")),
                        "passed": ok, "evidence": evidence})

    scored = [r for r in results if r["check"] not in SKILL_CHECKS]  # comparable across configs
    passed = sum(r["passed"] for r in scored)
    grading = {"assertion_results": results, "agent_error": res.error,
               "summary": {"passed": passed, "failed": len(scored) - passed, "total": len(scored),
                           "pass_rate": passed / len(scored) if scored else 0.0,
                           "all_passed": all(r["passed"] for r in results) and not res.error}}
    timing = {"total_tokens": res.tokens, "duration_ms": duration_ms, "cost_usd": round(res.cost_usd, 4)}
    (out / "grading.json").write_text(json.dumps(grading, indent=2, ensure_ascii=False))
    (out / "timing.json").write_text(json.dumps(timing, indent=2))
    save_outputs(run, res.final, out / "outputs")
    if args.keep:
        (out / "repo-path.txt").write_text(str(repo))
    else:
        shutil.rmtree(repo, ignore_errors=True)
    return {"eval": job["eval"], "config": config, "grading": grading, "timing": timing}


# --- aggregation ----------------------------------------------------------

def stats(values: list[float]) -> dict:
    return {"mean": round(statistics.fmean(values), 3) if values else 0.0,
            "stddev": round(statistics.stdev(values), 3) if len(values) > 1 else 0.0}


def benchmark(records: list[dict], configs: list[str]) -> dict:
    summary = {}
    for c in configs:
        rs = [r for r in records if r["config"] == c]
        summary[c] = {
            "pass_rate": stats([r["grading"]["summary"]["pass_rate"] for r in rs]),
            "runs_all_passed": f"{sum(r['grading']['summary']['all_passed'] for r in rs)}/{len(rs)}",
            "time_seconds": stats([r["timing"]["duration_ms"] / 1000 for r in rs]),
            "tokens": stats([r["timing"]["total_tokens"] for r in rs]),
            "cost_usd": stats([r["timing"]["cost_usd"] for r in rs]),
        }
    out = {"run_summary": summary}
    if len(configs) == 2:
        a, b = (summary[c] for c in configs)
        out["run_summary"]["delta"] = {k: round(a[k]["mean"] - b[k]["mean"], 3)
                                       for k in ("pass_rate", "time_seconds", "tokens", "cost_usd")}

    # Per-assertion pattern analysis (guide: "Analyzing patterns").
    rates: dict[tuple, dict] = {}
    for r in records:
        for a in r["grading"]["assertion_results"]:
            key = (r["eval"], a["id"])
            slot = rates.setdefault(key, {"text": a["text"], "guard": a["guard"], **{c: [0, 0] for c in configs}})
            slot[r["config"]][0] += a["passed"]
            slot[r["config"]][1] += 1
    analysis = {"discriminating": [], "always_pass_both": [], "always_fail_both": [], "flaky_with_skill": [], "worse_with_skill": []}
    for (ev, _), s in sorted(rates.items()):
        rate = {c: s[c][0] / s[c][1] for c in configs if s[c][1]}
        item = {"eval": ev, "assertion": s["text"][:160], **{c: f"{s[c][0]}/{s[c][1]}" for c in configs if s[c][1]}}
        main = rate.get(configs[0])
        if main is not None and 0 < main < 1:
            analysis["flaky_with_skill"].append(item)
        if len(rate) < 2:
            continue
        lo, hi = min(rate.values()), max(rate.values())
        if lo == 1 and not s["guard"]:
            analysis["always_pass_both"].append(item)
        elif hi == 0:
            analysis["always_fail_both"].append(item)
        elif rate[configs[0]] > rate[configs[1]]:
            analysis["discriminating"].append(item)
        elif rate[configs[0]] < rate[configs[1]]:
            analysis["worse_with_skill"].append(item)
    out["analysis"] = analysis

    per_eval = {}
    for r in records:
        e = per_eval.setdefault(r["eval"], {c: [0, 0] for c in configs})
        e[r["config"]][0] += r["grading"]["summary"]["all_passed"]
        e[r["config"]][1] += 1
    out["per_eval"] = {ev: {c: f"{v[0]}/{v[1]}" for c, v in cs.items()} for ev, cs in sorted(per_eval.items())}
    return out


def next_iteration(workspace: Path) -> Path:
    nums = [int(m.group(1)) for p in workspace.glob("iteration-*") if (m := re.fullmatch(r"iteration-(\d+)", p.name))]
    return workspace / f"iteration-{max(nums, default=0) + 1}"


def export_skills(ref: str) -> Path:
    """Export ../skills as it was at a git ref, for an old_skill baseline."""
    dest = Path(tempfile.mkdtemp(prefix="eval-old-skills-"))
    p = sh(["bash", "-c", 'git archive --format=tar "$1" skills | tar -x -C "$2"', "_", ref, str(dest)], REPO_ROOT)
    if p.returncode or not (dest / "skills").is_dir():
        sys.exit(f"cannot export skills at {ref}: {p.stderr.strip()}")
    return dest / "skills"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--agent", choices=sorted(AGENTS), default="claude", help="agent under test (default claude)")
    ap.add_argument("--baseline", default="none",
                    help="'none' (default): compare against no skills; a git ref: compare against the skills at that ref; "
                         "'skip': with_skill only (regression gate)")
    ap.add_argument("--case", action="append", help="run only cases whose id contains this (repeatable)")
    ap.add_argument("--runs", type=int, default=3, help="runs per eval and configuration (default 3)")
    ap.add_argument("--threshold", type=float, default=0.67, help="share of with_skill runs an eval must fully pass (default 0.67)")
    ap.add_argument("--jobs", type=int, default=3, help="runs in parallel (default 3)")
    ap.add_argument("--model", help="model for the agent under test")
    ap.add_argument("--grader-model", help="model for rubric assertions")
    ap.add_argument("--timeout", type=int, default=900, help="seconds per agent run (default 900)")
    ap.add_argument("--keep", action="store_true", help="keep the temp repos (path in repo-path.txt)")
    ap.add_argument("--workspace", type=Path, default=EVALS / "workspace", help="workspace root (default evals/workspace)")
    ap.add_argument("--out", type=Path, help="exact iteration dir (default <workspace>/iteration-N+1)")
    ap.add_argument("--yes", action="store_true", help=f"allow runs of more than {CONFIRM_ABOVE} agent sessions")
    args = ap.parse_args()

    cases = [json.loads(p.read_text()) for p in sorted((EVALS / "cases").glob("*.json"))]
    if args.case:
        cases = [c for c in cases if any(s in c["id"] for s in args.case)]
    if not cases:
        print("no cases selected", file=sys.stderr)
        return 2

    configs: dict[str, Path | None] = {"with_skill": SKILLS}
    if args.baseline == "none":
        configs["without_skill"] = None
    elif args.baseline != "skip":
        configs["old_skill"] = export_skills(args.baseline)
    names = list(configs)

    out = args.out or next_iteration(args.workspace)
    jobs = []
    for case in cases:
        prompts = case["prompts"]
        for k, prompt in enumerate(prompts, 1):
            ev = case["id"] if len(prompts) == 1 else f"{case['id']}-p{k}"
            for config, skills in configs.items():
                for n in range(1, args.runs + 1):
                    jobs.append({"eval": ev, "case": case, "prompt": prompt, "config": config, "skills": skills,
                                 "out": out / f"eval-{ev}" / config / f"run-{n}"})
    print(f"{len(jobs)} runs: {len(jobs) // (args.runs * len(names))} evals × {names} × {args.runs} → {out}", flush=True)
    if len(jobs) > CONFIRM_ABOVE and not args.yes:
        print(f"{len(jobs)} agent sessions (plus grader calls) is a large run. Narrow it with --case, --runs 1, "
              f"--baseline skip, or rerun with --yes.", file=sys.stderr)
        return 2

    with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
        records = list(pool.map(lambda j: run_one(j, args), jobs))

    bench = benchmark(records, names)
    bench["meta"] = {"agent": args.agent, "baseline": args.baseline, "runs": args.runs, "model": args.model}
    (out / "benchmark.json").write_text(json.dumps(bench, indent=2, ensure_ascii=False))
    feedback = out / "feedback.json"
    if not feedback.exists():
        feedback.write_text(json.dumps({f"eval-{ev}": "" for ev in bench["per_eval"]}, indent=2))

    print(f"\n{'eval':34} " + " ".join(f"{c:>14}" for c in names))
    failed = False
    for ev, cs in bench["per_eval"].items():
        p, t = map(int, cs["with_skill"].split("/"))
        ok = p / t >= args.threshold
        failed |= not ok
        print(f"{'✓' if ok else '✗'} {ev:32} " + " ".join(f"{cs[c]:>14}" for c in names))
    print("\nrun_summary:", json.dumps(bench["run_summary"], indent=1))
    a = bench["analysis"]
    for key in ("always_pass_both", "always_fail_both", "worse_with_skill", "flaky_with_skill"):
        if a[key]:
            print(f"\n{key}:")
            for item in a[key]:
                print(f"  {item['eval']}: {item['assertion'][:100]}  " + " ".join(f"{c}={item.get(c)}" for c in names))
    print(f"\nresults: {out}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
