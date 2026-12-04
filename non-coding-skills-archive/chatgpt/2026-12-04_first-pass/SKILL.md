---
name: first-pass
description: Create structured, evidence-grounded first-pass summaries of academic research papers, including preprints and scholarly surveys. Use only when the user supplies or identifies a research paper and asks for an overview or summary of the paper. Produce a TL;DR, a PARC summary, four key takeaways, and a section-by-section summary with inline paper citations.
---

Use this workflow only for an overview or summary of an identified academic research paper.


# First-Pass Summary

Read the paper closely and produce a layered summary that is useful both for rapid triage and careful study. Favor precise synthesis over paraphrase.

## Inspect the paper

1. Read the complete main text before drafting. Inspect tables, figures, captions, equations, and footnotes when they materially affect the claims.
2. Identify the abstract, introduction, conclusion or discussion, section hierarchy, PDF page numbers, and printed page labels when available.
3. Exclude acknowledgments, references, and appendices from the section-by-section summary unless the user explicitly requests them. Use appendix content only when needed to resolve an ambiguity, and disclose that use.
4. If text extraction, scans, missing pages, or malformed headings prevent reliable coverage, state the limitation briefly rather than guessing.

## Maintain evidence discipline

- Attribute proposals, interpretations, and reported outcomes to the authors. Do not present a paper's claims as independently verified facts.
- Preserve important qualifiers, experimental scope, baselines, datasets, metrics, and uncertainty. Do not inflate causal or general claims.
- Distinguish a measured result from an author-stated conclusion.
- Use exact numbers only after verifying them in the paper. Include only numbers that help explain the headline finding.
- Do not invent missing motivations, methods, results, contributions, section content, or citations.

## Cite inline

Support substantive claims with compact citations to the uploaded paper.

- Prefer `(Section 3.2, p. 6)` when both the section and page are known.
- Use `(Section 3.2)` or `(p. 6)` when only one locator is reliable.
- Use the paper's printed page number when visible. If it differs from the PDF viewer page and confusion is likely, write `PDF p. 8`.
- Place citations immediately after the supported claim. A citation may support multiple adjacent sentences only when its scope is unambiguous.
- Never cite the references section as evidence for the paper's own claim.

## Produce the response in this order

### TL;DR

Write one compact paragraph, normally 2–4 sentences. State the problem, central idea, main result, and why the work matters. Optimize for a reader deciding whether to read the paper.

### PARC summary

Base this section only on the abstract, introduction, and conclusion or discussion, even when more detail appears elsewhere. Write four labeled bullets:

- **Problem:** Explain the gap, limitation, or question motivating the work.
- **Approach:** Explain the proposed solution at the level supported by these three source regions.
- **Results:** Report the principal findings stated in these regions, including a key quantitative result when informative.
- **Contributions:** Synthesize what the authors claim the work newly provides.

Cite every bullet. If one component is not stated in the abstract, introduction, or conclusion, say so instead of importing it from another section.

### Four key takeaways

Write exactly four bullets in this exact conceptual order:

- **Core problem:** The central motivation.
- **Key methodological idea:** The defining idea behind the approach, not an inventory of components.
- **Headline result:** The most decision-relevant empirical or theoretical finding.
- **Bigger significance:** What the work changes, enables, or suggests beyond the immediate experiment, without overstating it.

Keep each bullet to one or two sentences and cite it inline.

### Section-by-section summary

Follow the paper's original main-text hierarchy and preserve its section and subsection titles. For each section or subsection:

- Give the most important takeaway first.
- Use 1–3 concise bullets by default.
- Expand only when the content is technically central, unusually dense, or contains multiple distinct findings.
- Explain the purpose of the section, the key reasoning or mechanism, and the conclusion reached. Do not merely restate sentences in order.
- Mention crucial equations, algorithms, figures, tables, datasets, ablations, or limitations when they change understanding of the paper.
- Avoid repeating points already explained unless the later section adds a new role, detail, or result.
- Cite each bullet or tightly connected group of bullets.

Summarize a section directly when it has no subsections. When it has subsections, give a brief section-level synthesis only if it adds useful orientation, then summarize each subsection.

## Adapt to the paper

- For theoretical work, emphasize assumptions, statements of results, proof strategy, and implications rather than reproducing proofs line by line.
- For empirical work, emphasize experimental design, comparisons, metrics, major results, ablations, and stated limitations.
- For survey or position papers, adapt "Approach" and "Results" to the paper's organizing framework, analysis, or thesis while retaining the PARC labels.
- Preserve the default structure unless the user explicitly asks for a different length, emphasis, or format.

## End with a follow-up

End every completed paper summary with this exact standalone question:

> Is there anything that needs to be clarified, or anything you want me to unpack or expand on?
