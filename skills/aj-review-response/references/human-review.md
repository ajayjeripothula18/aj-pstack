# Human review checklist

Triage, verify, fix, and reply cleanly to human PR review comments.

1. **Audit comments against reality**: Follow `aj-review-response` (inspecting commit history via `pstack:why` and runtime ownership via `pstack:how`). Never blindly obey a review comment or dismiss a valid catch; check each thread against current `HEAD`, tests, and living specs.
2. **Prove before patching**:
   - Valid bug or edge-case comment: write or run a failing test reproducing the issue first (`pstack:tdd`), fix root cause cleanly (`pstack:principle-fix-root-causes`), confirm `GREEN`.
   - Valid readability or design note: apply subtractive simplification (`pstack:principle-subtract-before-you-add`, `pstack:principle-minimize-reader-load`) without introducing bloat.
   - Invalid premise or already fixed in a later commit: capture exact `file:line`, commit evidence, and test output disproving it.
3. **Re-verify diff**: Run affected test suites, typecheck, lint, and a proportional `aj-review-loop` pass on the new delta.
4. **Stage and draft replies**: Stage explicit task files only (never `.aj-pstack/` or scratch artifacts). Draft concise, non-defensive per-thread replies via `pstack:unslop` and `pstack:technical-writing`, citing exact commit SHAs or test proof. Ask the user to confirm before pushing or posting external replies in restricted environments.

**Reply format:** comment triage table (`Accepted` vs `Disproved` vs `Clarified`), commits and checks run, and ready-to-post thread replies.
