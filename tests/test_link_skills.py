"""Tests for scripts/link_skills.py."""

from __future__ import annotations

import importlib.util
import os
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("link_skills", REPO_ROOT / "scripts" / "link_skills.py")
link_skills = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(link_skills)

windows_only = pytest.mark.skipif(os.name != "nt", reason="junctions are Windows-only")


def _symlinks_allowed(tmp_path: Path) -> bool:
    probe = tmp_path / "probe"
    try:
        os.symlink(tmp_path, probe, target_is_directory=True)
    except OSError:
        return False
    probe.unlink()
    return True


def _make_skill(source: Path, name: str) -> Path:
    skill = source / name
    skill.mkdir(parents=True)
    (skill / "SKILL.md").write_text(f"---\nname: {name}\n---\n", encoding="utf-8")
    return skill


def _junction(target: Path, link: Path) -> None:
    import _winapi

    _winapi.CreateJunction(str(target), str(link))


@pytest.fixture
def dirs(tmp_path: Path):
    source, dest = tmp_path / "src", tmp_path / "dest"
    source.mkdir()
    if not _symlinks_allowed(tmp_path):
        pytest.skip("symlink creation not permitted here")
    return source, dest


def test_new_skill_gets_symlink(dirs):
    source, dest = dirs
    _make_skill(source, "alpha")
    (source / "notes").mkdir()  # no SKILL.md: skipped

    link_skills.link_skills(source, dest)

    assert os.path.islink(dest / "alpha")
    assert (dest / "alpha" / "SKILL.md").is_file()
    assert not os.path.lexists(dest / "notes")


@windows_only
def test_junction_to_same_skill_is_upgraded(dirs):
    source, dest = dirs
    skill = _make_skill(source, "alpha")
    dest.mkdir()
    _junction(skill, dest / "alpha")

    link_skills.link_skills(source, dest)

    assert os.path.islink(dest / "alpha")
    assert not os.path.isjunction(dest / "alpha")
    assert (skill / "SKILL.md").is_file()  # the skill's files survive
    assert not os.path.lexists(dest / "alpha.symlink-tmp")


@windows_only
def test_junction_to_other_folder_is_left_alone(dirs, tmp_path):
    source, dest = dirs
    _make_skill(source, "alpha")
    elsewhere = _make_skill(tmp_path / "other", "alpha")
    dest.mkdir()
    _junction(elsewhere, dest / "alpha")

    link_skills.link_skills(source, dest)

    assert os.path.isjunction(dest / "alpha")


def test_plain_folder_is_left_alone(dirs):
    source, dest = dirs
    _make_skill(source, "alpha")
    (dest / "alpha").mkdir(parents=True)
    (dest / "alpha" / "local.txt").write_text("keep", encoding="utf-8")

    link_skills.link_skills(source, dest)

    assert not os.path.islink(dest / "alpha")
    assert (dest / "alpha" / "local.txt").read_text(encoding="utf-8") == "keep"


def test_dangling_link_is_replaced(dirs, tmp_path):
    source, dest = dirs
    _make_skill(source, "alpha")
    gone = tmp_path / "gone"
    gone.mkdir()
    dest.mkdir()
    os.symlink(gone, dest / "alpha", target_is_directory=True)
    gone.rmdir()

    link_skills.link_skills(source, dest)

    assert (dest / "alpha" / "SKILL.md").is_file()


def test_rerun_is_idempotent(dirs):
    source, dest = dirs
    _make_skill(source, "alpha")
    link_skills.link_skills(source, dest)
    link_skills.link_skills(source, dest)

    assert sorted(p.name for p in dest.iterdir()) == ["alpha"]
