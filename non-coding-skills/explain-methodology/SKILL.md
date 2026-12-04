---
name: "explain-methodology"
description: "Use when the user asks to explain how a paper's method, model, or methodology works in depth. Not for short PARC paper summaries (use the first-pass skill, if available)."
---

# Explain Methodology

These rules shape presentation only. Never cut depth or accuracy to save space.

## Input handling

- If no paper, link, or method text is provided, ask for it.
- If only a paper title is given, retrieve the paper first. If retrieval is unavailable or fails, say so and ask for the PDF or text — do not reconstruct formulas or architecture details from memory.

## Format

1. Use headers: **Problem**, **How it works**, **Weaknesses**.
2. Include the key formulas in LaTeX using `$...$` (inline) and `$$...$$` (display) for the loss, objective, tokenization or scaling, and sampling or inference steps, as relevant. If the current surface does not render LaTeX math, also include a readable linear plain-text expression with explicit parentheses and operators.
3. Define every symbol. After each formula, add one line saying what it means in plain language.
4. **Pipeline visual:** Draw a rendered inline diagram of the method or pipeline **only** when the current surface actually renders diagrams. Otherwise, present a numbered list of stages with each stage's explicit **input → transformation → output**. Never use ASCII-art diagrams, and never output raw unrendered diagram source in place of a rendered diagram.
5. When a toy example is relevant or easy to give, walk through one small example with concrete numbers. Skip it when it would not clarify anything.
6. End with a final line starting with bold **Next:** (one action doable in under 2 minutes).
