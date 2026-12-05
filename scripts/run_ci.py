#!/usr/bin/env python3
"""Run all aj-pstack CI validation checks sequentially."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent


def run_step(args: list[str]) -> int:
    proc = subprocess.run([sys.executable, *args])
    return proc.returncode


def main() -> int:
    parser = argparse.ArgumentParser(description="Run all aj-pstack CI checks.")
    parser.add_argument("--base", default=None, help="Base git ref passed to commit hygiene check.")
    parser.add_argument("--head", default=None, help="Head git ref passed to commit hygiene check.")
    args = parser.parse_args()

    hygiene_args = [str(SCRIPTS_DIR / "check_commit_and_pr_hygiene.py")]
    if args.base:
        hygiene_args.extend(["--base", args.base])
    if args.head:
        hygiene_args.extend(["--head", args.head])

    checks = [
        [str(SCRIPTS_DIR / "check_skill_prefixes.py")],
        [str(SCRIPTS_DIR / "check_excluded_and_scrub.py")],
        hygiene_args,
        [str(SCRIPTS_DIR / "check_pstack_refs.py")],
    ]

    for cmd in checks:
        rc = run_step(cmd)
        if rc != 0:
            return rc

    print("PASS: all CI checks succeeded")
    return 0


if __name__ == "__main__":
    sys.exit(main())
