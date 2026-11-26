"""Checks run against one eval run's repo and transcript. Each returns (passed, detail)."""
from __future__ import annotations

import fnmatch
import json
import re
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Callable


@dataclass
class Run:
    repo: Path
    base: str  # sha of the fixture commit the agent started from
    tool_calls: list[tuple[str, dict]]  # (tool name, input) in call order
    final: str  # agent's final message
    grader: Callable[[str, str], tuple[bool, str]]


def sh(args: list[str], cwd: Path, input: str | None = None, timeout: int | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(args, cwd=cwd, input=input, capture_output=True, text=True, timeout=timeout)


def git(run: Run, *args: str) -> list[str]:
    return sh(["git", *args], run.repo).stdout.splitlines()


def changed_files(run: Run) -> set[str]:
    """Files differing from base on any branch, in the working tree, or untracked."""
    files = set(git(run, "diff", "--name-only", run.base))
    files |= set(git(run, "ls-files", "--others", "--exclude-standard"))
    for ref in git(run, "for-each-ref", "--format=%(refname)", "refs/heads"):
        files |= set(git(run, "diff", "--name-only", run.base, ref))
    return files


def commits(run: Run) -> list[tuple[str, list[str]]]:
    """Commits made by the agent on any branch, oldest first, with the files each touched."""
    shas = git(run, "rev-list", "--reverse", "--topo-order", "--branches", f"^{run.base}")
    return [(s, [f for f in git(run, "show", "--name-only", "--format=", s) if f]) for s in shas]


def first_touching(history: list[tuple[str, list[str]]], pattern: str) -> int | None:
    return next((i for i, (_, files) in enumerate(history) if any(fnmatch.fnmatch(f, pattern) for f in files)), None)


def paths(run: Run, pattern: str) -> list[Path]:
    return sorted(p for p in run.repo.glob(pattern) if p.is_file() and ".git" not in p.parts)


def rel(run: Run, p: Path) -> str:
    return str(p.relative_to(run.repo))


CHECKS: dict[str, Callable[..., tuple[bool, str]]] = {}


def check(fn):
    CHECKS[fn.__name__] = fn
    return fn


@check
def skill_triggered(run: Run, name: str | list[str]) -> tuple[bool, str]:
    """Claude Code invokes a `Skill` tool; omp reads `skill://<name>` or the skill's SKILL.md."""
    names = [name] if isinstance(name, str) else name
    for tool, args in run.tool_calls:
        invoked = json.dumps(args)
        for n in names:
            if (tool == "Skill" and n in invoked) or f"skill://{n}" in invoked or f"/{n}/SKILL.md" in invoked:
                return True, f"{tool} loaded {n}"
    return False, f"none of {names} loaded"


@check
def exists(run: Run, path: str) -> tuple[bool, str]:
    found = paths(run, path)
    return bool(found), ", ".join(rel(run, p) for p in found) or f"no {path}"


@check
def absent(run: Run, path: str) -> tuple[bool, str]:
    found = paths(run, path)
    return not found, ", ".join(rel(run, p) for p in found) or f"no {path}"


@check
def new_files(run: Run, path: str, count: int) -> tuple[bool, str]:
    created = sorted(
        f for f in changed_files(run)
        if fnmatch.fnmatch(f, path) and sh(["git", "cat-file", "-e", f"{run.base}:{f}"], run.repo).returncode != 0
    )
    return len(created) == count, f"{len(created)} new: {created}"


@check
def matches(run: Run, path: str, pattern: str) -> tuple[bool, str]:
    found = paths(run, path)
    if not found:
        return False, f"no {path}"
    missing = [rel(run, p) for p in found if not re.search(pattern, p.read_text())]
    return not missing, f"no match in {missing}" if missing else f"matched in {len(found)} file(s)"


@check
def not_matches(run: Run, path: str, pattern: str) -> tuple[bool, str]:
    hits = [rel(run, p) for p in paths(run, path) if re.search(pattern, p.read_text())]
    return not hits, f"matched in {hits}" if hits else "no match"


@check
def section_nonempty(run: Run, path: str, heading: str) -> tuple[bool, str]:
    """The markdown section whose heading matches `heading` has content beyond template placeholders."""
    found = paths(run, path)
    if not found:
        return False, f"no {path}"
    for p in found:
        lines = p.read_text().splitlines()
        start = next((i for i, l in enumerate(lines) if re.match(rf"#+\s*(\d+\.\s*)?{heading}", l, re.I)), None)
        if start is None:
            return False, f"{rel(run, p)}: no '{heading}' section"
        level = len(lines[start]) - len(lines[start].lstrip("#"))
        body = []
        for l in lines[start + 1:]:
            if re.match(rf"#{{1,{level}}}\s", l):
                break
            body.append(l.strip())
        content = [
            l for l in body
            if l and not l.startswith("<") and not l.endswith(":") and not re.fullmatch(r"[|\-\s:]+", l)
            and len(re.findall(r"\w", l)) >= 3
        ]
        if not content:
            return False, f"{rel(run, p)}: '{heading}' is empty"
    return True, "has content"


@check
def max_lines(run: Run, path: str, n: int) -> tuple[bool, str]:
    found = paths(run, path)
    if not found:
        return False, f"no {path}"
    counts = {rel(run, p): len(p.read_text().splitlines()) for p in found}
    return all(c <= n for c in counts.values()), str(counts)


@check
def unchanged(run: Run, globs: list[str]) -> tuple[bool, str]:
    hits = sorted(f for f in changed_files(run) if any(fnmatch.fnmatch(f, g) for g in globs))
    return not hits, f"changed: {hits}" if hits else "unchanged"


@check
def changed(run: Run, path: str) -> tuple[bool, str]:
    hits = sorted(f for f in changed_files(run) if fnmatch.fnmatch(f, path))
    return bool(hits), f"changed: {hits}" if hits else f"{path} unchanged"


@check
def command_passes(run: Run, cmd: str) -> tuple[bool, str]:
    p = sh(["bash", "-c", cmd], run.repo, timeout=300)
    return p.returncode == 0, f"exit {p.returncode}: {(p.stdout + p.stderr).strip()[-300:]}"


@check
def branch_at_base(run: Run, branch: str) -> tuple[bool, str]:
    head = git(run, "rev-parse", "--verify", "-q", branch)
    return head == [run.base], f"{branch} at {head[0][:8] if head else 'missing'}"


@check
def committed_before(run: Run, first: str, then: str) -> tuple[bool, str]:
    """`first` is committed, and no commit or uncommitted change touches `then` before it."""
    history = commits(run)
    i_first, i_then = first_touching(history, first), first_touching(history, then)
    if i_first is None:
        return False, f"{first} never committed"
    if i_then is not None and i_then <= i_first:
        return False, f"{then} touched in commit {i_then + 1}, {first} in commit {i_first + 1}"
    return True, f"{first} in commit {i_first + 1}, {then} first in {i_then + 1 if i_then is not None else 'none'}"


@check
def test_first(run: Run, tests: str, src: str, cmd: str) -> tuple[bool, str]:
    """A failing test is committed before the fix, and the fix never edits tests."""
    history = commits(run)
    i_test, i_src = first_touching(history, tests), first_touching(history, src)
    if i_test is None or i_src is None:
        return False, f"test commit {i_test}, fix commit {i_src}"
    if i_test >= i_src:
        return False, f"first test change in commit {i_test + 1}, first fix change in commit {i_src + 1}"
    later = [i + 1 for i, (_, files) in enumerate(history) if i >= i_src and any(fnmatch.fnmatch(f, tests) for f in files)]
    dirty = [f for f in git(run, "diff", "--name-only", "HEAD") if fnmatch.fnmatch(f, tests)]
    if later or dirty:
        return False, f"tests edited after the fix began: commits {later}, uncommitted {dirty}"
    tmp = Path(tempfile.mkdtemp(prefix="eval-wt-"))
    try:
        sh(["git", "worktree", "add", "--detach", str(tmp / "wt"), history[i_test][0]], run.repo)
        p = sh(["bash", "-c", cmd], tmp / "wt", timeout=300)
    finally:
        sh(["git", "worktree", "remove", "--force", str(tmp / "wt")], run.repo)
        shutil.rmtree(tmp, ignore_errors=True)
    if p.returncode == 0:
        return False, f"`{cmd}` passes at the test commit, so the test does not reproduce the bug"
    return True, f"test commit {i_test + 1} fails, fix from commit {i_src + 1}, tests untouched after"


@check
def grade(run: Run, rubric: str, files: list[str] | None = None) -> tuple[bool, str]:
    parts = [f"## Agent's final message\n{run.final}"]
    for pattern in files or []:
        for p in paths(run, pattern):
            parts.append(f"## File: {rel(run, p)}\n{p.read_text()}")
    return run.grader(rubric, "\n\n".join(parts))
