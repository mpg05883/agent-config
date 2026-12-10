---
name: experiment-report-html
description: Build or refine self-contained experiment HTML reports with plain-language toy examples, real single-instance data cards, and inline figures. Use when rendering experiment findings, error analyses, audits, or provenance reports to HTML.
---

# Experiment Report HTML

Build a single self-contained HTML report (`results/<name>.html`) so a collaborator can inspect findings, figures, and concrete data examples offline in a browser without guesswork.

## Page Architecture

- **Single self-contained file:** Inline all CSS, JS, and base64-encoded PNG/SVG plots so the HTML renders offline with zero external dependencies.
- **Navigation and theming:** Include sticky category tabs (starting with `Overview`), a light/dark theme toggle, and clean status/severity badges where applicable.
- **Plain-language labels everywhere:** Use human-readable legends and titles (`Input + Output Windows` / `Output Window Only`, `Winter (Dec–Feb)` instead of `DJF`, `5 distinct lengths` instead of `5 distinct`).

## Finding Cards

Structure each finding card with:
1. **Header:** Explicit title, status/severity badge, and headline metric or count.
2. **Summary:** 1–3 concise sentences stating the empirical finding and exact denominator.
3. **`TOY EXAMPLE` box:** A single concrete moment or number spelled out in plain English so the mechanism is unmistakable at a glance.
   - Ground time/timezone mismatches in one exact timestamp with both clocks shown (e.g., `8:30 AM PST (UTC-8)` stored as naive `16:30` UTC and misread as `4:30 PM`).
   - Reserve hypotheticals strictly for the `TOY EXAMPLE` box.
4. **Collapsible `<details>` supporting examples:** Concrete real-data evidence (tables, full text excerpts, or JSON schemas) and, for code findings, highlighted `<pre class="src">` verbatim snippets with exact file paths and line numbers.

## Real-Data Example Rules

Every supporting example inside `<details>` comes from real data (never fabricated rows):

- **Header and caption:** Print `Instance: <relative file path> (row <N> / <id>)` and a one-sentence caption telling the reader what to look for.
- **Single-instance context:** Show 1 concrete instance (or 2 when contrasting two distinct mechanisms) with a tight 5–10 row window before, at, and after the event rather than broad multi-row dumps.
- **Self-explanatory tables:**
  - Name both the field and its unit/role in headers (`timestamp (grid UTC)`, `real_timestamp (trade UTC)`, `expected_5min_grid_utc`, `raw_price`, `adjusted_price`, `ratio`).
  - Place directly compared columns side by side.
  - Split composite values into separate columns (e.g., `pct_change` and `label` instead of `(+2% ~ +4%)`).
  - Keep only columns that advance the point; omit redundant diff or derived columns.
  - Add a leading `mark` column (`BAD`, `INFO`, or blank) to highlight key rows.
- **Full text excerpts:** For text, article, or narrative findings, pick 1–2 clear instances and show the complete readable text inside `<pre>` instead of truncated fragments.
- **JSON schema blocks:** For missing-field or structural findings, render a `<pre>` JSON object with actual keys and `["..."]` for array values so present and absent fields stand out immediately.

## Review & Delivery (Plannotator)

After generating or updating the HTML report, always open it for interactive markup using the `plannotator` skill:

1. **Launch Plannotator annotate:**
   - If the HTML file is `<= 2 MB`, run `plannotator annotate "<abs-path-to-report.html>"` (in the background so it stays live until the user submits feedback or closes the tab).
   - If the HTML file exceeds Plannotator's 2 MB single-file cap, serve its directory on a free loopback port and run `plannotator annotate http://localhost:<PORT>/<report>.html` in live-app mode.
2. **Surface a clickable live link:** Read the session URL printed by Plannotator (`http://localhost:<PORT>`) and always include it as a clickable link in your reply to the user (alongside the local file path).

## Completion Criteria

1. The report runner exits `0` offline and writes the self-contained HTML file alongside structured JSON/CSV outputs.
2. Every finding card has both a single-moment `TOY EXAMPLE` and a real-data `<details>` example (or verbatim code snippet for code findings) following the rules above.
3. Lint, format, and unit tests pass on the report code and rendering helpers.
4. The rendered HTML report is launched in `plannotator annotate` and its clickable live `http://localhost:<PORT>` link is shared with the user.
