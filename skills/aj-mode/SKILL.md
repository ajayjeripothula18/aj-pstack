---
name: aj-mode
description: Orchestrator skill for spec-driven delivery (sdd-delivery) that locates Lauren Tan's pstack skills and composes them with aj-* workflows. Use for /aj-mode or requests to run the aj-pstack delivery workflow.
disable-model-invocation: true
---

# AJ Mode

Spec-driven engineering orchestrator built on top of Lauren Tan's `pstack:poteto-mode` (`pstack`, MIT License; see `NOTICE`).

## Step 1: Locate `pstack`

Disabled `pstack` skills (`disable-model-invocation: true`) cannot be invoked via `/name` from inside another skill. Resolve every `pstack:<name>` reference by reading `<pstack_skills>/<name>/SKILL.md` directly from disk, matching how `pstack`'s own Claude Code adapter loads bundled skills.

Pick the first available location for the active environment. When multiple versions exist in a plugin cache, compare the `version` field in each parent `plugin.json` by semver and pick the newest version (fall back to directory mtime if `plugin.json` is missing):

- **Cursor**: `%USERPROFILE%\.cursor\plugins\cache\cursor-public\pstack\<sha>\skills\` (confirmed Windows path example: `C:\Users\ajayn\.cursor\plugins\cache\cursor-public\pstack\eae858f3b0c8f6feb1cc2b37095d13133261fc58\skills\poteto-mode`) or `~/.cursor/plugins/cache/*/pstack/*/skills/`.
- **Claude Code**: `~/.claude/plugins/cache/*/pstack/<version>/skills/`. Also read `<pstack>/docs/harness/claude-code.md` once per session to map Cursor tool and subagent names to Claude Code equivalents.
- **Antigravity**: `~/.gemini/config/skills/` (verify `poteto-mode/SKILL.md` exists there). If missing locally, install the pinned release with:

  ```bash
  npx skills add https://github.com/cursor/plugins/tree/eae858f3b0c8f6feb1cc2b37095d13133261fc58/pstack/skills --skill '*' -g -a antigravity
  ```

- **Pinned repository fallback (remote environments without global `pstack`)**: `<repo>/vendor/pstack/skills/`, which mirrors `cursor/plugins` at the SHA pinned in `pstack.lock`.

Verify that `<pstack_skills>/poteto-mode/SKILL.md` exists. If none of the paths above contains `pstack`, stop and report the install command for the current host.

Read `<pstack_skills>/poteto-mode/SKILL.md` in full before executing any delivery phase. Whenever a step or principle below cites `pstack:<name>`, read `<pstack_skills>/<name>/SKILL.md` in full directly from disk before applying it.

## Step 2: Main Route (`sdd-delivery`)

Open and follow [playbooks/sdd-delivery.md](playbooks/sdd-delivery.md) relative to this file as the default workflow for feature delivery, bug fixes, and multi-step engineering changes.

Use the supporting `pstack` skills below by reading their `SKILL.md` directly when a task needs them:

| Phase or trigger | `pstack` skill |
| --- | --- |
| Core discipline and autonomy rules | `pstack:poteto-mode` |
| How subsystem works or ownership question | `pstack:how` |
| Design history or regression provenance | `pstack:why` |
| Blast radius check before shipping | `pstack:blast-radius` |
| Clarify problem framing or sharpen scope | `pstack:reframe`, `pstack:sharpen` |
| Open-ended multi-phase design | `pstack:figure-it-out` |
| Module boundaries, types, and signatures | `pstack:architect` |
| State machine or proof visualization | `pstack:statechart` |
| Focused failing-then-passing regression test | `pstack:tdd` |
| Parallel fan-out or competing implementations | `pstack:swarm`, `pstack:arena` |
| Pre-commit adversarial diff interrogation | `pstack:interrogate` |
| Comment cleanup and plain prose | `pstack:no-comments`, `pstack:unslop`, `pstack:technical-writing` |
| Measurement validation and unattended logs | `pstack:benchmark-checklist`, `pstack:show-me-your-work` |

## Principles

Read the corresponding leaf skill in `<pstack_skills>/` before citing or applying it:

- `pstack:principle-subtract-before-you-add`
- `pstack:principle-laziness-protocol`
- `pstack:principle-minimize-reader-load`
- `pstack:principle-fix-root-causes`
- `pstack:principle-sequence-verifiable-units`
- `pstack:principle-test-behavior-not-implementation`
- `pstack:principle-prove-it-works`
- `pstack:principle-explain-the-number`
