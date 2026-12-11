---
name: backlog
description: Manage a lightweight Markdown task backlog. Use when the user asks to add, list, triage, reprioritize, or complete backlog items, or capture deferred follow-ups.
---

# Backlog

Maintain a single lightweight Markdown backlog so deferred ideas and follow-ups survive across sessions.

## Storage location

Resolve the backlog path in this order:

1. An existing `backlog.md` in the current workspace (`notes/backlog.md`, `docs/backlog.md`, or repo-root `backlog.md`).
2. Otherwise, inside a workspace: `notes/backlog.md` if `notes/` exists, else `docs/backlog.md` if `docs/` exists, else `backlog.md` at the workspace root.
3. If no workspace is open—or the user explicitly asks for an in-chat artifact—use the conversation artifact `backlog.md`.

## Format

```markdown
# Backlog

Tags: `[data]` ... · `[model]` ... · `[eval]` ... · `[docs]` ...

## Now

- [ ] `[area]` **Short imperative title** — One-line goal or concrete context.

## Next

- [ ] `[area]` `[auto]` **Self-contained item** — One-line goal.

## Later

- [ ] `[area]` **Polish or idea** — One-line goal. (blocked by: short prerequisite)

## Done

- [x] `[area]` **Finished item** — Outcome. (2026-12-11)
```

### Section rules

- **`## Now`:** Being worked on. Flag when it holds more than 3 items.
- **`## Next`:** Do soon. Default for new items.
- **`## Later`:** Low priority or blocked. Safe to skip.
- **`## Done`:** Finished, kept as a record. Newest first. Use `- [x]` and end the line with the completion date.

### The `[auto]` flag

Add `` `[auto]` `` after the area tag only when ALL hold:

- The spec is concrete: the item names the file(s) and the exact change.
- It touches one or two files.
- A command or visible check proves it worked.
- It needs no decision from the user (no "decide whether", no design choice).
- It is not blocked.

The user runs `/backlog-runner` to dispatch `[auto]` items to subagents (one branch per item, never a push to `main`). The coordinator moves an item to `## Done` after its branch merges. When unsure, leave the flag off.

### Item rules

- Keep every item to one line: ``- [ ] `[area]` `[auto]` **Title** — One-line goal.`` (`[auto]` is optional).
- Pick 3–6 short lowercase `[area]` tags per repo (e.g., `[data]`, `[eda]`, `[model]`, `[training]`, `[eval]`, `[docs]`, `[infra]`).
- Append `(blocked by: <short item>)` only when a real prerequisite exists.

## Steps

1. **Read first:** Open the resolved backlog file (or create it with the template above if missing). If an existing file uses `Critical / High / Medium / Low` or a flat `## Open` section, offer to migrate to `Now / Next / Later / Done` during triage (Critical and High go to Now or Next, Medium to Next, Low to Later).
2. **Apply the operation:**
   - **Add:** Place in `## Next` by default (`## Later` for speculative, low-priority or blocked ideas, `## Now` only when work starts immediately or the user asks). Add `[auto]` if it meets every condition above. Merge or sharpen an existing open item instead of duplicating it.
   - **List / triage:** Show `## Now` and `## Next` in full first, then `## Later` (filter by `[area]` or `[auto]` when asked). Mention `## Done` only when asked.
   - **Reprioritize:** Move items between `Now`, `Next` and `Later`.
   - **Complete:** Move the item to the top of `## Done`, tick it `[x]`, and add the outcome and date.
   - **Remove:** Delete the requested item only; leave all other items intact.
3. **Confirm concisely:** Reply in 1–2 lines naming what changed and linking to the backlog file.

## Parallel branches and worktrees

- Do not edit `backlog.md` inside parallel worker branches or worktrees (moving finished items to `## Done` causes merge conflicts).
- Have each worker report its completed item outcome and any new follow-ups in its final summary.
- Update `backlog.md` once from the coordinator on the target branch after merging worker branches.
