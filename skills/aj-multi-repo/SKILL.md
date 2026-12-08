---
name: aj-multi-repo
description: Coordinate changes across multiple Git repositories with pinned API contracts, isolated worktrees, safe dependency links, port-ownership checks, and ordered handoffs.
---

# Multi-repo coordination (`aj-multi-repo`)

Deliver coordinated features or contract changes across multiple Git repositories under one workspace (such as `<workspace>/api-repo` and `<workspace>/web-repo`) without cross-checkout contamination, stale ports, or broken merge order.

## 1. Map cross-repo impact and pin contracts first

1. Inspect each target repository's `AGENTS.md`, `README.md`, living specs (`docs/specs/`), and `git status --short` / `git branch --show-current`.
2. Run `pstack:how` and `pstack:architect` to pin the shared API contract (OpenAPI schemas, request/response types, error codes, and auth roles) before editing either repository.
3. Keep each repository's pull request focused (`<= 400 LOC` where practical). Never mix workspace notes or `.aj-pstack/` files into any target repository.

## 2. Isolate each repository in its own worktree

Give every editing task its own isolated branch and worktree off `<base-branch>` (for example `origin/main`). Never edit directly on shared integration branches, and never share one checkout across parallel tasks.

Inside each affected repository:
1. Fetch latest refs (`git fetch origin`) and inspect local `git worktree list` and `git branch -a` to avoid overlapping worktrees.
2. Create a unique worktree and branch (if the directory exists, choose a new slug rather than forcing or reusing):
   ```bash
   git worktree add .worktrees/<task-slug> -b <type>/<task-slug> <base-branch>
   ```
3. Ensure `.worktrees/` is listed in `<repo>/.git/info/exclude` rather than modifying tracked `.gitignore`.
4. If parallel workers run across repositories via `pstack:swarm`, assign one worker per repository in its own `.worktrees/<task-slug>`.

### Sharing `node_modules` safely across worktrees

Link dependencies instead of duplicating heavy installs when `node_modules` exists at the repository root:
- **PowerShell**:
  ```powershell
  New-Item -ItemType Junction -Path ".worktrees\<task-slug>\node_modules" -Target (Resolve-Path "node_modules")
  ```
- **POSIX (macOS / Linux)**:
  ```bash
  ln -s ../../node_modules ".worktrees/<task-slug>/node_modules"
  ```

## 3. Verify port ownership and cross-repo runtime

Git worktrees do **not** isolate network ports or local databases. Before running cross-repo UI or API checks, confirm every local dev port answers **your** worktree process rather than a stale checkout:
- **PowerShell**:
  ```powershell
  Get-NetTCPConnection -LocalPort <port> | Select-Object LocalAddress, LocalPort, State, OwningProcess
  Get-CimInstance Win32_Process -Filter "ProcessId=<pid>" | Select-Object ProcessId, CommandLine
  ```
- **POSIX (macOS / Linux)**:
  ```bash
  lsof -nP -iTCP:<port> -sTCP:LISTEN
  lsof -p <pid> | grep cwd
  ```

Always regenerate OpenAPI specs and typed API clients in the producer repository (`api-repo`) before updating consumer code (`web-repo`).

## 4. Validate, review, and hand off in dependency order

1. Run each repository's native checks (`typecheck`, `lint`, unit/integration/UI tests, `build`).
2. Run `aj-review-loop` and `pstack:blast-radius` covering cross-repo contract parity.
3. Generate per-repository `aj-handoff` bundles explicitly stating merge order (for example: merge `api-repo` PR before `web-repo` PR).

## 5. Safe cleanup after merge or handoff

Never run recursive deletion (such as PowerShell `Remove-Item -Recurse`) on a worktree containing a linked `node_modules` directory reparse point, because recursive traversal can follow the link and delete the shared root `node_modules`. Unlink `node_modules` first, then remove the worktree:

- **PowerShell**:
  ```powershell
  cmd /c rmdir ".worktrees\<task-slug>\node_modules"
  git worktree remove ".worktrees\<task-slug>"
  git branch -d "<type>/<task-slug>"
  ```
- **POSIX (macOS / Linux)**:
  ```bash
  rm ".worktrees/<task-slug>/node_modules"
  git worktree remove ".worktrees/<task-slug>"
  git branch -d "<type>/<task-slug>"
  ```
