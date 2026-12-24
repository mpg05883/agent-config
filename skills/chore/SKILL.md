---
name: chore
description: Make a small, mechanical change on a new chore branch, open a PR, and enable squash auto-merge. Use only when the user types /chore <change>.
disable-model-invocation: true
---

# chore

Ship one trivial change through a branch and an auto-merging PR. The argument is the change to make.
You are responsible only for the branch you create here. Never touch other branches.

## 1. Preconditions (stop and tell the user if any fail)

- `git status --porcelain` is empty. Never start on a dirty checkout.
- `gh auth status` succeeds.
- Resolve the default branch: `gh repo view --json defaultBranchRef --jq .defaultBranchRef.name`
  (call it `<base>`; do not assume `main`).
- Auto-merge is allowed: `gh api repos/{owner}/{repo} --jq .allow_auto_merge` prints `true`.
  If not, still open the PR, say auto-merge is unavailable, and stop after step 4.3.
- Read the repo's `AGENTS.md`/`CLAUDE.md` first. Its branch, commit and PR rules override this skill.

## 2. Judge the change

Proceed only if the change is mechanical: the user stated exactly what to change, and no design decision
is needed (a rename across many files qualifies). If it is ambiguous or needs a judgment call, stop
and ask. Do not guess.

## 3. Branch and implement

1. `git fetch origin <base>`, then get onto `chore/<slug>`.
   `<slug>` is 2-4 kebab-case words from the request (no dates or ids).
   - **Fresh linked worktree** (`git rev-parse --git-dir` differs from `--git-common-dir`, the current
     branch is not `<base>`, `git log origin/<base>..HEAD` is empty, and
     `gh pr list --head <current-branch> --state all` lists nothing): rename the worktree's branch with
     `git branch -m chore/<slug>`, then `git merge --ff-only origin/<base>`. The cleanup hook matches a
     worktree to its merged PR by branch name, so a second branch would leave the worktree behind.
   - **Otherwise:** `git switch -c chore/<slug> origin/<base>`.
2. Make the change.
3. Run the repo's format, lint and relevant tests on the touched files.
4. Review `git diff`. If it touches files unrelated to the request, stop and show the user before
   committing.

## 4. Commit, PR, auto-merge

1. Commit with the repo's message style and any attribution lines the environment requires.
2. `git push -u origin chore/<slug>`.
3. `gh pr create --base <base>` with a short title and body. Obey any pre-PR hooks first.
4. `gh pr merge --auto --squash`. Never merge by hand or bypass required checks.
   If the repo's workflow already enabled auto-merge, this is a harmless no-op.

## 5. Watch CI and clean up your own branch

1. Watch CI checks until they finish (`gh pr checks <number> --watch`, or the platform's PR helper such as `gh-pr`).
   - If CI fails: keep the branch (never delete it) and report the failure with the failing check name.
2. Once CI passes, switch back to `<base>` and fast-forward: `git switch <base>` and `git pull --ff-only`.
   In a linked worktree, skip this and stay on your branch, without fast-forwarding it: `<base>` is
   checked out elsewhere, and the cleanup hook needs the branch tip to match the PR head.
3. Check the PR state (`gh pr view <number> --json state --jq .state`, or verify the squash commit landed on `origin/<base>`).
   - `MERGED`: delete your branch (no confirmation needed when `git status --porcelain` is empty and the local branch tip matches the merged PR's head SHA).
     - Local: `git branch -D <branch>` (`-d` fails after a squash merge. This is safe only
       because the PR is merged). In a linked worktree, keep the local branch: the cleanup hook
       deletes it together with the worktree.
     - Remote: if `git ls-remote --heads origin <branch>` still lists it, run
       `git push origin --delete <branch>`. GitHub does not always delete it, for example when
       the merge is done by the Actions bot.
   - Otherwise: leave both branches in place.

## 6. Report

State the PR URL, whether it is merged or waiting on CI, and which branches were deleted.
If CI fails, keep the branch and report the failure. Never delete it.
