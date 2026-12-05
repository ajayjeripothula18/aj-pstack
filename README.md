# aj-pstack

Personal `aj-*` agent skills designed to work alongside Lauren Tan's [pstack](https://github.com/cursor/plugins/tree/main/pstack). `pstack` stays global and untouched.

## Installing `aj-pstack`

```bash
npx skills add ajayjeripothula18/aj-pstack
```

## Installing `pstack`

`aj-pstack` pins `pstack` in [pstack.lock](pstack.lock) (currently SHA `eae858f3b0c8f6feb1cc2b37095d13133261fc58`, version `0.15.51`).

- **Cursor**: install the `pstack` plugin from the Cursor marketplace (`/add-plugin pstack`).
- **Claude Code**:
  ```bash
  /plugin marketplace add cursor/plugins
  /plugin install pstack@cursor-plugins
  ```
- **Antigravity**:
  ```bash
  npx skills add https://github.com/cursor/plugins/tree/eae858f3b0c8f6feb1cc2b37095d13133261fc58/pstack/skills --skill '*' -g -a antigravity
  ```

## Repository Layout

- `skills/` — published `aj-*` skills (added incrementally across v1 pull requests)
- `pstack.lock` — pinned `cursor/plugins` `pstack` commit SHA and version
- `scripts/` — CI validation checks
- `AGENTS.md` — repository rules and conventions
- `NOTICE` — upstream attribution and Lauren Tan's MIT license notice
- `LICENSE` — MIT license for `aj-pstack`

## CI Checks

Pull requests and pushes to `main` run four blocking checks via `.github/workflows/ci.yml`:

1. **Skill prefix & layout** (`scripts/check_skill_prefixes.py`) — ensures every skill directory and frontmatter `name` starts with `aj-`, rejects dropped items, and blocks top-level hooks or modes.
2. **Excluded files & scrub list** (`scripts/check_excluded_and_scrub.py`) — blocks forbidden filenames/paths and private or internal terminology.
3. **Commit & PR hygiene** (`scripts/check_commit_and_pr_hygiene.py`) — blocks co-author trailers, attribution banners, and tool mentions in commit history and pull request text.
4. **Pinned `pstack` references** (`scripts/check_pstack_refs.py`) — verifies every `pstack` skill reference exists in `cursor/plugins` at the commit SHA pinned in `pstack.lock`.

## Attribution

Licensed under the MIT License ([LICENSE](LICENSE)). See [NOTICE](NOTICE) for `pstack` and `poteto-mode` attribution to Lauren Tan.
