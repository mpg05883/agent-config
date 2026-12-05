---
name: why
description: "Trace design rationale from commits, PR discussions, and decision records when asked why a design, tradeoff, or threshold was chosen. Use how for runtime behavior."
---

# Why

Answer from the written record, not by guessing from code. Use the code only to locate the relevant symbols, files, and historical names.

## Steps

1. **Locate the history** using cross-shell read-only commands:
   - File history: `git log --follow -n 20 -- <path>`
   - Symbol introduction or changes: `git log -S"<symbol>" -- <path>`
   - Function evolution: `git log -L :<function>:<path>`
   - Line provenance: `git blame -w -C -- <path>`
2. **Follow the discussion record.** Read the introducing commit and materially relevant later commits. For squash merges, extract the PR number from the commit subject and inspect the PR thread when a forge CLI is available (e.g., `gh pr view <number> --comments`). Check ADRs, issue threads, docs, and changelogs if the commit trail is thin.
3. **Report with evidence discipline:**
   - **Cited rationale:** Quote or paraphrase what authors actually wrote, citing commit SHAs, PR numbers, or doc paths.
   - **Inferences:** Label any conclusion you drew beyond the text explicitly as an **inference**.
   - **Gaps:** State clearly what the record does not answer.
