---
name: "notion-paper-notes"
description: "Fill a Notion page the user links with a summary of a research paper (PDF or arXiv link), matching the format and style of their existing notes. Works across multiple databases and learns each database's style over time."
---

# Notion Paper Notes

Fill a Notion page the user created with a summary of a paper, so it looks like the user wrote it. The user's existing notes in that page's database are the style guide. The skill learns from them, saves what it learned in a standalone Notion page it creates itself (the style guide), and from then on works from that page. The user never has to write or create the style guide.

The user keeps papers in more than one database, and each database can have its own format. The style is therefore learned and stored per database.

## Notion Operations (Capability Map)

Use whatever Notion integration, connector, or toolset the current platform exposes for these abstract operations:
- **Read page:** fetch a page's properties, parent relationship, and body.
- **Search Notion:** search pages by title.
- **Read database schema:** fetch a database/data source's property names, types, and select/status options.
- **Query database:** list pages in a database, newest first.
- **Update page:** set properties and write native blocks to an existing page.
- **Create standalone page:** create a private page outside any database (used **only** for the style guide).

*(For example, Notion MCP connectors expose these as `notion-fetch`, `notion-search`, `notion-query-data-sources`, `notion-update-page`, and `notion-create-pages`.)*

### Fallback When Notion Access Is Unavailable
- **No Notion connector / read-only session:** Do **not** claim the page was updated and do **not** create a local style file. Output the prepared note body in Markdown plus a property list headed **`NOT saved to Notion`**, state that style-guide updates were skipped, and ask for 1–2 example notes only if the user wants the handoff style-matched.
- **Read works, write does not:** Follow the same `NOT saved to Notion` handoff and also include the pending style-guide update text, clearly labeled `pending`.

## Inputs

1. **Paper** (required), in one of two forms:
   - An attached PDF.
   - An arXiv link. Prefer the HTML version, `https://arxiv.org/html/<id>`. If the user gives an `/abs/` or `/pdf/` link, derive the ID and try the HTML URL first using the platform's web-fetching capability (reading in chunks if needed on long pages). If the HTML version does not exist or cannot be fetched, fall back to the PDF link; if that also fails, ask the user for the PDF or text.
   - Read the full paper before writing. Notes built from the abstract miss the setup, numbers, and limitations the user's notes usually carry.
2. **Target page link** (required): the Notion page to fill. If the user did not give one, ask once. **Never create a paper-note target page on your own.** Creating the separate standalone style-guide page is the only exception (when Notion write access exists).

No database link is needed. The parent database is resolved from the target page's parent relationship, so any database works. The only case that needs a question is a target page that is not in a database (see Edge cases).

## Phase check (do this first)

1. **Read the target page** in Notion and resolve its parent database name and parent ID (store whichever identifier the connector returns — `database_id` or `data_source_id`).
2. **Search Notion** for a page titled **"Paper Notes Style Guide"**.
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
Use the read-page result from the phase check. Note its current content. If the page already has content beyond an empty template, ask whether to replace it, append below it, or stop (if running non-interactively and unable to ask, default to append and state that assumption — never overwrite existing body content unprompted). Keep any template headings or blocks the user put there unless they say otherwise.

### 2. Read the live schema (every run, if the page is in a database)
Read the parent database's live schema. Record property names, types, and the current options of every select, multi-select, and status property. Options change, so the guide never replaces this call.

### 3. Learn the style (learning phase or refresh only)
- **Query the database** newest first and **read 3 to 5 pages**. Exclude the target page. Prefer recent, fully filled-in notes over stubs.
- Include every note listed under "Generated notes" in this database's section, and give **identifiable user edits** (additions, cuts, or rewordings compared to the section's skeleton and voice rules) the **most weight**. Do not treat unchanged assistant-generated prose as confirmed user preference.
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
**Update the target page** in Notion:
- Set properties (if the page is in a database) and write the body using native Notion blocks.
- Reuse existing option values for select, multi-select, and status properties. Add a new option only if nothing fits, and say so in the report.
- Leave a property blank if the user's notes usually leave it blank, you do not know the value, or the user already filled it on the target page. Do not overwrite values the user set.
- Put the paper link where the user's notes put it.
- If the target page is not in a database, fill the body only.

### 6. Check
**Read the target page** again. Confirm properties are set, headings match the skeleton, and content rendered as formatted native blocks rather than a raw Markdown blob. Fix any issues with an update call, and note any block types (such as toggles, callouts, or tables) that the connector had to flatten.

### 7. Save what was learned
Create or update the style guide page (format below):
- No guide yet: create it as a standalone page outside any database so it does not show up as a paper note. Call it "private" only if the connector confirms private access. Tell the user it exists and that they can leave it alone.
- Create or update this database's section. Add the target page's URL to its "Generated notes". Increment `notes_since_refresh`, or reset it to 0 after a refresh.
- Promote this database's `status` from `learning` to `steady` when its `notes_generated` reaches 3 **and** the last learning run found no material differences between the section and the user's newest notes. If the user's edits still change the section, stay in `learning`.
- Only update the sections for databases used in this run.

### 8. Report (short)
- Link to the filled page.
- One line on the style cues matched, and which database's style was used.
- Gaps: unclear info, a new tag option created, flattened block types, or sections left for the user.
- Phase for this database: "Still learning this database, N of 3" or "Style saved for this database. No database link needed."

## Style guide page format

Title: `Paper Notes Style Guide`. Created and edited by the assistant. The user may edit it, and user edits win. Keep each database section under about 40 lines. Layout:

```
## Standing rules (all databases)
Corrections the user made that apply everywhere (dated, one line each).

## Database: <name>
parent_id: <database_id or data_source_id>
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
- Apply it to the same page with an update call. Do not create a duplicate.
- If the request is general ("always", "I prefer", "from now on", or the same correction a second time), save it and say so in one line. Put it under "Standing rules (all databases)" if it is about voice or content, or under the database's own rules if it is about that database's layout or properties. If it only concerns this paper, do not save it.
- If the user says the whole format is wrong, set that database's `status: learning` and refresh it.

## Edge cases

- **Target page is not in a database**: fill the body only. Use the style of the database section the user names, or the most recently used one, and say which. If no section exists yet, ask the user which database's notes to learn from (a link or name), once.
- **Fewer than 3 usable notes in the database**: use what exists, say the profile is thin, and stay in `learning`.
- **Empty database and no other section to copy**: ask whether to use a default skeleton (TL;DR, Problem, Approach, Results, Limitations, Takeaways) or to point to another database.
- **Target page link missing or not accessible**: ask for it again. Do not fall back to creating a new paper-note page.
- **Same paper already summarized in another page of the database**: mention the existing page in the report and still fill the target page.
- **Guide page deleted or not found by search**: start again as the first run.
- **Several guide pages found**: use the most recently edited and mention the duplicate.

## Why this approach

The user decides where each paper note lives by creating the target page, so the skill fills that page and never creates paper-note pages on its own (only the standalone style-guide page is created automatically). Each database gets its own learned style because notes in different databases can look different, and the target page's parent identifies the database without any extra input. A Notion style guide is readable and editable by the user, and works from any device, model, and session. Weighting identifiable user edits to earlier assistant-written notes teaches the style faster than the original notes alone.
