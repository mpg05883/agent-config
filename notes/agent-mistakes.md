# Agent mistakes

Running log of things agents did wrong, or that I didn't like, across all repos. Add rows with `/mistake`.

"Rule or skill involved" says which `AGENTS.md` rule, skill, or doc the agent followed or should have followed. `none` means no rule covers it, which marks a gap.

Review when tuning instructions. Three rows naming the same rule means change that rule. A cluster of `none` rows means add a rule or a hook. A row that keeps repeating in one repo is a cue to run `/correct` there.

| Date | Repo | What the agent did | What I wanted | Rule or skill involved |
| --- | --- | --- | --- | --- |
| 2026-12-10 | mtbench-resubmission | Ran the full suite (about 1,000 tests, ~100 s) after a change confined to `experiments/`. | Scoped tests plus the baseline comparison. | none (gap). `docs/testing.md` "What to test" was empty. Rule added 2026-12-11. |
| 2026-12-11 | .agents | Reported `AGENTS.md` line count (73 lines, 9,532 bytes) with no verdict, twice. | A verdict on whether the size is small, normal, or large. | `AGENTS.md` rule 9. Rule tightened 2026-12-11 to name quick lookups. |
| 2026-12-11 | .agents | Offered the reply trigger "do 5" (a backlog list number), but the work was edits to two files, so the trigger did not show the scope. | A reply trigger that names the action, such as "edit both files". | none (gap). Rule 3 asks for a short reply trigger but does not say it must show the scope. |
| 2026-12-11 | .agents | Announced it was adding a Side chats rule to `AGENTS.md` without showing the text or asking whether it belonged in `AGENTS.md` or memory. | Show the exact text and ask which location first, since the rule grants permission. | none (gap). Rule 13 says to apply small edits without waiting but does not say to ask where a new rule belongs. |
| 2026-12-11 | mtbench-resubmission | During a prompt audit, said `scripts/` held only `.gitkeep` after a top-level glob, then built a finding on it. The directory has 15 tracked scripts in subfolders. | Claims of absence checked with `git ls-files` or a recursive listing before they go in a report. | none (gap). `verification-before-completion` covers done claims, not factual claims about repo state. |
| 2026-12-11 | mtbench-resubmission | Stated how the Stop hook behaves (when it fires, that it is model-judged, where hooks live) as fact without checking. | Claims that are false get caught: state a fact only with its source, and label the rest as inferred. | none (gap). The Stop hook and `verification-before-completion` gate completion claims only. |
| 2026-12-12 | ai-best-practices | Wrapped a plain number as `$0.01$` in a chat reply, and it showed as raw text in the app (likely read as a price). | Numbers and math that display correctly; this one "wasn't rendered using LaTeX". | Global `CLAUDE.md` output style rule 8 (LaTeX for math), which does not say plain numbers stay plain. |
