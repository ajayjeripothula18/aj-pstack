# SDD Delivery (`sdd-delivery`)

Default delivery playbook for `aj-mode`. Credit: builds on Lauren Tan's `pstack:poteto-mode`.

Before starting Step 2, complete Step 1 of `../SKILL.md` to resolve `<pstack_skills>` and read `<pstack_skills>/poteto-mode/SKILL.md` in full. Read each referenced `pstack:<name>` file at `<pstack_skills>/<name>/SKILL.md` directly when entering its phase.

## 1. Locate and Orient

1. Confirm `<pstack_skills>` is already installed in the host's local plugin directory (newest version wins); if missing, stop and ask the user to install `pstack` manually rather than running an automated install.
2. Read the task specification, repository `AGENTS.md`, and current branch/worktree state (`git status`, `git branch --show-current`).
3. Restate the concrete goal and the smallest change that achieves it.

## 2. Understand and Scope

1. Investigate existing code and history before editing:
   - Read `pstack:how` to trace runtime flow, ownership, and boundaries.
   - Read `pstack:why` when rationale or regression history matters.
2. If the problem statement is ambiguous or underspecified, read `pstack:reframe` or `pstack:sharpen` to tighten scope before writing code.
3. For large or novel multi-phase work with no clear structure, read `pstack:figure-it-out` and `pstack:show-me-your-work` to record decisions.

## 3. Design and Isolate

1. For boundary or data-model changes, read `pstack:architect` and sketch the types, signatures, and single owner for each piece of state.
2. For complex state transitions or formal models, read `pstack:statechart`.
3. Apply `pstack:principle-subtract-before-you-add`, `pstack:principle-laziness-protocol`, and `pstack:principle-minimize-reader-load` so dead paths are deleted and the diff stays minimal.
4. Keep each task isolated on its own feature branch off the latest `origin/main`. Never commit directly to `main`.

## 4. Implement and Test

1. Work in small verifiable slices using `pstack:principle-sequence-verifiable-units`.
2. When fixing a bug with a clear local test target or writing a requested regression test, read `pstack:tdd` and record a failing test before the fix and passing test after.
3. Read `pstack:principle-fix-root-causes` and `pstack:principle-test-behavior-not-implementation` to fix faults at their source and assert observable behavior.
4. When fanning out disjoint work or comparing competing implementations, read `pstack:swarm` or `pstack:arena`.

## 5. Verify and Prove

1. Read `pstack:principle-prove-it-works` and run checks against the real artifact (build, tests, CLI/runtime runs, CI scripts).
2. Before trusting or reporting any measured metric, read `pstack:benchmark-checklist` and `pstack:principle-explain-the-number`.
3. Assess side effects outside the diff using `pstack:blast-radius`.

## 6. Interrogate and Clean Up

1. Before committing or pushing, read `pstack:interrogate` to challenge the diff for failure boundaries, races, and contract breaks.
2. Read `pstack:no-comments` to remove redundant or speculative comments from code changes.
3. Read `pstack:unslop` and `pstack:technical-writing` to edit commit messages, docs, and pull request text for clarity. Keep commits and pull request text free of co-author trailers and tool attribution.

## 7. Ship

1. Run repository verification (for `aj-pstack`: `python3 scripts/run_ci.py --base origin/main --head HEAD`).
2. Push the feature branch, open a pull request against `main` with exact proofs, wait for all CI checks to pass, and squash-merge cleanly.
