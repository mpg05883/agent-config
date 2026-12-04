---
name: "literature-search"
description: "Search academic literature across Semantic Scholar, arXiv, OpenAlex, and CrossRef. Returns a ranked results table plus detailed entries with BibTeX keys and preprint status. Use when the user needs to find papers, check related work, or build a bibliography."
---

# Literature Search

Search multiple academic databases to find relevant papers, deduplicate them, rank them transparently, and deliver a structured table plus BibTeX entries.

## Input

- **Search query:** The user's natural-language research query, plus any optional filters (year range, venue, minimum citations, peer-reviewed only).

## Execution Ladder (Pick the Richest Available Mode)

Use the highest rung supported by the current environment. **Every rung follows the exact same workflow, deduplication, ranking, and output contract.**

### Rung 1 — Bundled Local Scripts (when shell + Python + outbound network are available)
Resolve scripts relative to this skill's directory (`<SKILL_DIR>/scripts/`). Use `python` or `py`, whichever is installed. Pass `--year-range <START-END>` only when the user requests a date range (and state the range used). Pass `--api-key "$S2_API_KEY"` (POSIX) or `--api-key "$env:S2_API_KEY"` (PowerShell) only if a Semantic Scholar key is already set in the environment. JSONL files are an internal intermediate format for the scripts.

- **Semantic Scholar (primary — best for ML/AI, includes BibTeX):**
  `python <SKILL_DIR>/scripts/search_semantic_scholar.py --query "QUERY" --max-results 20 -o results_s2.jsonl`
  *(Optional flags: `--year-range START-END`, `--peer-reviewed-only`, `--top-conferences`, `--min-citations N`, `--venue NeurIPS ICML`)*
- **arXiv (latest preprints):**
  `python <SKILL_DIR>/scripts/search_arxiv.py --query "QUERY" --max-results 10 -o results_arxiv.jsonl`
- **OpenAlex (broadest coverage, free, no API key):**
  `python <SKILL_DIR>/scripts/search_openalex.py --query "QUERY" --max-results 20 --min-citations 5 -o results_openalex.jsonl`
- **CrossRef (DOI-based lookup, broadest type coverage):**
  `python <SKILL_DIR>/scripts/search_crossref.py --query "QUERY" --rows 10 --output results_crossref.jsonl`
- **Merge & Deduplicate:**
  `python <SKILL_DIR>/scripts/paper_db.py merge --inputs results_s2.jsonl results_arxiv.jsonl results_openalex.jsonl --output merged.jsonl`
- **Generate BibTeX:**
  `python <SKILL_DIR>/scripts/bibtex_manager.py --jsonl merged.jsonl --output references.bib`

### Rung 2 — Direct HTTPS APIs (when web/HTTP fetch is available without a local shell)
Query the public endpoints directly:
- Semantic Scholar: `https://api.semanticscholar.org/graph/v1/paper/search`
- arXiv: `https://export.arxiv.org/api/query`
- OpenAlex: `https://api.openalex.org/works?search=...`
- CrossRef: `https://api.crossref.org/works?query=...`

Extract: `title`, `authors`, `year`, `venue`, `abstract`, `citations`, `doi` / `arxiv_id`, `url`, and `bibtex` (when returned).

### Rung 3 — Web Search Only (when only a search tool is available)
Run targeted web searches (e.g., `site:arxiv.org`, `site:semanticscholar.org`, `site:openalex.org`, and venue proceedings) for each expanded query. Leave citation counts or BibTeX fields blank if they were not present on a retrieved page — **never estimate or reconstruct citations, authors, years, or BibTeX from memory**.

### If No Retrieval Tool Is Available
State that retrieval is unavailable in the current session, output the 2–4 expanded search queries the user should run, and mark the search incomplete. Never invent papers.

---

## Workflow (All Rungs)

1. Expand the user's query into **2–4 complementary search queries**.
2. Search **Semantic Scholar** (primary). If Semantic Scholar rate-limits (HTTP 429) or fails, continue with **OpenAlex**, then **CrossRef**, and note the fallback in the output.
3. Search **arXiv** for very recent preprints (< 3 months).
4. Optionally search **OpenAlex** (and **CrossRef** for DOI verification) for broader coverage.
5. **Merge and deduplicate** in this order: exact `DOI` → exact `arXiv ID` → normalized lowercase title.
6. **Rank** using fixed weights: `citations (0.3) + recency (0.3) + venue quality (0.2) + relevance (0.2)`:
   - Normalize each component to `[0, 1]` across the merged set (`log1p(citations)` min-max scaled, `recency = max(0, 1 - age_in_years / 5)`, `venue = 1.0 / 0.6 / 0.2` for Tier 1 / 2 / 3, `relevance` judged 0–1 against the query).
   - A missing component scores `0` and its table cell stays blank. Note `"citations as of <date>"` in the header.
7. **Build BibTeX strictly from retrieved fields.** If the source did not provide a BibTeX key, use `firstauthorYEARfirstword` and label assembled entries `assembled from retrieved fields`.

## Venue Quality Tiers (Default: ML/AI)

For non-ML fields, substitute the field's equivalent top venues and state that substitution in the output.

- **Tier 1:** NeurIPS, ICML, ICLR, ACL, EMNLP, NAACL, CVPR, ICCV, ECCV, KDD, AAAI, IJCAI, SIGIR, WWW
- **Tier 2:** AISTATS, UAI, COLT, COLING, EACL, WACV, JMLR, TACL
- **Tier 3:** Workshops, arXiv preprints — always mark with `(preprint)`

## Optional Local Feature: Download arXiv `.tex` Source

Only if the user explicitly asks for `.tex` source files **and** a local shell can write files:
`python <SKILL_DIR>/scripts/download_arxiv_source.py --title "Paper Title" --output-dir arxiv_papers/` *(or `--arxiv-id 1706.03762`)*

## Output Format

Present a ranked Markdown summary table (title, authors, year, venue + preprint status, citations, score, link) followed by detailed entries with BibTeX keys. State which execution rung, date range (if filtered), and citation date were used.
