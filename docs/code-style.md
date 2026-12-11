# Code style

Global defaults for all repos. A repo's own AGENTS.md or `docs/agents/code-style.md` overrides this file.

## Naming

- Use descriptive names, kept concise. Single letters are fine for loop and comprehension variables (`for i in ...`, `[x for x in ...]`). Abbreviate when it is a standard convention of the library or tool, e.g. `df` for a pandas DataFrame or `conf` for a Hydra config directory. Otherwise spell the name out.

## Structure

- Prefer `pathlib.Path` methods over `os` / `os.path`. Keep `os` only where pathlib has no equivalent (e.g. `os.name`). Follow `requires-python` in each repo's `pyproject.toml`. Example: `scripts/link_skills.py`.

## Comments and docstrings

- Every bash script opens with a comment block under the shebang: one-line purpose, usage and flags, env overrides. Example: `cli/setup.sh`, `cli/sync.sh`.
