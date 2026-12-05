---
name: aj-spec
description: Initialize living project specs (PRD, architecture, data model, API contracts, ADRs) and decompose approved specs into ordered vertical Linear slices.
---

# Project specs and Linear slicing (`aj-spec`)

Turn an idea or approved change into minimal, verified living documentation (`project-init`) and small, independently verifiable vertical slices (`linear-slice`).

## Part A: Project initialization (`project-init`)

1. **Clarify scope before writing specs**:
   - Inspect existing files, schemas, and routes first so specs describe real constraints rather than guesses.
   - Apply `pstack:reframe` and `pstack:sharpen` when goals or boundaries are ambiguous.
2. **Design clean boundaries**:
   - Apply `pstack:architect` to define component ownership, module interfaces, failure modes, and a single source of truth for each piece of state.
3. **Create only the living specs the project needs** under `docs/specs/` using [references/spec-templates.md](references/spec-templates.md):
   - `docs/specs/PRD.md`: problem statement, target users, non-goals, and observable acceptance criteria.
   - `docs/specs/ARCHITECTURE.md`: system boundaries, runtime flows, trust zones, and external dependencies.
   - `docs/specs/DATA_MODEL.md`: entities, keys, constraints, state transitions, and migration invariants.
   - `docs/specs/API.md`: OpenAPI/RPC endpoints, request/response schemas, auth rules, error codes, and idempotency semantics.
   - `docs/specs/ADR-NNNN-<slug>.md`: focused architecture decision records for non-obvious tradeoffs.
4. Keep every spec concise and free of filler using `pstack:technical-writing` and `pstack:unslop`.

## Part B: Linear vertical slicing (`linear-slice`)

1. **Decompose into verifiable vertical units**:
   - Follow `pstack:principle-sequence-verifiable-units` so each slice delivers a working, testable increment (target `<= 400 LOC` per pull request where practical).
   - Avoid horizontal-only slices (such as isolated schemas with no verification) when a thin end-to-end slice can prove behavior sooner.
2. **Define every slice completely** using [references/linear-slice-template.md](references/linear-slice-template.md):
   - Title, target branch name, and ordered dependency links (`blocks` / `blockedBy`).
   - **Scope** and explicit **Out of scope**.
   - **Acceptance criteria** in `Given / When / Then` form.
   - **Proof required**: concrete commands, tests, CI checks, or runtime probes that must pass before merge.
3. **Review before external writes**:
   - Present the ordered slice plan to the user for confirmation before creating or updating Linear issues via MCP (or emit copy-paste Markdown when no Linear integration is configured).
   - **Corporate privacy rule**: Never copy internal company specs or proprietary ticket details into personal or external Linear workspaces; keep sensitive plans local inside untracked `.aj-pstack/` notes.
