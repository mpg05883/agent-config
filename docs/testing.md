# Testing

Global defaults for all repos. A repo's own AGENTS.md, or a doc it links, overrides this file.

## What to test

- Run the tests for the code you changed, plus any test that imports it. Do not run the rest of the suite for a localized change. Skip tests for changes that cannot affect behavior (docstrings, comments, docs).
- Run the full suite before opening a PR that changes behavior, or when you change something every test depends on (shared fixtures, `conftest.py`, configs, or a core utility).
- A change confined to one experiment folder needs that folder's tests and its baseline comparison, not the whole suite.
- When you report results, say which scope you ran.
