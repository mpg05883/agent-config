"""Tests for scripts/merge_claude_rules.py."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

SCRIPT = (
    Path(__file__).resolve().parents[1] / "scripts" / "merge_claude_rules.py"
)


def _run(home: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--home", str(home)],
        capture_output=True,
        text=True,
        check=True,
    )


def _settings(home: Path) -> Path:
    path = home / ".claude" / "settings.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def _deny(path: Path) -> list[str]:
    return json.loads(path.read_text(encoding="utf-8"))["permissions"]["deny"]


def test_missing_settings_gets_deny_rules(tmp_path: Path):
    _run(tmp_path)

    deny = _deny(tmp_path / ".claude" / "settings.json")
    assert "Bash(git reset --hard*)" in deny
    assert "Read(~/.ssh/**)" in deny


def test_existing_settings_are_kept_and_reruns_add_nothing(tmp_path: Path):
    path = _settings(tmp_path)
    mine = {
        "theme": "dark",
        "permissions": {"allow": ["Bash(ls)"], "deny": ["Bash(sudo *)"]},
    }
    path.write_text(json.dumps(mine), encoding="utf-8")

    _run(tmp_path)
    first = path.read_text(encoding="utf-8")
    _run(tmp_path)

    data = json.loads(first)
    assert data["theme"] == "dark"
    assert data["permissions"]["allow"] == ["Bash(ls)"]
    assert data["permissions"]["deny"][0] == "Bash(sudo *)"
    assert len(set(_deny(path))) == len(_deny(path))
    assert path.read_text(encoding="utf-8") == first


def test_unexpected_shapes_are_left_alone(tmp_path: Path):
    path = _settings(tmp_path)
    for text in (
        "{not json",
        '{"permissions": []}',
        '{"permissions": {"deny": "x"}}',
    ):
        path.write_text(text, encoding="utf-8")

        result = _run(tmp_path)

        assert path.read_text(encoding="utf-8") == text
        assert "[warn]" in result.stderr
