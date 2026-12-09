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

- [ ] `[area]` **Queued item** — One-line goal. (blocked by: short prerequisite)

## Later

- [ ] `[area]` **Future idea or polish** — One-line goal.

## Done

- [x] `[area]` **Completed title** — Brief outcome or commit/PR link.
```

### Tier rules

- **`## Now` (target ≤ 5 items):** Active focus or immediate blockers. Flag when adding a 6th item so something can move to `## Next`.
- **`## Next`:** Queued after `## Now`, or blocked on a `## Now` item.
- **`## Later`:** Good ideas, explorations, and low-urgency cleanup.
- **`## Done`:** Completed items with a brief outcome or commit/PR reference.

### Item rules

- Keep every item to one line: ``- [ ] `[area]` **Title** — One-line goal.``
- Pick 3–6 short lowercase `[area]` tags per repo (e.g., `[data]`, `[eda]`, `[model]`, `[training]`, `[eval]`, `[docs]`, `[infra]`).
- Append `(blocked by: <short item>)` only when a real prerequisite exists.

## Steps

1. **Read first:** Open the resolved backlog file (or create it with the template above if missing). If an existing file still uses a flat `## Open` section, keep adding to `## Open` for quick captures and offer to migrate to `Now / Next / Later` during triage.
2. **Apply the operation:**
   - **Add:** Place in `## Next` by default (`## Later` for speculative ideas; `## Now` only when urgent or requested). Merge or sharpen an existing open item instead of duplicating it.
   - **List / triage:** Show `## Now` in full first, then `## Next` and `## Later` (filter by `[area]` when asked).
   - **Reprioritize:** Move items between `## Now`, `## Next`, and `## Later`.
   - **Complete:** Move finished items to `## Done` as `- [x]` with a brief outcome.
   - **Remove:** Delete the requested item only; leave all other items intact.
3. **Confirm concisely:** Reply in 1–2 lines naming what changed and linking to the backlog file.

## Parallel branches and worktrees

- Do not edit `backlog.md` inside parallel worker branches or worktrees (moving items to `## Done` causes merge conflicts).
- Have each worker report its completed item outcome and any new follow-ups in its final summary.
- Update `backlog.md` once from the coordinator on the target branch after merging worker branches.
