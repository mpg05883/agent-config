# message-queue

A Claude Code mod that queues messages for the agent. Each time the main
agent finishes a turn, it sends the top queued message as your own words.

## Use

- **Add:** type `/queue <message>`, or type into the **Queue** pane and press
  Enter. Bare `/queue` opens the pane (or says why it can't be shown).
- **Reorder:** each item has **Top**, **Up**, **Down** and **Remove** buttons.
- **Send:** after a main-agent turn ends normally, item #1 is sent and removed.
  Subagent turns don't trigger a send. **Send next now** (shown while the
  agent is idle) starts the chain by hand.
- **Pause:** **Pause/Resume** in the pane. An interrupted or failed turn
  pauses the queue automatically instead of sending. Pressing **Resume**
  while the agent is idle also sends item #1 at once. While the agent is
  busy, Resume only clears the pause and #1 goes out when the turn ends.
- **Band:** a row above the prompt shows `Queue: N waiting` and an
  **Open queue** button.

The queue lives in session state: each session has its own, and it is gone
when the session ends.

## Load it

- One session: `claude --plugin-dir ~/.agents/mods/message-queue`
- Every session on this machine: add this folder to `CLAUDE_CODE_PLUGIN_DIRS`.

## Check it

```bash
claude plugin validate ~/.agents/mods/message-queue
claude plugin test ~/.agents/mods/message-queue
```

`.claude-plugin/types/` is written by Claude Code when it loads the mod and
ignores itself in git.
