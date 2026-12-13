---
name: deslop
description: "Clean AI-generated code slop (extra comments, abnormal defensive checks, type-escape casts, deep nesting) from the current branch diff, preserving behavior. Use before review, and before opening a PR by any route: gh pr create, gh_pr.py create, or the GitHub MCP create_pull_request tool."
---

# Deslop

Remove AI-generated code slop introduced in the current branch diff while strictly preserving behavior.

## Steps

1. **Resolve the base branch.** Check PR metadata first (e.g., `gh pr view --json baseRefName` when available), else `git symbolic-ref refs/remotes/origin/HEAD`, else ask the user.
2. **Inspect the full branch diff** using two separate commands (avoid `$(...)` for shell portability):
   - `git merge-base HEAD <base>`
   - `git diff <merge-base-sha>`
   - Also check untracked files via `git status --porcelain`.
3. **Capture baseline and snapshot.** Record pre-existing test/lint/typecheck failures before editing. Snapshot tracked edits with `git diff HEAD --binary --output=<scratch-file>` (note: this does not capture untracked files — never delete or overwrite untracked files listed by `git status --porcelain`).
4. **Clean focused slop only:**
   - Unnecessary comments or comments inconsistent with local style.
   - Abnormal defensive checks or `try/catch` blocks on trusted internal paths (verify caller contracts first before removing any check).
   - Type-escape casts (e.g., `any`, unchecked casts) used only to silence type errors.
   - Deeply nested branches that simplify cleanly with early returns.
   - Patterns inconsistent with the surrounding file and codebase.
5. **Re-verify.** Rerun the project's tests, typecheck, lint, and relevant UI/integration checks.

## Guardrails

- **Strictly behavior-preserving.** If you discover a real bug, do not fix it silently here — report it and route it through `systematic-debugging` separately.
- **Minimal edits.** Avoid broad refactors or touching lines outside the branch diff.
- **Safe revert.** If a check regresses due to your cleanup, revert **only your own hunks** via inverse edit. Never run `git checkout` or `git restore`, which can wipe pre-existing uncommitted work.
- **Receipt, last.** After the final edit and check, run `python "$HOME/.agents/hooks/deslop_receipt.py"` from the repository. Opening a pull request is blocked without it, and any later edit voids it.
- **Review handoff.** Hand the final diff and verification output to `code-review` when the independent review gate applies.
- **Summary:** End with a concise 1–3 sentence summary of what was cleaned and the verification results.
