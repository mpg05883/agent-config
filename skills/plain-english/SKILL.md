---
name: plain-english
description: Explain a report, section, tab, analysis, or code module in plain English. Use for /plain-english or requests to "walk me through X in plain English" or "explain X in plain English" (for multi-part walkthroughs, distinct from /clarify for a single term).
---

Walk the user through a target artifact, section, tab, analysis, or code module (`X`) in plain English from top to bottom.

## Steps

1. **Inspect the source**: Read `X` directly before writing. For rendered HTML reports, large outputs, or multi-tab artifacts, extract the exact target section's headings, tables, figures, and footnotes (plus underlying CSV/JSON tables when a figure's values aren't in the text) so every number and claim is verified against the file.
2. **Follow the source's structure**: Mirror `X`'s natural top-to-bottom order using numbered headings. Account for every substantive section, table, or figure in `X` (group minor reference tables into one compact bullet).
3. **Explain each part in plain language**:
   - Open non-obvious sections or methods with the **core question** it answers, then walk through the logic in short steps.
   - Translate technical, statistical, or domain jargon **inline** the first time it appears (e.g., *oktas* — eighths of the sky covered by clouds; *ACF(1)* — hour-to-hour persistence).
   - Anchor every claim with **concrete numbers** (counts, rates, ranges, sample sizes) directly from the source.
   - State **what the evidence shows and its caveats** — call out edge cases, missingness, confounders, sanity checks, and what a check does *not* prove.
4. **Close with the takeaway**: End with a 1–2 sentence **bottom line** when `X` supports a decision or has a main finding. If `X` is one tab or section of a larger artifact, offer to walk through the next one.

## Scope & style

- **Read-only**: Inspect files only to ground the walkthrough; leave all files untouched.
- **Scannable**: Use bold lead-ins, short bullets, and compact Markdown tables where comparing rows is clearer than prose. Link referenced files with clickable `file://` links.
