import importlib.util
import os
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "slurm_watch.py"


def load_module():
    spec = importlib.util.spec_from_file_location("slurm_watch", SCRIPT)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class SlurmWatchPruningTest(unittest.TestCase):
    def setUp(self):
        self.mod = load_module()
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.state_dir = Path(temp.name)
        self.reports_dir = self.state_dir / "reports"
        self.reports_dir.mkdir()
        self.mod.STATE_DIR = self.state_dir
        self.mod.JOBS_FILE = self.state_dir / "jobs.json"
        self.mod.SEEN_FILE = self.state_dir / "seen.json"
        self.mod.REPORTS_DIR = self.reports_dir
        self.mod.LOCK_FILE = self.state_dir / "poll.lock"
        self.mod.CRON_LOG_FILE = self.state_dir / "cron.log"

    def test_prunes_old_reports_and_preserves_recent_and_state_files(self):
        now = 1_800_000_000.0
        old_report = self.reports_dir / "100_completed.md"
        recent_report = self.reports_dir / "101_completed.md"
        non_md = self.reports_dir / "notes.txt"
        subdir = self.reports_dir / "nested"
        subdir.mkdir()

        old_report.write_text("old", encoding="utf-8")
        recent_report.write_text("recent", encoding="utf-8")
        non_md.write_text("keep", encoding="utf-8")
        self.mod.JOBS_FILE.write_text("{}", encoding="utf-8")
        self.mod.SEEN_FILE.write_text('["100"]', encoding="utf-8")
        self.mod.LOCK_FILE.write_text("12345", encoding="utf-8")

        old_mtime = now - (91 * 86400)
        recent_mtime = now - (10 * 86400)
        os.utime(old_report, (old_mtime, old_mtime))
        os.utime(non_md, (old_mtime, old_mtime))
        os.utime(recent_report, (recent_mtime, recent_mtime))
        os.utime(self.mod.JOBS_FILE, (old_mtime, old_mtime))
        os.utime(self.mod.SEEN_FILE, (old_mtime, old_mtime))
        os.utime(self.mod.LOCK_FILE, (old_mtime, old_mtime))

        pruned = self.mod.prune_old_files(report_max_age_days=90, now=now)

        self.assertEqual(pruned, 1)
        self.assertFalse(old_report.exists())
        self.assertTrue(recent_report.exists())
        self.assertTrue(non_md.exists())
        self.assertTrue(subdir.is_dir())
        self.assertTrue(self.mod.JOBS_FILE.exists())
        self.assertTrue(self.mod.SEEN_FILE.exists())
        self.assertTrue(self.mod.LOCK_FILE.exists())

    def test_zero_max_age_disables_report_pruning(self):
        now = 1_800_000_000.0
        old_report = self.reports_dir / "100_failed.md"
        old_report.write_text("old", encoding="utf-8")
        old_mtime = now - (365 * 86400)
        os.utime(old_report, (old_mtime, old_mtime))

        pruned = self.mod.prune_old_files(report_max_age_days=0, now=now)

        self.assertEqual(pruned, 0)
        self.assertTrue(old_report.exists())

    def test_truncates_oversized_cron_log_on_line_boundary(self):
        lines = [f"line-{i:04d} payload\n" for i in range(100)]
        self.mod.CRON_LOG_FILE.write_text("".join(lines), encoding="utf-8")
        original_size = self.mod.CRON_LOG_FILE.stat().st_size

        self.mod.prune_old_files(report_max_age_days=90, max_log_bytes=400)

        new_text = self.mod.CRON_LOG_FILE.read_text(encoding="utf-8")
        self.assertLess(len(new_text.encode("utf-8")), original_size)
        self.assertLessEqual(len(new_text.encode("utf-8")), 200)
        self.assertTrue(new_text.startswith("line-"))
        self.assertTrue(new_text.endswith("line-0099 payload\n"))

    def test_leaves_small_cron_log_unchanged(self):
        content = "line-1\nline-2\n"
        self.mod.CRON_LOG_FILE.write_text(content, encoding="utf-8")

        self.mod.prune_old_files(report_max_age_days=90, max_log_bytes=1024)

        self.assertEqual(
            self.mod.CRON_LOG_FILE.read_text(encoding="utf-8"), content
        )

    def test_poll_once_prunes_even_with_no_active_jobs(self):
        old_report = self.reports_dir / "99_completed.md"
        old_report.write_text("old", encoding="utf-8")
        old_mtime = 1_000_000.0
        os.utime(old_report, (old_mtime, old_mtime))

        self.mod.poll_once(auto=False, report_max_age_days=90)

        self.assertFalse(old_report.exists())
        self.assertFalse(self.mod.LOCK_FILE.exists())

    def test_cli_parses_report_max_age_days_for_poll_and_daemon(self):
        parser = self.mod.build_parser()
        poll_default = parser.parse_args(["poll"])
        self.assertEqual(poll_default.report_max_age_days, 90)
        poll_custom = parser.parse_args(
            ["poll", "--report-max-age-days", "30"]
        )
        self.assertEqual(poll_custom.report_max_age_days, 30)
        daemon_default = parser.parse_args(["daemon"])
        self.assertEqual(daemon_default.report_max_age_days, 90)
        daemon_custom = parser.parse_args(
            ["daemon", "--report-max-age-days", "0"]
        )
        self.assertEqual(daemon_custom.report_max_age_days, 0)


if __name__ == "__main__":
    unittest.main()
