---
name: summarize-experiment
description: Summarize a finished ML experiment or EDA into a factual, paper-oriented note under notes/paper/. Use when the user asks to summarize, write up or record a completed experiment's methods and findings for the paper.
category: Understand and catch up
---

# Summarize Experiment

One experiment in, one note out: factual notes the user writes the paper from, not paper prose. Run it only when the user asks.

Read the repo's instructions first; they own its experiment layout, status tracking and notes folder.

## 1. Gate

- **Finished:** the repo's status record says completed. With no status record, ask the user to confirm. Otherwise stop and report the status.
- **Review:** find the newest `post-run` review of this experiment that has a `receipt.json`, under `experiments/<experiment-folder-name>/results/reviews/*/*/` in the main checkout (the first entry of `git worktree list`). Older records may still be under `experiment-reviews/<experiment-folder-name>/*/` in the git common dir and its `worktrees/*/`.
  - Verdict `BLOCKED`: stop and report the High and Critical findings.
  - `READY` or `CAVEATS`: record the verdict and reviewed commit, and carry every caveat into Limits. If results or code changed after that commit, say the review predates them.
  - No receipt: continue, and label the note `Unreviewed`.

## 2. Read

The experiment README, its approved plan and amendments, result tables, figures and run metadata, and the review report. In a linked worktree, results may live in the main checkout.

Check whether the data or code the experiment measured has changed since its run (data docs, later commits). If it has, open the note with a warning that says which build the numbers describe.

## 3. Verify

Trace every number that goes into the note to a result file, by reading the file or recomputing from it. A README is a claim, not evidence. Check how each headline result was produced, and say so where a status or label was set by hand rather than computed.

- Mismatch in a fact the note uses: report both values in the note and to the user. Leave the sources as they are.
- No result file holds it: mark it `(unverified, from <source>)`.

## 4. Write

Save to `notes/paper/<experiment-folder-name>.md`; if the repo has no `notes/paper/`, ask where. If the note already exists, read it and ask before replacing it.

Pick the template from what the README and plan say was done: **experiment** (tests a hypothesis, method or baseline) or **EDA** (describes data). If unclear, ask. A mixed study uses the closer one plus the missing section.

| Experiment | EDA |
| --- | --- |
| **Question**: question and hypothesis | **Purpose**: what data was examined and why |
| **Methods**: data, splits, method, baselines, metrics, hardware | **Scope**: data version, row counts, filters, checks run |
| **Findings**: claims, each with a number and source file | **Observations**: each with count out of total and source file |
| **Interpretation**: whether the hypothesis held | **Implications**: for the dataset or later experiments |
| **Limits**: caveats and open items | **Limits**: what was not checked, sampling limits |

Both end with:

- **Paper use**: candidate tables, figures and target section.
- **Provenance**: commit, data revision, seeds, result paths, review status. Write `none recorded` for any that is missing.

Keep it short (under about 1,000 words): the 3 to 5 findings that would change what the paper says, with links to the full report for the rest.

**Figures:** embed each figure that supports a finding directly under it. Copy it from the experiment's `results/figures/` to `notes/paper/figures/<experiment-folder-name>/`, one folder per note, and link the copy: `![what it shows](figures/<experiment-folder-name>/<file>.png)`. Open each figure before captioning it, and flag any value in it that disagrees with the text. When replacing a note, refresh its copies. Record the source folder under Provenance.

EDA notes state what was observed; label any explanation the data did not test as `untested`. Experiment notes claim only what was compared.

## Done

The note exists, every number in it has a source or an `unverified` mark, every image link resolves to a copy in the note's figure folder, and the reply names the note's path, its review status and any mismatches.
