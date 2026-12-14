"""Randomized properties of publish_check and hook registration."""

import contextlib
import copy
import io
import json
import os
import random
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "hooks"))
sys.path.insert(0, str(ROOT / "scripts"))
import publish_check  # noqa: E402
import register_hooks  # noqa: E402


class PublishCheckPropertiesTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        (self.root / "docs").mkdir()
        self.state = self.root / ".git" / publish_check.STATE_NAME
        finder = mock.patch.object(
            publish_check.hook_io, "find_git_path", return_value=self.state
        )
        finder.start()
        self.addCleanup(finder.stop)

    def run_hook(self, payload, entrypoint="cli", attended="1", args=()):
        stdin = io.StringIO(payload)
        out = io.StringIO()
        env = {
            "CLAUDE_CODE_ENTRYPOINT": entrypoint,
            "CLAUDE_CODE_SESSION_ATTENDED": attended,
        }
        with (
            mock.patch.object(sys, "stdin", stdin),
            mock.patch.dict(os.environ, env),
            contextlib.redirect_stdout(out),
        ):
            code = publish_check.main(["--agents-dir", str(self.root), *args])
        self.assertEqual(code, 0)
        return out.getvalue()

    def test_each_session_is_asked_once_per_new_version(self):
        for seed in range(100):
            rng = random.Random(seed)
            self.state.unlink(missing_ok=True)
            current, asked, marked, version = {}, set(), {}, 0
            for relative, _, _ in publish_check.PAGES.values():
                (self.root / relative).unlink(missing_ok=True)
            for _ in range(30):
                name = rng.choice(list(publish_check.PAGES))
                path = self.root / publish_check.PAGES[name][0]
                op = rng.choice(["edit", "stop", "stop", "mark", "quiet"])
                if op == "edit":
                    # Versions repeat, as when a branch switch reverts a page.
                    version = rng.randint(1, max(version, 1) + 1)
                    path.write_text(f"v{version}", encoding="utf-8")
                    current[name] = publish_check.hash_page(path)
                elif op == "mark" and name in current:
                    marked[name] = current[name]
                    args = ("--mark", name, current[name])
                    self.run_hook("", args=args)
                elif op == "quiet":
                    payload, entry, attended = rng.choice(
                        [
                            ({"stop_hook_active": True}, "cli", "1"),
                            ({"session_id": "s"}, "sdk-cli", "0"),
                            ({"session_id": "s"}, "claude-desktop", "0"),
                        ]
                    )
                    out = self.run_hook(json.dumps(payload), entry, attended)
                    self.assertEqual(out, "")
                elif op == "stop":
                    session = rng.choice(["a", "b", "c"])
                    out = self.run_hook(json.dumps({"session_id": session}))
                    due = {
                        (n, d)
                        for n, d in current.items()
                        # A clone that never published is never asked.
                        if marked
                        and marked.get(n) != d
                        and (session, n, d) not in asked
                    }
                    reason = json.loads(out)["reason"] if out else ""
                    got = {
                        (n, d)
                        for n, d in current.items()
                        if f"--mark {n} {d}" in reason
                    }
                    self.assertEqual(got, due, f"seed {seed}")
                    asked |= {(session, n, d) for n, d in due}

    def test_garbage_state_and_payload_never_crash(self):
        path = self.root / "docs" / "hooks.html"
        path.write_text("page", encoding="utf-8")
        atoms = [None, True, 1, "x", [], {}, ["s", "x"], {"hooks": 1}]
        for seed in range(300):
            rng = random.Random(seed)
            data = {
                k: rng.choice(atoms) for k in ("published", "asked", "other")
            }
            raw = rng.choice(
                [json.dumps(data), json.dumps(rng.choice(atoms)), "{", ""]
            )
            self.state.write_bytes(
                rng.choice([raw.encode(), rng.randbytes(20)])
            )
            payload = rng.choice(
                [json.dumps(rng.choice(atoms)), "{", "", json.dumps(data)]
            )
            out = self.run_hook(payload)
            if out:
                self.assertEqual(json.loads(out)["decision"], "block")


class RegisterPropertiesTest(unittest.TestCase):
    def test_registering_is_idempotent_and_keeps_user_hooks(self):
        agents = Path("/home/u/.agents")
        builders = (
            register_hooks.build_claude_hooks,
            register_hooks.build_codex_hooks,
        )
        for seed in range(200):
            rng = random.Random(seed)
            mine = [
                {"type": "command", "command": f"python /opt/{i}/{script}"}
                for i, script in enumerate(
                    rng.sample(register_hooks.OUR_SCRIPTS, rng.randint(1, 4))
                )
            ]
            hooks = {"Stop": [{"hooks": copy.deepcopy(mine)}]}
            wanted = rng.choice(builders)(agents)
            register_hooks.replace_entries(hooks, wanted, agents)
            once = copy.deepcopy(hooks)
            register_hooks.replace_entries(
                hooks, copy.deepcopy(wanted), agents
            )
            self.assertEqual(hooks, once, f"seed {seed}")
            kept = [h for e in hooks["Stop"] for h in e["hooks"]]
            for hook in mine:
                self.assertIn(hook, kept, f"seed {seed}")


if __name__ == "__main__":
    unittest.main()
