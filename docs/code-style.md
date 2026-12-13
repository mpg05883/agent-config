# Code style

Global defaults for all repos. A repo's own AGENTS.md, or a doc it links, overrides this file.

## Naming

- Use descriptive names, kept concise. Single letters are fine for loop and comprehension variables (`for i in ...`, `[x for x in ...]`). Abbreviate when it is a standard convention of the library or tool, e.g. `df` for a pandas DataFrame or `conf` for a Hydra config directory. Otherwise spell the name out.
- Start function names with a verb, e.g. `build_runs_table` instead of `runs_table`.

## Structure

- Always use `pathlib` for file and directory path operations, not `os` / `os.path`. Use `os` only for functionality that `pathlib` does not have. Example: `scripts/link_skills.py`.
- Target the Python version in the repo's `.python-version` if it exists, otherwise the range in `requires-python` in `pyproject.toml`. Don't use syntax or features newer than that version.

## Comments and docstrings

- Every bash script opens with a comment block under the shebang: one-line purpose, usage and flags, env overrides. Example: `cli/setup.sh`, `cli/sync.sh`.
- Public functions get a full docstring with `Args:` and `Returns:`. Private functions (leading `_`) need only a 1-2 line docstring.
