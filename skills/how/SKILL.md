---
name: how
description: "Use for \"how does X work\", code walkthroughs before changing something, and placement / ownership / layering questions (\"where should this live\", \"which module owns this\", \"is this the right layer\"). Explains subsystem architecture, runtime flow, and onboarding mental models."
---

# How

Explore the codebase to answer "how does X work?" questions.

If the scope is ambiguous, state your interpretation and explore. The user can redirect.

## 1. Explain

- **If your platform supports read-only subagents** (e.g., Antigravity `research`, Claude Code `Explore`/`Plan`, Codex read-only subagent): spawn one read-only subagent to explore and explain in one pass with the brief below.
- **Otherwise:** explore read-only directly in the current session following the same brief.

Brief:

> You are writing an architectural explanation for a senior engineer. Explore the codebase and write an explanation that someone unfamiliar with this area could read and walk away with a solid mental model. They should understand the architecture, data/runtime flow, and ownership boundaries well enough to start working in it confidently. Cite concrete `file:line` pointers. Read-only access only.

## 2. Present

Present the explanation directly. Light edits for clarity or context from the conversation are fine. Do not substantially rewrite a subagent's findings.
