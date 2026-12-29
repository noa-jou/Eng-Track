import subprocess
import sys
from argparse import Namespace
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from data.helpers.instance import acquire_instance_lock
from dev_tools.sandbox import prepare
from set.helpers.ui_language import load_messages


class InstanceTests(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        prepare(self.root, Namespace(lang="en", bad_limit=False))
        self.database = self.root / "data/eng-track.sqlite"

    def launch(self):
        return subprocess.run(
            [sys.executable, "-B", "-X", "utf8", "eng-start.py"],
            cwd=self.root, input="0\n", capture_output=True,
            encoding="utf-8", timeout=10,
        )

    def test_second_process_stops_before_settings_change(self):
        settings = self.root / ".env"
        settings.unlink()
        with closing(acquire_instance_lock(self.database)):
            result = self.launch()
            self.assertEqual(result.returncode, 1, result.stderr)
            for language in ("zh-TW", "en"):
                self.assertIn(load_messages(language)["menus_database_busy"], result.stdout)
            self.assertFalse(settings.exists())
            self.assertFalse(self.database.exists())

        # Leaving the lock file on disk must not prevent restarting.
        with closing(acquire_instance_lock(self.root / "other.sqlite")):
            self.assertEqual(self.launch().returncode, 0)

    def test_crash_releases_lock(self):
        subprocess.run(
            [sys.executable, "-B", "-c",
             "import os; from data.helpers.instance import acquire_instance_lock; "
             "lock = acquire_instance_lock(); os._exit(0)"],
            cwd=self.root, check=True, timeout=10,
        )
        self.assertEqual(self.launch().returncode, 0)

    def test_lock_path_error(self):
        self.database.with_suffix(".sqlite.lock").mkdir()
        result = self.launch()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn(load_messages("en")["menus_lock_error"], result.stdout)
