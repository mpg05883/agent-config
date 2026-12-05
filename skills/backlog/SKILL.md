---
name: backlog
description: Manage a lightweight Markdown task backlog. Use when the user asks to add, list, triage, or complete backlog items, or capture deferred follow-ups.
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

## Open

- [ ] **Short imperative title** — One-line goal or concrete context.

## Done

- [x] **Completed title** — Brief outcome or commit/PR link.
```

## Steps

1. **Read first:** Open the resolved backlog file (or create it with the template above if missing).
2. **Apply the operation:**
   - **Add:** Append each new item under `## Open` with a bold title and one-line goal. If an item overlaps an existing open item, merge or sharpen the existing line instead of duplicating it.
   - **List / triage:** Show open items (grouped by priority only when asked).
   - **Complete:** Move finished items to `## Done` as `- [x]` with a brief outcome.
   - **Remove:** Delete the requested item only; leave all other items intact.
3. **Confirm concisely:** Reply in 1–2 lines naming what changed and linking to the backlog file.
