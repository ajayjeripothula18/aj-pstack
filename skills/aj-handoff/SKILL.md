---
name: aj-handoff
description: Generate an unslopped, copy-pasteable PR handoff bundle with reviewer walkthrough, blast radius, local evidence paths, and rollback notes when direct merge or gh access is absent.
---

# PR handoff (`aj-handoff`)

Prepare a complete, review-ready pull request handoff bundle under `.aj-pstack/handoffs/<repo>-<branch-slug>.md` when working in restricted environments, without `gh` CLI access, or when someone else creates or merges the PR.

## 1. Pre-handoff readiness checks

Before generating the handoff bundle:
1. Confirm `aj-review-loop` passed with `Score: 5/5` at the current commit (`git rev-parse --short HEAD`).
2. Verify all configured repository checks (`typecheck`, `lint`, unit/integration tests, `build`) passed after the final edit.
3. Verify repository quarantine cleanliness:
   - Run `git status --short` and `git diff --name-only <base-branch>...HEAD` to confirm zero `.aj-pstack/`, `.agents/`, `.claude/`, `.cursor/`, `.worktrees/`, or local scratch notes appear in committed or tracked paths.
4. **Clean-text writing rule**: Inspect recent commit messages (`git log -n 10 --format=%B <base-branch>..HEAD`) and every word of the generated PR title, PR body, and handoff bundle to verify there are **zero** mentions of coding assistants, `Co-authored-by:` trailers, `"generated with"` lines, attribution banners, or internal `.aj-pstack` paths inside copy-pasteable PR text.

## 2. Generate the handoff bundle

Write `.aj-pstack/handoffs/<repo>-<branch-slug>.md` using [references/handoff-template.md](references/handoff-template.md) and apply `pstack:unslop` and `pstack:technical-writing` across all copy-pasteable text:
- Ready-to-copy PR title (`type(scope): subject`) and concise PR body (`< 40` lines, headings in order dropping empty ones: `Why`, `What changed`, `Scope`, `Tradeoffs`, `Blast Radius`, `Verification`).
- Logical reviewer reading order (`1..N` files with a one-line focus per file).
- Local attachment checklist listing exact `.aj-pstack/evidence/` PNG, MP4, or probe log paths ready to attach in the forge web UI.
- Explicit database migration, OpenAPI/API contract regeneration, multi-repo merge ordering (for example API repo PR before web client PR), and rollback steps.

Present the clickable handoff file path plus the ready-to-paste PR title and body directly in chat.
