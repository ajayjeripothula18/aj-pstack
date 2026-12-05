# PR handoff bundle template

Save to `.aj-pstack/handoffs/<repo>-<branch-slug>.md` (keep `.aj-pstack/` untracked via `.gitignore` or `.git/info/exclude`). Keep copy-paste PR titles and bodies under 40 lines and free of mentions of coding assistants, `Co-authored-by:` trailers, or `"generated with"` lines.

```markdown
# PR handoff: <repo> / <branch-name>

- **Base branch**: `<base-branch>`
- **Head SHA**: `<short-sha>`
- **Local review score**: `5/5` (`.aj-pstack/reviews/<cycle-file>`)
- **Ticket**: `<TICKET-ID>`

## Copy-paste PR title
`<type>(<scope>): <concise subject naming key symbol or behavior>`

## Copy-paste PR body
## Why
<1 to 3 sentences stating the ticket problem or broken invariant.>

## What changed
- <Concrete file or behavior delta>

## Scope
- Diff summary: `+X / -Y` lines across `N` files
- Out of scope: <explicitly excluded items>

## Tradeoffs
- <Only alternatives a reviewer would reasonably ask about>

## Blast Radius
- <Untouched callers, contracts, DB tables, or sibling repos verified safe and how>

## Verification
- `<typecheck / lint / test / build command>`: PASS (`<exact summary>`)
- Manual / UI proof: <attach screenshots or note probe result>

---

## Reviewer reading order
1. `<path/to/first-file.ts>` -> <start here because...>
2. `<path/to/second-file.ts>` -> <verify caller/validator parity>

## Local evidence attachments (drag into PR web UI)
- Before/After PNGs: `.aj-pstack/evidence/screenshots/...`
- Video / Probe log: `.aj-pstack/evidence/...`

## Merge order and rollback
- **Dependencies**: <"Standalone" or "Merge API repo PR #XX first">
- **DB / OpenAPI**: <migration idempotency note or regenerated API schema file>
- **Rollback**: `git revert <merge-sha>` (plus migration reverse note if stateful)
```
