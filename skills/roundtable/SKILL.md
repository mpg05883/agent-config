---
name: "roundtable"
description: "Orchestrate a 2-round multi-model roundtable across installed coding-agent CLIs (Antigravity/agy, Claude Code, Codex, Grok Build) and Perplexity (via the browser subagent on perplexity.ai by default) for any coding or non-coding topic. Use when the user asks to have multiple models review, debate, design, audit, or reach consensus together."
---

# Roundtable

Run a structured, 2-round multi-model roundtable where each installed model CLI gives an independent Round 1 take, then reads every other model's response in Round 2 to critique, push back, and converge on a consensus plan.

Any of the four agents (`agy` / Antigravity, `claude` / Claude Code, `codex`, `grok`) can act as the **lead coordinator** by passing `--exclude <self>` so it participates directly while dispatching the other installed CLIs in parallel.

## When to Use

- Architecture, design, or refactoring tradeoffs where multiple perspectives catch blind spots.
- Auditing skills, prompts, docs, configs, or research plans.
- High-stakes decisions where you want independent critique before editing files.

Do **not** use for trivial single-step edits or lookups.

## Script Location

Resolve `<SKILL_DIR>/scripts/roundtable.py` relative to this skill's directory (typically `~/.agents/skills/roundtable/scripts/roundtable.py`). Requires Python 3.10+ (stdlib only, no pip installs).

All worker CLIs run in **read-only / plan mode** so no worker mutates repository files behind the lead agent's back:
- `agy`: `agy -p --mode plan --output-format text --disable-slash-commands`
- `claude`: `claude -p --permission-mode plan`
- `codex`: `codex exec -s read-only --skip-git-repo-check -C <work_dir> -o <out> -`
- `grok`: `grok --permission-mode plan --no-subagents --output-format plain --prompt-file <prompt>`

Missing CLIs on `PATH` are skipped with a warning rather than failing the run.

## Workflow (4 Steps)

### 1. Prepare a working directory and topic
Pick a temporary or scratch directory `<WORK_DIR>` (do not pollute the user's repo root). Define a crisp topic/brief and list any relevant files or folders to bundle via `--context` (repeatable).

### 2. Round 1 — Independent Takes (Parallel)
1. Launch the other installed CLIs via `roundtable.py round1`:
   ```bash
   python <SKILL_DIR>/scripts/roundtable.py round1 \
     --work-dir "<WORK_DIR>" \
     --exclude <self> \
     --topic "<clear task or question>" \
     --context "<path1>" --context "<path2>"
   ```
   *(Use `--topic-file <path>` for long prompts. Accepted `--exclude` values: `agy`/`antigravity`/`gemini`, `claude`, `codex`, `grok`.)*
2. **Write your own independent `round1_<self>.md`** inside `<WORK_DIR>` **before** reading the other models' outputs, using the same 4 sections (Diagnosis, Concrete Proposals, Risks & Tradeoffs, Open Questions).
3. **Perplexity participant (default via browser):** When a browser subagent is available, stage `prompt_round1.md` into `browser_sandbox/references/prompt_round1.md`, submit it in default mode on `https://www.perplexity.ai` in parallel with step 1, and save the verbatim reply to `<WORK_DIR>/round1_perplexity.md`. Leave the browser subagent idle so you can reuse it in Round 2. (Skip if no browser subagent is available or the user is signed out and declines login.)

### 3. Round 2 — Cross-Model Critique (Parallel)
1. Once all Round 1 files (`round1_*.md`) exist in `<WORK_DIR>`, launch Round 2:
   ```bash
   python <SKILL_DIR>/scripts/roundtable.py round2 \
     --work-dir "<WORK_DIR>" \
     --exclude <self>
   ```
   The script automatically bundles every `round1_*.md` in `<WORK_DIR>` (including your own) into `prompt_round2.md`.
2. Read the other models' `round1_*.md` files and write your own `round2_<self>.md` responding directly to them by name (Strong Agreements, Pushback & Disagreements, Best Catches You Missed, Final Concrete Action Checklist).
3. **Perplexity participant:** If `round1_perplexity.md` was included in Round 1, stage `prompt_round2.md` into `browser_sandbox/references/prompt_round2.md`, send it to the existing browser subagent to run in a fresh thread on `https://www.perplexity.ai`, and save the verbatim reply to `<WORK_DIR>/round2_perplexity.md`.

### 4. Synthesize Consensus (Before Editing)
Read every `round2_*.md` file in `<WORK_DIR>` and present a concise consensus plan to the user:
- **Resolved debates:** Where models disagreed, who pushed back, and how it settled.
- **Consensus action plan:** Concrete, ordered edits or decisions ready to execute.
- **Links to transcripts:** Point to `<WORK_DIR>/round1_*.md` and `round2_*.md` so the user can inspect any model's raw take.
- **Do not apply edits** to user files until the user approves (unless they explicitly asked to apply automatically).

## Useful Flags

- `--models agy claude` — run only a specific subset of workers.
- `--max-context-kb 200` — cap bundled context size (default 200 KB; binary files and `.git`/`node_modules`/`__pycache__` are skipped automatically).
- `--timeout 360` — per-model timeout in seconds (default 360; Grok reasoning runs often take 2–4 minutes).
- `--dry-run` — generate `prompt_round1.md` / `prompt_round2.md` and print resolved workers without invoking CLIs.
