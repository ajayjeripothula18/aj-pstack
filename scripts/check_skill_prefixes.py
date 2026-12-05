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


def strip_inline_comment(val: str) -> str:
    if not val:
        return ""
    if val[0] in ("'", '"') and len(val) >= 2:
        quote = val[0]
        end = val.find(quote, 1)
        if end != -1:
            return val[1:end].strip()
    return re.split(r"\s+#", val, maxsplit=1)[0].strip()


def parse_frontmatter(skill_md: Path) -> tuple[dict[str, str], list[str]]:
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
    fm_lines = lines[1:end_idx]
    idx = 0
    while idx < len(fm_lines):
        raw_line = fm_lines[idx]
        if not raw_line.strip() or raw_line.lstrip().startswith("#") or raw_line[0].isspace():
            idx += 1
            continue
        match = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", raw_line)
        if not match:
            idx += 1
            continue

        key = match.group(1).strip()
        raw_val = match.group(2).strip()
        is_block = raw_val in ("|", ">", "|-", ">-", "|+", ">+")
        if is_block or raw_val == "":
            cont_lines: list[str] = []
            next_idx = idx + 1
            while next_idx < len(fm_lines):
                nxt = fm_lines[next_idx]
                if nxt.strip() == "" or nxt[0].isspace():
                    if nxt.strip():
                        cont_lines.append(nxt.strip())
                    next_idx += 1
                    continue
                break
            data[key] = " ".join(cont_lines).strip()
            idx = next_idx
            continue

        data[key] = strip_inline_comment(raw_val)
        idx += 1
    return data, []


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
                if not entry.name.startswith("."):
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
