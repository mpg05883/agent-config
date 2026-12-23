"""Randomized property tests for the pre-shell hook's handoff note gate."""

import importlib.util
import random
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

spec = importlib.util.spec_from_file_location(
    "pre_shell", ROOT / "hooks" / "pre_shell.py"
)
hook = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hook)

BASES = ("main", "dev", "release/1", "mainline", "Main", None)
EXTRAS = (
    "--fill",
    "--draft",
    "-d",
    "--title 'a; b && c'",
    "--body 'see -B dev'",
    '--body "--base main now"',
    "-t '--base=dev'",
    "--label bug",
)
CONTINUATIONS = {"posix": " \\\n  ", "powershell": " `\n  "}


def build_create(rng, dialect, base):
    options = rng.sample(EXTRAS, rng.randrange(4))
    if base:
        quote = rng.choice(("", "'", '"'))
        value = f"{quote}{base}{quote}"
        form = rng.choice(("--base {}", "--base={}", "-B {}", "-B{}"))
        options.append(form.format(value))
    rng.shuffle(options)
    command = "gh pr create"
    for option in options:
        command += rng.choice((" ", CONTINUATIONS[dialect])) + option
    return command


def test_base_is_read_in_a_known_dialect():
    rng = random.Random(0)
    for _ in range(3000):
        dialect = rng.choice(hook.DIALECTS)
        base = rng.choice(BASES)
        command = build_create(rng, dialect, base)
        targets = hook.find_pr_targets("Bash", {}, command, dialect)
        assert targets == [(base, None)], command


def test_base_is_read_in_an_unknown_dialect():
    rng = random.Random(3)
    for _ in range(3000):
        base = rng.choice(BASES)
        command = build_create(rng, rng.choice(hook.DIALECTS), base)
        targets = hook.find_pr_targets("Bash", {}, command, None)
        assert set(targets) == {(base, None)}, command


def test_handoff_note_names():
    rng = random.Random(1)
    pieces = ("a", "-", "_", ".", " ", "hand", "off", "md", "txt", "é", "/")
    for _ in range(3000):
        name = "".join(rng.choices(pieces, k=rng.randrange(1, 7)))
        if rng.random() < 0.5:
            name += rng.choice(("handoff", "HandOff")) + rng.choice(
                (".md", ".MD", ".mdx", "/a.md", "")
            )
        name = "".join(rng.choice((c, c.upper())) for c in name)
        last = name.split("/")[-1].casefold()
        expected = "handoff" in last and last[-3:] == ".md"
        assert hook.is_handoff_note(name) is expected, name


def git(repo, *args):
    subprocess.run(
        ["git", "-C", str(repo), *args], check=True, capture_output=True
    )


FILES = (
    "HANDOFF.md",
    "notes/a b-handoff.MD",
    "d/é_HandOff.md",
    "handoff/SKILL.md",
    "handoff.txt",
    "read.md",
)


def test_denied_exactly_when_main_gets_a_note(tmp_path):
    rng = random.Random(2)
    for index in range(20):
        repo = tmp_path / str(index)
        repo.mkdir()
        git(repo, "init", "-q", "-b", "feat")
        git(repo, "config", "user.email", "t@example.com")
        git(repo, "config", "user.name", "t")
        chosen = rng.sample(FILES, rng.randrange(1, len(FILES) + 1))
        for name in chosen:
            (repo / name).parent.mkdir(parents=True, exist_ok=True)
            (repo / name).write_text("x\n", encoding="utf-8")
        git(repo, "add", "-A")
        git(repo, "commit", "-qm", "files")
        notes = sorted(n for n in chosen if hook.is_handoff_note(n))
        for head in (None, "feat", "me:feat", "$B"):
            assert hook.find_handoff_notes(repo, head) == notes
            for base in BASES:
                reason = hook.find_handoff_problem(repo, [(base, head)])
                held = bool(notes) and base in ("main", None)
                assert (reason is not None) is held, (chosen, base, head)
                assert not reason or all(n in reason for n in notes)
        assert all((repo / name).exists() for name in chosen)
