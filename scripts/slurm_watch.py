#!/usr/bin/env python3
"""Cluster-agnostic Slurm job watcher with optional agent summary & autofix.

Works on any Slurm HPC cluster (Yale Grace, Bouchet, McCleary, Milgram, Misha,
or any other Slurm cluster). Uses Python stdlib only.

Zero tokens are consumed while jobs are PENDING or RUNNING. Only when a watched
job reaches a terminal state does it invoke the configured headless agent CLI
(default: `claude -p`) inside the job's WorkDir (loading that repo's AGENTS.md)
and optionally email a concise summary.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import shutil
import socket
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

STATE_DIR = Path(
    os.environ.get("SLURM_WATCH_DIR", Path.home() / ".slurm_watch")
)
JOBS_FILE = STATE_DIR / "jobs.json"
SEEN_FILE = STATE_DIR / "seen.json"
REPORTS_DIR = STATE_DIR / "reports"
LOCK_FILE = STATE_DIR / "poll.lock"
CRON_LOG_FILE = STATE_DIR / "cron.log"
DEFAULT_REPORT_MAX_AGE_DAYS = 90
DEFAULT_CRON_LOG_MAX_BYTES = 1_048_576  # 1 MiB

DEFAULT_IGNORE_PARTITIONS = {"interactive"}
INTERACTIVE_JOB_NAMES = {
    "bash",
    "sh",
    "zsh",
    "interactive",
    "sys/dashboard/sys/bc_desktop",
}

ACTIVE_STATES = {
    "PENDING",
    "CONFIGURING",
    "RUNNING",
    "COMPLETING",
    "STAGE_OUT",
    "SUSPENDED",
    "PREEMPTED",
    "REQUEUED",
}
TERMINAL_OK = {"COMPLETED"}
MAX_RETRIES_CAP = 2


def run_cmd(
    cmd: list[str], cwd: str | None = None, timeout: int = 30
) -> tuple[int, str, str]:
    try:
        proc = subprocess.run(
            cmd,
            cwd=cwd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
        return proc.returncode, proc.stdout.strip(), proc.stderr.strip()
    except FileNotFoundError:
        return 127, "", f"Command not found: {cmd[0]}"
    except subprocess.TimeoutExpired:
        return 124, "", f"Command timed out after {timeout}s: {' '.join(cmd)}"


def detect_cluster_name() -> str:
    rc, out, _ = run_cmd(["scontrol", "show", "config"])
    if rc == 0:
        match = re.search(r"^\s*ClusterName\s*=\s*(\S+)", out, re.MULTILINE)
        if match:
            return match.group(1)
    return socket.gethostname().split(".")[0]


def default_email() -> str:
    """Resolve email from SLURM_WATCH_EMAIL, else `git config --global
    user.email`."""
    env_email = os.environ.get("SLURM_WATCH_EMAIL", "").strip()
    if env_email:
        return env_email
    rc, out, _ = run_cmd(["git", "config", "--global", "user.email"])
    return out.strip() if rc == 0 and out.strip() else ""


def load_jobs() -> dict[str, dict]:
    if not JOBS_FILE.exists():
        return {}
    try:
        data = json.loads(JOBS_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def save_jobs(jobs: dict[str, dict]) -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    tmp = JOBS_FILE.with_suffix(".tmp")
    tmp.write_text(
        json.dumps(jobs, indent=2, sort_keys=True), encoding="utf-8"
    )
    tmp.replace(JOBS_FILE)


def load_seen() -> set[str]:
    if not SEEN_FILE.exists():
        return set()
    try:
        data = json.loads(SEEN_FILE.read_text(encoding="utf-8"))
        return set(data) if isinstance(data, list) else set()
    except Exception:
        return set()


def save_seen(seen: set[str]) -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    # Keep bounded history of the most recent 2000 job IDs.
    recent = sorted(seen)[-2000:]
    tmp = SEEN_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(recent, indent=2), encoding="utf-8")
    tmp.replace(SEEN_FILE)


def auto_discover_jobs(
    jobs: dict[str, dict],
    seen: set[str],
    ignore_partitions: set[str],
    autofix: bool,
    max_retries: int,
    max_time: str,
    email: str,
) -> bool:
    """Register any new non-interactive batch jobs owned by the current
    user."""
    user = os.environ.get("USER") or os.environ.get("LOGNAME") or ""
    if not user:
        return False
    rc, out, _ = run_cmd(["squeue", "-u", user, "-h", "-o", "%i|%P|%j"])
    if rc != 0 or not out:
        return False
    cluster = detect_cluster_name()
    added = False
    for line in out.splitlines():
        parts = line.split("|", 2)
        if len(parts) < 3:
            continue
        jid = parts[0].strip()
        partition = parts[1].strip()
        jname = parts[2].strip()
        if not jid or jid in jobs or jid in seen:
            continue
        if partition in ignore_partitions:
            continue
        if jname.lower() in INTERACTIVE_JOB_NAMES or jname.startswith(
            "sys/dashboard/"
        ):
            continue
        meta = query_scontrol(jid)
        # Skip interactive allocations that have no batch script (BatchFlag=0).
        if meta.get("BatchFlag") == "0":
            continue
        workdir = meta.get("WorkDir") or ""
        stdout_path = meta.get("StdOut", "")
        stderr_path = meta.get("StdErr", "") or stdout_path
        jobs[jid] = {
            "cluster": cluster,
            "job_name": meta.get("JobName") or jname or jid,
            "workdir": workdir,
            "stdout": stdout_path,
            "stderr": stderr_path,
            "autofix": bool(autofix),
            "retries": 0,
            "max_retries": min(max_retries, MAX_RETRIES_CAP),
            "max_time": max_time,
            "email": email or default_email(),
            "added_at": datetime.now(timezone.utc).isoformat(),
            "auto_discovered": True,
        }
        print(
            f"[slurm_watch] Auto-registered [{cluster}] job {jid} ({jname}, "
            f"partition={partition})"
        )
        added = True
    return added


def query_scontrol(job_id: str) -> dict[str, str]:
    rc, out, _ = run_cmd(["scontrol", "show", "job", "-o", job_id])
    if rc != 0 or not out:
        return {}
    fields: dict[str, str] = {}
    for token in out.split():
        if "=" in token:
            k, v = token.split("=", 1)
            fields[k] = v
    return fields


def query_job_status(job_id: str) -> tuple[str, str, dict[str, str]]:
    """Return (state, exit_code, metadata) using squeue/scontrol/sacct."""
    rc, out, _ = run_cmd(["squeue", "-j", job_id, "-h", "-o", "%T"])
    if rc == 0 and out:
        state = out.splitlines()[0].strip().split()[0].upper()
        meta = query_scontrol(job_id)
        return state, "", meta

    rc, out, _ = run_cmd(
        [
            "sacct",
            "-j",
            job_id,
            "-n",
            "-P",
            "--format=JobIDRaw,State,ExitCode,WorkDir,JobName,Elapsed",
        ]
    )
    if rc == 0 and out:
        for line in out.splitlines():
            parts = line.split("|")
            if len(parts) < 3:
                continue
            raw_id = parts[0].strip()
            if (
                raw_id == job_id
                or raw_id.split(".")[0] == job_id
                and "." not in raw_id
            ):
                state = parts[1].strip().split()[0].upper()
                exit_code = parts[2].strip()
                meta = {
                    "WorkDir": parts[3].strip() if len(parts) > 3 else "",
                    "JobName": parts[4].strip() if len(parts) > 4 else "",
                    "Elapsed": parts[5].strip() if len(parts) > 5 else "",
                }
                return state, exit_code, meta

    return "UNKNOWN", "", {}


def tail_file(path_str: str, lines: int = 80) -> str:
    if not path_str:
        return "(no log path recorded)"
    p = Path(path_str)
    if not p.exists():
        return f"(log file not found: {path_str})"
    try:
        content = p.read_text(encoding="utf-8", errors="replace").splitlines()
        return "\n".join(content[-lines:])
    except Exception as exc:
        return f"(could not read {path_str}: {exc})"


def build_agent_prompt(
    job_id: str, job: dict, state: str, exit_code: str
) -> str:
    stdout_tail = tail_file(job.get("stdout", ""), 80)
    stderr_tail = tail_file(job.get("stderr", ""), 80)
    autofix = bool(job.get("autofix", False))
    retries = int(job.get("retries", 0))
    max_retries = min(int(job.get("max_retries", 2)), MAX_RETRIES_CAP)
    max_time = job.get("max_time", "24:00:00")
    can_fix = autofix and state not in TERMINAL_OK and retries < max_retries

    header = (
        f"Slurm job {job_id} ({job.get('job_name', 'unnamed')}) on cluster "
        f"{job.get('cluster', 'unknown')} reached terminal state: {state} "
        f"(ExitCode: {exit_code or 'n/a'}).\n"
        f"WorkDir: {job.get('workdir', '')}\n"
        f"StdOut: {job.get('stdout', '')}\n"
        f"StdErr: {job.get('stderr', '')}\n"
        f"Retries used: {retries}/{max_retries}\n\n"
        f"--- StdOut (last 80 lines) ---\n{stdout_tail}\n\n"
        f"--- StdErr (last 80 lines) ---\n{stderr_tail}\n\n"
    )

    if state in TERMINAL_OK:
        promote_cmd = (job.get("promote_cmd") or "").strip()
        if promote_cmd:
            return (
                header
                + "Task (smoke-run verification + authorized promotion):\n"
                "1. Inspect the smoke-run logs and outputs to confirm it "
                "actually "
                "succeeded cleanly (zero NaNs, no silent exceptions, expected "
                "checkpoint/output written).\n"
                "2. If the smoke run is healthy, execute this user-authorized "
                f"command in WorkDir to launch the real job:\n   "
                f"{promote_cmd}\n"
                "   Then include a standalone line at the very end of your "
                "response:\n"
                "   NEW_JOB_ID: <numeric_job_id>\n"
                "3. If the smoke run shows NaNs, errors, or suspicious "
                "outputs, DO NOT "
                "submit the real job — explain what went wrong instead.\n"
                "4. Provide a concise summary of smoke-run metrics and the "
                "promoted "
                "job ID (or why promotion was withheld).\n"
            )
        return (
            header + "Task:\n"
            "1. Summarize the completed run concisely (key final metrics, "
            "output paths, "
            "and any warnings in the logs).\n"
            "2. Do NOT edit files or submit new jobs.\n"
        )

    if not can_fix:
        return (
            header + "Task:\n"
            "1. Diagnose why this job failed from the logs and repo context.\n"
            "2. State the likely root cause and the exact next fix the user "
            "should take.\n"
            "3. Do NOT edit files or resubmit (autofix disabled or retry cap "
            "reached).\n"
        )

    return (
        header + "Task (autofix enabled):\n"
        "1. Diagnose the failure from the logs.\n"
        "2. Decide whether it is safe to auto-fix and resubmit:\n"
        f"   - TIMEOUT: bump #SBATCH --time (up to ceiling {max_time}), "
        f"confirm "
        "checkpoint resume is enabled, and resubmit.\n"
        "   - OUT_OF_MEMORY: bump --mem modestly or halve batch size + double "
        "grad "
        "accum (preserving effective batch size), commit the change on the "
        "current "
        "branch, and resubmit.\n"
        "   - Clear code bug (missing dir, typo, import/path error): fix "
        "minimally, "
        "run a fast local/CPU sanity check, commit on the current branch, and "
        "resubmit.\n"
        "   - DO NOT resubmit on NaN loss, scientific divergence, missing "
        "datasets, "
        "or anything requiring a GPU/time increase beyond the ceiling.\n"
        "3. Never edit files if another Slurm job is currently running in "
        "this checkout.\n"
        "4. If you submit a replacement job via sbatch, include a standalone "
        "line at "
        "the very end of your response in exact format:\n"
        "   NEW_JOB_ID: <numeric_job_id>\n"
        "5. Provide a concise summary of diagnosis, action taken, and any new "
        "job ID.\n"
    )


def invoke_agent(prompt: str, workdir: str) -> str:
    agent_cmd_str = os.environ.get("SLURM_WATCH_AGENT_CMD", "claude -p")
    agent_cmd = shlex.split(agent_cmd_str)
    if not shutil.which(agent_cmd[0]):
        return (
            f"(Agent CLI {agent_cmd[0]!r} not found on PATH; set "
            f"SLURM_WATCH_AGENT_CMD "
            "or install the CLI. Raw prompt/logs saved in report.)\n\n"
            + prompt[:3000]
        )
    cwd = workdir if workdir and Path(workdir).is_dir() else None
    rc, out, err = run_cmd([*agent_cmd, prompt], cwd=cwd, timeout=600)
    if rc != 0:
        return f"(Agent command exited {rc})\nSTDOUT:\n{out}\n\nSTDERR:\n{err}"
    return out or "(Agent returned empty output)"


def send_email(recipient: str, subject: str, body: str) -> None:
    if not recipient:
        return
    mail_bin = shutil.which("mail") or shutil.which("mailx")
    if not mail_bin:
        print(
            f"[slurm_watch] No `mail`/`mailx` binary found; skipped email to "
            f"{recipient}",
            file=sys.stderr,
        )
        return
    subprocess.run(
        [mail_bin, "-s", subject, recipient],
        input=body,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=30,
    )


def cmd_add(args: argparse.Namespace) -> None:
    jobs = load_jobs()
    job_id = str(args.job_id).strip()
    meta = query_scontrol(job_id)
    state, _, sacct_meta = query_job_status(job_id)
    workdir = (
        args.workdir
        or meta.get("WorkDir")
        or sacct_meta.get("WorkDir")
        or str(Path.cwd())
    )
    stdout_path = args.stdout or meta.get("StdOut", "")
    stderr_path = args.stderr or meta.get("StdErr", "") or stdout_path
    job_name = meta.get("JobName") or sacct_meta.get("JobName") or job_id
    cluster = detect_cluster_name()
    email = args.email or default_email()
    max_retries = min(args.max_retries, MAX_RETRIES_CAP)

    jobs[job_id] = {
        "cluster": cluster,
        "job_name": job_name,
        "workdir": workdir,
        "stdout": stdout_path,
        "stderr": stderr_path,
        "autofix": bool(args.autofix),
        "retries": 0,
        "max_retries": max_retries,
        "max_time": args.max_time,
        "promote_cmd": (args.promote_cmd or "").strip(),
        "email": email,
        "added_at": datetime.now(timezone.utc).isoformat(),
    }
    save_jobs(jobs)
    mode = (
        f"autofix (max {max_retries} retries, ceiling {args.max_time})"
        if args.autofix
        else "notify-only"
    )
    promo = (
        f", promote='{args.promote_cmd.strip()}'" if args.promote_cmd else ""
    )
    print(
        f"Watching [{cluster}] job {job_id} ({job_name}, state={state}, "
        f"{mode}{promo}) in {workdir}"
    )


def cmd_list(_args: argparse.Namespace) -> None:
    jobs = load_jobs()
    if not jobs:
        print("No Slurm jobs currently watched.")
        return
    for jid, info in jobs.items():
        state, exit_code, _ = query_job_status(jid)
        mode = (
            f"autofix {info.get('retries', 0)}/{info.get('max_retries', 2)}"
            if info.get("autofix")
            else "notify"
        )
        print(
            f"{jid}  [{info.get('cluster', '?')}]  {state} "
            f"({exit_code or '-'})  "
            f"{mode}  {info.get('job_name', '')}  {info.get('workdir', '')}"
        )


def cmd_remove(args: argparse.Namespace) -> None:
    jobs = load_jobs()
    jid = str(args.job_id).strip()
    if jid in jobs:
        del jobs[jid]
        save_jobs(jobs)
        print(f"Removed job {jid} from watch list.")
    else:
        print(f"Job {jid} is not in watch list.")


def prune_old_files(
    report_max_age_days: int = DEFAULT_REPORT_MAX_AGE_DAYS,
    max_log_bytes: int = DEFAULT_CRON_LOG_MAX_BYTES,
    now: float | None = None,
) -> int:
    """Delete old markdown reports and cap cron.log size without touching state
    files.

    Returns the number of pruned report files.
    """
    pruned = 0
    current_time = time.time() if now is None else now

    if report_max_age_days > 0 and REPORTS_DIR.is_dir():
        cutoff = current_time - (report_max_age_days * 86400)
        try:
            entries = list(REPORTS_DIR.iterdir())
        except OSError:
            entries = []
        for path in entries:
            try:
                if (
                    path.suffix != ".md"
                    or path.is_symlink()
                    or not path.is_file()
                ):
                    continue
                if path.stat().st_mtime < cutoff:
                    path.unlink()
                    pruned += 1
            except OSError:
                continue

    if max_log_bytes > 0:
        try:
            if not CRON_LOG_FILE.is_symlink() and CRON_LOG_FILE.is_file():
                if CRON_LOG_FILE.stat().st_size > max_log_bytes:
                    with CRON_LOG_FILE.open("r+b") as fh:
                        fh.seek(0, os.SEEK_END)
                        size = fh.tell()
                        if size > max_log_bytes:
                            keep_bytes = max(1, max_log_bytes // 2)
                            fh.seek(max(0, size - keep_bytes))
                            tail = fh.read()
                            nl = tail.find(b"\n")
                            if 0 <= nl < len(tail) - 1:
                                tail = tail[nl + 1 :]
                            fh.seek(0)
                            fh.write(tail)
                            fh.truncate()
        except OSError:
            pass

    return pruned


def poll_once(
    auto: bool = False,
    ignore_partitions: set[str] | None = None,
    autofix: bool = False,
    max_retries: int = 2,
    max_time: str = "24:00:00",
    email: str = "",
    report_max_age_days: int = DEFAULT_REPORT_MAX_AGE_DAYS,
    max_log_bytes: int = DEFAULT_CRON_LOG_MAX_BYTES,
) -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    if LOCK_FILE.exists():
        # Guard against overlapping cron ticks; ignore stale lock > 30 min.
        age = time.time() - LOCK_FILE.stat().st_mtime
        if age < 1800:
            return
    LOCK_FILE.write_text(str(os.getpid()), encoding="utf-8")
    try:
        prune_old_files(
            report_max_age_days=report_max_age_days,
            max_log_bytes=max_log_bytes,
        )
        jobs = load_jobs()
        seen = load_seen()
        changed = False
        if auto:
            ign = (
                ignore_partitions
                if ignore_partitions is not None
                else DEFAULT_IGNORE_PARTITIONS
            )
            if auto_discover_jobs(
                jobs, seen, ign, autofix, max_retries, max_time, email
            ):
                changed = True
        if not jobs:
            if changed:
                save_jobs(jobs)
            return
        new_jobs: dict[str, dict] = {}
        to_remove: list[str] = []

        for jid, info in list(jobs.items()):
            state, exit_code, sacct_meta = query_job_status(jid)
            if state in ACTIVE_STATES or state == "UNKNOWN":
                continue

            if not info.get("workdir") and sacct_meta.get("WorkDir"):
                info["workdir"] = sacct_meta["WorkDir"]

            prompt = build_agent_prompt(jid, info, state, exit_code)
            summary = invoke_agent(prompt, info.get("workdir", ""))

            REPORTS_DIR.mkdir(parents=True, exist_ok=True)
            report_path = REPORTS_DIR / f"{jid}_{state.lower()}.md"
            report_body = (
                f"# [{info.get('cluster', 'slurm')}] Slurm Job {jid} — "
                f"{state}\n\n"
                f"- **Job name:** {info.get('job_name', '')}\n"
                f"- **WorkDir:** `{info.get('workdir', '')}`\n"
                f"- **ExitCode:** `{exit_code or 'n/a'}`\n\n"
                f"{summary}\n"
            )
            report_path.write_text(report_body, encoding="utf-8")

            subject = (
                f"[{info.get('cluster', 'slurm')}] Job {jid} "
                f"({info.get('job_name', '')}) {state}"
            )
            send_email(
                info.get("email") or default_email(), subject, report_body
            )

            match = re.search(
                r"^\s*NEW_JOB_ID:\s*(\d+)\s*$", summary, re.MULTILINE
            )
            promoted = bool(
                match and state in TERMINAL_OK and info.get("promote_cmd")
            )
            resubmitted = bool(
                match and state not in TERMINAL_OK and info.get("autofix")
            )
            if promoted or resubmitted:
                new_jid = match.group(1)
                new_meta = query_scontrol(new_jid)
                new_jobs[new_jid] = {
                    **info,
                    "job_name": new_meta.get("JobName")
                    or info.get("job_name", new_jid),
                    "stdout": new_meta.get("StdOut") or info.get("stdout", ""),
                    "stderr": new_meta.get("StdErr")
                    or new_meta.get("StdOut")
                    or info.get("stderr", ""),
                    "retries": 0
                    if promoted
                    else int(info.get("retries", 0)) + 1,
                    "promote_cmd": ""
                    if promoted
                    else info.get("promote_cmd", ""),
                    "parent_job_id": jid,
                    "added_at": datetime.now(timezone.utc).isoformat(),
                }
                if promoted:
                    print(
                        f"[slurm_watch] Smoke job {jid} PASSED -> promoted to "
                        f"real job {new_jid}"
                    )
                else:
                    print(
                        f"[slurm_watch] Job {jid} -> resubmitted as {new_jid} "
                        f"(retry {new_jobs[new_jid]['retries']})"
                    )
            else:
                print(
                    f"[slurm_watch] Job {jid} finished ({state}); report "
                    f"saved to {report_path}"
                )

            to_remove.append(jid)
            seen.add(jid)
            changed = True

        if changed:
            for jid in to_remove:
                jobs.pop(jid, None)
            jobs.update(new_jobs)
            save_jobs(jobs)
            save_seen(seen)
    finally:
        LOCK_FILE.unlink(missing_ok=True)


def parse_ignore_partitions(raw: str) -> set[str]:
    return {p.strip() for p in raw.split(",") if p.strip()}


def cmd_poll(args: argparse.Namespace) -> None:
    poll_once(
        auto=bool(args.auto),
        ignore_partitions=parse_ignore_partitions(args.ignore_partitions),
        autofix=bool(args.autofix),
        max_retries=args.max_retries,
        max_time=args.max_time,
        email=args.email,
        report_max_age_days=args.report_max_age_days,
    )


def cmd_daemon(args: argparse.Namespace) -> None:
    mode = "auto-discovery" if args.auto else "manual-only"
    print(
        f"[slurm_watch] Daemon polling every {args.interval}s ({mode}, Ctrl-C "
        f"to stop)..."
    )
    ign = parse_ignore_partitions(args.ignore_partitions)
    while True:
        poll_once(
            auto=bool(args.auto),
            ignore_partitions=ign,
            autofix=bool(args.autofix),
            max_retries=args.max_retries,
            max_time=args.max_time,
            email=args.email,
            report_max_age_days=args.report_max_age_days,
        )
        time.sleep(args.interval)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_add = sub.add_parser("add", help="Register a Slurm job ID to watch")
    p_add.add_argument("job_id", help="Slurm job ID")
    p_add.add_argument(
        "--autofix",
        action="store_true",
        help="Allow agent to debug/resubmit (capped)",
    )
    p_add.add_argument(
        "--max-retries",
        type=int,
        default=2,
        help="Max autofix retries (cap: 2)",
    )
    p_add.add_argument(
        "--max-time",
        default="24:00:00",
        help="Max walltime ceiling for TIMEOUT bumps",
    )
    p_add.add_argument(
        "--promote-cmd",
        default="",
        help=(
            "Command to run (e.g. 'sbatch cli/exp/run_real.sh') once a "
            "devel/gpu_devel smoke job completes cleanly"
        ),
    )
    p_add.add_argument(
        "--email",
        default="",
        help="Override SLURM_WATCH_EMAIL for notifications",
    )
    p_add.add_argument(
        "--workdir", default="", help="Override auto-detected WorkDir"
    )
    p_add.add_argument(
        "--stdout", default="", help="Override auto-detected StdOut log path"
    )
    p_add.add_argument(
        "--stderr", default="", help="Override auto-detected StdErr log path"
    )

    sub.add_parser("list", help="List currently watched Slurm jobs")

    p_rm = sub.add_parser("remove", help="Stop watching a Slurm job ID")
    p_rm.add_argument("job_id", help="Slurm job ID")

    p_poll = sub.add_parser(
        "poll", help="Run one poll pass (intended for crontab)"
    )
    p_poll.add_argument(
        "--auto",
        action="store_true",
        help="Auto-discover new batch jobs from squeue -u $USER",
    )
    p_poll.add_argument(
        "--autofix",
        action="store_true",
        help="Enable bounded autofix for auto-discovered jobs",
    )
    p_poll.add_argument(
        "--max-retries",
        type=int,
        default=2,
        help="Max autofix retries (cap: 2)",
    )
    p_poll.add_argument(
        "--max-time",
        default="24:00:00",
        help="Max walltime ceiling for TIMEOUT bumps",
    )
    p_poll.add_argument(
        "--ignore-partitions",
        default="interactive",
        help=(
            "Comma-separated partitions to skip in --auto mode (default: "
            "interactive; watches devel/gpu_devel)"
        ),
    )
    p_poll.add_argument(
        "--email",
        default="",
        help="Override SLURM_WATCH_EMAIL for auto-discovered jobs",
    )
    p_poll.add_argument(
        "--report-max-age-days",
        type=int,
        default=DEFAULT_REPORT_MAX_AGE_DAYS,
        help="Delete reports older than N days (default: 90; 0 disables)",
    )

    p_daemon = sub.add_parser("daemon", help="Poll continuously inside tmux")
    p_daemon.add_argument(
        "--interval",
        type=int,
        default=900,
        help="Seconds between polls (default: 900)",
    )
    p_daemon.add_argument(
        "--auto",
        action="store_true",
        help="Auto-discover new batch jobs from squeue -u $USER",
    )
    p_daemon.add_argument(
        "--autofix",
        action="store_true",
        help="Enable bounded autofix for auto-discovered jobs",
    )
    p_daemon.add_argument(
        "--max-retries",
        type=int,
        default=2,
        help="Max autofix retries (cap: 2)",
    )
    p_daemon.add_argument(
        "--max-time",
        default="24:00:00",
        help="Max walltime ceiling for TIMEOUT bumps",
    )
    p_daemon.add_argument(
        "--ignore-partitions",
        default="interactive",
        help=(
            "Comma-separated partitions to skip in --auto mode (default: "
            "interactive; watches devel/gpu_devel)"
        ),
    )
    p_daemon.add_argument(
        "--email",
        default="",
        help="Override SLURM_WATCH_EMAIL for auto-discovered jobs",
    )
    p_daemon.add_argument(
        "--report-max-age-days",
        type=int,
        default=DEFAULT_REPORT_MAX_AGE_DAYS,
        help="Delete reports older than N days (default: 90; 0 disables)",
    )

    return parser


def main() -> None:
    args = build_parser().parse_args()
    handlers = {
        "add": cmd_add,
        "list": cmd_list,
        "remove": cmd_remove,
        "poll": cmd_poll,
        "daemon": cmd_daemon,
    }
    handlers[args.cmd](args)


if __name__ == "__main__":
    main()
