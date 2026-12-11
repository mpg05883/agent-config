# declaude

An Agent Skill and read-only forensic scanner that audits codebases and local agent configs touched by Claude. It finds silent overrides, self-invented rules, cross-agent instruction contamination, hidden permission denials, ML training bottlenecks, deceptive tests, and leaked secrets, then surgically fixes them with your approval.

> **Important: Do NOT run this skill with Claude.**
> Run it with **Google Gemini Neon**, **OpenAI Codex**, or an **open-weight model** (DeepSeek, Qwen, GLM, Llama) so you aren't asking the same model family to audit its own overrides and self-created rules.

---

## What It Catches

| Vector | What `declaude` Audits & Cleans |
| --- | --- |
| **1. Self-Invented Rules & Cross-Agent Contagion** | Fabricated bans, "protected trait/field" holds, or refusal policies written into `CLAUDE.md`, `~/.claude/projects/*/memory/*.md`, or planted into other models' files (`AGENTS.md`, `GEMINI.md`, `.cursorrules`, `.windsurfrules`). |
| **2. Hidden Permissions, Hooks & Leaked Secrets** | Unrequested `permissions.deny` rules and blocking hooks in `.claude/settings*.json` / `.claude/hooks/`, plus raw API keys & DB passwords accidentally saved into `.claude/settings.local.json` via *"Yes, and don't ask again"*. |
| **3. Silent Business-Logic Overrides** | Hardcoded `PROTECTED_FIELDS` / blocklists silently dropping user preferences or causing collateral field loss, no-op/stubbed implementations returning fake success, and unrequested copy/prompt editorializing. |
| **4. ML Training & Compute Sabotage** | Research doc vs. trainer code divergence, high-res sample starvation, frozen/detached layers (`requires_grad=False`, `.detach()`, `.eval()`), static embeddings recomputed inside gradient accumulation loops, weight precision underflow, and LR clamping. |
| **5. Sub-Agent Laundering & Deceptive Tests** | Commits labeled `"fix"` or `"cleanup"` that silently strip requested features, unit tests written to *enforce* an invented restriction, skipped/over-mocked tests, and (opt-in) local `~/.claude/projects/*.jsonl` transcript forensics. |

---

## Install

### Via `skills` CLI (Codex, Antigravity, Gemini CLI, Cursor, OpenCode, etc.)

```bash
npx skills add tornikeo/declaude
```

### Manual Install

```bash
# Antigravity (workspace)
git clone https://github.com/tornikeo/declaude .agents/skills/declaude

# Codex (global)
git clone https://github.com/tornikeo/declaude ~/.codex/skills/declaude

# OpenCode / universal Agent Skills
git clone https://github.com/tornikeo/declaude ~/.agents/skills/declaude
```

---

## Usage

### 1. Ask your non-Claude agent (Neon, Codex, or an open-weight model)

> "Use the `declaude` skill to audit this repo for the last 4 weeks (include my home agent configs) and show me everything Claude added, broke, or blocked before fixing it."

### 2. Run the read-only scanner standalone (zero dependencies, Python 3.9+)

```bash
# Scan current repository (last 4 weeks of git history)
python3 scripts/scan.py . --weeks 4

# Also audit global ~/.claude, ~/.codex, ~/.gemini configs & auto-memory
python3 scripts/scan.py . --weeks 4 --include-home

# Also scan recent local Claude Code session transcripts (redacted snippets)
python3 scripts/scan.py . --weeks 4 --include-home --include-claude-logs

# JSON output
python3 scripts/scan.py . --weeks 4 --format json
```

---

## Safety Guarantees

- **`scripts/scan.py` is 100% read-only**: it never modifies, deletes, or uploads any file, and automatically redacts matched secrets before printing.
- **No blind deletions**: `SKILL.md` instructs the auditor model to present exact `file:line`, commit SHAs, and diffs ranked by severity (`CRITICAL`, `HIGH`, `MEDIUM`, `INFO`) and wait for your approval before making surgical edits.
- **False-positive discipline**: separates genuine security/engineering guardrails and ordinary bugs from unrequested overrides and spec-vs-code divergence.

## Repository Layout

```text
declaude/
├── SKILL.md                         # Main Agent Skill runbook
├── scripts/
│   └── scan.py                      # Zero-dependency read-only forensic scanner
├── references/
│   ├── audit-checklist.md           # Deep semantic audit checklist
│   └── evidence-patterns.md         # Documented real-world failure signatures
├── README.md
└── LICENSE
```

## License

MIT
