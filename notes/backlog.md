# Backlog

Areas: `[skills]` shared skills · `[mods]` Claude Code mods · `[docs]` instructions and notes · `[infra]` scripts and setup

Flag: `[auto]` = a subagent can finish this unattended (concrete spec, one or two files, checkable result, no decisions needed).

## Critical

## High

- [ ] `[infra]` **Respond to repo audit feedback on running tests** — The repo audits (from chats in the mtbench-resubmission project) flagged that tests are not run after every change and commit. Decide what to enforce (for example a hook or a pre-commit step) and act on it.
- [ ] `[infra]` **Respond to rebuild audit feedback on hooks** — The rebuild audit (from chats in the mtbench-resubmission project) flagged that the hooks do not check for incorrect code. Decide which checks to add to `hooks/` and act on it.

## Medium

- [ ] `[skills]` **Skill usage audit and auto-suggest (runs weekly)** — Extend `scripts/skill_usage.py` (or a scheduled task) to recommend deleting or disabling unused skills, and to recommend making a user-only skill agent-invocable (`disable-model-invocation` removed) once it passes the README's use threshold of about 5 uses in a week. Suggest only, never apply automatically. The audit already runs every Friday 9:00 (scheduled task `audit-skills-2027-01`, id kept from when it was one-time). Once the suggestions exist, act on them each week.
- [ ] `[infra]` **Design self-improving agents that learn from their mistakes** — Work out how agents improve over time: reread past conversations, spot repeated mistakes and things you corrected, and turn them into edits to skills, `AGENTS.md`, hooks or memory. Start by checking what the local `retro` and `correct` skills already cover and by looking for existing tools. Propose a design with a human approval step before anything changes. (Replaces "Find a skill that self-improves skill definitions".)
- [ ] `[docs]` **Audit AGENTS.md** — Review the global `AGENTS.md` for rules that are stale, duplicated elsewhere, or no longer earn their context cost, and trim what doesn't.
- [ ] `[docs]` **Decide whether to add ML research domain context to AGENTS.md** — Decide if the global `AGENTS.md` should say that all your work revolves around ML research. If yes, add a 1-sentence `## Domain context`. (blocked by: Audit AGENTS.md)
- [ ] `[mods]` **message-queue: send #1 when Resume is pressed while idle** — Resume only clears the pause flag, so nothing sends until a turn ends or Send next now is pressed (`mods/message-queue/hooks/register.tsx`).
- [ ] `[skills]` **Try the `backlog-runner` skill on real `[auto]` items** — Run `/backlog-runner` once on the five `[auto]` items, then fix whatever breaks in `skills/backlog-runner/SKILL.md`. Decide afterward whether to schedule it weekly.
- [ ] `[docs]` `[auto]` **Add "prefer pathlib" rule to code-style doc** — In `docs/code-style.md`, prefer `pathlib.Path` methods over `os` / `os.path`. Keep `os` only where pathlib has no equivalent (e.g. `os.name`). All machines run Python 3.12+. Example: `scripts/link_skills.py`.
- [ ] `[docs]` `[auto]` **Add "header comment on shell scripts" rule to code-style doc** — In `docs/code-style.md`, require a comment block under the shebang of every bash script: one-line purpose, usage and flags, env overrides. Example: `setup.sh`, `scripts/sync.sh`.

## Low

- [ ] `[mods]` `[auto]` **message-queue: stop reopening the pane on every reload** — `session.start` calls `openPane($)`, so the pane pops up after each mod edit and in every session. Open it once per session via a `$.state` flag.
- [ ] `[mods]` `[auto]` **message-queue: keep the id counter across reloads** — `seq` is a module variable reset by hot reload, so ids `<clock>-<seq>` could clash in the same millisecond. Store it in `$.state`.
- [ ] `[mods]` `[auto]` **message-queue: reset `isBusy` at `session.start`** — A reload mid-turn can miss the turn end, leaving "Agent is working" and Send next now hidden until the next turn ends.
