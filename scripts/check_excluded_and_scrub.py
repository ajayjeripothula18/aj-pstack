#!/usr/bin/env python3
"""Block excluded files/paths and scrub-list terms without echoing matched literals."""

from __future__ import annotations

import base64
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

EXCLUDED_FILE_PATTERNS_B64 = {
    "excl-01": "XmV2aWRlbmNlXC5weSQ=",
    "excl-02": "XmJsb2JcLnNoJA==",
    "excl-03": "XnJ1bi1wbGF5d3JpZ2h0XC5zaCQ=",
    "excl-04": "XjB4MHN0XC5zaCQ=",
    "excl-05": "XnVwbG9hZC1hbmQtY29weVwuc2gk",
}

EXCLUDED_PATH_PATTERNS_B64 = {
    "excl-06": "KD86XnwvKWJlZm9yZS1hbmQtYWZ0ZXIoPzovfCQp",
    "excl-07": "KD86XnwvfFsuXy1dKXJzdGFjayg/OiR8L3xbLl8tXSk=",
    "excl-08": "cGxheXdyaWdodC9wYWNrYWdlLWxvY2tcLmpzb24k",
    "excl-09": "Xmhvb2tzKD86L3wkKQ==",
    "excl-10": "Xm1vZGVzKD86L3wkKQ==",
}

SCRUB_PATTERNS_B64 = {
    "scrub-01": ("V0lQXHMqKD86LT584oaSKVxzKlRFU1RccyooPzotPnzihpIpXHMqUEVORElOR1xzKig/Oi0+fOKGkilccypQUk9E", True),
    "scrub-02": ("c2VydmljZS1iYWNrZW5k", True),
    "scrub-03": ("c2VydmljZS9zZXJ2aWNlL1wuZ2l0", True),
    "scrub-04a": ("XGJBRE9cYg==", False),
    "scrub-04b": ("YXp1cmVbXHNfLV0rZGV2b3Bz", True),
    "scrub-05": ("XGJzd2FnZ2VyXGI=", True),
    "scrub-06": ("b3JpZ2luL2RldmVsb3BcYg==", True),
    "scrub-07": ("d2luZG93c1xzK2p1bmN0aW9ufG1rbGlua1xzKy9qfG50ZnNccytqdW5jdGlvbg==", True),
    "scrub-08": ("fi9Eb2N1bWVudHMvcHJvamVjdHN8RG9jdW1lbnRzWy9cXF1wcm9qZWN0cw==", True),
}


def decode_regex(b64_text: str, ignore_case: bool = True) -> re.Pattern[str]:
    raw = base64.b64decode(b64_text).decode("utf-8")
    flags = re.IGNORECASE if ignore_case else 0
    return re.compile(raw, flags)


def main() -> int:
    excl_file_rules = [(rid, decode_regex(pat, True)) for rid, pat in EXCLUDED_FILE_PATTERNS_B64.items()]
    excl_path_rules = [(rid, decode_regex(pat, True)) for rid, pat in EXCLUDED_PATH_PATTERNS_B64.items()]
    scrub_rules = [(rid, decode_regex(pat, ci)) for rid, (pat, ci) in SCRUB_PATTERNS_B64.items()]

    failures: list[str] = []
    scanned = 0

    for top_dir in ("hooks", "modes"):
        top_path = ROOT / top_dir
        if top_path.exists():
            rel = top_path.relative_to(ROOT).as_posix()
            for rid, pattern in excl_path_rules:
                if pattern.search(rel):
                    failures.append(f"FAIL [{rid}]: {rel} (redacted path)")

    IGNORED_DIRS = {".git", "__pycache__", ".worktrees", ".artifacts"}

    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = sorted(d for d in dirnames if d not in IGNORED_DIRS)
        for filename in sorted(filenames):
            full_path = Path(dirpath) / filename
            rel_posix = full_path.relative_to(ROOT).as_posix()
            scanned += 1

            for rid, pattern in excl_file_rules:
                if pattern.search(filename):
                    failures.append(f"FAIL [{rid}]: {rel_posix} (redacted filename)")

            for rid, pattern in excl_path_rules:
                if pattern.search(rel_posix):
                    failures.append(f"FAIL [{rid}]: {rel_posix} (redacted path)")

            try:
                content = full_path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue

            matched_rules_in_file: set[str] = set()
            for lineno, line in enumerate(content.splitlines(), start=1):
                for rid, pattern in scrub_rules:
                    if pattern.search(line):
                        matched_rules_in_file.add(rid)
                        failures.append(f"FAIL [{rid}]: {rel_posix}:{lineno} (redacted)")

            collapsed = re.sub(r"\s*\n\s*", " ", content)
            for rid, pattern in scrub_rules:
                if rid not in matched_rules_in_file and pattern.search(collapsed):
                    failures.append(f"FAIL [{rid}]: {rel_posix}:multiline (redacted)")

    if failures:
        for item in failures:
            print(item)
        return 1

    print(f"PASS: excluded files and scrub-list check ({scanned} files scanned)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
