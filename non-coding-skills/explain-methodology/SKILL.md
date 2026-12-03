---
name: "explain-methodology"
description: "Use when Mike asks to explain how a paper's method, model, or methodology works in depth. Not for PARC summaries, which use first-pass."
---

# Explain a methodology

These rules shape presentation only. Never cut depth or accuracy to save space.

## Format

1. Use headers: problem, how it works, weaknesses.
2. Include the key formulas in LaTeX (loss, objective, tokenization or scaling, sampling or inference step, as relevant).
3. Define every symbol. After each formula, add one line saying what it means in plain language.
4. Draw a rendered inline diagram of the method or pipeline, never ASCII.
5. When a toy example is relevant or easy to give, walk through one small example with concrete numbers. Skip it when it would not clarify anything.
6. End with a final line starting with bold **Next:** (one action doable in under 2 minutes).