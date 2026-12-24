---
name: backlog
description: Manage the task backlog in Linear. Use when the user asks to add, list, triage, reprioritize, or complete backlog items, or capture deferred follow-ups.
---

# Backlog

Keep one backlog per repo in Linear so deferred ideas and follow-ups survive across sessions.

## Where the backlog lives

1. **Repo not yet migrated:** if the workspace has a `backlog.md` (`notes/`, `docs/`, or repo root) that still holds `- [ ]` items, keep using that file in its existing format and offer to migrate it.
2. **Otherwise:** Linear team `MPG`, in the project named after the **main checkout's** folder, so a worktree resolves to the same project:
   `git rev-parse --path-format=absolute --git-common-dir` → the parent folder's name.
3. **No matching project, or no repo:** ask which project to use. Create one only when the user says so.
4. **Linear unavailable** (no connector or not signed in): list the follow-ups in the final reply and say they were not filed. Do not write them to a file.

A `backlog.md` that only links to Linear is a pointer: follow it.

## Format

| Meaning | Linear state |
|---|---|
| Being worked on. Flag more than 3. | `In Progress` |
| Do soon. Default for new items. | `Todo` |
| Low priority or blocked | `Backlog` |
| PR open | `In Review` |
| Finished | `Done` |
| Dropped | `Canceled` |

- **Title:** short and imperative.
- **Description:** the goal or concrete context, in a few lines.
- **Labels:** one area label. Reuse the team's labels (`data`, `eda`, `eval`, `docs`, `infra`, `skills`, ...) and create one only if none fits.
- **Blockers:** use a `blocked by` relation when the blocker is an issue. Otherwise end the description with `(blocked by: ...)`.

### The `auto` label

Add `auto` only when ALL hold:

- The spec is concrete: the issue names the file(s) and the exact change.
- It touches one or two files.
- A command or visible check proves it worked.
- It needs no decision from the user (no "decide whether", no design choice).
- It is not blocked.

The label marks issues an agent could finish unattended. When unsure, leave it off.

## Steps

1. **Search first:** list the project's open issues. Merge into or sharpen an existing issue instead of creating a duplicate.
2. **Apply the operation:**
   - **Add:** create it with team, project, state, and labels.
   - **List / triage:** show `In Progress` and `Todo` in full first, then `Backlog` (filter by label when asked). Mention `Done` only when asked.
   - **Reprioritize:** change the state.
   - **Complete:** set `Done` after the work is merged, and comment with the outcome.
   - **Remove:** set `Canceled`. Delete only when asked.
3. **Confirm concisely:** reply in 1–2 lines with the issue identifier and title.

## Parallel workers

Workers do not create or update issues. Each reports its outcome and new follow-ups in its final summary, and the coordinator updates Linear once, which avoids duplicates.
