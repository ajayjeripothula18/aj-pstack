# Local PR review rubric and cycle report

Save each cycle report—including Tier 0 inline reviews—to `.aj-pstack/reviews/<branch-slug>-cycle-<N>.md` (keep `.aj-pstack/` untracked via `.gitignore` or `.git/info/exclude`).

## Scoring rubric (`1` to `5`)

| Score | Meaning | Gate outcome |
| :--- | :--- | :--- |
| **`5/5`** | Zero Critical or Major defects; zero missing high-value test coverage; contracts, schemas, and OpenAPI definitions align with living specs; prose and comments clean. | **APPROVED** (ready for PR or `aj-handoff`) |
| **`4/5`** | One isolated Major edge-case gap, whitespace/check failure, or spec/contract mismatch proven by repro or `file:line` evidence; Minor craft items may also exist. | **FIX AND RE-REVIEW** |
| **`3/5`** | Multiple Major defects, missing auth/validation/transaction coverage, or broken downstream caller in `pstack:blast-radius`. | **FIX AND RE-REVIEW** |
| **`1/5–2/5`** | Critical security/secret leak, concurrency race, destructive migration, or core acceptance criteria failure. | **BLOCKED** |

*Rule*: Subjective style opinions without a failing repro test or spec contradiction cannot lower a score below `5/5`.

## Report template

```markdown
# Local PR Review: <branch-name> (Cycle <N>)

- **Tier**: Tier <0|1|2>
- **Head**: `<git-rev-parse-short>` against `<base-branch>`
- **Reviewer Isolation**: Inline Tier 0 check | Blind fresh context
- **Score**: `<X>/5`

## Lens summary
- **Breakage & Interrogation**: PASS | N findings
- **Test Completeness (`aj-test-audit`)**: COVERED | N missing high-value scenarios
- **Blast Radius & Spec/API Parity**: PASS | N mismatches
- **Subtractive Craft & Comment Hygiene**: CLEAN | N fixes

## Blocking findings (Critical / Major)
1. **[<Severity>] <Title>** (`<file:line>`)
   - **Proof / Contract Violation**: <Exact command + failing output, or exact spec line mismatch>
   - **Root-Cause Fix**: <Minimal change required>

## Non-blocking observations (Minor)
- <Optional cleanup note>

## Next action
- <`Proceed to aj-handoff` | `Fix N items and run Cycle N+1` | `Escalate to user after max cycles`>
```
