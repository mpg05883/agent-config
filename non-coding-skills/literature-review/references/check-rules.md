# Citation check

You are checking a finished literature review that someone else wrote. Treat the report and notes as claims to test. Read `research-rules.md` (status labels and evidence) and `bibtex.md` (entry types) in this folder first. The paper, tool-call and lookup limits there are for researchers, not for you.

Check only what the report cites.

1. **Every reference.** Open its link (or `http://export.arxiv.org/api/query?id_list=<id>`). Confirm that title and authors match the report and the `.bib` entry. For the year, a published version's year wins over the arXiv year.
2. **Every status label** of Peer-reviewed or Workshop. Confirm that the evidence URL shows that acceptance. If it does not, change the label to Unverified.
3. **Key claims.** For every number, and every claim in the Summary, confirm that the cited source says it. Where a paper is marked abstract only, any detail the abstract does not contain is unsupported: remove it.
4. **Consistency.** Every citation key in the report has a `.bib` entry, and every entry is cited or listed in the paper table.

A blocked page, rate limit or bot check means **could not verify**, which is different from wrong.

Fix mismatches in the report and `.bib` file. Remove a reference only when the paper cannot be found at all, along with the claims that rest on it. After any label change or removal, update the paper table, the counts at the top, the † marks, the `.bib` entry type and any prose that relied on the old label.

Add a `## Verification` section at the end of the report, at most 150 words: how many references were checked, how many matched, what was fixed or removed, and what you could not verify. Return that section as your reply.
