---
name: "github-paper-notes"
description: "Turn an empirical ML paper that releases models, datasets, or benchmarks into a concise markdown reference file (about 100 lines) that a coding agent reads as repo context when designing or running experiments."
---

# GitHub Paper Notes

Produce a markdown file that a coding agent can read in a few seconds and then use to write correct experiment code. The reader is a coding agent, mid-task, in a repo that builds on this paper. It does not need the paper's argument or story. It needs the facts it would otherwise have to guess: exact settings, exact formats, exact names, and the traps the authors found.

This is different from a reading summary (use the `first-pass` skill, if available). Do not summarize motivation, related work, or the narrative. Capture concrete technical and experimental details.

## Workflow

1. **Ask about focus first.** Before reading in depth, ask the user once whether there is a specific part of the paper the file should focus on or be limited to (for example: how the dataset was created, the model architecture, the tasks or evaluation, the training setup, or the results). Offer these as examples and make clear they can say "whole paper" or name something else. If they name a focus, cover only that in the file and drop the other template sections. If they say no preference, use the full template. Skip the question if they already stated a focus in the request. If running non-interactively and you cannot ask, assume the whole paper, state that assumption in one line, and proceed.
2. **Read the whole paper, appendices included.** Hyperparameter tables, dataset construction, prompt formats, and caveats usually live in the appendix. If a main-text sentence says "details in Appendix X", go read Appendix X before writing about it. This is the most common failure: leaving a placeholder like "format TBD" when the appendix specifies it. If an appendix or supplement is inaccessible in your environment, disclose that explicitly and mark affected fields `[unverified — appendix inaccessible]` rather than inferring or marking them `[not stated]`.
3. **Extract only what constrains an experiment.** Use the sections below as a checklist, narrowed to the user's chosen focus if they gave one. Skip any section the paper has nothing for rather than padding it.
4. **Write the file** using the template, then re-read it as the agent would: could it write the training config, the data loader, or the eval call from this alone? If not, a detail is missing.
5. **Deliver `<short-name>.md`** (lowercase, hyphenated, e.g. `hubble.md`). If the current platform supports creating a real downloadable file, attach it and provide the returned link (never invent a download link). Otherwise — or when downloads are unsupported — output the full Markdown in a fenced block using four backticks (```` ```` ````) or tildes (`~~~~`) so any inner code fences cannot break rendering, labeled with `<short-name>.md`. You may suggest `docs/papers/<short-name>.md` as its optional repo location. Do not modify a repository unless the user explicitly requests it, and do not commit unless asked.

## Template

~~~~markdown
# <Name> — Reference Notes

**Paper:** <arXiv/DOI link> (<month year>)
**Authors:** <short list>
**Code / models / data:** <links and Hugging Face IDs>

## What was released
Table of every model/dataset variant: size, data, conditions, anything that distinguishes runs.

## Setup and hyperparameters
Architecture, tokenizer, optimizer, LR schedule, batch size, sequence length, steps, precision, hardware and compute. Use a table. Exact values with units.

## Data / benchmark construction
What is in it, sizes, splits, sampling, preprocessing, insertion or filtering procedure, exact formats.

## Evaluation protocol
Metrics, prompt formats, shots, normalization, harness and version, how each task is scored.

## What this means for experiments
Ground-truth facts the design gives you (what is known, controlled, or labeled), stated as direct consequences.

## Results that constrain design
Only findings that change how to run or interpret an experiment. Include the numbers.

## Pitfalls and caveats
Anything the authors flag as invalid, confounded, saturated, or brittle, with where they say so.

## Key variables
| Variable | Values | Effect |
~~~~

Rename, merge, or drop sections to fit the paper. The template serves the content, not the reverse.

## Writing rules

- **Tables over prose** for anything enumerable (models, hyperparameters, datasets, metrics). Bullets for facts. Almost no paragraphs.
- **Exact numbers.** Copy values as the paper states them. Never round or reconstruct from memory.
- **Point to the source** for non-obvious details: "(App. B, Table 5)", "(Sec. 4)". The agent can look it up and the user can verify.
- **Flag uncertainty inline.** When the paper is ambiguous or contradictory, write `[unclear from paper]`. When an inspected section omits a value, write `[not stated]`. When an appendix or supplement could not be accessed, write `[unverified — appendix inaccessible]`. Always say what is missing. Never fill a gap with a plausible guess, and never leave an unexplained "TBD".
- **Paraphrase.** Do not paste long passages from the paper. Short factual phrases (names, metric definitions) are fine.
- **Length.** Aim for about 100 lines. A large hyperparameter table can justify more. If you need to cut, drop results before setup details, and narrative before everything.
- **Surface the gotchas.** Authors often note that a dataset is flawed, a metric saturates, or a result is format-specific. These save the most wasted experiments, so give them their own section and do not bury them.

## Scope

Meant for empirical papers that release models, datasets, or benchmarks. If the paper is a pure method, theory, or survey paper, say so and ask whether the user still wants a file. The template will fit poorly.

## Finishing

Provide the real download link to `<short-name>.md` if the host created one, or the full Markdown in a four-backtick / `~~~~` fenced block with that filename. List every `[unclear from paper]`, `[not stated]`, and `[unverified — appendix inaccessible]` flag with enough context for the user to identify what needs resolving. If there are no uncertainty flags, say so. Do not recap the contents.
