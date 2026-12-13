"""Randomized property tests for scripts/skill_usage.py."""

import importlib.util
import itertools
import json
import os
import random
import string
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

spec = importlib.util.spec_from_file_location(
    "skill_usage", ROOT / "scripts" / "skill_usage.py"
)
skill_usage = importlib.util.module_from_spec(spec)
spec.loader.exec_module(skill_usage)

NAME_CHARS = string.ascii_lowercase + string.digits + "_-."
SEPS = ("/", "\\", "\\\\")
ROOT_PARTS = (
    (".agents",),
    (".codex",),
    (".claude",),
    (".gemini", "config"),
)
SUBDIR_PARTS = (
    ("skills",),
    ("non-claude-skills",),
    ("non-coding-skills",),
    ("skills-extra", "non-claude"),
    ("skills-extra", "gemini"),
    ("web", "skills"),
)
HOST_PREFIXES = (
    "/home/user",
    "/Users/mike",
    "C:\\Users\\Mike",
    "D:/work/home",
)
NON_READ_TOOLS = ("edit_file", "write_file", "run_command", "grep_search")
ARG_KEYS = ("Path", "AbsolutePath", "file_path", "target")


def make_skill_name(rng):
    length = rng.randint(2, 14)
    first = rng.choice(string.ascii_lowercase)
    middle = "".join(rng.choice(NAME_CHARS) for _ in range(length - 2))
    last = rng.choice(string.ascii_lowercase + string.digits)
    return first + middle + last


def join_parts(parts, sep):
    return sep.join(parts)


def make_installed_path(rng, name):
    sep = rng.choice(SEPS)
    prefix = rng.choice(HOST_PREFIXES)
    root = rng.choice(ROOT_PARTS)
    subdir = rng.choice(SUBDIR_PARTS)
    path = join_parts((prefix, *root, *subdir, name, "SKILL.md"), sep)
    if rng.random() < 0.3:
        path = f'"{path}"'
    return path


def make_excluded_path(rng, name):
    sep = rng.choice(SEPS)
    prefix = rng.choice(HOST_PREFIXES)
    kind = rng.randrange(5)
    if kind == 0:
        parts = (
            prefix,
            ".gemini",
            "antigravity",
            "builtin",
            "skills",
            name,
            "SKILL.md",
        )
    elif kind == 1:
        plugin = make_skill_name(rng)
        parts = (
            prefix,
            ".gemini",
            "config",
            "plugins",
            plugin,
            "skills",
            name,
            "SKILL.md",
        )
    elif kind == 2:
        root = rng.choice(ROOT_PARTS)
        parts = (prefix, *root, "skills", "archive", name, "SKILL.md")
    elif kind == 3:
        parts = (prefix, "repo", "skills", name, "SKILL.md")
    else:
        root = rng.choice(ROOT_PARTS)
        other = rng.choice(("README.md", "notes.md", "SKILL.txt", "run.py"))
        parts = (prefix, *root, "skills", name, other)
    return join_parts(parts, sep)


def test_opened_skill_re_extracts_installed_paths_across_roots_and_seps():
    rng = random.Random(0)
    for _ in range(2000):
        name = make_skill_name(rng)
        path = make_installed_path(rng, name)
        assert skill_usage.OPENED_SKILL_RE.findall(path) == [name], path


def test_opened_skill_re_rejects_builtins_plugins_archives_and_other_files():
    rng = random.Random(1)
    for _ in range(2000):
        name = make_skill_name(rng)
        path = make_excluded_path(rng, name)
        assert skill_usage.OPENED_SKILL_RE.findall(path) == [], path


def make_usage_record(rng, name):
    path = make_installed_path(rng, name)
    if rng.random() < 0.5:
        body = f"Use {name}\n{path}\n"
        return {
            "type": "USER_INPUT",
            "content": f"prefix <SKILL>{body}</SKILL> suffix",
        }
    tool = rng.choice(tuple(skill_usage.AGY_READ_TOOLS))
    key = rng.choice(ARG_KEYS)
    return {
        "type": "PLANNER_RESPONSE",
        "tool_calls": [{"name": tool, "args": {key: path}}],
    }


def make_noise_line(rng, name):
    kind = rng.randrange(5)
    if kind == 0:
        path = make_installed_path(rng, name)
        return json.dumps({"type": "USER_INPUT", "content": f"read {path}"})
    if kind == 1:
        path = make_installed_path(rng, name)
        tool = rng.choice(NON_READ_TOOLS)
        return json.dumps(
            {
                "type": "PLANNER_RESPONSE",
                "tool_calls": [{"name": tool, "args": {"Path": path}}],
            }
        )
    if kind == 2:
        path = make_excluded_path(rng, name)
        tool = rng.choice(tuple(skill_usage.AGY_READ_TOOLS))
        return json.dumps(
            {
                "type": "PLANNER_RESPONSE",
                "tool_calls": [{"name": tool, "args": {"Path": path}}],
            }
        )
    if kind == 3:
        path = make_installed_path(rng, name)
        return f"{{broken json containing {path}"
    return json.dumps({"type": "OTHER", "content": "no skill reference"})


def test_antigravity_usage_oracle_dedup_and_noise_invariance(tmp_path):
    rng = random.Random(2)
    cutoff = 1_700_000_000

    for trial in range(40):
        brain = tmp_path / f"trial-{trial}"
        brain.mkdir()
        tracked = [f"skill-{i}" for i in range(rng.randint(1, 6))]
        untracked = [f"extra-{i}" for i in range(rng.randint(1, 3))]
        pool = tracked + untracked

        expected = dict.fromkeys(tracked, 0)
        recent_sessions = 0

        for idx in range(rng.randint(0, 6)):
            is_recent = rng.random() < 0.7
            is_compact = rng.random() < 0.8
            filename = (
                "transcript.jsonl" if is_compact else "transcript_full.jsonl"
            )
            log_dir = brain / f"conv-{idx}" / ".system_generated" / "logs"
            log_dir.mkdir(parents=True)

            lines = []
            session_used = set()
            for _ in range(rng.randint(0, 5)):
                chosen = rng.choice(pool)
                session_used.add(chosen)
                for _ in range(rng.randint(1, 3)):
                    lines.append(json.dumps(make_usage_record(rng, chosen)))
            for _ in range(rng.randint(0, 5)):
                lines.append(make_noise_line(rng, rng.choice(pool)))
            rng.shuffle(lines)

            transcript = log_dir / filename
            transcript.write_text("\n".join(lines) + "\n", encoding="utf-8")
            mtime = (
                cutoff + rng.randint(0, 1000)
                if is_recent
                else cutoff - rng.randint(1, 1000)
            )
            os.utime(transcript, (mtime, mtime))

            if is_recent and is_compact:
                recent_sessions += 1
                for name in session_used & expected.keys():
                    expected[name] += 1

        got = skill_usage.antigravity_usage(tracked, brain, since=cutoff)
        assert got == expected
        assert set(got.keys()) == set(tracked)
        assert all(0 <= count <= recent_sessions for count in got.values())
        assert (
            skill_usage.antigravity_usage(
                (name for name in tracked), brain, since=cutoff
            )
            == expected
        )


def test_antigravity_usage_is_monotonic_in_since_cutoff(tmp_path):
    rng = random.Random(3)
    skills = ["alpha", "beta", "gamma"]
    timestamps = [1_700_000_000 + i * 1000 for i in range(8)]

    for idx, ts in enumerate(timestamps):
        log_dir = tmp_path / f"conv-{idx}" / ".system_generated" / "logs"
        log_dir.mkdir(parents=True)
        chosen = rng.sample(skills, k=rng.randint(1, len(skills)))
        lines = [json.dumps(make_usage_record(rng, name)) for name in chosen]
        transcript = log_dir / "transcript.jsonl"
        transcript.write_text("\n".join(lines) + "\n", encoding="utf-8")
        os.utime(transcript, (ts, ts))

    cutoffs = sorted([timestamps[0] - 500, *timestamps, timestamps[-1] + 500])
    snapshots = [
        skill_usage.antigravity_usage(skills, tmp_path, since=c)
        for c in cutoffs
    ]
    for earlier, later in itertools.pairwise(snapshots):
        for name in skills:
            assert earlier[name] >= later[name]
    assert snapshots[-1] == dict.fromkeys(skills, 0)


def test_find_skills_includes_all_roots_and_excludes_archive(tmp_path):
    rng = random.Random(4)
    for trial in range(25):
        repo = tmp_path / f"repo-{trial}"
        expected = {}
        seen = set()
        for root in skill_usage.SKILL_ROOTS:
            for _ in range(rng.randint(0, 3)):
                name = make_skill_name(rng)
                if name in seen:
                    continue
                seen.add(name)
                skill_dir = repo / root / name
                skill_dir.mkdir(parents=True)
                (skill_dir / "SKILL.md").write_text("# s\n", encoding="utf-8")
                expected[name] = skill_dir
            archived = repo / root / "archive" / f"old-{trial}"
            archived.mkdir(parents=True)
            (archived / "SKILL.md").write_text("# old\n", encoding="utf-8")

        web_skill = repo / "web" / "skills" / f"web-{trial}"
        web_skill.mkdir(parents=True)
        (web_skill / "SKILL.md").write_text("# web\n", encoding="utf-8")

        assert skill_usage.find_skills(repo) == expected
