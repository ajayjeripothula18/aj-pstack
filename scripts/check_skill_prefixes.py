#!/usr/bin/env python3
"""Verify skill directory names, frontmatter prefixes, and banned structure."""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IGNORED_TOP_DIRS = {".git", "vendor"}
DISCOVERY_CONTAINERS = [
    Path("skills"),
    Path(".agents/skills"),
    Path(".claude/skills"),
    Path(".cursor/skills"),
]
DROPPED_SKILL_NAMES = {
    "setup",
    "code-structure",
    "forensics",
    "graduate",
    "aj-help",
    "aj-agent",
    "aj-interrogator",
}
BANNED_TOP_DIRS = ("hooks", "modes")


def parse_frontmatter(skill_md: Path) -> tuple[dict[str, str], list[str]]:
    errors: list[str] = []
    text = skill_md.read_text(encoding="utf-8")
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, [f"FAIL [prefix]: {skill_md.relative_to(ROOT)} missing YAML frontmatter opening '---'"]

    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        return {}, [f"FAIL [prefix]: {skill_md.relative_to(ROOT)} missing YAML frontmatter closing '---'"]

    data: dict[str, str] = {}
    for raw_line in lines[1:end_idx]:
        if not raw_line.strip() or raw_line.lstrip().startswith("#"):
            continue
        if raw_line[0].isspace():
            continue
        match = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", raw_line)
        if match:
            key = match.group(1).strip()
            val = match.group(2).strip().strip("'\"")
            data[key] = val
    return data, errors


def main() -> int:
    failures: list[str] = []
    validated = 0

    for top_dir in BANNED_TOP_DIRS:
        if (ROOT / top_dir).exists():
            failures.append(f"FAIL [prefix]: forbidden top-level directory '{top_dir}/' exists")

    if (ROOT / "SKILL.md").exists():
        failures.append("FAIL [prefix]: root SKILL.md is not allowed; skills must live under skills/aj-<name>/")

    for container in DISCOVERY_CONTAINERS:
        container_path = ROOT / container
        if not container_path.exists():
            continue
        if container != Path("skills"):
            for entry in sorted(container_path.iterdir()):
                if entry.is_dir():
                    failures.append(
                        f"FAIL [prefix]: skills must only live under skills/aj-<name>/, found '{entry.relative_to(ROOT)}'"
                    )
            continue

        for entry in sorted(container_path.iterdir()):
            if entry.name.startswith("."):
                continue
            if not entry.is_dir():
                failures.append(f"FAIL [prefix]: unexpected non-directory entry '{entry.relative_to(ROOT)}' in skills/")
                continue
            if entry.name in DROPPED_SKILL_NAMES:
                failures.append(f"FAIL [prefix]: dropped v1 skill '{entry.name}' is not allowed")
            if not entry.name.startswith("aj-"):
                failures.append(f"FAIL [prefix]: skill directory '{entry.relative_to(ROOT)}' must start with 'aj-'")
            if not (entry / "SKILL.md").is_file():
                failures.append(f"FAIL [prefix]: skill directory '{entry.relative_to(ROOT)}' is missing SKILL.md")

    for dirpath, dirnames, filenames in os.walk(ROOT):
        rel_dir = Path(dirpath).relative_to(ROOT)
        dirnames[:] = sorted(
            d for d in dirnames
            if d != ".git" and not (rel_dir == Path(".") and d in IGNORED_TOP_DIRS)
        )
        if "SKILL.md" not in filenames:
            continue

        skill_md = Path(dirpath) / "SKILL.md"
        rel_skill = skill_md.relative_to(ROOT)
        parts = rel_skill.parts

        if len(parts) != 3 or parts[0] != "skills":
            failures.append(
                f"FAIL [prefix]: '{rel_skill}' must reside at 'skills/aj-<name>/SKILL.md'"
            )
            continue

        dir_name = parts[1]
        if dir_name in DROPPED_SKILL_NAMES or not dir_name.startswith("aj-"):
            if dir_name in DROPPED_SKILL_NAMES:
                failures.append(f"FAIL [prefix]: dropped v1 skill '{dir_name}' in '{rel_skill}'")
            else:
                failures.append(f"FAIL [prefix]: non-aj skill directory '{dir_name}' in '{rel_skill}'")

        meta, parse_errors = parse_frontmatter(skill_md)
        failures.extend(parse_errors)
        if not parse_errors:
            name = meta.get("name", "")
            desc = meta.get("description", "")
            if not name:
                failures.append(f"FAIL [prefix]: '{rel_skill}' frontmatter missing 'name'")
            else:
                if not name.startswith("aj-"):
                    failures.append(f"FAIL [prefix]: '{rel_skill}' frontmatter name '{name}' must start with 'aj-'")
                if name != dir_name:
                    failures.append(
                        f"FAIL [prefix]: '{rel_skill}' frontmatter name '{name}' does not match directory '{dir_name}'"
                    )
                if name in DROPPED_SKILL_NAMES:
                    failures.append(f"FAIL [prefix]: '{rel_skill}' uses dropped v1 skill name '{name}'")
            if not desc:
                failures.append(f"FAIL [prefix]: '{rel_skill}' frontmatter missing 'description'")
            if name.startswith("aj-") and name == dir_name and desc and dir_name not in DROPPED_SKILL_NAMES:
                validated += 1

    if failures:
        for err in sorted(set(failures)):
            print(err)
        return 1

    print(f"PASS: skill prefix check ({validated} aj-* skills validated)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
