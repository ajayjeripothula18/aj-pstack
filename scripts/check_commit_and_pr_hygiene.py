#!/usr/bin/env python3
"""Block assistant mentions, co-author trailers, and generated-by lines in commits and PR text."""

from __future__ import annotations

import argparse
import base64
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

HYGIENE_COMMON_B64 = {
    "hygiene-coauthor": "Y28tYXV0aG9yZWQtYnlccyo6",
    "hygiene-generated": "Z2VuZXJhdGVkXHMrd2l0aFxifGFpWy0gXWdlbmVyYXRlZFxifGFpWy0gXWFzc2lzdGVkXGI=",
    "hygiene-assistant-phrase": "XGIoPzpjb2Rpbmdccythc3Npc3RhbnR8YWlccythc3Npc3RhbnR8bGxtWy0gXWdlbmVyYXRlZHx3cml0dGVuXHMrYnlccythaXxhc3Npc3RlZFxzK2J5XHMrYWkpXGI=",
    "hygiene-bot-email": "bm9yZXBseUBhbnRocm9waWNcLmNvbXxjdXJzb3JhZ2VudEBjdXJzb3JcLmNvbXxjb3BpbG90QGdpdGh1YlwuY29tfG5vcmVwbHlAb3BlbmFpXC5jb20=",
    "hygiene-attribution": "XGIoPzpnZW5lcmF0ZWR8d3JpdHRlbnxhdXRob3JlZHxjcmVhdGVkfGJ1aWx0fGNvZGVkfGFzc2lzdGVkfHBvd2VyZWR8aW1wbGVtZW50ZWR8ZHJhZnRlZClccysoPzp3aXRofGJ5fHVzaW5nKVxzKyg/OmFuP1xzKyk/KD86YWl8bGxtfGFnZW50fGNsYXVkZXxjdXJzb3J8Y29waWxvdHxjaGF0Z3B0fGNvZGV4fGdlbWluaXxhbnRpZ3Jhdml0eXx3aW5kc3VyZnxhaWRlcnxjbGluZXxkZXZpbnxvcGVuYWl8YW50aHJvcGljKVxi",
    "hygiene-other-assistants": "XGIoPzpjb3BpbG90fGdpdGh1YlxzK2NvcGlsb3R8Y2hhdGdwdHxvcGVuYWl8YW50aHJvcGljfHdpbmRzdXJmfGNvZGVpdW18YWlkZXJ8Y2xpbmV8cm9vXHMrY29kZXxkZXZpbnxjb2RleHxncHQtNHxncHQtNXxjbGF1ZGVccytzb25uZXR8Y2xhdWRlXHMrb3B1c3xjbGF1ZGVccytoYWlrdSlcYg==",
}

HYGIENE_STRICT_B64 = {
    "hygiene-host-in-commit-or-title": "XGIoPzpjbGF1ZGV8Y3Vyc29yfGFudGlncmF2aXR5fGdlbWluaSlcYg==",
}


def decode_rules(mapping: dict[str, str]) -> list[tuple[str, re.Pattern[str]]]:
    rules: list[tuple[str, re.Pattern[str]]] = []
    for rid, b64_text in mapping.items():
        raw = base64.b64decode(b64_text).decode("utf-8")
        rules.append((rid, re.compile(raw, re.IGNORECASE)))
    return rules


def git_ok(args: list[str]) -> str | None:
    proc = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    if proc.returncode != 0:
        return None
    return proc.stdout.strip()


def resolve_commits(base: str | None, head: str | None) -> list[str]:
    head_ref = head or "HEAD"
    resolved_head = git_ok(["rev-parse", "--verify", head_ref])
    if not resolved_head:
        raise RuntimeError(f"FAIL [hygiene]: unable to resolve head ref '{head_ref}'")

    if base:
        if not git_ok(["rev-parse", "--verify", base]):
            raise RuntimeError(f"FAIL [hygiene]: unable to resolve base ref '{base}'")
        raw = git_ok(["rev-list", f"{base}..{head_ref}"]) or ""
        shas = [line.strip() for line in raw.splitlines() if line.strip()]
        if shas:
            return shas
        return [resolved_head]

    if git_ok(["rev-parse", "--verify", "origin/main"]):
        raw = git_ok(["rev-list", f"origin/main..{head_ref}"]) or ""
        shas = [line.strip() for line in raw.splitlines() if line.strip()]
        if shas:
            return shas

    return [resolved_head]


def check_text(source: str, text: str, rules: list[tuple[str, re.Pattern[str]]], failures: list[str]) -> None:
    for rid, pattern in rules:
        if pattern.search(text):
            failures.append(f"FAIL [{rid}]: {source} (redacted)")


def main() -> int:
    parser = argparse.ArgumentParser(description="Check commits and PR text for hygiene compliance.")
    parser.add_argument("--base", default=None, help="Base git ref for commit range.")
    parser.add_argument("--head", default=None, help="Head git ref for commit range.")
    parser.add_argument("--commit-msg-file", default=None, help="Check a standalone commit message file.")
    parser.add_argument("--pr-title", default=None, help="Pull request title string.")
    parser.add_argument("--pr-body", default=None, help="Pull request body string.")
    parser.add_argument("--pr-body-file", default=None, help="File containing pull request body.")
    args = parser.parse_args()

    common_rules = decode_rules(HYGIENE_COMMON_B64)
    strict_rules = common_rules + decode_rules(HYGIENE_STRICT_B64)

    pr_title = args.pr_title if args.pr_title is not None else os.environ.get("PR_TITLE", "")
    if args.pr_body_file is not None:
        pr_body = Path(args.pr_body_file).read_text(encoding="utf-8")
    elif args.pr_body is not None:
        pr_body = args.pr_body
    else:
        pr_body = os.environ.get("PR_BODY", "")

    failures: list[str] = []
    commits_checked = 0

    if args.commit_msg_file is not None:
        msg_text = Path(args.commit_msg_file).read_text(encoding="utf-8")
        check_text(f"commit-msg-file:{args.commit_msg_file}", msg_text, strict_rules, failures)
        commits_checked += 1

    should_check_git = (
        args.base is not None
        or args.head is not None
        or (args.commit_msg_file is None and not pr_title and not pr_body)
    )
    if should_check_git:
        try:
            shas = resolve_commits(args.base, args.head)
        except RuntimeError as exc:
            print(str(exc))
            return 1
        for sha in shas:
            meta = git_ok(["show", "-s", "--format=%B%n%an <%ae>%n%cn <%ce>", sha]) or ""
            check_text(f"commit:{sha[:12]}", meta, strict_rules, failures)
            commits_checked += 1

    if pr_title:
        check_text("pr-title", pr_title, strict_rules, failures)
    if pr_body:
        check_text("pr-body", pr_body, common_rules, failures)

    if failures:
        for item in failures:
            print(item)
        return 1

    print(f"PASS: commit and PR hygiene check ({commits_checked} commit source(s) checked)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
