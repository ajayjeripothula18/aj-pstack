# Local ticket snapshot template

Save to `.aj-pstack/tickets/<TICKET-ID>-<slug>.md` (keep `.aj-pstack/` untracked via `.gitignore` or `.git/info/exclude`).

```markdown
# [<TICKET-ID>] <Short Title>

> Reference Snapshot Only. Verify against current codebase `HEAD`, living specs, and the live upstream ticket (<SOURCE>) before shipping.

## Source summary
- **Origin**: Jira | Linear | GitHub Issues | Slack | CI Logs | Spreadsheet | Plain Text | Screenshot
- **Captured**: <YYYY-MM-DD>
- **Workspace scope**: corporate-restricted | personal | open-source

## Premise check verdict
- **Status**: CONFIRMED | PARTIALLY STALE | INVALID PREMISE | NEEDS ROOT-CAUSE INVESTIGATION
- **Codebase findings**:
  - `[CONFIRMED]` <Exact file path and symbol verified on HEAD>
  - `[DISCREPANCY]` <Where ticket text or chat note disagrees with actual code>

## Repository and file touchpoints
- **Repo(s)**: <affected repository names>
- **Files to modify or create**:
  - `<path/to/file.ts#L10-L40>` (<reason>)
- **Contract / migration impact**: <OpenAPI / DB migration / auth role impact, or None>

## Acceptance criteria (Given / When / Then)
- [ ] Given <precondition>, when <action>, then <expected behavior>.
- [ ] Given <error or boundary input>, when <submitted>, then <expected validation or status>.

## Scenario matrix preview (for `aj-test-audit`)
- Happy path: ...
- Invalid input / boundary: ...
- Auth / permission check: ...
- Concurrency / rollback / state edge case: ...

## Out of scope
- <Explicit exclusions to keep the PR focused and small>

## Decisions and stakeholder questions
### Resolved locally (`[DECIDE-LOCALLY]`)
- **<Decision>**: <Chosen option and reason>

### Open for PM / tech lead (`[ASK-STAKEHOLDER]`)
1. <Copy-pasteable question targeting specific ambiguity>

## Recommended next step
- Run `aj-mode` (`playbooks/sdd-delivery.md`), or `aj-multi-repo` for cross-repo changes.
```
