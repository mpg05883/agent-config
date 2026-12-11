---
name: mistake
description: Log an agent mistake or something the user disliked into the running cross-repo log, then commit it. Use only for /mistake.
disable-model-invocation: true
---

# Mistake

Keep one running log of agent mistakes across all repos, so repeated problems show up as rows and can be traced to a rule, a skill, or a gap.

The log is `notes/agent-mistakes.md` in `~/.agents` (on Windows `$env:USERPROFILE\.agents`). Always write to that copy, whatever repo you are in. Do not edit it from a parallel worker branch or worktree. Report the row in your final summary and let the coordinator add it.

## Steps

1. **Read the file first** so the new row matches the format and does not duplicate an existing one. If a row already describes the same mistake, add the new repo to that row instead of adding another.
2. **Append one row** to the table, newest at the bottom:
   `| YYYY-MM-DD | <repo name> | <what the agent did> | <what the user wanted> | <rule or skill involved, or "none"> |`
   - Use the user's words for the last two columns where you can. Keep each cell to one line and avoid `|` inside a cell.
   - In the last column name the specific `AGENTS.md` rule, skill, or doc the agent followed or should have followed. Write `none` when no rule covers it, since that marks a gap.
   - Leave out secrets, tokens, personal data, and long quotes.
3. **Commit only that file**, locally, never push:
   `git -C <agents-dir> add notes/agent-mistakes.md` then `git -C <agents-dir> commit -m "Log agent mistake: <short summary>" -- notes/agent-mistakes.md`
   The path-limited commit keeps other uncommitted work in `~/.agents` out of it. End the message with the attribution lines your environment requires. If the commit fails on an `index.lock`, wait a few seconds and retry once.
4. **Confirm in one line:** the row you added and the commit hash.

Then carry on with the user's original task. Logging is not a reason to stop, apologize at length, or change the subject.
