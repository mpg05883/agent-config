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
- [ ] `[skills]` **Decide whether to schedule `backlog-runner` weekly** — The first manual run worked on five `[auto]` items (2 branches, tests passed). Use it by hand a few more times as new `[auto]` items appear, then decide. An unattended run piles up unreviewed branches.

- [ ] `[docs]` **Watch whether the new test-scope rule stops full-suite runs on small changes** — `docs/testing.md` "What to test" now says to run scoped tests unless shared code changed. Log each time an agent still runs the full suite (about 100 s in mtbench) for a contained change with `/mistake` (rows go to `notes/agent-mistakes.md`). Three such cases means the rule or `skills/verification-before-completion/SKILL.md` ("Execute the full command fresh") needs a change.

## Low

- [ ] `[docs]` **Make agents clean up after every merge** — Decided: no new skill and no hook. Add one line to the Core gates in `AGENTS.md`: after merging a branch that has a worktree, run Step 5 of `finishing-a-development-branch` (it already checks nothing is missing from the base, the worktree is clean, and links are unlinked, then runs `git worktree remove` and `git branch -d`). Point `skills/backlog-runner/SKILL.md` step 6 at that Step 5 instead of its inline commands. A hook is out because `post-merge` does not say which branch was merged, so it could delete a new branch sitting at the tip of `main`.
