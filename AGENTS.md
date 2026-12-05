# Repository Guidelines

## Skill Conventions

- Every published skill in this repository lives under `skills/aj-<name>/SKILL.md`.
- Each `SKILL.md` must include YAML frontmatter with `name` and `description`, where `name` starts with `aj-` and matches the skill directory name.
- Reference upstream `pstack` skills with `pstack:<name>` or `<pstack>/skills/<name>/SKILL.md`. Every referenced skill must exist in `cursor/plugins` at the SHA pinned in `pstack.lock`.
- Do not edit `pstack` files, and do not add guard hooks, custom modes, or excluded/dropped files.

## Hygiene Rules

- Keep all commits, PR titles, PR descriptions, and merge messages free of co-author trailers, attribution banners, or tool mentions.
- Keep the public repository free of employer names, internal systems, internal paths, and scrub-listed terms.
- Never copy legacy excluded scripts or PolyForm-licensed folders into this repository.

## Local Verification

Run the full CI check suite before pushing:

```bash
python3 scripts/run_ci.py --base origin/main --head HEAD
```
