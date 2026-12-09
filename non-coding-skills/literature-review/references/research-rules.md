# Research rules for literature reviews

## Where to search

| Need | Source |
|---|---|
| Recent preprints | `http://export.arxiv.org/api/query?search_query=all:%22<phrase>%22&max_results=20` |
| References and citing papers | `https://api.semanticscholar.org/graph/v1/paper/arXiv:<id>/citations?fields=title,year,venue,externalIds,citationCount&limit=100` (swap `citations` for `references`, or `arXiv:<id>` for `DOI:<doi>`) |
| Submission and decision status | `https://api2.openreview.net/notes/search?term=<title>` |
| Everything else | Web search, then the publisher or proceedings page (NeurIPS proceedings, PMLR, ACL Anthology, CVF Open Access, journal sites) |

These services rate-limit or block automated requests at times. Semantic Scholar's keyword search often returns 429, and OpenReview's web pages and DBLP can return a bot-check page with status 200. Treat a blocked page as no data: move to another source and record the gap.

## How many papers

Record at most 6 papers, or 5 if you are the survey scout, unless your assignment gives a different number. Pick the ones a reader most needs: foundational work, the strongest evidence, the important recent results and any credible disagreement.

## Citation chasing

For the 2 or 3 most central papers in your theme, go through both their references and the papers citing them. Use what you find to improve your picks, within the paper limit. A heavily cited paper has more than one page of results: add `&offset=100`, then `200`, and log how far you got.

## Peer-review status

Preprints and unverified papers are welcome, because the field moves faster than peer review. The label tells the reader how much caution to apply. Spend one lookup per paper on status, then label it and move on.

Give every paper one label, with the URL that shows it (for Unverified, the paper's own link):

- **Peer-reviewed:** accepted to a main conference track or a journal.
- **Workshop:** accepted at a workshop, even when it appears on OpenReview or in a proceedings volume.
- **Preprint:** you looked for a published version and found only a preprint. Note a rejected or withdrawn submission.
- **Unverified:** you could not check.

Evidence is the venue's own record: its proceedings or journal page, or the OpenReview record belonging to that venue. In OpenReview API results, read `content.venue.value` on the record whose `content.venueid.value` is the venue (for example `ICLR 2024 spotlight` under `ICLR.cc/2024/Conference`). "Submitted to" and "Withdrawn" are not acceptance. Records whose venue ID starts with `dblp.org` are imports, and `CoRR` there means arXiv.

A venue name from anywhere else (search metadata, an author's own listing) is a lead to follow, and stays **Unverified** until the venue's record confirms it.

## Reading depth

Label each paper **full text** or **abstract only**. For central papers read the body at `https://arxiv.org/html/<id>` or `https://arxiv.org/pdf/<id>`. The `/abs/` page is abstract only. If a long page is cut off, say which sections you read. Take numbers, limitations and method details only from text you actually read, and mark each cited finding in your notes `(full text)` or `(abstract)`.

## Results and comparisons

For each reported number record the dataset, split, metric and baseline. Mark numbers as comparable only when dataset, split and metric all match.

## Budget

You may use up to 20 tool calls. When they run short, finish the records you have and label the rest **Unverified**.

## Output

Write your notes as `researcher.md` describes. Also write a second file beside them, with the same name plus `_papers` (`<notes name>_papers.md`), with one record per paper:

```markdown
## <Exact title>
- Authors: <as listed on the source page>
- Year: <of the published version, if there is one>
- Venue:
- Status: <label> ([evidence](URL))
- Link:
- Depth: full text | abstract only
- Type: survey | benchmark | method | analysis | position
- Summary: <problem, approach, main result, limitation>
- Found by: <query, or "cited by / cites <paper>">
```

End that file with a `## Search log` section: every query or lookup, the source, the date, and whether it worked.
