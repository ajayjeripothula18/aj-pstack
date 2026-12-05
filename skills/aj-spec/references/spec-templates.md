# Living spec templates (`docs/specs/`)

Create only the documents needed by the project. Keep every section anchored to verifiable files, commands, and invariants.

## `PRD.md`

```markdown
# <Project / Feature Name> — PRD

## Problem & Goals
- <Concrete problem being solved and measurable success criteria>

## Non-Goals
- <Explicit exclusions for this release>

## Acceptance Criteria
- [ ] Given <context>, when <action>, then <observable outcome>.
```

## `ARCHITECTURE.md`

```markdown
# Architecture

## Components & Ownership
- **<Component>**: <responsibility, entry point, owned state>

## Data & Control Flow
1. <Step from ingress to persistence / side effect>

## Failure Boundaries & Invariants
- <Idempotency, retries, timeout budgets, and authorization boundaries>
```

## `DATA_MODEL.md`

```markdown
# Data Model

## Entities
- **<Entity>**: <primary key, required fields, unique constraints, indexes>

## State Transitions
- `<State A>` -> `<State B>`: <trigger, guard condition, atomic persistence rule>
```

## `API.md`

```markdown
# API Contracts

## `<METHOD> <path>`
- **Auth**: <required role / scope>
- **Idempotency**: <key or safe retry guarantee>
- **Request**: `<schema / fields>`
- **Responses**: `200/201` `<payload>`, `400/401/403/409` `<error format>`
```

## `ADR-NNNN-<slug>.md`

```markdown
# ADR-NNNN: <Short Decision Title>

- **Status**: Proposed | Accepted | Superseded by ADR-XXXX
- **Date**: <YYYY-MM-DD>

## Context
<Constraint or tradeoff forcing a decision.>

## Decision
<Chosen option and why alternatives were rejected.>

## Consequences
<Operational, migration, or maintenance impact.>
```
