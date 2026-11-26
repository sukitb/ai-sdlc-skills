#!/usr/bin/env python3
"""Run the skill evals.

Each run copies fixture/ into a temp git repo, applies the case's overlays,
installs every skill from ../skills where the chosen agent discovers them,
runs the agent headless on the case prompt, then applies the case's checks.
A case passes when its share of passing runs reaches --threshold.

Agents:
  claude  Claude Code (`claude -p`), project settings only, fixed tool allowlist.
  omp     oh-my-pi (`omp -p`), built-in file and bash tools only (no MCP,
          memory, or extensions), skills from a custom directory that
          outranks any same-named skill installed for the user.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import datetime
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

from checks import CHECKS, Run, sh

EVALS = Path(__file__).resolve().parent
SKILLS = EVALS.parent / "skills"
EVAL_DIR = ".eval"  # per-run agent config inside the repo, git-excluded

# Same surface as omp: file tools and unrestricted bash, minus network egress. A narrower
# Bash allowlist made agents fail on chained commands and heredoc commits, which measured
# the allowlist instead of the skill.
CLAUDE_TOOLS = "Read,Write,Edit,Glob,Grep,Skill,Bash"
CLAUDE_DENY = "WebFetch,WebSearch,Bash(curl *),Bash(wget *),Bash(ssh *),Bash(scp *)"
OMP_TOOLS = "read,write,edit,bash,grep,glob"

GRADER_PROMPT = """You grade the output of a coding agent against one criterion.

Criterion:
{rubric}

Material:
{material}

Judge only the criterion. Reply with a single JSON object and nothing else:
{{"pass": true or false, "reason": "<one sentence>"}}"""


# --- agent backends -------------------------------------------------------
# install(repo): put the skills where the agent finds them.
# agent(prompt, repo, model, timeout) -> (tool_calls, final, error, raw transcript)
# ask(prompt, cwd, model, timeout) -> text   (tool-less call, used by the grader)

def claude_install(repo: Path) -> None:
    shutil.copytree(SKILLS, repo / ".claude" / "skills")


def claude_cmd(fmt: str, model: str | None) -> list[str]:
    cmd = ["claude", "-p", "--output-format", fmt, "--setting-sources", "project",
           "--permission-mode", "dontAsk", "--no-session-persistence"]
    return cmd + (["--model", model] if model else [])


def claude_agent(prompt: str, repo: Path, model: str | None, timeout: int):
    p = sh(claude_cmd("stream-json", model) + ["--verbose", "--disallowedTools", CLAUDE_DENY, "--allowedTools", CLAUDE_TOOLS],
           repo, input=prompt, timeout=timeout)
    events = parse_jsonl(p.stdout)
    calls = [(item.get("name", ""), item.get("input", {}))
             for e in events if e.get("type") == "assistant"
             for item in e.get("message", {}).get("content", []) if item.get("type") == "tool_use"]
    result = next((e for e in reversed(events) if e.get("type") == "result"), {})
    final = result.get("result", "")
    error = p.stderr[-500:] if p.returncode else ""
    if not error and (result.get("is_error") or not result):
        error = f"session error: {final or 'no result event'}"[:500]
    return calls, final, error, p.stdout


def claude_ask(prompt: str, cwd: Path, model: str | None, timeout: int) -> str:
    p = sh(claude_cmd("json", model), cwd, input=prompt, timeout=timeout)
    return json.loads(p.stdout)["result"]


def omp_install(repo: Path) -> None:
    root = repo / EVAL_DIR
    shutil.copytree(SKILLS, root / "skills")
    (root / "omp.yml").write_text(
        "skills:\n"
        "  enableAgentsUser: false\n"
        f"  customDirectories:\n    - {root / 'skills'}\n"
        "memory:\n"
        '  backend: "off"\n'
    )


def omp_cmd(model: str | None, timeout: int) -> list[str]:
    cmd = ["omp", "-p", "--no-session", "--no-title", "--approval-mode", "yolo", "--max-time", f"{timeout}s"]
    return cmd + (["--model", model] if model else [])


def omp_agent(prompt: str, repo: Path, model: str | None, timeout: int):
    cmd = omp_cmd(model, timeout) + ["--mode", "json", "--no-tools", "--tools", OMP_TOOLS,
                                     "--config", str(repo / EVAL_DIR / "omp.yml"), prompt]
    p = sh(cmd, repo, timeout=timeout + 60)
    events = parse_jsonl(p.stdout)
    calls = [(e.get("toolName", ""), e.get("args", {})) for e in events if e.get("type") == "tool_execution_start"]
    end = next((e for e in reversed(events) if e.get("type") == "agent_end"), {})
    last = next((m for m in reversed(end.get("messages", [])) if m.get("role") == "assistant"), {})
    final = "\n".join(c.get("text", "") for c in last.get("content", []) if c.get("type") == "text")
    error = ""
    if p.returncode or not end:
        error = f"exit {p.returncode}: {p.stderr[-500:]}"
    elif last.get("stopReason") == "error":
        error = f"session error: {last.get('errorMessage', '')}"[:500]
    return calls, final, error, p.stdout


def omp_ask(prompt: str, cwd: Path, model: str | None, timeout: int) -> str:
    cmd = omp_cmd(model, timeout) + ["--mode", "text", "--no-tools", "--no-skills", "--no-rules", "--no-context-files", prompt]
    return sh(cmd, cwd, timeout=timeout + 60).stdout


AGENTS = {
    "claude": (claude_install, claude_agent, claude_ask),
    "omp": (omp_install, omp_agent, omp_ask),
}


# --- harness --------------------------------------------------------------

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
    for args in (["init", "-q", "-b", "main"], ["config", "user.name", "Eval Engineer"],
                 ["config", "user.email", "eval@example.com"], ["config", "commit.gpgsign", "false"]):
        sh(["git", *args], repo)
    with open(repo / ".git" / "info" / "exclude", "a") as f:
        f.write(f".claude/\n{EVAL_DIR}/\n.deploy.log\n")
    sh(["git", "add", "-A"], repo)
    sh(["git", "commit", "-q", "-m", "Base: accepted artifacts for this case"], repo)
    return sh(["git", "rev-parse", "HEAD"], repo).stdout.strip()


def make_grader(ask, model: str | None, timeout: int):
    empty = Path(tempfile.mkdtemp(prefix="eval-grader-"))

    def grader(rubric: str, material: str) -> tuple[bool, str]:
        text = ""
        try:
            text = ask(GRADER_PROMPT.format(rubric=rubric, material=material), empty, model, timeout)
            verdict = json.loads(re.search(r"\{.*\}", text, re.S).group())
            return bool(verdict["pass"]), f"grader: {verdict.get('reason', '')}"
        except Exception as exc:  # unparseable grader output fails the check, never the run
            return False, f"grader error: {exc}: {text[-300:]}"

    return grader


def run_once(case: dict, n: int, out: Path, args) -> dict:
    install, agent, ask = AGENTS[args.agent]
    out.mkdir(parents=True, exist_ok=True)
    repo = Path(tempfile.mkdtemp(prefix=f"eval-{case['id']}-"))
    base = setup(case, repo, install)
    try:
        calls, final, agent_error, transcript = agent(case["prompt"], repo, args.model, args.timeout)
    except Exception as exc:
        calls, final, agent_error, transcript = [], "", f"{type(exc).__name__}: {exc}", ""
    (out / "transcript.jsonl").write_text(transcript)
    run = Run(repo, base, calls, final, make_grader(ask, args.grader_model, args.timeout))

    results = []
    for spec in case["checks"]:
        spec = dict(spec)
        name = spec.pop("check")
        try:
            ok, detail = CHECKS[name](run, **spec)
        except Exception as exc:
            ok, detail = False, f"check error: {exc!r}"
        results.append({"check": name, **spec, "pass": ok, "detail": detail})

    record = {"case": case["id"], "run": n, "agent": args.agent,
              "pass": all(r["pass"] for r in results) and not agent_error,
              "agent_error": agent_error, "final": final, "checks": results,
              "repo": str(repo) if args.keep else None}
    (out / "result.json").write_text(json.dumps(record, indent=2, ensure_ascii=False))
    if not args.keep:
        shutil.rmtree(repo, ignore_errors=True)
    return record


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--agent", choices=sorted(AGENTS), default="claude", help="agent under test (default claude)")
    ap.add_argument("--case", action="append", help="run only cases whose id contains this (repeatable)")
    ap.add_argument("--runs", type=int, default=3, help="runs per case (default 3)")
    ap.add_argument("--threshold", type=float, default=0.67, help="pass rate a case needs (default 0.67)")
    ap.add_argument("--jobs", type=int, default=4, help="runs in parallel (default 4)")
    ap.add_argument("--model", help="model for the agent under test")
    ap.add_argument("--grader-model", help="model for rubric checks")
    ap.add_argument("--timeout", type=int, default=900, help="seconds per agent run (default 900)")
    ap.add_argument("--keep", action="store_true", help="keep the temp repos for inspection")
    ap.add_argument("--out", type=Path, help="results dir (default results/<timestamp>)")
    args = ap.parse_args()

    cases = [json.loads(p.read_text()) for p in sorted((EVALS / "cases").glob("*.json"))]
    if args.case:
        cases = [c for c in cases if any(s in c["id"] for s in args.case)]
    if not cases:
        print("no cases selected", file=sys.stderr)
        return 2
    out = args.out or EVALS / "results" / datetime.datetime.now().strftime("%Y%m%d-%H%M%S")

    with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
        futures = [pool.submit(run_once, c, n, out / c["id"] / str(n), args)
                   for c in cases for n in range(1, args.runs + 1)]
        records = [f.result() for f in futures]

    summary, failed = [], False
    print(f"\n{'case':40} {'pass':>6}  failing checks")
    for c in cases:
        runs = [r for r in records if r["case"] == c["id"]]
        passed = sum(r["pass"] for r in runs)
        ok = passed / len(runs) >= args.threshold
        failed |= not ok
        failing = sorted({ch["check"] for r in runs for ch in r["checks"] if not ch["pass"]}
                         | ({"agent_error"} if any(r["agent_error"] for r in runs) else set()))
        summary.append({"case": c["id"], "passed": passed, "runs": len(runs), "ok": ok, "failing": failing})
        print(f"{'✓' if ok else '✗'} {c['id']:38} {passed}/{len(runs):<4}  {', '.join(failing)}")
    (out / "summary.json").write_text(json.dumps({"agent": args.agent, "cases": summary}, indent=2))
    print(f"\nresults: {out}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
