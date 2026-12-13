"""PR open -> CI watch -> fresh-agent fix loop for Antigravity `run_workflow`.

Stages:
  1. Preflight: verify clean working tree on a non-main branch and push branch.
  2. Open or reuse PR (draft by default; stdlib urllib + SSL_CERT_FILE).
  3. Watch CI checks on HEAD; if red, fetch failing check summaries & job logs.
  4. Fix loop (hard cap: 2 rounds): classify code vs. infra failure; spawn
     fresh fixer agent for real code/test/lint failures, verify locally,
     commit, push, and re-watch CI. Never auto-merges or force-pushes.
"""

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

MAX_FIX_ROUNDS_CAP = 2
PROTECTED_BRANCHES = {"main", "master"}
OK_CONCLUSIONS = {"success", "neutral", "skipped"}
SKILLS_DIR = (Path.home() / ".agents" / "skills").resolve()


def skill_path(name):
    return (SKILLS_DIR / name / "SKILL.md").as_posix()


def run_git(*git_args):
    proc = subprocess.run(
        ["git", *git_args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return proc.returncode, proc.stdout.strip(), proc.stderr.strip()


def get_token():
    for var in ("GH_TOKEN", "GITHUB_TOKEN"):
        val = os.environ.get(var, "").strip()
        if val:
            return val
    proc = subprocess.run(
        ["gh", "auth", "token"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if proc.returncode != 0 or not proc.stdout.strip():
        raise RuntimeError(
            "No GitHub token found in GH_TOKEN, GITHUB_TOKEN, or `gh auth "
            "token`."
        )
    return proc.stdout.strip()


def require_deslop():
    """Stop unless deslop has run on the current code.

    This script calls GitHub directly, so no agent hook sees it open the PR.
    """
    script = Path.home() / ".agents" / "hooks" / "deslop_receipt.py"
    proc = subprocess.run(
        [sys.executable, str(script), "--check"],
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip())


def detect_repo():
    rc, url, err = run_git("remote", "get-url", "origin")
    if rc != 0 or not url:
        raise RuntimeError(f"Could not read git remote origin: {err}")
    match = re.search(r"github\.com[:/]([^/]+/[^/]+?)(?:\.git)?$", url)
    if not match:
        raise RuntimeError(
            f"Could not parse GitHub OWNER/REPO from origin: {url}"
        )
    return match.group(1)


def ssl_context():
    ca = os.environ.get("SSL_CERT_FILE") or os.environ.get(
        "REQUESTS_CA_BUNDLE"
    )
    return (
        ssl.create_default_context(cafile=ca)
        if ca
        else ssl.create_default_context()
    )


def gh_api(method, path, token, payload=None, raw_text=False):
    url = f"https://api.github.com{path}"
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "agy-pr-ci-loop",
    }
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(
        url, data=data, method=method, headers=headers
    )
    try:
        with urllib.request.urlopen(
            req, context=ssl_context(), timeout=30
        ) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            return body if raw_text else json.loads(body)
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(
            f"GitHub API {method} {path} HTTP {exc.code}: {err_body}"
        ) from exc


def find_existing_pr(repo, branch, base, token):
    owner = repo.split("/")[0]
    prs = gh_api(
        "GET",
        f"/repos/{repo}/pulls?state=open&head={owner}:{branch}&base={base}",
        token,
    )
    return prs[0] if prs else None


def poll_check_runs(repo, sha, token, timeout_sec, interval_sec=10):
    deadline = time.monotonic() + timeout_sec
    last_runs = []
    # Give GitHub a brief window to register workflows right after push.
    grace_deadline = time.monotonic() + min(45, timeout_sec)
    while True:
        resp = gh_api("GET", f"/repos/{repo}/commits/{sha}/check-runs", token)
        runs = resp.get("check_runs", [])
        last_runs = runs
        if runs:
            summary = ", ".join(
                f"{r['name']}={r['status']}:{r.get('conclusion')}"
                for r in runs
            )
            log(f"CI ({sha[:7]}): {summary}")
            if all(r["status"] == "completed" for r in runs):
                passed = all(
                    r.get("conclusion") in OK_CONCLUSIONS for r in runs
                )
                return ("GREEN" if passed else "RED"), runs
        else:
            if time.monotonic() >= grace_deadline:
                log(
                    f"CI ({sha[:7]}): no check runs registered after grace "
                    f"period."
                )
                return "NO_CHECKS", []
            log(f"CI ({sha[:7]}): waiting for check runs to register...")
        if time.monotonic() >= deadline:
            return "TIMEOUT", last_runs
        time.sleep(interval_sec)


def fetch_failed_details(repo, runs, token, max_log_lines=150):
    failed = []
    for run in runs:
        if run.get("conclusion") in OK_CONCLUSIONS:
            continue
        entry = {
            "name": run.get("name"),
            "conclusion": run.get("conclusion"),
            "details_url": run.get("details_url") or run.get("html_url"),
            "output_title": (run.get("output") or {}).get("title"),
            "output_summary": ((run.get("output") or {}).get("summary") or "")[
                :2000
            ],
            "log_tail": "",
        }
        job_id = run.get("id")
        if job_id:
            try:
                raw = gh_api(
                    "GET",
                    f"/repos/{repo}/actions/jobs/{job_id}/logs",
                    token,
                    raw_text=True,
                )
                lines = raw.splitlines()
                entry["log_tail"] = "\n".join(lines[-max_log_lines:])
            except Exception as exc:
                entry["log_tail"] = f"(could not fetch job log: {exc})"
        failed.append(entry)
    return failed


PR_META_SCHEMA = {
    "type": "object",
    "properties": {
        "title": {"type": "string"},
        "body": {"type": "string"},
    },
    "required": ["title", "body"],
}

CLASSIFY_SCHEMA = {
    "type": "object",
    "properties": {
        "kind": {"type": "string", "enum": ["code_failure", "infra_flake"]},
        "reason": {"type": "string"},
        "repro_command": {"type": "string"},
    },
    "required": ["kind", "reason", "repro_command"],
}

FIX_SCHEMA = {
    "type": "object",
    "properties": {
        "fixed": {"type": "boolean"},
        "summary": {"type": "string"},
        "verification_command": {"type": "string"},
        "verification_output": {"type": "string"},
        "commit_message": {"type": "string"},
    },
    "required": [
        "fixed",
        "summary",
        "verification_command",
        "verification_output",
        "commit_message",
    ],
}


async def main():
    cfg = args if isinstance(args, dict) else {}
    base = cfg.get("base") or "main"
    ready = bool(cfg.get("ready", False))
    timeout_sec = int(cfg.get("timeout") or 600)
    max_rounds = min(int(cfg.get("max_fix_rounds", 2)), MAX_FIX_ROUNDS_CAP)
    explicit_pr = cfg.get("pr_number")
    explicit_title = cfg.get("title")
    repo = cfg.get("repo") or detect_repo()

    # ── Stage 1: Preflight & push branch ───────────────────────────────────
    phase("Stage 1: Preflight")
    rc, branch, err = run_git("rev-parse", "--abbrev-ref", "HEAD")
    if rc != 0 or not branch or branch == "HEAD":
        raise RuntimeError(
            f"Must be on a named git branch (got {branch!r}): {err}"
        )
    if branch in PROTECTED_BRANCHES:
        raise RuntimeError(
            f"Refusing to run pr-ci-loop on protected branch {branch!r}. "
            "Switch to a feature branch first."
        )

    rc, dirty, _ = run_git("status", "--porcelain")
    if rc != 0:
        raise RuntimeError("git status failed.")
    if dirty:
        raise RuntimeError(
            "Working tree is dirty. Commit or stash changes before running "
            "pr-ci-loop."
        )

    rc, head_sha, _ = run_git("rev-parse", "HEAD")
    if rc != 0:
        raise RuntimeError("Could not resolve HEAD SHA.")

    p_rc, p_out, p_err = run_git("push", "-u", "origin", branch)
    if p_rc != 0:
        raise RuntimeError(
            f"git push -u origin {branch} failed: {p_err or p_out}"
        )
    log(f"Branch {branch} ({head_sha[:7]}) pushed to origin.")

    token = get_token()

    # ── Stage 2: Open or locate PR ─────────────────────────────────────────
    phase("Stage 2: Open or locate PR")
    if explicit_pr:
        pr = gh_api("GET", f"/repos/{repo}/pulls/{int(explicit_pr)}", token)
        log(f"Reusing PR #{pr['number']}: {pr['html_url']}")
    else:
        pr = find_existing_pr(repo, branch, base, token)
        if pr:
            log(f"Found existing open PR #{pr['number']}: {pr['html_url']}")
        else:
            require_deslop()
            _, commit_log, _ = run_git(
                "log", "--oneline", f"origin/{base}..HEAD"
            )
            _, diff_stat, _ = run_git("diff", "--stat", f"origin/{base}..HEAD")
            if explicit_title:
                title = explicit_title
                body = (
                    "## Summary\n\n"
                    f"Commits:\n```\n{commit_log or head_sha[:7]}\n```\n\n"
                    f"Diff:\n```\n{diff_stat}\n```"
                )
            else:
                meta = await agent(
                    (
                        "Write a concise, clear GitHub PR title (<= 72 chars) "
                        "and "
                        "Markdown body (Summary + Verification sections) from "
                        "this "
                        "branch's commits and diff stat.\n\n"
                        f"Branch: {branch} -> {base}\n"
                        f"Commits:\n{commit_log}\n\n"
                        f"Diff stat:\n{diff_stat}\n"
                    ),
                    schema=PR_META_SCHEMA,
                    role="Draft PR title/body",
                    model="flash",
                )
                title = meta["title"].strip()
                body = meta["body"].strip()

            pr = gh_api(
                "POST",
                f"/repos/{repo}/pulls",
                token,
                {
                    "title": title,
                    "head": branch,
                    "base": base,
                    "body": body,
                    "draft": not ready,
                },
            )
            state_label = "ready" if ready else "draft"
            log(f"Created {state_label} PR #{pr['number']}: {pr['html_url']}")

    pr_number = pr["number"]
    pr_url = pr["html_url"]

    # ── Stage 3: Watch CI & Fix loop (max 2 rounds) ────────────────────────
    fix_history = []
    final_status = "UNKNOWN"
    final_runs = []
    failed_details = []

    for round_num in range(max_rounds + 1):
        phase(f"CI Check (attempt {round_num + 1})")
        _, current_sha, _ = run_git("rev-parse", "HEAD")
        status, runs = poll_check_runs(repo, current_sha, token, timeout_sec)
        final_status = status
        final_runs = runs

        if status in ("GREEN", "NO_CHECKS", "TIMEOUT"):
            break

        failed_details = fetch_failed_details(repo, runs, token)
        if round_num >= max_rounds:
            final_status = "ESCALATED"
            log(
                f"ESCALATING: CI still failing after {max_rounds} fix "
                f"round(s)."
            )
            break

        phase(f"Fix Round {round_num + 1} of {max_rounds}")
        classification = await agent(
            (
                "Classify these failing GitHub Actions checks as either "
                "`code_failure` (real bug, test failure, lint/type/build "
                "error in "
                "the repo) or `infra_flake` (runner outage, transient "
                "network/rate "
                "limit, missing CI secret, or permissions error). Give a "
                "1-sentence "
                "reason and the local command to reproduce if "
                "code_failure.\n\n"
                f"{json.dumps(failed_details, indent=2)}"
            ),
            schema=CLASSIFY_SCHEMA,
            role=f"Classify CI failure (round {round_num + 1})",
            model="flash",
        )
        log(
            f"Failure classified as {classification['kind']}: "
            f"{classification['reason']}"
        )

        if classification["kind"] == "infra_flake":
            final_status = "INFRA_FLAKE"
            break

        fix_res = await agent(
            (
                "Fix the failing CI check(s) on this branch.\n\n"
                f"Follow systematic-debugging "
                f"({skill_path('systematic-debugging')}) "
                f"and verification-before-completion "
                f"({skill_path('verification-before-completion')}).\n"
                "Rules:\n"
                "- Make the minimal fix for the root cause.\n"
                "- Run the failing test/lint/build command fresh locally and "
                "confirm exit 0.\n"
                "- Do NOT commit or push (the workflow script commits and "
                "pushes cleanly).\n"
                "- Do NOT weaken assertions or disable checks to make CI "
                "pass.\n\n"
                f"Likely repro command: {classification['repro_command']}\n"
                f"Failed CI details:\n{json.dumps(failed_details, indent=2)}"
            ),
            schema=FIX_SCHEMA,
            role=f"Fix CI failure (round {round_num + 1})",
        )

        _, changed, _ = run_git("status", "--porcelain")
        if not fix_res["fixed"] or not changed:
            final_status = "ESCALATED"
            log("Fixer did not produce code changes; escalating.")
            break

        run_git("add", "-A")
        msg = (
            fix_res["commit_message"].strip()
            or f"fix(ci): resolve CI failure (round {round_num + 1})"
        )
        c_rc, _, c_err = run_git("commit", "-m", msg)
        if c_rc != 0:
            raise RuntimeError(f"git commit failed after CI fix: {c_err}")

        _, new_sha, _ = run_git("rev-parse", "HEAD")
        p_rc, p_out, p_err = run_git("push", "origin", branch)
        if p_rc != 0:
            raise RuntimeError(
                f"git push origin {branch} failed: {p_err or p_out}"
            )

        fix_history.append(
            {
                "round": round_num + 1,
                "commit": new_sha,
                "summary": fix_res["summary"],
                "verification_command": fix_res["verification_command"],
            }
        )
        log(f"Pushed fix commit {new_sha[:7]}: {fix_res['summary']}")

    # ── Stage 4: Final Summary (never auto-merges) ─────────────────────────
    phase("Final Report")
    summary = {
        "status": final_status,
        "pr_number": pr_number,
        "pr_url": pr_url,
        "draft": bool(pr.get("draft", not ready)),
        "branch": branch,
        "base": base,
        "checks": [
            {
                "name": r.get("name"),
                "status": r.get("status"),
                "conclusion": r.get("conclusion"),
            }
            for r in final_runs
        ],
        "fix_rounds_executed": len(fix_history),
        "fix_history": fix_history,
        "remaining_failures": failed_details
        if final_status not in ("GREEN", "NO_CHECKS")
        else [],
    }
    print(json.dumps(summary, indent=2))


await main()
