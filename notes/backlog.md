# Backlog

Tags: `[skills]` shared skills · `[mods]` Claude Code mods · `[docs]` instructions and notes · `[infra]` scripts and setup

## Now

## Next

- [ ] `[skills]` **Audit skills on 2027-01-08** — Run `python scripts/skill_usage.py` and remove unused skills (scheduled task `audit-skills-2027-01`).
- [ ] `[docs]` **Add ML research domain context to AGENTS.md** — Add a 1-sentence `## Domain context` noting all code/skills target ML research only (after trimming `AGENTS.md`).
- [ ] `[mods]` **message-queue: send #1 when Resume is pressed while idle** — Resume only clears the pause flag, so nothing sends until a turn ends or Send next now is pressed (`mods/message-queue/hooks/register.tsx`).
- [ ] `[docs]` **Add "prefer pathlib" rule to code-style doc** — In `docs/code-style.md`, prefer `pathlib.Path` methods over `os` / `os.path`; keep `os` only where pathlib has no equivalent (e.g. `os.name`). All machines run Python 3.12+. Example: `scripts/link_skills.py`.
- [ ] `[docs]` **Add "header comment on shell scripts" rule to code-style doc** — In `docs/code-style.md`, require a comment block under the shebang of every bash script: one-line purpose, usage and flags, env overrides. Example: `setup.sh`, `scripts/sync.sh`.
- [ ] `[infra]` **Respond to repo audit feedback on running tests** — The repo audits flagged that tests are not run after every change and commit; decide what to enforce (for example a hook or a pre-commit step) and act on it.
- [ ] `[infra]` **Respond to rebuild audit feedback on hooks** — The rebuild audit flagged that the hooks do not check for incorrect code; decide which checks to add to `hooks/` and act on it.

## Later

- [ ] `[mods]` **message-queue: stop reopening the pane on every reload** — `session.start` calls `openPane($)`, so the pane pops up after each mod edit and in every session; open it once per session via a `$.state` flag.
- [ ] `[mods]` **message-queue: keep the id counter across reloads** — `seq` is a module variable reset by hot reload, so ids `<clock>-<seq>` could clash in the same millisecond; store it in `$.state`.
- [ ] `[mods]` **message-queue: reset `isBusy` at `session.start`** — A reload mid-turn can miss the turn end, leaving "Agent is working" and Send next now hidden until the next turn ends.

## Done
