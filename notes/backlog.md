# Backlog

Areas: `[skills]` shared skills · `[mods]` Claude Code mods · `[docs]` instructions and notes · `[infra]` scripts and setup

Flag: `[auto]` = a subagent can finish this unattended (concrete spec, one or two files, checkable result, no decisions needed).

## Critical

## High

- [ ] `[infra]` **Respond to repo audit feedback on running tests** — The repo audits (from chats in the mtbench-resubmission project) flagged that tests are not run after every change and commit. Decide what to enforce (for example a hook or a pre-commit step) and act on it.
- [ ] `[infra]` **Respond to rebuild audit feedback on hooks** — The rebuild audit (from chats in the mtbench-resubmission project) flagged that the hooks do not check for incorrect code. Decide which checks to add to `hooks/` and act on it.

## Medium

- [ ] `[infra]` **Design self-improving agents that learn from their mistakes** — Work out how agents improve over time: reread past conversations, spot repeated mistakes and things you corrected, and turn them into edits to skills, `AGENTS.md`, hooks or memory. Start by checking what the local `retro` and `correct` skills already cover and by looking for existing tools. Propose a design with a human approval step before anything changes. (Replaces "Find a skill that self-improves skill definitions".)

- [ ] `[docs]` **Watch whether the new test-scope rule stops full-suite runs on small changes** — `docs/testing.md` "What to test" now says to run scoped tests unless shared code changed. Log each time an agent still runs the full suite (about 100 s in mtbench) for a contained change with `/mistake` (rows go to `notes/agent-mistakes.md`). Three such cases means the rule or `skills/verification-before-completion/SKILL.md` ("Execute the full command fresh") needs a change.

- [ ] `[docs]` **Decide what else `docs/testing.md` needs, and grow both docs only from logged mistakes** — Decided 2026-12-11: `docs/code-style.md` stays minimal, because each repo already has its own code conventions and duplicating them globally means deduplicating them in every repo. It now has the Python-version fix and the abbreviation rule. Still open: whether `docs/testing.md` needs more than "What to test" (the survey's candidates: `uv run pytest` only, `monkeypatch` not `unittest.mock`, hand-written fakes, no network or real-model calls in unit tests). Add rules to either doc only when `/mistake` logs a miss that a rule would have prevented. The survey report with the full candidate list is `side-session-notes/local_24950c7f-028a-447a-9c01-167eaabab8ce/code-style-testing-survey-v2-narrow.md` under the Claude app data folder.

## Low

- [ ] `[infra]` **Add ruff `I` (import sorting) to mtbench, fwp4tsf and ggl-project** — None of the three repos selects `I` (all use `E4,E7,E9,F,E501,W505`) and nothing in their history or docs explains why, so import grouping is by habit. In each repo's `pyproject.toml`, add `"I"` to `[tool.ruff.lint] select`, then run `uv run ruff check --fix` once and review the diff. Not tried yet, so the number of files it touches is unknown. Lower priority, and it does not depend on any doc.

- [ ] `[docs]` **Add `docs/workflow.md` for cross-repo workflow conventions** — Only helps new repos, since existing repos already state these in their own `AGENTS.md`. Consolidate what mtbench, fwp4tsf and ggl-project all state: experiment folders `YYYY-MM-DD_<short-name>` (never rewrite an old one), branches `<type>/<kebab-desc>`, commits `type: lowercase imperative` with `(#N)` on squash merges, W&B `key:value` tags with no `:` in run or artifact names, never push to main. List it under "Global docs" in `AGENTS.md` with the same "repo overrides this" line. Keep repo-specific items (W&B run-name templates, data-editing rules) in each repo. Consider fixing the shared repo template instead. (blocked by: fill out `docs/code-style.md` and `docs/testing.md`)

