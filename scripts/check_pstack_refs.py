#!/usr/bin/env python3
"""Verify aj-* references to pstack skills exist at the SHA pinned in pstack.lock."""

from __future__ import annotations

import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCK_FILE = ROOT / "pstack.lock"

REF_PATTERNS = [
    re.compile(r"\bpstack:([a-z0-9][a-z0-9-]*)(?![a-z0-9_-])"),
    re.compile(r"(?:^|[\s(`\"'<])(?:<pstack>|pstack)/skills/([a-z0-9][a-z0-9-]*)(?![a-z0-9_-])"),
]


def load_lock() -> dict[str, str]:
    if not LOCK_FILE.is_file():
        raise RuntimeError("FAIL [pstack-ref]: pstack.lock is missing")
    data = json.loads(LOCK_FILE.read_text(encoding="utf-8"))
    for key in ("repository", "skills_path", "sha"):
        if not isinstance(data.get(key), str) or not data[key].strip():
            raise RuntimeError(f"FAIL [pstack-ref]: pstack.lock missing non-empty '{key}'")
    if not re.fullmatch(r"[0-9a-f]{40}", data["sha"]):
        raise RuntimeError("FAIL [pstack-ref]: pstack.lock 'sha' must be a 40-char lowercase hex commit SHA")
    return data


def fetch_pinned_skills(repo: str, skills_path: str, sha: str) -> set[str]:
    url = f"https://api.github.com/repos/{repo}/contents/{skills_path}?ref={sha}"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "aj-pstack-ci",
    }
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if token:
        headers["Authorization"] = f"Bearer {token}"

    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"FAIL [pstack-ref]: GitHub API returned HTTP {exc.code} for {repo}/{skills_path}@{sha[:12]}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"FAIL [pstack-ref]: network error querying {repo}: {exc.reason}") from exc

    if not isinstance(payload, list):
        raise RuntimeError("FAIL [pstack-ref]: unexpected GitHub API payload for skills directory")
    return {item["name"] for item in payload if isinstance(item, dict) and item.get("type") == "dir" and "name" in item}


def iter_doc_files() -> list[Path]:
    files: list[Path] = []
    for doc_name in ("AGENTS.md", "README.md"):
        doc_path = ROOT / doc_name
        if doc_path.is_file():
            files.append(doc_path)
    skills_dir = ROOT / "skills"
    if skills_dir.is_dir():
        for md_file in sorted(skills_dir.glob("aj-*/**/*.md")):
            if md_file.is_file():
                files.append(md_file)
    return files


def main() -> int:
    try:
        lock = load_lock()
        pinned_skills = fetch_pinned_skills(lock["repository"], lock["skills_path"], lock["sha"])
    except RuntimeError as exc:
        print(str(exc))
        return 1

    failures: list[str] = []
    refs_checked = 0

    for doc_file in iter_doc_files():
        rel_path = doc_file.relative_to(ROOT).as_posix()
        for lineno, line in enumerate(doc_file.read_text(encoding="utf-8").splitlines(), start=1):
            for pattern in REF_PATTERNS:
                for match in pattern.finditer(line):
                    skill_name = match.group(1)
                    refs_checked += 1
                    if skill_name not in pinned_skills:
                        failures.append(
                            f"FAIL [pstack-ref]: {rel_path}:{lineno} references missing pstack skill '{skill_name}' at SHA {lock['sha']}"
                        )

    vendor_skills_dir = ROOT / "vendor" / "pstack" / "skills"
    if vendor_skills_dir.is_dir():
        vendored = {p.name for p in vendor_skills_dir.iterdir() if p.is_dir()}
        missing = sorted(pinned_skills - vendored)
        extra = sorted(vendored - pinned_skills)
        if missing:
            failures.append(f"FAIL [pstack-ref]: vendor/pstack/skills missing pinned skills: {', '.join(missing)}")
        if extra:
            failures.append(f"FAIL [pstack-ref]: vendor/pstack/skills has unpinned skills: {', '.join(extra)}")

    if failures:
        for item in failures:
            print(item)
        return 1

    print(
        f"PASS: pstack ref check ({refs_checked} references checked against {len(pinned_skills)} skills at {lock['sha'][:12]})"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
