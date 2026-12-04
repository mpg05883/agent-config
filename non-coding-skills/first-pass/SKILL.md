---
name: "first-pass"
description: "Generates a PARC (Problem, Approach, Results, Contributions) summary of a research paper. ALWAYS use this skill when: (1) a PDF is uploaded alongside any request to summarize, explain, or read a paper — even casual phrasing like \"what's this about\", \"write a parc summary\", \"summarize this\", \"give me a summary\", or just \"parc\"; (2) an arXiv or DOI link is shared with similar intent; (3) the user pastes paper text and asks for a summary or breakdown. Do not wait for the user to say \"PARC\" explicitly — a PDF plus any summary-like request is sufficient to trigger this skill. Output is a TL;DR, a rendered inline 2×2 PARC card grid, and a brief four-bullet chat summary."
---

# PARC Summary Skill

Generate a structured PARC summary for any research paper: concise, insight-driven, and rendered as a polished 2×2 card grid using available native inline visual capabilities (or as structured Markdown when no suitable inline visual surface is available). Always prefer a rich inline visual (HTML widget, Canvas, or Artifact) over Markdown whenever supported.

The user must end up seeing three things, in this order: the TL;DR, the PARC cards, and the chat summary. Follow the sections below **in order**.

**Important — visible output order:** deliver the TL;DR exactly once before the cards, then the four-bullet summary. Choose a delivery method that preserves this visible order. Do not rely on progress text that the interface may hide or summarize.

---

## Input handling

The user may provide the paper in any of these forms:
- **Uploaded PDF** — read it directly using your platform's PDF/file reading capability
- **Pasted text** — use directly
- **arXiv or DOI URL** — fetch the abstract page; if insufficient, fetch the HTML full text or PDF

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
- **Toy examples and significance inline.** When a claim is abstract or surprising, add a ≤2-sentence concrete illustration directly in the card — e.g. "Think of it like…" or "In practice, this means…". Don't cluster examples in a separate section; weave them in.
- **Active voice, tight prose.** Prefer "They train a probe on layer 12 activations" over "A probe is trained on layer 12 activations by the authors."

---

## What goes in each card

### Card titles (`parc-title` in the optional HTML reference)
Every card's title should be a **concise, informative headline** — not a generic label. It should tell the reader something real:
- P: state the failure mode or gap, e.g. *"Single-scale pre-training ignores the multi-scale nature of time series"*
- A: name the method and its core mechanism, e.g. *"NoTS — autoregressive next-scale prediction over a smoothing hierarchy"*
- R: state the headline finding, e.g. *"Consistent gains across 22 real-world datasets and two synthetic benchmarks"*
- C: always use *"Why does this matter?"*

### P — Problem
- What gap, failure mode, or unmet need does the paper address?
- After the opening sentence, include a **Research Question** line: a single italicized sentence phrased as a question that the paper is trying to answer (e.g. *"Can a model learn richer time series representations by predicting across scales rather than within a single scale?"*). Use an italicized Research Question line in the chosen output format. In HTML, this can be `<p class="rq">🔍 <em>[Research question?]</em></p>`.
- 2–4 bullets, each **naming the specific failure mode in bold** (e.g. **artificial boundaries**, **implicit scale bias**) before explaining it. This makes the card scannable at a glance.
- Add tags for the application domains this problem affects.
- Inline toy example if the problem is abstract.

### A — Approach
- Name the method/system prominently in the opening sentence.
- Walk through the full pipeline with **descriptive step labels in bold** (e.g. **Degradation hierarchy →**, **Tokenization + causal masking →**). Use the actual names of components, not generic placeholders like "Step 1."
- For each step, include what it does *and* why — design rationale, not just description.
- Include specific technical details where they aid understanding (parameter counts, loss names, architectural choices).
- Add keyword tags for the core technical ideas.

### R — Results
- Present 2–4 key numbers with comparison context above them. Use native result rows, `result-row` divs when rendering HTML, or a compact table in structured Markdown.
- After the numbers, add 1–2 sentences interpreting what the results *imply* — not just restating them. Include any notable secondary findings (e.g. frozen fine-tuning behavior, plug-in compatibility).

### C — Contributions
- Categorize under: **Conceptual**, **Theoretical**, **Methodological**, **Empirical**, **Future work** (use only the categories that apply; include Theoretical if the paper proves formal results).
- Each bullet = one concrete, transferable takeaway. Avoid vague claims like "advances the field."
- End with tags connecting the paper to adjacent work or open problems.
- If the paper has a direct relationship to work the user is familiar with (e.g. cites EvalTree, extends prior work), call it out explicitly in a tag or note.

---

## Step 1 — TL;DR (must be visible to the user, and must come first)

Write a **TL;DR** — a single bolded sentence (≤35 words) that captures the paper's core contribution in plain language. Format it like:

**TL;DR:** [One sentence — what they built/showed and why it matters, no jargon unless unavoidable.]

Think of it as the answer to "what's this paper about?" if someone asked in a hallway.

**How to deliver it so the user actually sees it:**
- If a native inline visual appears before the final reply, include the TL;DR once at the top of that visual, above the paper header and cards. Alternatively, send it through a user-facing message capability before the visual only when that capability guarantees visible placement. Do not repeat it in the final reply.
- If the interface can place the visual within the final reply, put the TL;DR first, then the visual cards, then the four-bullet summary in that reply.
- If neither approach guarantees the order, use structured Markdown in one final reply: TL;DR first, then paper header and four PARC sections, then the four-bullet summary.

The TL;DR must appear exactly once in the delivered summary, always before the cards. Do not put it for the first time in a final reply that appears after an already-rendered visual.

---

## Step 2 — Visual PARC card output

After Step 1: do **not** create a standalone file on disk unless the user asked for one. Prefer a rich inline visual (HTML widget, Canvas, or Artifact) over Markdown whenever supported. Use the platform's available native inline visual capabilities to render the paper header and 2×2 PARC grid. Inspect the available tools and follow their supported rendering format rather than assuming a particular product or tool name. Preserve the visible delivery order from Step 1.

- **Native inline visual available:** adapt the card design to that surface. Use HTML only if the surface supports it. Load any required visual module using the available tool's instructions.
- **No suitable inline visual or ordered delivery available:** render the same four cards (`P — Problem`, `A — Approach`, `R — Results`, `C — Contributions`) as four structured Markdown sections with headline titles, the italicized Research Question, bold failure modes/pipeline steps, a compact key-results table, toy examples as blockquotes, and categorized contributions. Include the paper header before the sections. Render tags as short text labels.

The HTML/CSS below is an **optional design reference**, not a required rendering technology. For an HTML-capable surface, adapt it into a single visual containing the paper header and all four cards. If Step 1 places the TL;DR inside the visual, prepend it once above the header. For other native surfaces or Markdown, preserve the content and hierarchy without emitting unsupported HTML or CSS.

```html
<style>
  /* ── Light mode (default) ── */
  :root {
    --bg:          #ffffff;
    --card-bg:     #ffffff;
    --border:      #e0e0e5;
    --text-pri:    #111111;
    --text-sec:    #444444;
    --text-meta:   #666666;
    --toy-bg:      #f7f7f8;
    --toy-border:  #d0d0d5;
    --toy-text:    #555555;
  }
  /* ── Dark mode ── */
  @media (prefers-color-scheme: dark) {
    :root {
      --bg:          #1a1a1a;
      --card-bg:     #252525;
      --border:      #3a3a3a;
      --text-pri:    #f0f0f0;
      --text-sec:    #b0b0b0;
      --text-meta:   #888888;
      --toy-bg:      #2e2e2e;
      --toy-border:  #4a4a4a;
      --toy-text:    #999999;
    }
  }
  body { background: var(--bg); margin: 0; }
  .parc-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; padding: 1rem 0; }
  .parc-card { background: var(--card-bg); border: 0.5px solid var(--border); border-radius: 10px; padding: 1.25rem; }
  .parc-label { font-size: 11px; font-weight: 500; letter-spacing: 0.08em; text-transform: uppercase; margin-bottom: 6px; }
  .parc-title { font-size: 16px; font-weight: 500; margin-bottom: 12px; color: var(--text-pri); }
  .parc-body { font-size: 14px; line-height: 1.65; color: var(--text-sec); }
  .parc-body ul { margin: 8px 0 0 0; padding-left: 18px; }
  .parc-body li { margin-bottom: 6px; }
  .parc-body strong { color: var(--text-pri); }
  .tag { display: inline-block; font-size: 12px; font-weight: 500; padding: 2px 10px; border-radius: 20px; margin-right: 4px; margin-bottom: 4px; }
  .tag-purple { background: #EEEDFE; color: #3C3489; }
  .tag-teal   { background: #E1F5EE; color: #085041; }
  .tag-amber  { background: #FAEEDA; color: #633806; }
  .tag-coral  { background: #FAECE7; color: #712B13; }
  .header-bar { display: flex; align-items: center; gap: 10px; margin-bottom: 20px; padding-bottom: 16px; border-bottom: 0.5px solid var(--border); }
  .letter-badge { width: 36px; height: 36px; border-radius: 8px; display: flex; align-items: center; justify-content: center; font-size: 17px; font-weight: 500; flex-shrink: 0; }
  .result-row { display: flex; justify-content: space-between; align-items: baseline; padding: 5px 0; border-bottom: 0.5px solid var(--border); font-size: 13px; color: var(--text-sec); }
  .result-row:last-child { border-bottom: none; }
  .num { font-weight: 500; font-size: 15px; color: var(--text-pri); }
  .toy-example { background: var(--toy-bg); border-left: 2px solid var(--toy-border); border-radius: 4px; padding: 8px 10px; margin-top: 10px; font-size: 13px; color: var(--toy-text); font-style: italic; }
  .rq { font-size: 13px; color: var(--text-meta); margin: 8px 0 10px 0; }
  .meta { font-size: 13px; color: var(--text-meta); margin: 0 0 4px 0; }
  .paper-title { font-size: 19px; font-weight: 500; margin: 0; color: var(--text-pri); }
  .result-context { margin-bottom: 10px; font-size: 13px; color: var(--text-meta); }
  .result-interp { margin-top: 12px; font-size: 13px; color: var(--text-meta); }
</style>

<!-- Paper header -->
<div style="padding: 0.5rem 0 1.5rem;">
  <p class="meta">[Authors] · [Institution] · [Venue/arXiv ID] · [Date]</p>
  <p class="paper-title">[Full Paper Title]</p>
</div>

<div class="parc-grid">

  <!-- P card: purple -->
  <div class="parc-card">
    <div class="header-bar">
      <div class="letter-badge" style="background:#EEEDFE; color:#3C3489;">P</div>
      <div>
        <div class="parc-label" style="color:#534AB7;">Problem</div>
        <div class="parc-title" style="margin-bottom:0;">[One-line framing of the gap]</div>
      </div>
    </div>
    <div class="parc-body">
      [Opening sentence framing the gap]
      <p class="rq">🔍 <em>[Research question the paper is trying to answer?]</em></p>
      <ul>
        <li>[Specific limitation 1]</li>
        <li>[Specific limitation 2]</li>
        <li>[Specific limitation 3]</li>
      </ul>
      <!-- Optional toy example -->
      <div class="toy-example">💡 [Concrete scenario illustrating why this matters]</div>
      <div style="margin-top:12px;">
        <span class="tag tag-purple">[domain tag]</span>
      </div>
    </div>
  </div>

  <!-- A card: teal -->
  <div class="parc-card">
    <div class="header-bar">
      <div class="letter-badge" style="background:#E1F5EE; color:#085041;">A</div>
      <div>
        <div class="parc-label" style="color:#0F6E56;">Approach</div>
        <div class="parc-title" style="margin-bottom:0;">[Method name or one-line description]</div>
      </div>
    </div>
    <div class="parc-body">
      <strong>[System name]</strong> [one sentence overview]:
      <ul>
        <li><strong>[Step 1] →</strong> [what happens + why]</li>
        <li><strong>[Step 2] →</strong> [what happens + why]</li>
        <li><strong>[Step 3] →</strong> [what happens + why]</li>
      </ul>
      <!-- Optional toy example -->
      <div class="toy-example">💡 [Analogy or concrete instantiation of the pipeline]</div>
      <div style="margin-top:12px;">
        <span class="tag tag-teal">[technical tag]</span>
      </div>
    </div>
  </div>

  <!-- R card: amber -->
  <div class="parc-card">
    <div class="header-bar">
      <div class="letter-badge" style="background:#FAEEDA; color:#633806;">R</div>
      <div>
        <div class="parc-label" style="color:#854F0B;">Results</div>
        <div class="parc-title" style="margin-bottom:0;">[Headline finding]</div>
      </div>
    </div>
    <div class="parc-body">
      <div class="result-context">[Comparison context, e.g. "vs. random baseline (Pass@1)"]</div>
      <div class="result-row"><span>[Metric / benchmark]</span><span class="num">[+X%]</span></div>
      <div class="result-row"><span>[Metric / benchmark]</span><span class="num">[value]</span></div>
      <div class="result-interp">[1–2 sentences interpreting what the numbers imply — not just restating them]</div>
    </div>
  </div>

  <!-- C card: coral -->
  <div class="parc-card">
    <div class="header-bar">
      <div class="letter-badge" style="background:#FAECE7; color:#712B13;">C</div>
      <div>
        <div class="parc-label" style="color:#993C1D;">Contributions</div>
        <div class="parc-title" style="margin-bottom:0;">Why does this matter?</div>
      </div>
    </div>
    <div class="parc-body">
      <ul>
        <li><strong>Conceptual:</strong> [transferable insight]</li>
        <li><strong>Methodological:</strong> [reusable technique]</li>
        <li><strong>Empirical:</strong> [key empirical finding]</li>
        <li><strong>Future:</strong> [open question or next step]</li>
      </ul>
      <div style="margin-top:12px;">
        <span class="tag tag-coral">[related work tag]</span>
      </div>
    </div>
  </div>

</div>
```

When rendering HTML, the CSS above uses `prefers-color-scheme` to define explicit light and dark palettes via `:root` CSS variables. Do not use hardcoded hex colors like `#111` or `#666` directly on text — always reference `var(--text-pri)`, `var(--text-sec)`, etc. so the widget adapts automatically to the user's system theme. For other native visual surfaces, use their supported theme-aware styling. This CSS requirement does not apply to Markdown.

### Toy example block
Use a toy example (with 💡 prefix) whenever a claim would benefit from grounding. Use a native callout, the `.toy-example` div for HTML, or a blockquote for Markdown:
- The problem is abstract ("distributional skew hides model weaknesses") → give a concrete model/benchmark scenario
- The approach has a non-obvious step → give an analogy
- A result is surprising → explain what you'd have expected and why this deviates

Don't add toy examples where the text is already concrete (e.g. a result table).

---

## Step 3 — Chat summary (always produce after the PARC cards)

Place the chat summary after the PARC cards. For a separately rendered inline visual, put the four bullets in the final reply after that visual, without repeating the TL;DR. For a visual embedded in the final reply or the Markdown fallback, use one final reply ordered as TL;DR, paper header and cards, then summary. Use exactly these four bullets in this order, each with the bold label shown:

* **Core problem:** explain the core problem that motivated the paper
* **Key idea:** summarize the key idea in the authors' methodology
* **Headline result:** state the headline result of the authors' findings
* **Bigger significance:** describe the bigger significance of the authors' work

Keep each bullet to one or two sentences in plain language — this is the "elevator pitch" version for quick orientation. Always include all four bullets, and don't add extra bullets or a closing paragraph before the follow-up line.

After the summary, always end with a single follow-up line asking if the user has any questions or wants any terminology explained. Keep it light — one short, open invitation like "Any questions, or anything here you'd like me to unpack?" Do not use multiple questions or a bulleted list.

---

## Quality checklist (run mentally before outputting)

- [ ] TL;DR is guaranteed visible before the cards: at the top of the visual, through a guaranteed visible message before it, or first in a final reply containing the cards — never only in hidden progress text
- [ ] TL;DR appears exactly once in what the user sees
- [ ] No sentence is a verbatim lift from the paper
- [ ] Every non-obvious technical term has an inline intuition on first use
- [ ] At least one toy example exists (either P or A card, whichever needs it more)
- [ ] Result numbers use native result rows, `result-row` divs (HTML), or a compact table (Markdown fallback), with comparison context
- [ ] Tags are specific (e.g. "activation steering") not generic (e.g. "deep learning")
- [ ] The C card has concrete takeaways, not vague gestures at impact
- [ ] If using HTML, text CSS uses `var(--text-pri)` / `var(--text-sec)` etc., never hardcoded dark hex values. Other native visuals use supported theme-aware styling. Markdown needs no CSS
- [ ] Cards prefer a rich inline visual (HTML widget, Canvas, or Artifact) over Markdown whenever supported, falling back to clean structured Markdown only if unavailable or unable to preserve output order
- [ ] A chat summary follows the cards, using the four required bullets (Core problem / Key idea / Headline result / Bigger significance)
- [ ] Response ends with a single casual follow-up invitation