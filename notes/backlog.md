# Backlog

Areas: `[skills]` shared skills · `[mods]` Claude Code mods · `[docs]` instructions and notes · `[infra]` scripts and setup

Sections: **Now** being worked on · **Next** do soon · **Later** low priority or blocked · **Done** finished, kept as a record

Flag: `[auto]` = a subagent can finish this unattended (concrete spec, one or two files, checkable result, no decisions needed).

## Now

## Next

- [ ] `[infra]` **Design self-improving agents that learn from their mistakes** — Work out how agents improve over time: reread past conversations, spot repeated mistakes and things you corrected, and turn them into edits to skills, `AGENTS.md`, hooks or memory. Start by checking what the local `retro` and `correct` skills already cover and by looking for existing tools. Propose a design with a human approval step before anything changes. (Replaces "Find a skill that self-improves skill definitions".)

- [ ] `[docs]` **Watch whether the new test-scope rule stops full-suite runs on small changes** — `docs/testing.md` "What to test" now says to run scoped tests unless shared code changed. Log each time an agent still runs the full suite (about 100 s in mtbench) for a contained change with `/mistake` (rows go to `notes/agent-mistakes.md`). Three such cases means the rule or `skills/verification-before-completion/SKILL.md` ("Execute the full command fresh") needs a change.

- [ ] `[skills]` **Eval the worktree cleanup skills** — In a throwaway repo with a worktree linked to fake `data/`, run cleanup about 5 times with and without `skills/finishing-a-development-branch` (and `using-git-worktrees` for setup), and pass a run only if the files in `data/` survive. Use `skill-creator` to run the evals.

## Later

- [ ] `[infra]` **Use the deslop run check in Codex** — Capture what Codex logs when the deslop skill runs, then require it in the deslop gate like the other agents (receipt only until then). (blocked by: your Codex output for the deslop skill)
- [ ] `[infra]` **Add global PreToolUse safety guard hook** — Block destructive edits/deletes on `.env`, existing `data/` files, and `experiments/*/results/` in `~/.agents/hooks/` and wire into Claude Code and Codex.

- [ ] `[infra]` **Consider deny/ask permission rules in `~/.claude/settings.json`** — Proposed: deny `Edit(**/data/raw/**)`, `Read(**/.env)` and `git push --force *`; ask on delete commands and `Edit(**/checkpoints/**)`. Deferred 2026-12-12 ("Not now"). Rules are untested and do not stop scripts.

- [ ] `[infra]` **Add a git-level pre-commit check to mtbench, fwp4tsf and ggl-project** — The global `hooks/pre_commit_check.py` is an agent-only `PreToolUse` hook, so it runs only when an agent's Bash call matches `git commit`. A plain `git commit` in a terminal or VS Code, a cloud agent, a collaborator or a fresh machine skips it, and problems only surface in CI. Run the same ruff check (`ruff check` and `ruff format --check`) as a real git `pre-commit` hook in each repo, for example through `.pre-commit-config.yaml`. Keep it fast: no tests, since the mtbench suite takes about 112 s. Smaller related gaps from the same research: `hooks/post_edit.py` checks only `E501,W505` (add `F,E9` so undefined names surface right after an edit), the hook fails open if ruff errors. Done: `scripts/` is now in `FORMAT_DIRS` in `hooks/pre_commit_check.py` (a50419e). Replaces "Respond to rebuild audit feedback on hooks": the audits did not say hooks fail to check incorrect code, and the source chats are the mtbench Repository readiness audit and its side chat "Global hooks preventing bad commits".

- [ ] `[infra]` **Add `slow` markers and a fast `pytest -m "not slow"` tier to mtbench-resubmission** — The Repository readiness audit said the full suite (1,017 tests, about 112 s) is too slow to run in the edit loop and suggested `slow` markers so feedback drops to seconds. mtbench has no `slow` marker today: none in `pyproject.toml` and no test uses `mark.slow`. Register the marker, tag the slow tests, and document `uv run pytest -m "not slow"` in the repo. Replaces the old "Respond to repo audit feedback on running tests" item, whose claim that the audits flagged tests not being run is not in either chat.

- [ ] `[infra]` **Add `.python-version` to ggl-project and mtbench-resubmission** — Neither repo has one (fwp4tsf does not either), so agents fall back to the `requires-python` range (`>=3.11,<3.14` in all three). Add a `.python-version` file pinning the Python version each repo is developed and tested on (check CI and `uv.lock` for the version in use), so `uv` and agents pick the same interpreter. `docs/code-style.md` now says to follow `.python-version` if present, otherwise `requires-python`.

- [ ] `[docs]` **Revisit `docs/code-style.md` and `docs/testing.md` later, driven by logged mistakes (low priority)** — Decided 2026-12-11: the user is happy with the code agents write now, and each repo already has its own conventions, so a global code-style doc would only duplicate them. `docs/code-style.md` has just the Python-version fix, the pathlib rule, the naming rule and the bash header rule. Revisit when `/mistake` rows show an agent writing code or tests in a way a global rule would have prevented. Also open: whether `docs/testing.md` needs more than "What to test" (candidates: `uv run pytest` only, `monkeypatch` not `unittest.mock`, hand-written fakes, no network or real-model calls in unit tests). The full survey candidate list is `side-session-notes/local_24950c7f-028a-447a-9c01-167eaabab8ce/code-style-testing-survey-v2-narrow.md` under the Claude app data folder.

- [ ] `[docs]` **Consolidate shared ML-repo workflow conventions (low priority)** — Experiment folder names (`YYYY-MM-DD_<short-name>`), branch names (`<type>/<kebab-desc>`), commit format (`type: lowercase imperative`, `(#N)` on squash merges) and W&B tags (`key:value`) hold in mtbench, fwp4tsf and ggl-project, and each repo's `AGENTS.md` repeats them, likely from a shared template. Decide later whether one place should own them so the copies stop drifting, for example by fixing the shared repo template. No separate `docs/workflow.md`: that was decided against on 2026-12-11. Not code style.

- [ ] `[infra]` **Add ruff `I` (import sorting) to mtbench, fwp4tsf and ggl-project** — None of the three repos selects `I` (all use `E4,E7,E9,F,E501,W505`) and nothing in their history or docs explains why, so import grouping is by habit. In each repo's `pyproject.toml`, add `"I"` to `[tool.ruff.lint] select`, then run `uv run ruff check --fix` once and review the diff. Not tried yet, so the number of files it touches is unknown. Lower priority, and it does not depend on any doc.

## Done
