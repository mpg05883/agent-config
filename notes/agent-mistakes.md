# Agent mistakes

Running log of things agents did wrong, or that I didn't like, across all repos. Add rows with `/mistake`.

"Rule or skill involved" says which `AGENTS.md` rule, skill, or doc the agent followed or should have followed. `none` means no rule covers it, which marks a gap.

Review when tuning instructions. Three rows naming the same rule means change that rule. A cluster of `none` rows means add a rule or a hook. A row that keeps repeating in one repo is a cue to run `/correct` there.

| Date | Repo | What the agent did | What I wanted | Rule or skill involved |
| --- | --- | --- | --- | --- |
| 2026-12-10 | mtbench-resubmission | Ran the full suite (about 1,000 tests, ~100 s) after a change confined to `experiments/`. | Scoped tests plus the baseline comparison. | none (gap). `docs/testing.md` "What to test" was empty. Rule added 2026-12-11. |
| 2026-12-11 | .agents | Reported `AGENTS.md` line count (73 lines, 9,532 bytes) with no verdict, twice. | A verdict on whether the size is small, normal, or large. | `AGENTS.md` rule 9. Rule tightened 2026-12-11 to name quick lookups. |
