# aj-pstack

Personal `aj-*` agent skills designed to work alongside Lauren Tan's [pstack](https://github.com/cursor/plugins/tree/main/pstack). `pstack` stays global and untouched.

## Installing `aj-pstack`

```bash
npx skills add ajayjeripothula18/aj-pstack
```

## Published Skills

- `aj-mode` — spec-driven delivery orchestrator (`sdd-delivery`) that locates `pstack` across Cursor, Claude Code, Antigravity, or the pinned repository fallback (`vendor/pstack/skills/`) and reads `pstack` skills directly from disk. Built on `pstack:poteto-mode`.
- `aj-intake` — normalizes tickets from issue trackers, chat threads, CI logs, spreadsheets, and screenshots, verifies premises against current code before asking questions, and writes local snapshots.
- `aj-handoff` — builds clean, review-ready pull request handoff bundles with reviewer walkthroughs, blast radius, local evidence paths, and rollback notes.
- `aj-review-response` — audits human PR review comments against current `HEAD` and specs, proves valid fixes with failing-first reproductions, and drafts concise per-thread replies.
- `aj-review-loop` — runs local, blind fresh-context review and fix convergence across Tier 0 (with scored cycle reports), Tier 1, and Tier 2 until reaching `5/5`.
- `aj-test-audit` — audits behavioral test coverage across happy paths, boundaries, auth, state transitions, and concurrency, and drives failing-first TDD fixes.
- `aj-spec` — creates living project specifications (`PRD`, `ARCHITECTURE`, `DATA_MODEL`, `API`, `ADR` records) and decomposes specs into ordered vertical Linear slices.
- `aj-multi-repo` — coordinates cross-repo contract changes with isolated worktrees, safe dependency links, port-ownership checks, and ordered PR handoffs.
- `aj-evidence` — captures reproducible runtime, API, database, test, and UI before/after evidence bundles using permissive tooling with fail-closed reporting.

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

Remote environments without a global `~/.gemini/config/skills` install fall back to the untouched pinned `pstack` copy under `vendor/pstack/`, which sits outside `npx skills` discovery roots so `npx skills add ajayjeripothula18/aj-pstack` installs only `aj-*` skills.

## Repository Layout

- `skills/` — published `aj-*` skills
- `vendor/pstack/` — untouched pinned `pstack` copy for remote environments lacking global `pstack`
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
