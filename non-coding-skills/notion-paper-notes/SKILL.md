---
name: "notion-paper-notes"
description: "Fill a Notion page you link with a summary of a research paper (PDF or arXiv HTML link), matching the format and style of your existing notes. Works across several databases and learns each one's style over time."
---

# Notion paper notes

Fill a Notion page the user created with a summary of a paper, so it looks like the user wrote it. The user's existing notes in that page's database are the style guide. The skill learns from them, saves what it learned in a Notion page it creates itself (the style guide), and from then on works from that page. The user never has to write or create the style guide.

The user keeps papers in more than one database, and each database can have its own format. The style is therefore learned and stored per database.

## Inputs

1. **Paper** (required), in one of two forms:
   - An attached PDF.
   - An arXiv link. Prefer the HTML version, `https://arxiv.org/html/<id>`. If the user gives an `/abs/` or `/pdf/` link, derive the id and try the HTML URL first. Fetch and read the whole paper using your web-fetching tool (reading in chunks if needed on long pages). If the HTML version does not exist (older papers), fall back to the PDF link. If that also fails, ask for the PDF.
   - Read the full paper before writing. Notes built from the abstract miss the setup, numbers, and limitations the user's notes usually carry.
2. **Target page link** (required): the Notion page to fill. If the user did not give one, ask once. Never create a page on your own.

No database link is needed. The database is the target page's parent, so any database works. The only case that needs a question is a target page that is not in a database (see Edge cases).

## Phase check (do this first)

1. Fetch the target page in Notion (e.g. `notion-fetch`) and find its parent database (name and data source ID).
2. Search Notion (e.g. `notion-search`) for a page titled **"Paper Notes Style Guide"** (or legacy **"Paper Notes Style Guide (Claude)"** — reuse whichever already exists).
3. Pick a phase **for this database**:

| Situation | Phase |
|---|---|
| No guide page found | **Learning, first run**: create the guide at the end of this run. |
| Guide found, no section for this database | **Learning, new database**: see "New database" below. |
| Section found, `status: learning` | **Learning**: re-sample this database. |
| Section found, `status: steady` | **Steady**: write from the section. Do not sample the database unless a refresh trigger fires. |

Refresh triggers (steady phase, per database): the user says "refresh my style" or similar, `notes_since_refresh` reaches 5, or the schema fetch fails. A refresh runs the same sampling as the learning phase.

**New database**: copy the most recently used database's section as a starting draft, so the first note is not a blank guess. Then sample the new database as in the learning phase and let what you find override the draft. Mark the new section `status: learning`.

## Workflow

### 1. Open the target page
Use the `notion-fetch` result from the phase check. Note its current content. If the page already has content beyond an empty template, ask whether to replace it, append below it, or stop. Keep any template headings or blocks the user put there unless they say otherwise, since they are the user's choice of structure for this paper.

### 2. Fetch the live schema (every run, if the page is in a database)
Call `notion-fetch` on the database. Record property names, types, and the current options of every select, multi-select, and status property. Options change, so the guide never replaces this call.

### 3. Learn the style (learning phase or refresh only)
- Query the database with `notion-query-data-sources`, newest first. Fetch 3 to 5 pages with `notion-fetch`. Exclude the target page. Prefer recent, fully filled-in notes over stubs.
- Include every note listed under "Generated notes" in this database's section, and give those the **most weight**. The user's edits to an assistant-written note show exactly what they want changed. Compare each such note with the section's skeleton and voice rules, and look for what the user added, cut, or reworded.
- Extract a style profile:
  - Property values: which are always filled, and how (authors as text, venue and year as tags, status, paper link).
  - Page skeleton: heading names, levels, order.
  - Block types: bullets vs prose, toggles, callouts, tables, equations, emoji, bold.
  - Length per section and overall.
  - Voice: person, terseness, how critiques are phrased.
  - Recurring elements: TL;DR line, open questions, relevance to the user's work.
- If exemplars disagree, follow the newest ones and the majority.

### 4. Write the note
Fill each section of the skeleton from the paper. Rules:
- Report only what the paper states. Do not invent numbers, baselines, or claims. Mark anything unclear.
- Keep the specifics the user's notes keep (datasets, metrics, key numbers). Drop what they drop.
- For personal sections ("my thoughts", "relevance to my work"), write a short draft labeled as a draft. Do not fabricate the user's opinions.
- Apply the guide's "Standing rules (all databases)" and the database section's rules.

### 5. Fill the target page
Call `notion-update-page` on the target page.
- Set properties (if the page is in a database) and write the body.
- Reuse existing option values for select, multi-select, and status properties. Add a new option only if nothing fits, and say so in the report.
- Leave a property blank if the user's notes usually leave it blank, you do not know the value, or the user already filled it on the target page. Do not overwrite values the user set.
- Put the paper link where the user's notes put it.
- If the target page is not in a database, fill the body only.

### 6. Check
`notion-fetch` the target page again. Confirm properties are set, headings match the skeleton, and nothing shows as raw markdown. Fix with `notion-update-page`.

### 7. Save what was learned
Create or update the style guide page (format below).
- No guide yet: create it as a standalone private page with `notion-create-pages` and no database parent. It must not be inside a paper database, or it would show up as a paper note. Tell the user it exists and that they can leave it alone.
- Create or update this database's section. Add the target page's URL to its "Generated notes". Increment `notes_since_refresh`, or reset it to 0 after a refresh.
- Promote this database's `status` from `learning` to `steady` when its `notes_generated` reaches 3 **and** the last learning run found no material differences between the section and the user's newest notes. If the user's edits still change the section, stay in `learning`.
- Only update the sections for databases used in this run.

### 8. Report (short)
- Link to the filled page.
- One line on the style cues matched, and which database's style was used.
- Gaps: unclear info, a new tag option created, sections left for the user.
- Phase for this database: "Still learning this database, N of 3" or "Style saved for this database. No database link needed."

## Style guide page format

Title: `Paper Notes Style Guide` (if a legacy `Paper Notes Style Guide (Claude)` page already exists, keep using it). Created and edited by the assistant. The user may edit it, and edits win. Keep each database section under about 40 lines. Layout:

```
## Standing rules (all databases)
Corrections the user made that apply everywhere (dated, one line each).

## Database: <name>
data_source_id: <id>
database_url: <url>
status: learning | steady
notes_generated: N
notes_since_refresh: N
Properties: per property, how it is filled (source, format, example).
Skeleton: headings in order, with what goes under each and typical length.
Voice and formatting: bullets or prose, bold usage, toggles, equations, critique phrasing.
Rules for this database: corrections that apply only here.
Exemplar notes: 2 or 3 links to the user's best notes, for refreshes.
Generated notes: links to pages the assistant filled, newest last.

## Database: <next name>
(same fields)
```

## Learning from corrections

When the user asks for a change after seeing the page:
- Apply it to the same page with `notion-update-page`. Do not create a duplicate.
- If the request is general ("always", "I prefer", "from now on", or the same correction a second time), save it and say so in one line. Put it under "Standing rules (all databases)" if it is about voice or content, or under the database's own rules if it is about that database's layout or properties. If it only concerns this paper, do not save it.
- If the user says the whole format is wrong, set that database's `status: learning` and refresh it.

## Edge cases

- **Target page is not in a database**: fill the body only. Use the style of the database section the user names, or the most recently used one, and say which. If no section exists yet, ask the user which database's notes to learn from (a link or name), once.
- **Fewer than 3 usable notes in the database**: use what exists, say the profile is thin, and stay in `learning`.
- **Empty database and no other section to copy**: ask whether to use a default skeleton (TL;DR, Problem, Approach, Results, Limitations, Takeaways) or to point to another database.
- **Target page link missing or not accessible**: ask for it again. Do not fall back to creating a new page.
- **Same paper already summarized in another page of the database**: mention the existing page in the report and still fill the target page.
- **Guide page deleted or not found by search**: start again as the first run.
- **Several guide pages found**: use the most recently edited and mention the duplicate.

## Why this approach

The user decides where each note lives by creating the page, so the skill fills that page and never creates one. Each database gets its own learned style because notes in different databases can look different, and the target page's parent identifies the database without any extra input. A Notion style guide is readable and editable by the user, and works from any device and session. Weighting the user's edits to earlier assistant-written notes teaches the style faster than the original notes alone.