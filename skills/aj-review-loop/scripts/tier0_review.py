#!/usr/bin/env python3
"""Tier 0 inline review runner that writes a scored cycle report."""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Tier0Result:
    score: str
    report_path: Path
    blocking_findings: list[str]


def slugify_branch(branch: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "-", branch.strip()).strip("-")
    return cleaned or "detached-head"


def run_git(repo_dir: Path, args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=repo_dir,
        capture_output=True,
        text=True,
    )


def validate_git_context(repo_dir: Path, base_branch: str) -> tuple[str, str]:
    inside = run_git(repo_dir, ["rev-parse", "--is-inside-work-tree"])
    if inside.returncode != 0 or inside.stdout.strip() != "true":
        detail = inside.stderr.strip() or inside.stdout.strip() or "not a git repository"
        raise ValueError(f"Invalid repository path '{repo_dir}': {detail}")

    base_check = run_git(repo_dir, ["rev-parse", "--verify", base_branch])
    if base_check.returncode != 0:
        detail = base_check.stderr.strip() or f"ref '{base_branch}' not found"
        raise ValueError(f"Invalid base branch '{base_branch}': {detail}")

    head_proc = run_git(repo_dir, ["rev-parse", "--short", "HEAD"])
    if head_proc.returncode != 0 or not head_proc.stdout.strip():
        detail = head_proc.stderr.strip() or "unable to resolve HEAD"
        raise ValueError(f"Invalid HEAD in '{repo_dir}': {detail}")

    branch_proc = run_git(repo_dir, ["branch", "--show-current"])
    branch = branch_proc.stdout.strip() or f"detached-{head_proc.stdout.strip()}"
    return branch, head_proc.stdout.strip()


def collect_diff_check_findings(repo_dir: Path, base_branch: str) -> list[str]:
    findings: list[str] = []
    seen: set[str] = set()

    def add_lines(text: str) -> None:
        for raw_line in text.splitlines():
            line = raw_line.strip()
            if line and line not in seen:
                seen.add(line)
                findings.append(line)

    checks = [
        ["diff", "--check", f"{base_branch}...HEAD"],
        ["diff", "--cached", "--check"],
        ["diff", "--check"],
    ]
    for git_args in checks:
        proc = run_git(repo_dir, git_args)
        if proc.returncode != 0:
            if proc.stdout.strip():
                add_lines(proc.stdout)
            elif proc.stderr.strip():
                raise RuntimeError(f"git {' '.join(git_args)} failed: {proc.stderr.strip()}")
            else:
                raise RuntimeError(f"git {' '.join(git_args)} failed with exit code {proc.returncode}")

    return findings


def render_report(
    branch: str,
    head_sha: str,
    base_branch: str,
    cycle: int,
    score: str,
    blocking_findings: list[str],
) -> str:
    if blocking_findings:
        lens_summary = f"FAIL | {len(blocking_findings)} whitespace or inline finding(s)"
        findings_block = "\n".join(
            f"{idx}. **[Major] Inline Tier 0 check failed**\n   - **Proof**: `{item}`"
            for idx, item in enumerate(blocking_findings, start=1)
        )
        next_action = f"Fix blocking findings and re-run Tier 0 review (Cycle {cycle + 1})"
    else:
        lens_summary = "PASS | 0 findings (`git diff --check` clean)"
        findings_block = "- None."
        next_action = "Proceed to `aj-handoff`"

    return (
        f"# Local PR Review: {branch} (Cycle {cycle})\n\n"
        f"- **Tier**: Tier 0\n"
        f"- **Head**: `{head_sha}` against `{base_branch}`\n"
        f"- **Reviewer Isolation**: Inline Tier 0 check (0 subagents)\n"
        f"- **Score**: `{score}`\n\n"
        "## Lens summary\n"
        f"- **Inline Diff & Prose Hygiene (`git diff --check`, `pstack:unslop`, `pstack:technical-writing`)**: {lens_summary}\n\n"
        "## Blocking findings (Critical / Major)\n"
        f"{findings_block}\n\n"
        "## Non-blocking observations (Minor)\n"
        "- None.\n\n"
        "## Next action\n"
        f"- {next_action}\n"
    )


def run_tier0_review(
    repo_dir: Path,
    base_branch: str = "origin/main",
    cycle: int = 1,
    extra_findings: list[str] | None = None,
) -> Tier0Result:
    branch, head_sha = validate_git_context(repo_dir, base_branch)

    findings = collect_diff_check_findings(repo_dir, base_branch)
    if extra_findings:
        for item in extra_findings:
            cleaned = item.strip()
            if cleaned and cleaned not in findings:
                findings.append(cleaned)

    score = "5/5" if not findings else "4/5"
    reviews_dir = repo_dir / ".aj-pstack" / "reviews"
    reviews_dir.mkdir(parents=True, exist_ok=True)
    report_path = reviews_dir / f"{slugify_branch(branch)}-cycle-{cycle}.md"
    report_path.write_text(
        render_report(branch, head_sha, base_branch, cycle, score, findings),
        encoding="utf-8",
    )
    return Tier0Result(score=score, report_path=report_path, blocking_findings=findings)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run Tier 0 inline review and record score.")
    parser.add_argument("--repo", default=".", help="Target repository directory.")
    parser.add_argument("--base", default="origin/main", help="Base branch ref.")
    parser.add_argument("--cycle", type=int, default=1, help="Review cycle number.")
    parser.add_argument("--finding", action="append", default=[], help="Additional blocking finding.")
    args = parser.parse_args()

    try:
        result = run_tier0_review(Path(args.repo).resolve(), args.base, args.cycle, args.finding)
    except (ValueError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    print(f"Score: {result.score} ({result.report_path})")
    return 0 if result.score == "5/5" else 1


if __name__ == "__main__":
    sys.exit(main())
