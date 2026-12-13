"""Tests for scripts/link_skills.py."""

from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "link_skills.py"
_spec = importlib.util.spec_from_file_location("link_skills", SCRIPT)
link_skills = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(link_skills)

windows_only = pytest.mark.skipif(
    os.name != "nt", reason="junctions are Windows-only"
)


def _symlinks_allowed(tmp_path: Path) -> bool:
    probe = tmp_path / "probe"
    try:
        os.symlink(tmp_path, probe, target_is_directory=True)
    except OSError:
        return False
    probe.unlink()
    return True


def _can_create_junctions(tmp_path: Path) -> bool:
    """Return whether this process can create Windows NTFS junctions."""
    if os.name != "nt":
        return False
    import _winapi

    target = tmp_path / "junction-probe-target"
    probe = tmp_path / "junction-probe"
    target.mkdir()
    try:
        _winapi.CreateJunction(str(target), str(probe))
    except OSError:
        return False
    finally:
        if probe.exists(follow_symlinks=False):
            probe.rmdir()
        target.rmdir()
    return True


def _make_skill(source: Path, name: str) -> Path:
    skill = source / name
    skill.mkdir(parents=True)
    (skill / "SKILL.md").write_text(
        f"---\nname: {name}\n---\n", encoding="utf-8"
    )
    return skill


def _junction(target: Path, link: Path) -> None:
    import _winapi

    _winapi.CreateJunction(str(target), str(link))


def _refuse_symlinks(*args, **kwargs):
    error = OSError("A required privilege is not held by the client")
    error.winerror = link_skills.ERROR_PRIVILEGE_NOT_HELD
    raise error


@pytest.fixture
def dirs(tmp_path: Path):
    source, dest = tmp_path / "src", tmp_path / "dest"
    source.mkdir()
    return source, dest


@pytest.fixture
def symlinks(tmp_path: Path):
    if not _symlinks_allowed(tmp_path):
        pytest.skip("symlink creation not permitted here")


@pytest.fixture
def junctions(tmp_path: Path):
    if not _can_create_junctions(tmp_path):
        pytest.skip("junction creation not permitted here")


def test_new_skill_gets_symlink(dirs, symlinks):
    source, dest = dirs
    _make_skill(source, "alpha")
    (source / "notes").mkdir()  # no SKILL.md: skipped

    link_skills.link_skills(source, dest)

    assert os.path.islink(dest / "alpha")
    assert (dest / "alpha" / "SKILL.md").is_file()
    assert not os.path.lexists(dest / "notes")


@windows_only
def test_refused_symlink_falls_back_to_junction(dirs, junctions, monkeypatch):
    source, dest = dirs
    _make_skill(source, "alpha")
    monkeypatch.setattr(link_skills.os, "symlink", _refuse_symlinks)

    link_skills.link_skills(source, dest)

    assert link_skills._is_junction(dest / "alpha")
    assert (dest / "alpha" / "SKILL.md").is_file()


@windows_only
def test_junction_to_same_skill_is_upgraded(dirs, symlinks, junctions):
    source, dest = dirs
    skill = _make_skill(source, "alpha")
    dest.mkdir()
    _junction(skill, dest / "alpha")

    link_skills.link_skills(source, dest)

    assert os.path.islink(dest / "alpha")
    assert not link_skills._is_junction(dest / "alpha")
    assert (skill / "SKILL.md").is_file()  # the skill's files survive
    assert sorted(p.name for p in dest.iterdir()) == ["alpha"]


@windows_only
def test_failed_swap_restores_junction(dirs, symlinks, junctions, monkeypatch):
    source, dest = dirs
    skill = _make_skill(source, "alpha")
    dest.mkdir()
    _junction(skill, dest / "alpha")
    real_replace = os.replace

    def fail_on_tmp(src, dst):
        if str(src).endswith(link_skills.TMP_SUFFIX):
            raise PermissionError("file in use")
        real_replace(src, dst)

    monkeypatch.setattr(link_skills.os, "replace", fail_on_tmp)

    link_skills.link_skills(source, dest)

    assert link_skills._is_junction(dest / "alpha")
    assert (dest / "alpha" / "SKILL.md").is_file()
    assert sorted(p.name for p in dest.iterdir()) == ["alpha"]


@windows_only
def test_killed_swap_leftovers_are_recovered(dirs, symlinks, junctions):
    source, dest = dirs
    skill = _make_skill(source, "alpha")
    dest.mkdir()
    # State after a run killed between setting the junction aside and the final
    # rename.
    os.symlink(
        skill,
        dest / ("alpha" + link_skills.TMP_SUFFIX),
        target_is_directory=True,
    )
    _junction(skill, dest / ("alpha" + link_skills.OLD_SUFFIX))

    link_skills.link_skills(source, dest)

    assert os.path.islink(dest / "alpha")
    assert sorted(p.name for p in dest.iterdir()) == ["alpha"]
    assert (skill / "SKILL.md").is_file()


@windows_only
def test_junction_to_other_folder_is_left_alone(dirs, junctions, tmp_path):
    source, dest = dirs
    _make_skill(source, "alpha")
    elsewhere = _make_skill(tmp_path / "other", "alpha")
    dest.mkdir()
    _junction(elsewhere, dest / "alpha")

    link_skills.link_skills(source, dest)

    assert link_skills._is_junction(dest / "alpha")
    assert os.path.samefile(dest / "alpha", elsewhere)


def test_plain_folder_is_left_alone(dirs):
    source, dest = dirs
    _make_skill(source, "alpha")
    (dest / "alpha").mkdir(parents=True)
    (dest / "alpha" / "local.txt").write_text("keep", encoding="utf-8")

    link_skills.link_skills(source, dest)

    assert not os.path.islink(dest / "alpha")
    assert (dest / "alpha" / "local.txt").read_text(encoding="utf-8") == "keep"


def test_dangling_link_is_replaced(dirs, symlinks, tmp_path):
    source, dest = dirs
    _make_skill(source, "alpha")
    gone = tmp_path / "gone"
    gone.mkdir()
    dest.mkdir()
    os.symlink(gone, dest / "alpha", target_is_directory=True)
    gone.rmdir()

    link_skills.link_skills(source, dest)

    assert (dest / "alpha" / "SKILL.md").is_file()


def test_one_failing_skill_does_not_stop_the_rest(dirs, symlinks, monkeypatch):
    source, dest = dirs
    _make_skill(source, "alpha")
    _make_skill(source, "beta")
    real_make_link = link_skills._make_link

    def fail_alpha(skill, link):
        if skill.name == "alpha":
            raise PermissionError("denied")
        real_make_link(skill, link)

    monkeypatch.setattr(link_skills, "_make_link", fail_alpha)

    link_skills.link_skills(source, dest)

    assert not os.path.lexists(dest / "alpha")
    assert (dest / "beta" / "SKILL.md").is_file()


def test_rerun_is_idempotent(dirs, symlinks):
    source, dest = dirs
    _make_skill(source, "alpha")
    link_skills.link_skills(source, dest)
    link_skills.link_skills(source, dest)

    assert sorted(p.name for p in dest.iterdir()) == ["alpha"]


def test_script_prints_nothing_even_on_error(dirs, tmp_path):
    source, dest = dirs
    _make_skill(source, "alpha")
    ok = subprocess.run(
        [sys.executable, str(SCRIPT), str(source), str(dest)],
        capture_output=True,
        text=True,
    )
    missing = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            str(tmp_path / "no-such-source"),
            str(dest),
        ],
        capture_output=True,
        text=True,
    )

    assert (ok.returncode, ok.stdout, ok.stderr) == (0, "", "")
    assert (missing.returncode, missing.stdout, missing.stderr) == (0, "", "")
