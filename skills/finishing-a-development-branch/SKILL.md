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
GIT_DIR=$(cd "$(git rev-parse --git-dir)" 2>/dev/null && pwd -P)
GIT_COMMON=$(cd "$(git rev-parse --git-common-dir)" 2>/dev/null && pwd -P)
SUPER=$(git rev-parse --show-superproject-working-tree 2>/dev/null)
WORKTREE_PATH=$(git rev-parse --show-toplevel)
BRANCH=$(git branch --show-current)
MAIN_ROOT=$(git worktree list --porcelain | awk '/^worktree /{print substr($0,10); exit}')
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

- **Normal repo** (`GIT_DIR == GIT_COMMON` or `$SUPER` non-empty): no worktree cleanup needed.
- **Linked worktree, named branch** (`GIT_DIR != GIT_COMMON` and `$SUPER` empty, `$BRANCH` non-empty): merge, PR, or keep; provenance-checked cleanup on merge/discard.
- **Linked worktree, detached HEAD** (`$BRANCH` empty): push as new branch + PR, or keep as-is (leave externally managed workspace in place).

## Step 3: Confirm Base Branch & Choice

Confirm `<base-branch>` if not already known. If the user already specified merge, PR, or keep, execute it directly; otherwise ask concisely:
1. Merge back to `<base-branch>` locally
2. Push and create a Pull Request (detached HEAD: `git push origin HEAD:refs/heads/<new-branch>`)
3. Keep branch/worktree as-is

Discard only on explicit user request, after listing branch, commits, and worktree path and receiving exact `'discard'` confirmation.

## Step 4: Execute Integration

- **Merge locally:** `cd "$MAIN_ROOT"` → verify `git status --porcelain` is empty (if dirty, stop and ask before touching `$MAIN_ROOT`) → `git checkout <base-branch>` → if an upstream is configured (`git rev-parse --abbrev-ref --symbolic-full-name '@{u}' 2>$null` succeeds), run `git pull --ff-only` → `git merge <feature-branch>` (if merge conflicts occur, report conflicted files and stop rather than forcing resolution) → rerun verification (`verification-before-completion`). If tests fail on the merged result, stop and leave the worktree/branch intact. Once green, run Step 5, then `git branch -d <feature-branch>`.
- **Push & PR:** `git push -u origin <feature-branch>` and open PR against `<base-branch>` (`gh pr create` or report remote URL). Preserve the worktree for PR feedback.
- **Keep as-is:** Report branch name and worktree path; stop.
- **Confirmed `discard`:** `cd "$MAIN_ROOT"` → run Step 5 (all safety checks still apply) → `git branch -D <feature-branch>`.

## Step 5: Safe Worktree Cleanup (ML Safety Checks)

Runs **only** for local merge or confirmed `discard`, from `$MAIN_ROOT` (outside `$WORKTREE_PATH`), when `$WORKTREE_PATH` is a registered linked worktree (`git worktree list --porcelain` lists it, `$WORKTREE_PATH != $MAIN_ROOT`, and it is not a host-managed workspace). For host-managed workspaces, leave in place or use the platform's native workspace-exit tool.

1. **Active training / cluster jobs:** Warn and pause if any running local training process or cluster job references `$WORKTREE_PATH` (Linux clusters: `squeue -u $USER` + `scontrol show job <id>` for `WorkDir`; Windows: `Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like "*$WORKTREE_PATH*" }`).
2. **Unmerged commits:** Unless confirmed `discard`, verify `git log <base-branch>..<feature-branch> --oneline` is empty.
3. **Unlink symlinks / junctions FIRST — NEVER `rm -rf` or `git worktree remove` through linked `data/` or `checkpoints/`:**
   Check `.venv`, `.env`, `data`, `checkpoints` inside `$WORKTREE_PATH` (verified registered linked worktree, never `$MAIN_ROOT`):
   - **Linux / macOS / SSH (bash):**
     ```bash
     for item in .venv .env data checkpoints; do
       [ -L "$WORKTREE_PATH/$item" ] && rm "$WORKTREE_PATH/$item"
     done
     ```
   - **Windows (PowerShell):**
     ```powershell
     foreach ($item in @('.venv', '.env', 'data', 'checkpoints')) {
       $p = Join-Path $WORKTREE_PATH $item
       $fi = Get-Item -LiteralPath $p -Force -ErrorAction SilentlyContinue
       if ($fi -and ($fi.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
         if ($fi.PSIsContainer) { [System.IO.Directory]::Delete($p) } else { [System.IO.File]::Delete($p) }
       }
     }
     ```
     *(Non-recursive `[System.IO.Directory]::Delete($p)` removes the NTFS junction without touching target files and without `cmd /c`. Regular `.env` copies are removed cleanly by `git worktree remove` — do not delete `$MAIN_ROOT\.env`.)*
   - **Verify zero links remain:** Re-check `.venv`, `.env`, `data`, `checkpoints` in `$WORKTREE_PATH` (and any other top-level reparse points/symlinks). If any symlink or reparse point remains, **abort** — never run `git worktree remove` (on Git for Windows, `git worktree remove --force` traverses NTFS junctions and silently wipes target files).
4. **Remove worktree cleanly:**
   ```bash
   git worktree remove "$WORKTREE_PATH"
   git worktree prune
   ```
   If refused (`contains modified or untracked files`), **never `--force` on your own** — show `git -C "$WORKTREE_PATH" status --porcelain -uall` and ask whether to commit, move to `$MAIN_ROOT`, or delete.
