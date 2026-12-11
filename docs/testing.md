# Testing

Global defaults for all repos. A repo's own AGENTS.md or `docs/agents/testing.md` overrides this file.

## Framework and commands

<!-- e.g. pytest; `uv run pytest`, single test: `uv run pytest path::name` -->

## Layout and naming

<!-- where tests live, file and function naming -->

## What to test

- Run the tests for the code you changed, plus any test that imports it. Run the full suite only before opening a PR or when you touched shared code such as `src/`, configs, or fixtures.
- A change confined to one experiment folder needs that folder's tests and its baseline comparison, not the whole suite.
- When you report results, say which scope you ran.

## Fixtures and test data

<!-- shared fixtures, seeds, small synthetic data -->

## Mocking

<!-- what may be mocked, what must run for real -->

## Avoid

<!-- concrete anti-patterns you have seen agents produce -->
