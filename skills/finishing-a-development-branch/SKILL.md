---
name: finishing-a-development-branch
description: Use when implementation is complete and tests pass to integrate a branch (merge, PR, or keep) and safely clean up any worktree without damaging linked ML data/ or checkpoints/.
---

# Finishing a Development Branch

**Core principle:** Verify tests (`verification-before-completion`) → Detect environment → Integrate (merge/PR/keep) → Safely unlink & remove worktree. Run the command block matching your current OS/shell.

## Step 1: Verify Tests

Follow `verification-before-completion`: run the full or fast verification suite and read fresh output. If tests fail, report failures and stop — do not offer merge/PR until green.

## Step 2: Detect Environment (with Submodule Guard)

Capture these **while still inside the workspace** (Step 4 changes directory before cleanup):

**Linux / macOS / SSH (bash):**
```bash
raw=$(git rev-parse --git-dir 2>/dev/null) && GIT_DIR=$(cd "$raw" && pwd -P) || GIT_DIR=""
raw=$(git rev-parse --git-common-dir 2>/dev/null) && GIT_COMMON=$(cd "$raw" && pwd -P) || GIT_COMMON=""
SUPER=$(git rev-parse --show-superproject-working-tree 2>/dev/null)
raw=$(git rev-parse --show-toplevel 2>/dev/null) && WORKTREE_PATH=$(cd "$raw" && pwd -P) || WORKTREE_PATH=""
BRANCH=$(git branch --show-current 2>/dev/null)
raw=$(git worktree list --porcelain 2>/dev/null | awk '/^worktree /{print substr($0,10); exit}') && MAIN_ROOT=$(cd "$raw" && pwd -P) || MAIN_ROOT=""
```

**Windows (PowerShell):**
```powershell
$rawGitDir = git rev-parse --git-dir 2>$null
$rawGitCommon = git rev-parse --git-common-dir 2>$null
$rawTop = git rev-parse --show-toplevel 2>$null
$rawMain = ((git worktree list --porcelain 2>$null) | Select-String '^worktree ' | Select-Object -First 1)
$GIT_DIR = if ($rawGitDir) { (Resolve-Path -LiteralPath $rawGitDir).Path } else { $null }
$GIT_COMMON = if ($rawGitCommon) { (Resolve-Path -LiteralPath $rawGitCommon).Path } else { $null }
$SUPER = git rev-parse --show-superproject-working-tree 2>$null
$WORKTREE_PATH = if ($rawTop) { (Resolve-Path -LiteralPath $rawTop).Path } else { $null }
$BRANCH = git branch --show-current 2>$null
$MAIN_ROOT = if ($rawMain) { (Resolve-Path -LiteralPath $rawMain.Line.Substring(9)).Path } else { $null }
```

- **Normal repo** (`GIT_DIR == GIT_COMMON`, `$WORKTREE_PATH == $MAIN_ROOT`, or `$SUPER` non-empty): no worktree cleanup needed.
- **Linked worktree, named branch** (BOTH `$GIT_DIR != $GIT_COMMON` AND `$WORKTREE_PATH != $MAIN_ROOT`, `$SUPER` empty, `$BRANCH` non-empty): merge, PR, or keep; provenance-checked cleanup on merge/discard.
- **Linked worktree, detached HEAD** (BOTH `$GIT_DIR != $GIT_COMMON` AND `$WORKTREE_PATH != $MAIN_ROOT`, `$BRANCH` empty): push as new branch + PR, or keep as-is (leave externally managed workspace in place).

## Step 3: Confirm Base Branch & Choice

Confirm `<base-branch>` if not already known. If the user already specified merge, PR, or keep, execute it directly; otherwise ask concisely:
1. Merge back to `<base-branch>` locally
2. Push and create a Pull Request (detached HEAD: `git push origin HEAD:refs/heads/<new-branch>`)
3. Clean up after a PR has already merged on GitHub (safe worktree removal + fast-forward `<base-branch>`)
4. Keep branch/worktree as-is

Discard only on explicit user request, after listing branch, commits, and worktree path and receiving exact `'discard'` confirmation.

## Step 4: Execute Integration

- **Merge locally:**
  1. `cd "$MAIN_ROOT"`.
  2. Verify `git status --porcelain` is empty. If dirty, stop and ask before touching `$MAIN_ROOT`.
  3. `git checkout <base-branch>`.
  4. If an upstream is configured (bash: `git rev-parse --abbrev-ref --symbolic-full-name '@{u}' 2>/dev/null`; PowerShell: `git rev-parse --abbrev-ref --symbolic-full-name '@{u}' 2>$null` succeeds), run `git pull --ff-only`.
  5. `git merge --no-commit --no-ff <feature-branch>`. If merge conflicts occur, report conflicted files and stop rather than forcing resolution.
  6. Rerun verification (`verification-before-completion`). If tests fail on the staged merge, run `git merge --abort` so `<base-branch>` is never left with a broken merge commit, and leave the worktree/branch intact.
  7. Only if green: `git commit`, then run Step 5, then `git branch -d <feature-branch>`.
- **Push & PR:** `git push -u origin <feature-branch>` and open PR against `<base-branch>` (`gh pr create` or report remote URL). Preserve the worktree for PR feedback.
- **PR merged on GitHub (post-merge cleanup):** From `$MAIN_ROOT`, run `git fetch origin` and verify the PR is merged into `<base-branch>` (either `git merge-base --is-ancestor <feature-branch> origin/<base-branch>` exits `0`, or the merged PR's head SHA on GitHub matches `git rev-parse <feature-branch>` for squash-merged PRs). If not verified as merged, stop and ask. Once verified:
  1. Run Step 5 (all active-job, `git status --porcelain --ignored -uall`, and `worktree_links.py unlink` safety checks apply; skip the `git log <base-branch>..<feature-branch>` check only after squash-merge SHA verification above).
  2. If `$MAIN_ROOT` is on `<base-branch>` with empty `git status --porcelain`, run `git pull --ff-only origin <base-branch>`.
  3. Delete the merged local branch with `git branch -D <feature-branch>` (safe only because the PR merge was verified above).
- **Keep as-is:** Report branch name and worktree path; stop.
- **Confirmed `discard`:** `cd "$MAIN_ROOT"` → run Step 5 (all safety checks still apply) → `git branch -D <feature-branch>`.

## Step 5: Safe Worktree Cleanup (ML Safety Checks)

Runs **only** for local merge, verified GitHub PR merge cleanup, or confirmed `discard`, from `$MAIN_ROOT` (outside `$WORKTREE_PATH`), when `$WORKTREE_PATH` is a registered linked worktree (`git worktree list --porcelain` lists it, BOTH `$GIT_DIR != $GIT_COMMON` AND `$WORKTREE_PATH != $MAIN_ROOT`, and it is not a host-managed workspace). For host-managed workspaces, leave in place or use the platform's native workspace-exit tool.

1. **Active training / cluster jobs:** Warn and pause if any running local training process or cluster job references `$WORKTREE_PATH`:
   - **Linux clusters:** `squeue -u $USER` + `scontrol show job <id>` for `WorkDir`.
   - **Windows (PowerShell):** Normalize `/` vs `\` and escape wildcards before matching:
     ```powershell
     $wtNorm = ($WORKTREE_PATH -replace '/', '\').TrimEnd('\')
     $wtPat = '*' + [WildcardPattern]::Escape($wtNorm) + '*'
     Get-CimInstance Win32_Process | Where-Object { ($_.CommandLine -replace '/', '\') -like $wtPat }
     ```
     *Note:* `Win32_Process.CommandLine` cannot detect processes whose CWD is `$WORKTREE_PATH` without referencing the path in arguments — treat "no match" as **unknown, not guaranteed idle**.
2. **Preflight BEFORE unlinking (unmerged commits + dirty/ignored files):**
   - Unless confirmed `discard`, verify `git log <base-branch>..<feature-branch> --oneline` is empty.
   - Run `git -C "$WORKTREE_PATH" status --porcelain --ignored -uall` **before** unlinking anything. Confirm no unexpected dirty/untracked files or valuable ignored regular files (copied `.env` edits, non-link `data/` or `checkpoints/`, or training outputs) will be wiped by `git worktree remove`. Ask the user before deleting any non-link ignored outputs.
3. **Unlink symlinks / junctions FIRST — NEVER `rm -rf` or `git worktree remove` through linked `data/` or `checkpoints/`:**
   Run the cross-platform helper from `<SKILL_DIR>` (works identically on PowerShell, Windows Git Bash `MINGW*`/`MSYS*`, and Linux/macOS — never use PowerShell 5.1 `Get-ChildItem -Recurse`):
   ```bash
   python "<SKILL_DIR>/scripts/worktree_links.py" unlink "$WORKTREE_PATH"
   ```
   The script verifies `$WORKTREE_PATH` is a registered linked worktree (and never `$MAIN_ROOT`), performs a non-descending full-tree scan (skipping real `.git` dirs and never misclassifying OneDrive/Cloud Files placeholders as junctions), logs `unlinked\t<kind>\t<path>\t<target>` before unlinking non-recursively (so links can be restored if removal is refused), and immediately re-scans to confirm zero links remain.
   - **Abort gate:** If exit code != `0`, **abort immediately** — never run `git worktree remove` (on Git for Windows, `git worktree remove --force` traverses NTFS junctions and silently wipes target files).
4. **Remove worktree cleanly:**
   ```bash
   git worktree remove "$WORKTREE_PATH"
   git worktree prune
   ```
   If refused (`contains modified or untracked files`), **never `--force` on your own** — show `git -C "$WORKTREE_PATH" status --porcelain -uall` and ask whether to commit, move to `$MAIN_ROOT`, or delete.
   On Windows, `git worktree remove` can unregister the worktree and empty `$WORKTREE_PATH` while failing to delete the top folder (`Permission denied` from a transient handle). If `$WORKTREE_PATH` still exists and is completely empty (`Get-ChildItem -Force` / `ls -A` returns nothing), retry a non-recursive `Remove-Item` / `rmdir` (never `-Recurse`) after a brief pause; if still locked, report the locked empty folder.
