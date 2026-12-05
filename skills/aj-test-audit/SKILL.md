---
name: aj-test-audit
description: Audit whether all test cases are covered across happy paths, boundaries, auth, state transitions, and concurrency, or drive pragmatic failing-first TDD.
---

# Test audit (`aj-test-audit`)

Verify behavioral test completeness across a diff, feature, or ticket ("have we covered all test cases?") and run pragmatic failing-first regression testing when a cheap local test target exists.

- Read `pstack:benchmark-checklist` and `pstack:principle-explain-the-number` whenever measuring or auditing a performance claim or speedup.
- Read `pstack:statechart` when mapping multi-state workflows, approval pipelines, or race conditions.

## Mode A: Test completeness audit (default)

1. **Gather contracts**: Read the branch or uncommitted diff (`git diff <base-branch>...HEAD`), active `.aj-pstack/tickets/*.md`, and living specs (`DATA_MODEL.md`, `API.md`, `USER_FLOWS.md`).
2. **Build the 6-category scenario matrix**: Enumerate concrete test scenarios for every changed endpoint, function, UI flow, or migration across:
   1. **Happy path**: Core acceptance criteria and expected output/state changes.
   2. **Boundary and malformed inputs**: Empty strings, `null`/`undefined`, zero/negative/max limits, invalid enum values, missing required fields.
   3. **Auth and permissions**: Unauthenticated (`401`), unauthorized role (`403`), cross-tenant or ownership violations.
   4. **State transitions and illegal states**: Valid state transitions plus explicit rejection of skipped, duplicate, or backwards transitions (use `pstack:statechart` to model invariants).
   5. **Concurrency, rollback, and failure cleanup**: Parallel requests racing shared limits/versions, DB transaction rollback on downstream failure, external timeouts/rejections leaving zero orphaned locks.
   6. **Regression lock**: Specific defect scenario reported in the ticket or uncovered during `pstack:why` root-cause analysis.
3. **Classify every row honestly**:
   - `COVERED (<test-file:line>)`: Real behavioral test asserts user-observable output or persisted state (never mock-only tautologies).
   - `MISSING (High Value)`: Realistic failure mode lacking coverage -> **write and run this test now**.
   - `SKIP (Impractical)`: Document why (for example requires a live external third-party payment gateway; prove via the closest integration probe instead).
4. **Verify new tests fail on broken logic**: Run the suite (`npm test`, Jest, Vitest, Playwright, `unittest`), and verify each new test checks real behavior (`pstack:principle-test-behavior-not-implementation`), not brittle internal call counts.

## Mode B: Failing-first TDD bug fix

Use `pstack:tdd` when fixing a bug with a clear, cheap local test target (skip forcing mock-heavy unit tests when setup is fragile; use a targeted integration check or `aj-evidence` instead):
1. Identify intended vs broken behavior and narrowest test harness.
2. Write the smallest focused regression test encoding intended behavior.
3. Run it before editing production code and verify **RED** for the exact expected reason.
4. Implement the smallest root-cause fix and re-run to confirm **GREEN**.
5. Report exact failing-before and passing-after test names and outputs.
