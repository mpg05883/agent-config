---
name: handoff
description: Compact the current conversation into a handoff document for another agent to pick up.
argument-hint: "What will the next session be used for?"
---

Write a handoff document summarising the current conversation so a fresh agent can continue the work.

Save it to `notes/handoffs/` in the repository's main checkout, even when working in a worktree. Create the folder if missing. Outside a repository, save to `~/.agents/handoffs/`. Name it `YYYY-MM-DD-HH-MM_<topic>.md`:

- Date and time are local, 24-hour.
- `<topic>` is 1 to 5 words on what the next session will do, in lowercase kebab-case.
- If the name is taken, add `-2`, `-3`, and so on.

Handoffs are tracked in git: after writing the document, commit that file alone and do not push.

Start the document with the date and time you wrote it, and tell the next agent that every claim was true then but may have moved on: check any state (branches, PRs, issues) before acting on it.

Include a "suggested skills" section in the document, naming which skills the next agent should load or read.

Do not duplicate content already captured in other artifacts (specs, plans, ADRs, issues, commits, diffs). Reference them by path or URL instead.

Redact any sensitive information, such as API keys, passwords, or personally identifiable information.

If the user passed arguments, treat them as a description of what the next session will focus on and tailor the doc accordingly.

After saving the document, run the `give-me-prompt` skill to give the user the message to paste to the next agent. That prompt names the document by absolute path, says to read it first and check state before acting, and states the next task. The handoff is done when the user has that prompt.
