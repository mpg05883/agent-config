# Instruction File Templates (`AGENTS.md` / `CLAUDE.md`)

## Key Principles

- **Concise**: Always-loaded context costs tokens on every turn — one line per concept when possible.
- **No environment caching**: Leave full directory trees and standard `package.json`/`pyproject.toml` lookups to the repo; document only non-obvious entry points, quirks, and invariants.
- **Actionable**: Commands should be copy-paste ready.
- **Project-specific**: Capture conventions unique to this repo, not generic advice.

---

## Recommended Sections

Include only the sections that carry non-obvious project value.

### Commands

```markdown
## Commands

| Command | Notes |
|---------|-------|
| `<test command>` | Fast unit suite (required before commit) |
| `<build/lint command>` | Required flags or caveats |
```

### Architecture & Pointers

Describe non-obvious boundaries and link to deeper docs with trigger conditions (avoid full directory dumps).

```markdown
## Architecture & Pointers

- `<entry-point-path>` — <role / boundary>
- Read `<docs/design.md>` when changing <subsystem>.
```

### Code Style & Conventions

```markdown
## Conventions

- <project-specific rule or preference over alternative>
```

### Environment & Gotchas

```markdown
## Environment & Gotchas

- `<VAR_NAME>` — <required for X>
- <non-obvious ordering dependency, pitfall, or invariant>
```

---

## Template: Project Root (Minimal)

```markdown
# <Project Name>

<One-line purpose>

## Commands

| Command | Notes |
|---------|-------|
| `<command>` | <scope / caveat> |

## Key Entry Points

- `<path>` — <role>

## Gotchas

- <non-obvious pitfall>
```

---

## Template: Package / Subdirectory

Use only when a package has rules or commands that differ from the repo root.

```markdown
# <Package Name>

<One-line purpose and boundary>

## Commands

- `<package-specific command>` — <what it verifies>

## Gotchas

- <package-specific constraint or invariant>
```

---

## Update Principles

1. **Be specific**: Use verified paths and commands from this repo.
2. **Prefer cutting over adding**: Prune stale or obvious lines before adding new ones.
3. **Be brief**: One line per concept when possible.
4. **Test usefulness**: Ask whether a new agent session would fail or waste time without this line.
