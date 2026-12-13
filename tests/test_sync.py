"""Tests for cli/sync.sh and cli/setup.sh --install-cron."""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
SYNC_SCRIPT = REPO_ROOT / "cli" / "sync.sh"
SETUP_SCRIPT = REPO_ROOT / "cli" / "setup.sh"


def _find_working_bash() -> str | None:
    candidates = [
        r"C:\Program Files\Git\bin\bash.exe",
        shutil.which("bash"),
    ]
    for candidate in candidates:
        if not candidate or not Path(candidate).exists():
            continue
        try:
            res = subprocess.run(
                [candidate, "-c", "true"],
                capture_output=True,
                timeout=5,
                check=False,
            )
            if res.returncode == 0:
                return candidate
        except OSError:
            continue
    return None


BASH = _find_working_bash()
pytestmark = pytest.mark.skipif(BASH is None, reason="No runnable bash found")


def _git(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        check=True,
    )


def _init_remote_and_local(tmp_path: Path) -> tuple[Path, Path, Path]:
    """Create a bare origin, an upstream pusher clone, and a local clone."""
    bare = tmp_path / "origin.git"
    upstream = tmp_path / "upstream"
    local = tmp_path / "local"

    subprocess.run(
        ["git", "init", "--bare", "--initial-branch=main", str(bare)],
        capture_output=True,
        text=True,
        check=True,
    )
    subprocess.run(
        ["git", "clone", str(bare), str(upstream)],
        capture_output=True,
        text=True,
        check=True,
    )
    for repo in (upstream,):
        _git(repo, "config", "user.name", "Test")
        _git(repo, "config", "user.email", "test@example.com")

    (upstream / "AGENTS.md").write_text("v1\n", encoding="utf-8")
    _git(upstream, "add", "AGENTS.md")
    _git(upstream, "commit", "-m", "initial")
    _git(upstream, "push", "-u", "origin", "main")

    subprocess.run(
        ["git", "clone", str(bare), str(local)],
        capture_output=True,
        text=True,
        check=True,
    )
    _git(local, "config", "user.name", "Test")
    _git(local, "config", "user.email", "test@example.com")
    return bare, upstream, local


def _run_sync(
    local: Path, extra_env: dict[str, str] | None = None
) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["AGENTS_DIR"] = str(local)
    env["AGENTS_SYNC_SKIP_LINKS"] = "1"
    if extra_env:
        env.update(extra_env)
    return subprocess.run(
        [BASH, str(SYNC_SCRIPT)],
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )


def test_sync_up_to_date_is_quiet(tmp_path: Path) -> None:
    _, _, local = _init_remote_and_local(tmp_path)
    res = _run_sync(local)
    assert res.returncode == 0
    assert res.stdout == ""
    assert res.stderr == ""


def test_sync_pulls_new_commit(tmp_path: Path) -> None:
    _, upstream, local = _init_remote_and_local(tmp_path)
    (upstream / "AGENTS.md").write_text("v2\n", encoding="utf-8")
    _git(upstream, "add", "AGENTS.md")
    _git(upstream, "commit", "-m", "update")
    _git(upstream, "push", "origin", "main")

    res = _run_sync(local)
    assert res.returncode == 0, res.stderr
    assert "Updated " in res.stdout
    assert (local / "AGENTS.md").read_text(encoding="utf-8") == "v2\n"


def test_sync_local_ahead_is_quiet(tmp_path: Path) -> None:
    _, _, local = _init_remote_and_local(tmp_path)
    (local / "AGENTS.md").write_text("local-ahead\n", encoding="utf-8")
    _git(local, "add", "AGENTS.md")
    _git(local, "commit", "-m", "local commit")

    res = _run_sync(local)
    assert res.returncode == 0
    assert res.stdout == ""


def test_sync_skips_when_dirty(tmp_path: Path) -> None:
    _, upstream, local = _init_remote_and_local(tmp_path)
    (upstream / "AGENTS.md").write_text("v2\n", encoding="utf-8")
    _git(upstream, "add", "AGENTS.md")
    _git(upstream, "commit", "-m", "update")
    _git(upstream, "push", "origin", "main")

    (local / "AGENTS.md").write_text("dirty\n", encoding="utf-8")
    res = _run_sync(local)
    assert res.returncode != 0
    assert "uncommitted changes" in res.stderr
    assert (local / "AGENTS.md").read_text(encoding="utf-8") == "dirty\n"


def test_sync_fails_on_diverged_branch(tmp_path: Path) -> None:
    _, upstream, local = _init_remote_and_local(tmp_path)
    (upstream / "AGENTS.md").write_text("remote-change\n", encoding="utf-8")
    _git(upstream, "add", "AGENTS.md")
    _git(upstream, "commit", "-m", "remote")
    _git(upstream, "push", "origin", "main")

    (local / "AGENTS.md").write_text("local-change\n", encoding="utf-8")
    _git(local, "add", "AGENTS.md")
    _git(local, "commit", "-m", "local")

    res = _run_sync(local)
    assert res.returncode != 0
    assert "ff-only" in res.stderr


def test_install_cron_idempotent_and_replaces_legacy(tmp_path: Path) -> None:
    cron_store = tmp_path / "crontab.txt"
    cron_store.write_text(
        "*/15 * * * * python3 ~/.agents/scripts/slurm_watch.py poll\n"
        "0 9 * * * git -C ~/.agents pull --ff-only >> ~/.agents-pull.log "
        "2>&1\n"
        "0 * * * * bash ~/.agents/scripts/sync.sh >> ~/.agents/.sync.log "
        "2>&1\n",
        encoding="utf-8",
    )

    # Source only install_sync_cron from setup.sh with a mock crontab function
    # and run it twice
    snippet = (
        f'STORE="{cron_store.as_posix()}"\n'
        "crontab() {\n"
        '  if [[ "${1:-}" == "-l" ]]; then\n'
        '    cat "${STORE}"\n'
        '  elif [[ "${1:-}" == "-" ]]; then\n'
        '    cat > "${STORE}"\n'
        "  fi\n"
        "}\n"
        f'AGENTS_DIR="{tmp_path.as_posix()}/.agents"\n'
        f'eval "$(sed -n "/^install_sync_cron()/,/^}}/p" '
        f'"{SETUP_SCRIPT.as_posix()}")"\n'
        "install_sync_cron\n"
        "install_sync_cron\n"
    )
    res = subprocess.run(
        [BASH, "-c", snippet],
        capture_output=True,
        text=True,
        check=False,
    )
    assert res.returncode == 0, res.stderr

    lines = [
        ln
        for ln in cron_store.read_text(encoding="utf-8").splitlines()
        if ln.strip()
    ]
    assert any("slurm_watch.py" in ln for ln in lines)
    assert not any("git -C ~/.agents pull" in ln for ln in lines)
    assert not any(
        "scripts/sync.sh" in ln for ln in lines
    )  # pre-move entry replaced
    sync_lines = [ln for ln in lines if "cli/sync.sh" in ln]
    assert len(sync_lines) == 1
    assert sync_lines[0].startswith("0 * * * * ")


@pytest.mark.parametrize("linked", (True, False))
def test_sync_relinks_only_a_linked_install(
    linked: bool, tmp_path: Path
) -> None:
    _, upstream, local = _init_remote_and_local(tmp_path)
    home = tmp_path / "home"
    (home / ".claude").mkdir(parents=True)
    (upstream / "cli").mkdir()
    (upstream / "cli" / "setup.sh").write_text(
        'echo "$1" >> "${HOME}/calls"\n', encoding="utf-8", newline="\n"
    )
    _git(upstream, "add", "cli")
    _git(upstream, "commit", "-m", "add setup")
    _git(upstream, "push", "origin", "main")
    if linked:
        os.link(local / "AGENTS.md", home / ".claude" / "CLAUDE.md")

    res = _run_sync(
        local, {"HOME": home.as_posix(), "AGENTS_SYNC_SKIP_LINKS": "0"}
    )

    assert res.returncode == 0, res.stderr
    calls = (home / "calls").read_text(encoding="utf-8").split()
    assert calls == (["--links-only"] if linked else []) + ["--hooks-only"]
