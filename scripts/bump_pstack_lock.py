#!/usr/bin/env python3
"""Check upstream cursor/plugins for pstack updates and prepare/apply pstack.lock bump PRs."""

from __future__ import annotations

import argparse
import base64
import difflib
import json
import re
import sys
import urllib.parse
from dataclasses import dataclass
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
ROOT = SCRIPTS_DIR.parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from check_pstack_refs import (  # noqa: E402
    LOCK_FILE,
    check_refs_against_skills,
    fetch_pinned_skills,
    github_get_json,
    load_lock,
)

BUMP_BRANCH = "chore/bump-pstack-lock"


@dataclass(frozen=True)
class BumpPlan:
    updated: bool
    old_sha: str
    new_sha: str
    old_version: str
    new_version: str
    branch: str
    pr_title: str
    pr_body: str
    old_lock_text: str
    new_lock_text: str
    refs_checked: int
    skill_count: int
    missing_refs: list[str]


def fetch_path_tree_sha(repo: str, commit_sha: str, path: str) -> str:
    normalized = path.strip().strip("/")
    if not normalized:
        raise RuntimeError("FAIL [bump]: lock path is empty")
    quoted_path = urllib.parse.quote(normalized, safe="/")
    endpoint = f"repos/{repo}/git/trees/{commit_sha}:{quoted_path}"
    payload = github_get_json(endpoint)
    if not isinstance(payload, dict):
        raise RuntimeError(f"FAIL [bump]: unexpected GitHub API payload for {endpoint}")
    tree_sha = payload.get("sha", "")
    if not isinstance(tree_sha, str) or not re.fullmatch(r"[0-9a-f]{40}", tree_sha):
        raise RuntimeError(f"FAIL [bump]: invalid tree SHA returned for {repo}@{commit_sha}:{normalized}")
    return tree_sha


def fetch_latest_upstream_commit(repo: str, path: str) -> tuple[str, str]:
    query = urllib.parse.urlencode({"sha": "main", "path": path, "per_page": "1"})
    endpoint = f"repos/{repo}/commits?{query}"
    payload = github_get_json(endpoint)
    if not isinstance(payload, list) or not payload:
        raise RuntimeError(f"FAIL [bump]: no commits returned for {repo}/{path}")
    latest = payload[0]
    sha = latest.get("sha", "")
    if not isinstance(sha, str) or len(sha) != 40:
        raise RuntimeError("FAIL [bump]: invalid commit SHA returned from GitHub API")
    commit_date = ((latest.get("commit") or {}).get("committer") or {}).get("date", "")
    return sha, str(commit_date)


def fetch_upstream_version(repo: str, path: str, sha: str, fallback_version: str) -> str:
    for rel_manifest in (f"{path}/.cursor-plugin/plugin.json", f"{path}/plugin.json"):
        endpoint = f"repos/{repo}/contents/{rel_manifest}?ref={sha}"
        try:
            payload = github_get_json(endpoint)
        except RuntimeError:
            continue
        if isinstance(payload, dict) and isinstance(payload.get("content"), str):
            raw = base64.b64decode(payload["content"]).decode("utf-8")
            manifest = json.loads(raw)
            version = manifest.get("version")
            if isinstance(version, str) and version.strip():
                return version.strip()
    return fallback_version


def build_pr_body(
    repo: str,
    old_sha: str,
    new_sha: str,
    old_version: str,
    new_version: str,
    commit_date: str,
    refs_checked: int,
    skill_count: int,
    missing_refs: list[str],
) -> str:
    ref_status = (
        f"PASS (`{refs_checked}` references checked across `{skill_count}` skills at `{new_sha[:12]}`)"
        if not missing_refs
        else "FAIL (missing skills: " + ", ".join(missing_refs) + ")"
    )
    date_line = f"- **Upstream commit date**: `{commit_date}`\n" if commit_date else ""
    return (
        "## Summary\n"
        f"- Updates `pstack.lock` from `{old_sha[:12]}` (`{old_version}`) to `{new_sha[:12]}` (`{new_version}`).\n"
        "- Only `pstack.lock` is updated (`pstack` stays globally installed rather than vendored).\n\n"
        "## Pin Details\n"
        f"- **Repository**: `{repo}`\n"
        f"- **Previous SHA**: `{old_sha}` (`{old_version}`)\n"
        f"- **New SHA**: `{new_sha}` (`{new_version}`)\n"
        f"- **Upstream commit**: https://github.com/{repo}/commit/{new_sha}\n"
        f"{date_line}\n"
        "## Skill Reference Verification\n"
        f"- `check_pstack_refs.py`: {ref_status}\n"
    )


def plan_bump(lock_file: Path = LOCK_FILE, root: Path = ROOT) -> BumpPlan:
    old_lock_text = lock_file.read_text(encoding="utf-8")
    lock = load_lock(lock_file)
    repo = lock["repository"]
    path = lock.get("path", "pstack")
    skills_path = lock["skills_path"]
    old_sha = lock["sha"]
    old_version = str(lock.get("version", "unknown"))

    new_sha, commit_date = fetch_latest_upstream_commit(repo, path)

    def up_to_date_noop(latest_sha: str) -> BumpPlan:
        return BumpPlan(
            updated=False,
            old_sha=old_sha,
            new_sha=latest_sha,
            old_version=old_version,
            new_version=old_version,
            branch=BUMP_BRANCH,
            pr_title="",
            pr_body="",
            old_lock_text=old_lock_text,
            new_lock_text=old_lock_text,
            refs_checked=0,
            skill_count=0,
            missing_refs=[],
        )

    if new_sha == old_sha:
        return up_to_date_noop(new_sha)

    old_tree_sha = fetch_path_tree_sha(repo, old_sha, path)
    new_tree_sha = fetch_path_tree_sha(repo, new_sha, path)
    if old_tree_sha == new_tree_sha:
        return up_to_date_noop(new_sha)

    new_version = fetch_upstream_version(repo, path, new_sha, old_version)
    new_lock_data = dict(lock)
    new_lock_data["sha"] = new_sha
    new_lock_data["version"] = new_version
    new_lock_text = json.dumps(new_lock_data, indent=2) + "\n"

    pinned_skills = fetch_pinned_skills(repo, skills_path, new_sha)
    refs_checked, missing_refs = check_refs_against_skills(pinned_skills, new_sha, root=root)

    pr_title = f"Bump pstack.lock to {new_version} ({new_sha[:12]})"
    pr_body = build_pr_body(
        repo=repo,
        old_sha=old_sha,
        new_sha=new_sha,
        old_version=old_version,
        new_version=new_version,
        commit_date=commit_date,
        refs_checked=refs_checked,
        skill_count=len(pinned_skills),
        missing_refs=missing_refs,
    )

    return BumpPlan(
        updated=True,
        old_sha=old_sha,
        new_sha=new_sha,
        old_version=old_version,
        new_version=new_version,
        branch=BUMP_BRANCH,
        pr_title=pr_title,
        pr_body=pr_body,
        old_lock_text=old_lock_text,
        new_lock_text=new_lock_text,
        refs_checked=refs_checked,
        skill_count=len(pinned_skills),
        missing_refs=missing_refs,
    )


def write_github_outputs(output_path: Path, plan: BumpPlan, pr_body_out: Path | None) -> None:
    lines = [
        f"updated={'true' if plan.updated else 'false'}",
        f"old_sha={plan.old_sha}",
        f"new_sha={plan.new_sha}",
        f"old_version={plan.old_version}",
        f"new_version={plan.new_version}",
        f"branch={plan.branch}",
        f"pr_title={plan.pr_title}",
    ]
    if pr_body_out is not None:
        lines.append(f"pr_body_file={pr_body_out}")
    with output_path.open("a", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")


def run_bump(
    lock_file: Path = LOCK_FILE,
    root: Path = ROOT,
    write: bool = False,
    pr_body_out: Path | None = None,
    github_output: Path | None = None,
) -> BumpPlan:
    plan = plan_bump(lock_file=lock_file, root=root)
    if not plan.updated:
        print(f"UP_TO_DATE: pstack.lock already at {plan.old_sha} ({plan.old_version})")
        if github_output is not None:
            write_github_outputs(github_output, plan, pr_body_out)
        return plan

    diff_text = "".join(
        difflib.unified_diff(
            plan.old_lock_text.splitlines(keepends=True),
            plan.new_lock_text.splitlines(keepends=True),
            fromfile="a/pstack.lock",
            tofile="b/pstack.lock",
        )
    )

    if write:
        lock_file.write_text(plan.new_lock_text, encoding="utf-8")
        if pr_body_out is not None:
            pr_body_out.parent.mkdir(parents=True, exist_ok=True)
            pr_body_out.write_text(plan.pr_body, encoding="utf-8")
        if github_output is not None:
            write_github_outputs(github_output, plan, pr_body_out)
        print(f"UPDATED: {plan.old_sha[:12]} -> {plan.new_sha[:12]} ({plan.new_version})")
    else:
        print(f"DRY_RUN: update available {plan.old_sha[:12]} ({plan.old_version}) -> {plan.new_sha[:12]} ({plan.new_version})")
        print(f"Branch: {plan.branch}")
        print(f"Commit subject / PR title: {plan.pr_title}")
        print("\n--- Diff (pstack.lock only) ---")
        print(diff_text.rstrip())
        print("\n--- PR Body Preview ---")
        print(plan.pr_body.rstrip())
        if github_output is not None:
            write_github_outputs(github_output, plan, pr_body_out)

    return plan


def main() -> int:
    parser = argparse.ArgumentParser(description="Check or bump pstack.lock pin to latest upstream pstack SHA.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="Preview bump without modifying files (default).")
    mode.add_argument("--write", action="store_true", help="Write updated pstack.lock to disk.")
    parser.add_argument("--lock-file", type=Path, default=LOCK_FILE, help="Path to pstack.lock.")
    parser.add_argument("--pr-body-out", type=Path, default=None, help="Optional path to write PR body Markdown.")
    parser.add_argument("--github-output", type=Path, default=None, help="Optional GitHub Actions output file.")
    args = parser.parse_args()

    try:
        run_bump(
            lock_file=args.lock_file,
            root=ROOT,
            write=args.write,
            pr_body_out=args.pr_body_out,
            github_output=args.github_output,
        )
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
