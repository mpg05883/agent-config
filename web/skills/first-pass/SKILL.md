---
name: "first-pass"
description: "Generates a PARC (Problem, Approach, Results, Contributions) summary of a research paper. Use whenever the user shares a PDF, arXiv/DOI link, or pasted paper text and asks to summarize, read, or break it down (even casually, like 'what's this about' or 'parc'). For deep method-only explanations, use explain-methodology if available. Output: one TL;DR, four PARC cards (in a supported visual layout or structured Markdown), four summary bullets, and one follow-up line."
---

# First Pass — PARC Paper Summary

Generate a structured PARC summary for any research paper: concise, insight-driven, and rendered either in a native inline visual surface (when genuinely supported) or as clean structured Markdown. Both formats carry the exact same content and hierarchy.

**Visible output order (one rule):** Always deliver **TL;DR (once, first) → paper header + four PARC cards → four-bullet summary → one follow-up line**. Put everything in a single visible reply unless the platform's inline visual surface guarantees that exact order (for example, placing the TL;DR once at the top of the visual and not repeating it in the chat reply). Never rely on hidden progress text, and if ordering across surfaces is uncertain, use structured Markdown in one reply.

---

## Input handling

The user may provide the paper in any of these forms:
- **Uploaded PDF** — read it directly using the platform's file reading capability.
- **Pasted text** — use directly.
- **arXiv or DOI URL** — fetch the abstract page; if insufficient, fetch the HTML full text or PDF. If the link or PDF cannot be fetched or read in the current session, say so and ask the user to upload the PDF or paste the text. Do not summarize from the title or memory, and never label an abstract-only account a full-read summary.

Always extract: authors, institution, venue/date, and the arXiv ID or DOI if available.

---

## Reading depth: full read

This skill produces a **thorough** summary — read the abstract, introduction, methods, results, and conclusion. Don't skim; the goal is to accurately represent the paper's technical content.

Concretely, a full read extracts:
1. **Paper type** (theoretical / engineering / empirical) and subfield
2. **The problem** — the specific gap or failure mode the paper targets, named precisely
3. **The approach** — the full pipeline with named mechanisms, components, and design choices
4. **The results** — key numbers with comparison context; pick the most important 2–4, not every table row
5. **Contributions** — what the authors themselves claim, plus any theoretical results
6. **Future work / significance** — as the authors frame it, plus connections to adjacent work

---

## Tone and style

- **Audience:** ML researcher. Preserve technical jargon (SFT, PCA, KL divergence, etc.) but always pair non-obvious terms with a one-phrase intuition the first time they appear.
- **No verbatim copying.** Restate every claim in your own words. Never lift a sentence directly from the paper.
- **Toy examples inline.** When a claim is abstract or surprising, add a ≤2-sentence concrete illustration directly inside the card — e.g. "Think of it like…" or "In practice, this means…". Don't cluster examples in a separate section; weave them in. Skip toy examples where the text is already concrete (e.g. a result table).
- **Active voice, tight prose.** Prefer "They train a probe on layer 12 activations" over "A probe is trained on layer 12 activations by the authors."

---

## What goes in each card

### Card titles
Every card's title must be a **concise, informative headline** — not a generic label (illustrative examples):
- **P:** state the failure mode or gap, e.g. *"Single-scale pre-training ignores the multi-scale nature of time series"*
- **A:** name the method and its core mechanism, e.g. *"NoTS — autoregressive next-scale prediction over a smoothing hierarchy"*
- **R:** state the headline finding, e.g. *"Consistent gains across 22 real-world datasets and two synthetic benchmarks"*
- **C:** always use *"Why does this matter?"*

### P — Problem
- Opening sentence framing the gap, failure mode, or unmet need.
- **Research Question:** a single italicized sentence phrased as a question that the paper tries to answer (e.g. *"Can a model learn richer time series representations by predicting across scales rather than within a single scale?"*).
- 2–4 bullets, each **naming the specific failure mode in bold** (e.g. **artificial boundaries**, **implicit scale bias**) before explaining it.
- Inline toy example (blockquote in Markdown, callout in HTML) if the problem is abstract.
- Specific domain tags.

### A — Approach
- Name the method/system prominently in the opening sentence.
- Walk through the full pipeline with **descriptive step labels in bold** (e.g. **Degradation hierarchy →**, **Tokenization + causal masking →**). Use actual component names, not generic placeholders like "Step 1."
- For each step, include what it does *and* why — design rationale, not just description.
- Include specific technical details where they aid understanding (parameter counts, loss names, architectural choices).
- Inline toy example if a step is non-obvious.
- Specific technical keyword tags.

### R — Results
- Present 2–4 key numbers with comparison context above them (compact Markdown table, or result rows in HTML).
- After the numbers, add 1–2 sentences interpreting what the results *imply* — not just restating them. Include any notable secondary findings (e.g. frozen fine-tuning behavior, plug-in compatibility).

### C — Contributions
- Categorize under: **Conceptual**, **Theoretical**, **Methodological**, **Empirical**, **Future work** (use only the categories that apply; include Theoretical if the paper proves formal results).
- Each bullet = one concrete, transferable takeaway. Avoid vague claims like "advances the field."
- End with tags connecting the paper to adjacent work or open problems. If the paper connects directly to work the user already knows (illustrative example: cites EvalTree or extends prior work), call it out explicitly.

---

## Step 1 — TL;DR (visible, once, first)

Write a **TL;DR** — a single bolded sentence (≤35 words) capturing the paper's core contribution in plain language:

**TL;DR:** [One sentence — what they built/showed and why it matters, no jargon unless unavoidable.]

---

## Step 2 — PARC card output

Do **not** create a standalone file on disk unless the user asked for one.

- **Default (Canonical Structured Markdown):** Render the paper header (`Authors · Institution · Venue/arXiv ID · Date` and full title) followed by four clear sections (`P — Problem`, `A — Approach`, `R — Results`, `C — Contributions`) with headline titles, the italicized Research Question, bold failure modes/pipeline steps, a compact key-results table, blockquotes for toy examples, categorized contributions, and short text tags.
- **Optional Enhancement (Native Inline Visual):** Only if the current surface genuinely renders inline HTML/visual cards *and* preserves the Step 1 delivery order, you may render the header and 2×2 grid visually (stacking to 1 column on narrow screens). **Never** paste raw HTML or CSS into plain chat text where it displays as code, and **never** invent a tool named Canvas, Artifact, or widget if the platform does not provide one.

---

## Step 3 — Chat summary (always after the PARC cards)

Output exactly these four bullets in this order, each 1–2 plain-language sentences:

* **Core problem:** explain the core problem that motivated the paper
* **Key idea:** summarize the key idea in the authors' methodology
* **Headline result:** state the headline result of the authors' findings
* **Bigger significance:** describe the bigger significance of the authors' work

Do not add extra bullets or a closing paragraph before the follow-up line. End with one short, light follow-up line asking if the user has any questions or wants any terminology unpacked (not a bulleted list or multiple questions).

---

## Quality checklist (run mentally before outputting)

- [ ] Visible order is strictly `TL;DR (once) → paper header + 4 PARC cards → 4-bullet summary → 1 follow-up`
- [ ] Full paper was read (or inaccessible source was disclosed rather than faking a full read)
- [ ] No sentence is a verbatim lift from the paper
- [ ] Every non-obvious technical term has an inline intuition on first use
- [ ] Toy examples included inline wherever a claim is abstract, non-obvious, or surprising
- [ ] Result numbers include comparison context and 1–2 sentences of interpretation
- [ ] Tags are specific (e.g. "activation steering"), not generic (e.g. "deep learning")
- [ ] Contributions are concrete and categorized; no raw HTML/CSS dumped into plain chat
- [ ] Four summary bullets use exact labels, followed by one casual follow-up sentence

---

## Appendix — Optional HTML/CSS Reference (only when inline HTML renders)

Use `:root` CSS variables for all text, borders, badges, and tags (no hardcoded hex directly on elements) so light and dark modes stay readable:

```html
<style>
  :root {
    --bg: #ffffff; --card-bg: #ffffff; --border: #e0e0e5;
    --text-pri: #111111; --text-sec: #444444; --text-meta: #666666;
    --toy-bg: #f7f7f8; --toy-border: #d0d0d5; --toy-text: #555555;
    --p-bg: #eeedfe; --p-fg: #3c3489; --a-bg: #e1f5ee; --a-fg: #085041;
    --r-bg: #faeeda; --r-fg: #633806; --c-bg: #faece7; --c-fg: #712b13;
  }
  @media (prefers-color-scheme: dark) {
    :root {
      --bg: #1a1a1a; --card-bg: #252525; --border: #3a3a3a;
      --text-pri: #f0f0f0; --text-sec: #b0b0b0; --text-meta: #888888;
      --toy-bg: #2e2e2e; --toy-border: #4a4a4a; --toy-text: #999999;
      --p-bg: #2b2754; --p-fg: #cfcbfd; --a-bg: #12382e; --a-fg: #9ce6cf;
      --r-bg: #3d2c12; --r-fg: #f7d49c; --c-bg: #3f2118; --c-fg: #f5bfb0;
    }
  }
  body { background: var(--bg); color: var(--text-pri); margin: 0; font-family: system-ui, sans-serif; }
  .parc-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 16px; padding: 1rem 0; }
  .parc-card { background: var(--card-bg); border: 0.5px solid var(--border); border-radius: 10px; padding: 1.25rem; }
  .header-bar { display: flex; align-items: center; gap: 10px; margin-bottom: 14px; padding-bottom: 12px; border-bottom: 0.5px solid var(--border); }
  .badge { width: 34px; height: 34px; border-radius: 8px; display: flex; align-items: center; justify-content: center; font-weight: 600; flex-shrink: 0; }
  .badge-p { background: var(--p-bg); color: var(--p-fg); }
  .badge-a { background: var(--a-bg); color: var(--a-fg); }
  .badge-r { background: var(--r-bg); color: var(--r-fg); }
  .badge-c { background: var(--c-bg); color: var(--c-fg); }
  .parc-body { font-size: 14px; line-height: 1.6; color: var(--text-sec); }
  .parc-body strong { color: var(--text-pri); }
  .toy-example { background: var(--toy-bg); border-left: 2px solid var(--toy-border); padding: 8px 10px; margin-top: 10px; font-size: 13px; color: var(--toy-text); font-style: italic; }
  .result-row { display: flex; justify-content: space-between; padding: 5px 0; border-bottom: 0.5px solid var(--border); font-size: 13px; }
  .tag { display: inline-block; font-size: 12px; padding: 2px 10px; border-radius: 20px; margin: 4px 4px 0 0; }
</style>
<!-- Repeat .parc-card for P, A, R, C using badge-p / badge-a / badge-r / badge-c and the content spec above -->
```
