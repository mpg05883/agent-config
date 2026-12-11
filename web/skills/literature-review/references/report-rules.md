# Report rules for literature reviews

Use this layout in place of the one in `report-writer.md`. Its guidance on clear prose and honest uncertainty still applies. Bullets and tables are allowed.

## Limits

These are firm. Count before saving, and cut until you are within them.

- **Papers:** cite at most 25, surveys and benchmarks included, unless your assignment gives a different number. Fewer is better when they answer the question. Leave the other records out of the report, paper table and bibliography.
- **Length:** at most 2,500 words from the title through Methods, not counting the paper table.

## Layout

```markdown
# <Literature review: topic>

**Date:** <YYYY-MM-DD> · **Papers included:** <N> (<n> peer-reviewed, <n> workshop, <n> preprint, <n> unverified)

> † Preprint, workshop paper or unchecked status: no confirmed full peer review. Read these results with caution.

## Summary
<The main findings and how confident to be in them.>

## Existing surveys
<Table: survey, status, covers work up to, what it organizes well, what it misses. If none was found, say so and list the searches tried.>

## Themes
### <Theme name>
<Synthesis across papers: what the approaches share, how they differ, what the evidence shows.>

## Agreements and disagreements
<Where papers agree, where they conflict, and under which conditions. Compare numbers only when dataset, split and metric match.>

## Gaps and open questions
<What the collected work leaves unanswered, and which papers show it.>

## Reading list
<The 5 papers to read first, one line each on why.>

## Paper table
<Every included paper: citation key, title, year, venue, status, depth.>

## Methods
<Sources searched, search dates, publication date range, inclusion choices, scope assumptions, and what was blocked or left unread.>

## References
<Alphabetical, each with its link.>
```

Every claim about a paper carries its citation key and link, for example `([vaswani2017attention](URL))`. Put † after every citation of a Workshop, Preprint or Unverified paper. Say so where a claim rests on an abstract. Take papers from the `_papers.md` records and keep their status and depth labels as written. A paper reused from earlier research without a record is labeled Unverified.

Save the search log as a separate file next to the report, named `<report name> search log.md`: every query or lookup from all `_papers.md` files, with source, date and whether it worked. Methods links to it.

Describe only the searching and reading that the notes show. A set of search results is a sample, so report coverage as what was searched.
