---
name: claude-md-improver
description: Audit and improve CLAUDE.md and AGENTS.md instruction files in a repository.
disable-model-invocation: true
---

# CLAUDE.md / AGENTS.md Improver

Audit, evaluate, and improve project instruction files (`AGENTS.md`, `CLAUDE.md`, and local variants). Follow `writing-for-agents` principles when judging what belongs in permanent context: keep unwritten conventions, non-obvious commands, gotchas, and context pointers; leave one-file lookups (directory trees, `package.json`/`pyproject.toml` scripts) to the environment.

**Always present the quality report and get user approval before editing files.**

## Workflow

### Phase 1: Discovery

Find all instruction files in the repository (prune heavy/excluded directories before descent and do not follow symlinks or NTFS junctions):

```bash
find . \( -name .git -o -name node_modules -o -name .venv -o -name .worktrees -o -name data -o -name checkpoints -o -name AppData \) -prune -o \
  -type f \( -name "CLAUDE.md" -o -name "AGENTS.md" -o -name ".claude.md" -o -name ".claude.local.md" -o -name "CLAUDE.local.md" \) -print 2>/dev/null
```

PowerShell / cross-platform equivalent:

```powershell
# Fast tracked-only check (misses gitignored *.local.md):
git ls-files -- '*CLAUDE.md' '*AGENTS.md' '*.claude.md'

# Full pruned walk (prunes excluded dirs and skips symlinks/NTFS junctions before descent):
python -c "import os; skip={'.git','node_modules','.venv','.worktrees','data','checkpoints','AppData'}; names={'CLAUDE.md','AGENTS.md','.claude.md','CLAUDE.local.md','.claude.local.md'}; [print(os.path.join(r,f)) for r,ds,fs in os.walk('.',followlinks=False) if not ds.__setitem__(slice(None),[d for d in ds if d not in skip and not os.path.islink(os.path.join(r,d)) and not (getattr(os.lstat(os.path.join(r,d)),'st_file_attributes',0)&0x400)]) for f in fs if f in names]"
```

Do not silently truncate discovery output (e.g., `| head -50` or `Select-Object -First 50`). If you cap the per-file report on a large repo, still record the true total in `Files found: X` and state how many files were omitted.

| Type | Location | Purpose |
|------|----------|---------|
| Project root | `./AGENTS.md` or `./CLAUDE.md` | Shared project context (checked into git) |
| Local overrides | `./CLAUDE.local.md` or `./.claude.local.md` | Personal/local settings (gitignored) |
| Global defaults | `~/.agents/AGENTS.md` or `~/.claude/CLAUDE.md` | User-wide defaults across projects |
| Package / subdir | `./packages/*/AGENTS.md` or `CLAUDE.md` | Scoped module or domain context |

### Phase 2: Quality Assessment

Evaluate each file against [references/quality-criteria.md](references/quality-criteria.md) (100-point rubric: Commands/Workflows 20, Non-obvious Architecture/Pointers 20, Gotchas/Patterns 15, Conciseness/No Environment Caching 15, Currency 15, Actionability 15).

Grades: **A** (90–100), **B** (70–89), **C** (50–69), **D** (30–49), **F** (0–29).

### Phase 3: Quality Report Output

Output the quality report **before** proposing or making edits:

```markdown
## Instruction File Quality Report

### Summary
- Files found: X
- Average score: X/100
- Files needing update: X

### File-by-File Assessment

#### 1. ./AGENTS.md (or ./CLAUDE.md)
**Score: XX/100 (Grade: X)**

| Criterion | Score | Notes |
|-----------|-------|-------|
| Commands/workflows | X/20 | ... |
| Architecture & pointers | X/20 | ... |
| Non-obvious patterns | X/15 | ... |
| Conciseness & signal | X/15 | ... |
| Currency | X/15 | ... |
| Actionability | X/15 | ... |

**Issues:**
- [Specific stale, missing, or bloated items]

**Recommended changes:**
- [Targeted additions or cuts]
```

### Phase 4: Targeted Updates

After outputting the report, propose minimal diffs and ask for user confirmation before editing:

- **Add only high-signal context:** non-obvious commands, gotchas, invariants, testing quirks, and context pointers to deeper docs.
- **Cut sediment and caches:** remove stale commands, generic advice, and restatements of directory trees or config files.
- **Show diffs:** name the file, state why the change helps future sessions, and show a concrete diff block.

See [references/templates.md](references/templates.md) for concise section templates when creating or restructuring a file.

### Phase 5: Apply Updates

After user approval, apply the edits cleanly while preserving existing file structure.
