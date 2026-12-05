# Linear slice template

Use one slice per reviewable pull request (`<= 400 LOC` target). Verify dependency order before writing issues externally.

```markdown
# [<NN>] <Project>: <Vertical Slice Title>

## Scope
- <Concrete user-visible or verifiable engineering increment>
- Reference spec section: `<docs/specs/...#section>`

## Out of scope
- <Deferred work assigned to later slices>

## Acceptance criteria (Given / When / Then)
- [ ] Given <precondition>, when <action>, then <expected behavior>.
- [ ] Given <invalid or unauthorized input>, when <submitted>, then <expected rejection>.

## Proof required
- `<test / lint / typecheck / build command>`: PASS
- `<behavioral or integration probe>`: <expected output>

## Dependencies
- **Blocked by**: `<SLICE-ID or None>`
- **Blocks**: `<SLICE-ID or None>`

## Target branch
- `<type>/<nn>-<short-slug>` (branched off latest `origin/main`)
```
