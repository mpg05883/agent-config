---
name: gh-pr
description: Create, check CI on, list, and squash-merge GitHub pull requests via Python stdlib without the GitHub MCP interactive form or Windows `gh` TLS proxy errors. Use whenever creating, checking, or merging a GitHub PR in Antigravity.
---

# GitHub PR Helper (Antigravity-only)

Run the bundled `gh_pr.py` script in this skill's directory instead of the GitHub MCP `create_pull_request` / `merge_pull_request` tools (which force an interactive form) or `gh pr` (which fails on Windows behind Antigravity's HTTPS proxy).

`gh_pr.py` uses Python stdlib `urllib` with `SSL_CERT_FILE`, reads auth from `GH_TOKEN`, `GITHUB_TOKEN`, or `gh auth token`, and auto-detects `OWNER/REPO` and the current branch from git. Run with `BypassSandbox: true`.

## Commands

Use the absolute path to `gh_pr.py` in this skill folder (`~/.gemini/config/skills/gh-pr/gh_pr.py` on Linux/macOS, `C:\Users\Mike\.gemini\config\skills\gh-pr\gh_pr.py` on Windows):

- **Create PR:**
  `python <skill-dir>/gh_pr.py create --title "<title>" --body-file <path> [--base main] [--head <branch>] [--draft]`
- **Watch CI checks:**
  `python <skill-dir>/gh_pr.py checks <number> --watch`
- **Wait for CI and squash-merge:**
  `python <skill-dir>/gh_pr.py merge <number> --method squash --wait-ci`
- **List open PRs:**
  `python <skill-dir>/gh_pr.py list`

Pass `--repo OWNER/REPO` only if `origin` is not the target repo.
