---
name: "literature-review"
description: "Use when the user asks for a literature review or related-work survey of a research topic, especially in machine learning. Not for reading a single paper."
---

# Literature Review

Run the `deep-research` skill with the changes below. Load it first. Where this file and `deep-research` conflict, this file wins. Everything else, including its titles, folders and delivery steps, stays as written there.

## Scope

Settle these from the request. Ask only about a gap that would change which papers get found, and state every assumption in the report's Methods section.

- **Question:** the topic, plus any task, data type, method family or application that bounds it.
- **Time window:** if unstated, no start date for surveys and foundational work, with emphasis on the last 3 years for everything else.
- **Purpose:** related work for a paper, choosing baselines, finding open problems, or getting oriented.
- **Size:** the limits in the rule files apply unless the user asks for a different total number of papers. Put that total in the stage 4 prompt. If it is above 25, also tell each stage 2 researcher to record up to a quarter of it, plus two.

## Stages

These replace the research and report steps of `deep-research`. Run them in order, each as foreground subagents, and start a stage when the one before has returned. `{skill}` is the absolute path of this skill's folder. You pass file paths and leave the rule files for the subagents to read.

1. **Survey scout.** One researcher. Objective: find existing surveys, reviews and benchmark papers on the question. Ask it to return in its reply the notes path, the taxonomy those works use and the last date the newest good one covers. Done when it returns those, or reports that no survey was found.
2. **Theme researchers.** In parallel, one per theme or method family, at most 4, taken from the scout's taxonomy (or your own split if there is none). Give each the scout's notes path and cutoff date, to cover newer work as well as the key work before it. Done when every researcher has saved its notes and paper records.
3. **Gap round (at most once).** Only for a missing theme, or a key paper that several others cite and nobody covered. Done when those researchers return.
4. **Report writer.** One subagent writes the report, bibliography and search log. Done when all three files exist.
5. **Citation checker.** One fresh subagent that did no research or writing. Prompt: the report path, the `.bib` path, the notes folder and the line below. Done when the report has a Verification section.

Stages 1 to 3 use the `deep-research` researcher prompt, plus this last line:

> Then read {skill}/references/research-rules.md. It overrides researcher.md where they conflict.

Stage 4 uses the `deep-research` writer prompt, plus this last line:

> Then read {skill}/references/report-rules.md. It overrides report-writer.md where they conflict. Save the bibliography next to the report with the extension .bib, following {skill}/references/bibtex.md.

Stage 5:

> Read {skill}/references/check-rules.md and follow it.

Deliver after stage 5. Send or copy the `.bib` and search log files the same way as the report, and say in your summary what the checker could not verify.

## Without `deep-research`

If `deep-research` or a subagent tool is unavailable, say so. Do the stages yourself in order, reading each file in `references/` as you reach its stage. Skip its mentions of `researcher.md` and `report-writer.md`: keep notes with a source link on every claim. Tell the user the citation check was not independent.
