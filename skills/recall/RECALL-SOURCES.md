# Recall Transcript Sources (Probe Before Use)

Consult this file only when the current runtime has no native conversation-history tool. Always probe whether a path exists before reading; never fail if a path is absent.

## Candidate Locations by Runtime

| Runtime | Probe Pattern | Notes |
| :--- | :--- | :--- |
| **Antigravity** | Unix: `$HOME/.gemini/antigravity/brain/<id>/.system_generated/logs/transcript.jsonl`<br>PowerShell: `"$env:USERPROFILE\.gemini\antigravity\brain\<id>\.system_generated\logs\transcript.jsonl"` | Check `conversations` skill first if available. Match active workspace inside log metadata. |
| **Claude Code** | Unix: `${CLAUDE_CONFIG_DIR:-$HOME/.claude}/projects/*/*.jsonl`<br>PowerShell: `"$(if ($env:CLAUDE_CONFIG_DIR) { $env:CLAUDE_CONFIG_DIR } else { "$env:USERPROFILE\.claude" })\projects\*\*.jsonl"` | Match by the `cwd` field inside JSONL records rather than guessing encoded directory names. |
| **Codex** | Unix: `${CODEX_HOME:-$HOME/.codex}/sessions/YYYY/MM/DD/rollout-*.jsonl`<br>PowerShell: `"$(if ($env:CODEX_HOME) { $env:CODEX_HOME } else { "$env:USERPROFILE\.codex" })\sessions\*\*\*\rollout-*.jsonl"` | Honor `CODEX_HOME` when set; match workspace `cwd` inside session metadata. |
| **Grok Build** | *(Unverified — probe local config or skip)* | Do not assert a path if none is present; report coverage gap and rely on git/PRs/notes. |

## Cross-Shell Tips

- **Home directory:** Under Windows PowerShell, native executables may not expand `~`. Resolve `$env:USERPROFILE` (PowerShell) or `$HOME` (Unix) first.
- **Newest first:** Never sort by UUID filename.
  - PowerShell: `Get-ChildItem <path> | Sort-Object LastWriteTime -Descending`
  - Unix: `ls -t <path>`
- **Filter before reading:** Search for the topic keyword first, skip the active session and obvious test/subagent noise, and read only matching regions.
- **Privacy:** Redact any credentials, tokens, or private keys before returning findings. Cite chat IDs/paths as locators rather than pasting raw dumps.
