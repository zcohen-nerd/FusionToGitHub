"""Live-testing helpers in scripts/live: the diagnostics snapshot never copies a credential."""

import datetime as dt
import importlib.util
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import _paths  # noqa: F401

ROOT = Path(__file__).resolve().parents[2]
_SPEC = importlib.util.spec_from_file_location("collect_diagnostics", ROOT / "scripts" / "live" / "collect_diagnostics.py")
collect = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(collect)

FAKE_TOKEN = "ghp_" + "A1b2C3d4E5f6G7h8I9j0" * 2  # synthetic


class DiagnosticsSnapshotTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="ftg_diag_")
        self.addCleanup(self.tmp.cleanup)
        home = Path(self.tmp.name) / "home"
        (home / ".PushToGitHub_AddIn_Data").mkdir(parents=True)
        self.log = home / ".PushToGitHub_AddIn_Data" / "PushToGitHub.log"
        self.settings = home / ".fusion_git_repos.json"
        self.out = Path(self.tmp.name) / "evidence"
        for name, value in (("LOG_FILE", self.log), ("SETTINGS_FILE", self.settings)):
            patcher = mock.patch.object(collect, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def test_log_and_settings_are_copied_with_credentials_masked(self):
        self.log.write_text(
            f"INFO push to https://user:{FAKE_TOKEN}@github.com/o/r.git\n"
            f"DEBUG Authorization: Basic dXNlcjp0b2tlbg==\nDEBUG token {FAKE_TOKEN} seen\n",
            encoding="utf-8")
        self.settings.write_text('{"Repo": {"url": "https://github.com/o/r.git"}}', encoding="utf-8")
        folder = collect.snapshot("Link opened: the wrong folder!", self.out, dt.datetime(2026, 11, 29, 10, 5, 0))
        self.assertEqual(folder.name, "20261129-100500-link-opened-the-wrong-folder")
        self.assertEqual(folder.parent, self.out)
        log = (folder / "PushToGitHub.log").read_text(encoding="utf-8")
        self.assertNotIn(FAKE_TOKEN, log)
        self.assertNotIn("dXNlcjp0b2tlbg==", log)
        self.assertIn("github.com/o/r.git", log)
        self.assertIn("github.com/o/r.git", (folder / "settings.json").read_text(encoding="utf-8"))
        note = (folder / "note.txt").read_text(encoding="utf-8")
        self.assertIn("Note: Link opened: the wrong folder!", note)
        self.assertIn("Log: copied", note)
        self.assertIn("Installed add-in:", note)

    def test_missing_files_are_reported_not_fatal(self):
        folder = collect.snapshot("", self.out)
        note = (folder / "note.txt").read_text(encoding="utf-8")
        self.assertIn("Log: not found", note)
        self.assertIn("Settings: not found", note)
        self.assertEqual(sorted(os.listdir(folder)), ["note.txt"])


if __name__ == "__main__":
    unittest.main()
