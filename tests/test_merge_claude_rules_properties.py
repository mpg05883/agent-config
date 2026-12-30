"""Randomized property tests for scripts/merge_claude_rules.py."""

from __future__ import annotations

import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from merge_claude_rules import DENY_RULES, main  # noqa: E402
from register_hooks import main as register_main  # noqa: E402

TEXT = ["", "a", "Bash(ls)", "é中\U0001f600", '"\\\n\t', "\ud800", "__x"]


def _value(rng: random.Random, depth: int = 0) -> object:
    scalars = [None, True, False, 0, -7, 10**30, 1.5, -0.0, rng.choice(TEXT)]
    if depth > 2 or rng.random() < 0.6:
        return rng.choice(scalars)
    size = rng.randrange(4)
    if rng.random() < 0.5:
        return [_value(rng, depth + 1) for _ in range(size)]
    return {rng.choice(TEXT): _value(rng, depth + 1) for _ in range(size)}


def _settings(rng: random.Random) -> dict:
    data = {f"k{i}": _value(rng) for i in range(rng.randrange(4))}
    if rng.random() < 0.3:
        data["hooks"] = {
            "Stop": [{"hooks": [{"type": "command", "command": "mine"}]}]
        }
    if rng.random() < 0.8:
        perms = {f"p{i}": _value(rng) for i in range(rng.randrange(3))}
        if rng.random() < 0.8:
            pool = [*DENY_RULES, "Bash(sudo *)", "Read(./.env)", ""]
            perms["deny"] = [
                rng.choice(pool) for _ in range(rng.randrange(16))
            ]
        data["permissions"] = perms
    items = list(data.items())
    rng.shuffle(items)
    return dict(items)


def _exact(value: object) -> str:
    """Compare JSON values without treating 1, 1.0 and True as equal."""
    return json.dumps(value)


def _without_deny(data: dict) -> dict:
    perms = data.get("permissions", {})
    rest = {k: v for k, v in perms.items() if k != "deny"}
    return {**data, "permissions": rest}


def _write(rng: random.Random, path: Path, data: object) -> None:
    text = json.dumps(
        data,
        indent=rng.choice([None, 2, 4]),
        ensure_ascii=True,
    )
    path.write_text(text, encoding="utf-8")


def test_merge_adds_only_missing_rules_and_is_idempotent(tmp_path: Path):
    rng = random.Random(0)
    path = tmp_path / ".claude" / "settings.json"
    path.parent.mkdir()
    for case in range(400):
        before = _settings(rng)
        _write(rng, path, before)

        main(["--home", str(tmp_path)])
        first = path.read_bytes()
        after = json.loads(first)
        main(["--home", str(tmp_path)])

        old = before.get("permissions", {}).get("deny", [])
        added = [rule for rule in DENY_RULES if rule not in old]
        assert after["permissions"]["deny"] == old + added, case
        assert _exact(_without_deny(after)) == _exact(_without_deny(before))
        assert path.read_bytes() == first, case


def test_setup_order_converges_and_keeps_settings(tmp_path: Path):
    """setup.sh registers the hooks, then merges, on every full run."""
    rng = random.Random(1)
    path = tmp_path / ".claude" / "settings.json"
    path.parent.mkdir()
    args = ["--home", str(tmp_path)]
    for case in range(100):
        before = _settings(rng)
        _write(rng, path, before)

        register_main(args)
        main(args)
        first = path.read_bytes()
        register_main(args)
        main(args)

        assert path.read_bytes() == first, case
        after = json.loads(first)
        assert set(DENY_RULES) <= set(after["permissions"]["deny"])
        for key, value in before.items():
            if key not in ("hooks", "permissions"):
                assert _exact(after[key]) == _exact(value), case
        if "hooks" in before:
            assert before["hooks"]["Stop"][0] in after["hooks"]["Stop"]


def test_unmergeable_files_keep_their_bytes(tmp_path: Path):
    rng = random.Random(2)
    path = tmp_path / ".claude" / "settings.json"
    path.parent.mkdir()
    for case in range(300):
        kind = rng.randrange(5)
        value = _value(rng)
        if kind == 0:
            raw = json.dumps([value]).encode()
        elif kind == 1:
            bad = value if not isinstance(value, dict) else [value]
            raw = json.dumps({"permissions": bad}).encode()
        elif kind == 2:
            bad = value if not isinstance(value, list) else {"x": value}
            raw = json.dumps({"permissions": {"deny": bad}}).encode()
        elif kind == 3:
            # Truncated object.
            raw = json.dumps({"a": value}).encode()[:-1]
        else:
            # Not UTF-8, or starting with a byte-order mark.
            raw = rng.choice([b"\xff\xfe{}", b"\xef\xbb\xbf{}"])
        path.write_bytes(raw)

        assert main(["--home", str(tmp_path)]) == 0
        assert path.read_bytes() == raw, case
