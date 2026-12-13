"""GitHub PR helper using stdlib urllib + SSL_CERT_FILE.

Works through HTTPS proxies on Windows where Go's `gh` CLI ignores
`SSL_CERT_FILE`. Uses `GH_TOKEN`, `GITHUB_TOKEN`, or `gh auth token`.
"""

import argparse
import json
import os
import re
import ssl
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path


def get_token() -> str:
    """Return a GitHub token from env or `gh auth token`."""
    for var in ("GH_TOKEN", "GITHUB_TOKEN"):
        val = os.environ.get(var, "").strip()
        if val:
            return val
    return subprocess.check_output(["gh", "auth", "token"], text=True).strip()


def detect_repo() -> str:
    """Resolve OWNER/REPO from git remote `origin`."""
    url = subprocess.check_output(
        ["git", "remote", "get-url", "origin"], text=True
    ).strip()
    match = re.search(r"github\.com[:/]([^/]+/[^/]+?)(?:\.git)?$", url)
    if not match:
        raise SystemExit(f"Could not parse GitHub repo from origin: {url}")
    return match.group(1)


def detect_branch() -> str:
    """Return the current git branch name."""
    return subprocess.check_output(
        ["git", "rev-parse", "--abbrev-ref", "HEAD"], text=True
    ).strip()


def gh_api(
    method: str, path: str, token: str, payload: dict | None = None
) -> dict | list:
    """Send an authenticated GitHub REST API request."""
    url = f"https://api.github.com{path}"
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "Content-Type": "application/json",
            "User-Agent": "agy-gh-pr-helper",
        },
    )
    ca = os.environ.get("SSL_CERT_FILE") or os.environ.get(
        "REQUESTS_CA_BUNDLE"
    )
    ctx = (
        ssl.create_default_context(cafile=ca)
        if ca
        else ssl.create_default_context()
    )
    try:
        with urllib.request.urlopen(req, context=ctx, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        print(f"GitHub API HTTP {exc.code}: {body}", file=sys.stderr)
        raise SystemExit(1) from exc


def wait_for_checks(
    repo: str, sha: str, token: str, watch: bool, timeout: int, interval: int
) -> bool:
    """Check (and optionally poll) GitHub check runs on `sha`."""
    deadline = time.monotonic() + timeout
    while True:
        resp = gh_api("GET", f"/repos/{repo}/commits/{sha}/check-runs", token)
        runs = resp.get("check_runs", [])
        if runs:
            summary = ", ".join(
                f"{r['name']}={r['status']}:{r['conclusion']}" for r in runs
            )
            print(f"Checks ({sha[:7]}): {summary}")
            all_done = all(r["status"] == "completed" for r in runs)
            if all_done or not watch:
                ok_states = {"success", "neutral", "skipped"}
                return all_done and all(
                    r["conclusion"] in ok_states for r in runs
                )
        else:
            print(f"Checks ({sha[:7]}): none yet")
            if not watch:
                return False
        if time.monotonic() >= deadline:
            print("Timed out waiting for checks.", file=sys.stderr)
            return False
        time.sleep(interval)


def cmd_list(args: argparse.Namespace, repo: str, token: str) -> None:
    prs = gh_api("GET", f"/repos/{repo}/pulls?state={args.state}", token)
    if not prs:
        print(f"No {args.state} PRs in {repo}.")
        return
    for pr in prs:
        print(f"#{pr['number']} [{pr['head']['ref']}] {pr['title']}")


def cmd_create(args: argparse.Namespace, repo: str, token: str) -> None:
    body = args.body
    if args.body_file:
        body = Path(args.body_file).read_text(encoding="utf-8")
    payload = {
        "title": args.title,
        "head": args.head or detect_branch(),
        "base": args.base,
        "body": body,
        "draft": args.draft,
    }
    pr = gh_api("POST", f"/repos/{repo}/pulls", token, payload)
    print(f"Created PR #{pr['number']}: {pr['html_url']}")


def cmd_checks(args: argparse.Namespace, repo: str, token: str) -> None:
    pr = gh_api("GET", f"/repos/{repo}/pulls/{args.number}", token)
    ok = wait_for_checks(
        repo, pr["head"]["sha"], token, args.watch, args.timeout, args.interval
    )
    if not ok:
        raise SystemExit(1)


def cmd_merge(args: argparse.Namespace, repo: str, token: str) -> None:
    pr = gh_api("GET", f"/repos/{repo}/pulls/{args.number}", token)
    sha = pr["head"]["sha"]
    if args.wait_ci:
        ok = wait_for_checks(
            repo, sha, token, True, args.timeout, args.interval
        )
        if not ok:
            print("Checks failed; aborting merge.", file=sys.stderr)
            raise SystemExit(1)
    res = gh_api(
        "PUT",
        f"/repos/{repo}/pulls/{args.number}/merge",
        token,
        {"merge_method": args.method, "sha": sha},
    )
    merged_sha = res.get("sha", "")[:7]
    print(f"Merged PR #{args.number} ({args.method}): {merged_sha}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=None, help="OWNER/REPO (auto)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_list = sub.add_parser("list", help="List pull requests")
    p_list.add_argument("--state", default="open", choices=["open", "closed"])

    p_create = sub.add_parser("create", help="Create a pull request")
    p_create.add_argument("--title", required=True)
    p_create.add_argument("--body", default="")
    p_create.add_argument("--body-file", default=None)
    p_create.add_argument("--base", default="main")
    p_create.add_argument("--head", default=None)
    p_create.add_argument("--draft", action="store_true")

    p_checks = sub.add_parser("checks", help="Inspect PR check runs")
    p_checks.add_argument("number", type=int)
    p_checks.add_argument("--watch", action="store_true")
    p_checks.add_argument("--timeout", type=int, default=300)
    p_checks.add_argument("--interval", type=int, default=5)

    p_merge = sub.add_parser("merge", help="Merge a pull request")
    p_merge.add_argument("number", type=int)
    p_merge.add_argument(
        "--method", default="squash", choices=["squash", "merge", "rebase"]
    )
    p_merge.add_argument("--wait-ci", action="store_true")
    p_merge.add_argument("--timeout", type=int, default=300)
    p_merge.add_argument("--interval", type=int, default=5)

    return parser


def main() -> None:
    args = build_parser().parse_args()
    repo = args.repo or detect_repo()
    token = get_token()
    handlers = {
        "list": cmd_list,
        "create": cmd_create,
        "checks": cmd_checks,
        "merge": cmd_merge,
    }
    handlers[args.cmd](args, repo, token)


if __name__ == "__main__":
    main()
