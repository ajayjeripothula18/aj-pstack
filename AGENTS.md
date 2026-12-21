# Repository Guidelines

## Skill Conventions

- Every published skill in this repository lives under `skills/aj-<name>/SKILL.md`.
- Each `SKILL.md` must include YAML frontmatter with `name` and `description`, where `name` starts with `aj-` and matches the skill directory name.
- Reference upstream `pstack` skills with `pstack:<name>` or `<pstack>/skills/<name>/SKILL.md`. Every referenced skill must exist in `cursor/plugins` at the SHA pinned in `pstack.lock`.
- Do not edit `pstack` files, and do not add guard hooks, custom modes, or excluded/dropped files. `pstack` is installed globally rather than vendored in this repository.

## Hygiene Rules

- Keep all commits, PR titles, PR descriptions, and merge messages free of co-author trailers, attribution banners, or tool mentions.
- Keep the public repository free of employer names, internal systems, internal paths, and scrub-listed terms.
- Never copy legacy excluded scripts or PolyForm-licensed folders into this repository.

## Remote Session Setup

When running in a fresh remote Antigravity environment without `~/.gemini/config/skills/poteto-mode/SKILL.md`, install the SHA pinned in `pstack.lock` non-interactively before invoking `aj-*` workflows:

```bash
SHA=$(python3 -c 'import json, urllib.request; print(json.load(urllib.request.urlopen("https://raw.githubusercontent.com/ajayjeripothula18/aj-pstack/main/pstack.lock"))["sha"])') &&
npx --yes skills add "https://github.com/cursor/plugins/tree/${SHA}/pstack/skills" --skill '*' -g -a antigravity -y
```

## Local Verification

Run unit tests and the full CI check suite before pushing:

```bash
python3 -m unittest discover -s tests -v
python3 scripts/run_ci.py --base origin/main --head HEAD
```
