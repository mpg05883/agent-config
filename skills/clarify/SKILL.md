---
name: clarify
description: Clarify what a specific term, concept, phrase, or snippet means in plain language. Use for /clarify or questions like "What does X mean?" or "Can you explain what X means?" (for single-concept meaning, distinct from /bro for simplifying a prior message and /teach for full-system walkthroughs).
---

Explain what a specific term, concept, phrase, or snippet (`X`) means in plain language.

## Steps

1. **Define**: Open with a single plain-English sentence stating what `X` is and what it does.
2. **Ground**: When `X` appears in the current conversation, file, or codebase, tie the meaning directly to that usage (with a `file:line` pointer when relevant). Skip this step for general questions.
3. **Illustrate**: When `X` is abstract or technical, add one tiny concrete example (a short snippet or `input -> output` pair).
4. **Contrast**: When `X` is commonly confused with a neighboring concept, add one bullet naming the neighbor and the exact difference.

## Scope & style

- **Read-only**: Inspect files only if needed to ground `X`, and respond with an explanation only (leave all files untouched).
- **Formatting**: Follow `AGENTS.md` scannable formatting — short bullets with bold lead-ins, leading directly with the definition and ending once `X` is clear.
