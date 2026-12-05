---
name: "roundtable"
description: "Orchestrate a 2-round multi-model roundtable across installed coding-agent CLIs (Antigravity/agy, Claude Code, Codex, Grok Build)."
disable-model-invocation: true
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

Resolve `<SKILL_DIR>/scripts/roundtable.py` to an absolute path (typically `$HOME/.agents/skills/roundtable/scripts/roundtable.py` — do not pass literal `~` to `python.exe` on Windows). Requires Python 3.10+ (stdlib only, no pip installs).

All worker CLIs run in **read-only / plan mode** so no worker mutates repository files behind the lead agent's back:
- `agy`: `agy -p --mode plan --output-format text --disable-slash-commands`
- `claude`: `claude -p --permission-mode plan --settings <temp_no_hooks.json>` (disables user hooks so Stop hooks never overwrite Round 1/2 stdout)
- `codex`: `codex exec -s read-only --skip-git-repo-check -C <work_dir> -o <out> -`
- `grok`: `grok --permission-mode plan --no-subagents --output-format plain --prompt-file <prompt>`

Missing CLIs on `PATH` are skipped with a warning rather than failing the run.

## Workflow (4 Steps)

### 1. Prepare a working directory and topic
Pick a temporary or scratch directory `<WORK_DIR>` (do not pollute the user's repo root). Define a crisp topic/brief and list any relevant files or folders to bundle via `--context` (repeatable).

### 2. Round 1 — Independent Takes (Parallel)
1. **Write your own independent `round1_<self>.md`** inside `<WORK_DIR>` **first** (before launching workers, so independence is guaranteed even when the script runs synchronously), using the same 4 sections (Diagnosis, Concrete Proposals, Risks & Tradeoffs, Open Questions).
2. Launch the other installed CLIs via `roundtable.py round1`:
   ```text
   python "<SKILL_DIR>/scripts/roundtable.py" round1 --work-dir "<WORK_DIR>" --exclude <self> --topic "<clear task or question>" --context "<path1>" --context "<path2>"
   ```
   *(Use `--topic-file <path>` for long prompts — preferred on Windows PowerShell 5.1 to avoid embedded-quote mangling. Accepted `--exclude` values: `agy`/`antigravity`/`gemini`, `claude`, `codex`, `grok`. The script writes `manifest.json` scoping Round 2 to this run's panel.)*

### 3. Round 2 — Cross-Model Critique (Parallel)
1. Once Round 1 finishes (if a worker timed out or failed, you may retry that single worker with `--models <m> --timeout 600` or proceed with the partial panel — `round2` stubs failed workers as `[FAILED / MISSING IN ROUND 1]` and aborts only if `round1_<self>.md` is missing), launch Round 2:
   ```text
   python "<SKILL_DIR>/scripts/roundtable.py" round2 --work-dir "<WORK_DIR>" --exclude <self>
   ```
   The script automatically scopes Round 2 workers and exclusions from `manifest.json` (unioning any `--exclude` flags) and bundles the original topic and every panel `round1_*.md` in `<WORK_DIR>` (including your own) into `prompt_round2.md` with an untrusted-data fence.
2. Read the other models' `round1_*.md` files and write your own `round2_<self>.md` responding directly to them by name (Strong Agreements, Pushback & Disagreements, Best Catches You Missed, Final Concrete Action Checklist).

### 4. Synthesize Consensus (Before Editing)
Read every `round2_*.md` file in `<WORK_DIR>` and present a **short, scannable** consensus reply (aim for ≤12 lines of prose — leave deep detail in the transcript files unless the user asks for it):
- **Bottom line first:** 1–2 sentences with the verdict and what actually needs to change (or not change).
- **Proposed action:** The minimal concrete edits or next step ready to approve.
- **Key disagreements (only if material):** 1–3 brief bullets on debates that changed the plan. Skip minor/resolved tangents.
- **Links to transcripts:** One compact line linking to `<WORK_DIR>/round1_*.md` and `round2_*.md`.
- **Do not apply edits** to user files until the user approves (unless they explicitly asked to apply automatically).

## Useful Flags

- `--models agy claude` — run only a specific subset of workers.
- `--max-context-kb 200` — cap bundled context size (default 200 KB; binary files and `.git`/`node_modules`/`__pycache__` are skipped automatically).
- `--timeout 360` — per-model timeout in seconds (default 360; Grok reasoning runs often take 2–4 minutes).
- `--dry-run` — generate `prompt_round1.md` / `prompt_round2.md` and print resolved workers without invoking CLIs.
