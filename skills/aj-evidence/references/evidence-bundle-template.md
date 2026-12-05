# Evidence bundle template

Save to `.aj-pstack/evidence/<slug>/SUMMARY.md` (keep `.aj-pstack/` untracked via `.gitignore` or `.git/info/exclude`). Sanitize all tokens, cookies, credentials, and private paths before attaching artifacts to a pull request.

````markdown
# Evidence Summary: <TICKET-ID / feature-slug>

- **Repository**: `<repo-name>`
- **Branch / Commit**: `<branch>` @ `<short-sha>`
- **Captured**: `<YYYY-MM-DD HH:MM UTC>`
- **Target environment**: `<local port/PID or staging target verified via aj-multi-repo>`

## Proof matrix

| Acceptance criterion / check | Verification method | Outcome | Artifact |
| :--- | :--- | :--- | :--- |
| `<Behavior or bug fix>` | `<Test / API probe / UI capture>` | `PASS` | `logs/...` or `screenshots/...` |

## Command & probe excerpts

```text
$ <exact sanitized command>
<exact exit code and concise observable output>
```

## UI before / after captures

- **Desktop (`1440x900`)**: `screenshots/desktop-before.png`, `screenshots/desktop-after.png` (console errors: `0`)
- **Mobile (`390x844`)**: `screenshots/mobile-before.png`, `screenshots/mobile-after.png` (console errors: `0`)

## Unverified / manual verification required

- <List any check blocked by environment limits with exact commands or steps to run locally, or "None.">
````
