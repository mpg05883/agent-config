# Instruction File Quality Criteria (`AGENTS.md` / `CLAUDE.md`)

## Scoring Rubric

### 1. Commands & Workflows (20 points)

**20 points**: Non-obvious or essential commands documented with exact flags and context
- Build, test, lint, and verification commands that are not trivial to guess
- Ordering dependencies or environment prerequisites noted

**15 points**: Most key commands present, minor gaps
**10 points**: Basic commands only, missing flags or prerequisites
**5 points**: Few commands, several missing or unclear
**0 points**: No actionable commands documented

### 2. Architecture & Context Pointers (20 points)

**20 points**: High-signal map of boundaries and entry points (without caching full directory trees)
- Non-obvious module boundaries, ownership, and data flow explained
- Context pointers to deeper docs with clear trigger conditions
- Entry points identified without duplicating `ls`/tree output

**15 points**: Good overview, minor gaps or slight tree-caching
**10 points**: Basic listing only, missing boundaries or pointers
**5 points**: Vague, scattered, or mostly a stale directory dump
**0 points**: No orientation info

### 3. Non-Obvious Patterns & Gotchas (15 points)

**15 points**: Real gotchas, invariants, and quirks captured
- Known pitfalls, workarounds, and ordering constraints
- "Why we do it this way" for unusual conventions

**10 points**: Some patterns documented
**5 points**: Minimal pattern documentation
**0 points**: No patterns or gotchas

### 4. Conciseness & Signal (15 points)

**15 points**: Dense, always-loaded context earns its token cost
- No generic advice, filler, or no-op instructions
- Does not cache easily-looked-up config (`package.json`, `pyproject.toml`, full dir trees)
- Single source of truth (no duplication across files)

**10 points**: Mostly concise, some padding or minor caching
**5 points**: Verbose or caches config/trees that drift
**0 points**: Mostly filler, generic advice, or stale caches

### 5. Currency (15 points)

**15 points**: Reflects current codebase
- Documented commands work as written
- File references and paths exist
- Conventions match current tooling

**10 points**: Mostly current, minor staleness
**5 points**: Several outdated references
**0 points**: Severely outdated

### 6. Actionability (15 points)

**15 points**: Instructions are concrete and verifiable
- Commands are copy-paste ready
- Rules specify observable behavior rather than vague aspirations
- Paths are real

**10 points**: Mostly actionable
**5 points**: Some vague instructions
**0 points**: Vague or theoretical

## Assessment Process

1. Read the instruction file completely.
2. Cross-reference with the actual codebase (verify paths, commands, and conventions).
3. Score each criterion, calculate the total, and assign a grade.
4. List specific issues (including bloat/caching to cut) and propose minimal diffs.

## Red Flags

- Commands that fail (wrong paths, missing deps, wrong shell syntax)
- References to deleted files or renamed symbols
- Cached directory trees or verbatim `package.json`/`pyproject.toml` script dumps
- Generic best practices the agent already follows by default
- Unfinished `TODO` items or copy-pasted template placeholders
- Duplicate rules across `AGENTS.md`, `CLAUDE.md`, and nested files
