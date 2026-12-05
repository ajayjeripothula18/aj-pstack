---
name: aj-evidence
description: Capture verifiable runtime, API, database, test, and UI before/after evidence bundles using permissive tooling without fabricating unverified checks.
---

# Evidence capture (`aj-evidence`)

Assemble reproducible proof that an implementation works against real artifacts before calling work complete (`pstack:principle-prove-it-works`, `pstack:show-me-your-work`).

See [references/evidence-bundle-template.md](references/evidence-bundle-template.md) for the local bundle layout.

## 1. Define the proof matrix

Map every acceptance criterion, API contract, or bug fix to concrete observable evidence:
- **Tests**: exact test command and passing output (plus failing-before -> passing-after output for bug fixes).
- **CLI / API / DB**: real command, HTTP status/payload, or persisted database state under valid and invalid inputs.
- **UI / Visual**: before and after viewport captures showing the real rendered interface, console cleanliness, and expected network responses.
- **Performance**: numeric claims vetted through `pstack:benchmark-checklist` and `pstack:principle-explain-the-number`.

## 2. Verify target environment and port ownership

Before recording live probes or screenshots:
1. Record the current repository, branch, and commit SHA (`git rev-parse --short HEAD`).
2. Confirm local server ports belong to the active checkout/worktree using `aj-multi-repo` port-ownership checks so probes never hit stale background servers.
3. Run against real build outputs, real databases/fixtures, and non-mocked integration boundaries whenever available locally.

## 3. Capture real-artifact proof with permissive tooling

- **API, CLI, and database probes**: Capture exact commands, exit codes, HTTP statuses, and sanitized output excerpts in log files.
- **UI before/after screenshots**: Use the project's permissive open-source browser runner (such as project-installed Playwright under `Apache-2.0`, `npx playwright screenshot`, or the target repository's E2E suite) at consistent desktop (for example `1440x900`) and mobile (for example `390x844`) viewports. Confirm zero uncaught console or page errors and expected HTTP status codes. Do not invoke or bundle PolyForm-licensed screenshot wrappers.
- **Performance claims**: Measure interleaved baseline vs candidate trials and report median, range, and limiting resource per `pstack:benchmark-checklist`.

## 4. Assemble and quarantine the local evidence bundle

Store captured artifacts under `.aj-pstack/evidence/<slug>/`:
- `SUMMARY.md` written from [references/evidence-bundle-template.md](references/evidence-bundle-template.md)
- `screenshots/` (before/after PNGs or short walkthrough recordings)
- `logs/` (sanitized command, probe, and test transcripts)

Keep `.aj-pstack/` excluded via `.gitignore` or `.git/info/exclude`, and pass relative local attachment paths to `aj-handoff` when preparing a PR handoff bundle.

## 5. Sanitize and fail closed

1. **Redact secrets and PII**: Strip bearer tokens, cookies, API keys, passwords, private hostnames, and customer data from all logs and screenshots before sharing or attaching to a PR.
2. **Verify git cleanliness**: Run `git status --short` to ensure zero scratch logs or evidence files are staged or committed.
3. **Never fabricate passes**: If a check cannot run in the current environment (for example missing credentials, external service access, or local-only GUI hosts), record it explicitly under `Unverified / Manual Verification Required` with exact reproduction steps.
