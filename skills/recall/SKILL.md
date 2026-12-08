---
name: recall
description: "Reconstruct recent working context ('where did I leave off', 'catch me up on X') into a tight status brief verified against session history, live git state, and PRs."
disable-model-invocation: true
---

# Recall

Rebuild recent working context across session history, live repository state, and shared project records into a tight current-state brief.

## 1. Lock Scope

Pin three bounds before searching and state them back:
- **Workspace:** Active workspace only. Never scan unrelated projects unless asked.
- **Window:** Concrete date range ("recent" defaults to the last 7 days; never silently truncate "all").
- **Topic:** Named feature, bug, file, or open activity recall.

If the user already supplied a complete state capsule (paths, branch, change), use it and skip corpus mining.

## 2. Discover History and Shared Records

Run history mining and shared-record checks in parallel when supported, otherwise sequentially:

1. **Session history (in priority order):**
   - Prefer the current runtime's native conversation/history tool if available.
   - Otherwise read [`RECALL-SOURCES.md`](RECALL-SOURCES.md) to probe local transcripts, matching by the workspace `cwd` inside records rather than fragile directory-name encoding. Fan out read-only only when more than 5 chats match; otherwise read directly.
   - If no transcripts are reachable, note `"no transcripts reachable"` in one line and continue with shared records. Never fail the brief.
2. **Shared records (default whenever a topic/target is named):**
   - Check git history, branches, worktrees, and forge PRs/issues (e.g., `gh` if available).
   - Sweep standing project locations (`decisions.tsv`, `.audit/`, docs, notes, memory files) before claiming anything was never recorded.

## 3. Evidence Discipline

- **Timestamps:** Trust message timestamps over file modification times (copies/restores shift mtime).
- **Observed vs requested:** A tool call without its result does not prove the action succeeded.
- **Unverified vs absent:** Failed auth or an unavailable forge CLI means `"unverified"`, not `"absent"`.
- **Ruling provenance:** Copies of one summary remain one evidence chain. For scope-defining human rulings, find the original attributable wording and label agent summaries as summaries.
- **Privacy:** Minimize disclosure, redact secrets/tokens, and return findings with source locators rather than raw transcript dumps.
- **Live-state check:** Verify surfaced branches, PRs, and tickets against live `git` and forge state. `[verified, uncommitted]` requires a fresh check, not an old transcript claim.

## Output Contract

Lead with the capsule, then threads, problems, and next move:

- **Capsule:** At most 5 bullets stating what this work is and where it stands.
- **Threads:** Top 5 most relevant (plus count of any remaining), one line each prefixed with one status tag: `[merged #N]`, `[open PR #N]`, `[in flight <branch>]`, `[verified, uncommitted]`, `[reverted #N]`, `[blocked]`, `[planned, not started]`, or `[unknown]`.
- **Problems:** At most 5 recurring issues, user-reported symptoms, or reverted fixes.
- **Next move:** One concrete next action.
