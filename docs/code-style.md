# Code style

Global defaults for all repos. A repo's own AGENTS.md or `docs/agents/code-style.md` overrides this file.

## Languages and versions

<!-- e.g. Python 3.12, managed with uv -->

## Formatting and linting

<!-- tools and exact commands, e.g. `uv run ruff format`, `uv run ruff check` -->

## Naming

<!-- modules, functions, classes, constants, files -->

- Use descriptive names, kept concise. Single letters are fine for loop and comprehension variables (`for i in ...`, `[x for x in ...]`). Abbreviate when it is a standard convention of the library or tool, e.g. `df` for a pandas DataFrame or `conf` for a Hydra config directory. Otherwise spell the name out.

## Structure

<!-- module layout, function size, imports, typing -->

- Prefer `pathlib.Path` methods over `os` / `os.path`. Keep `os` only where pathlib has no equivalent (e.g. `os.name`). Follow `requires-python` in each repo's `pyproject.toml`. Example: `scripts/link_skills.py`.

## Comments and docstrings

<!-- when to write them, format -->

- Every bash script opens with a comment block under the shebang: one-line purpose, usage and flags, env overrides. Example: `cli/setup.sh`, `cli/sync.sh`.

## Avoid

<!-- concrete anti-patterns you have seen agents produce -->
