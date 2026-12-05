---
name: teach
description: "Explain a system or change plainly by combining how it works with why it was built that way, using progressive diagrams."
disable-model-invocation: true
---

# Teach

Explain what a system or change is, how it works, and why it is built that way in one plain account tailored to the user's pace. The goal is understanding, not changing code.

## Steps

1. **Scope to the reader.** Infer what they need to walk away understanding from why they are asking (changing, reviewing, debugging, or onboarding) and skip what they plainly already know.
2. **Gather mechanism and rationale.** Combine `how` (runtime behavior and ownership) and `why` (recorded commits, PRs, and tradeoffs). Run both read-only in parallel when supported, otherwise sequentially. Keep `why`'s confidence and inference labels intact.
3. **Explain concretely.** Start with a plain definition of what the thing is, tie it to the specific code in front of you, and walk through the concrete mechanism (what happens step by step) rather than listing functions as a dry reference.
4. **Build up visuals progressively.** For systems with 3+ moving parts where progression clarifies the mental model, draw a short series of diagrams where each redraw adds one part instead of dumping one dense diagram at the end. Default to Mermaid for flows and architecture; use an image-generation tool or rendered SVG/PNG for spatial layouts when the runtime supports it.
5. **Keep it direct.** State points plainly with no quizzes, no pacing theater, and no filler framing labels ("TL;DR", "key insight"). Follow `AGENTS.md` formatting rules (headers, scannable bullets, em dashes).
6. **End cleanly.** Finish with one concrete next action or a short reply trigger (e.g., reply `"deeper"` to trace a specific thread) rather than a generic closer.
