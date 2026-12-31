"""Exercise commit-based notes with a real temporary Git history."""

from pathlib import Path
import subprocess
import tempfile
import unittest

from scripts.release_notes import previous_tag, release_notes


class ReleaseNotesTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.git("init", "-b", "main")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.invalid")
        self.git("commit", "--allow-empty", "-m", "Initial firmware")
        self.first = self.git("rev-parse", "HEAD")
        self.git("tag", "v15.3.0-plum-bridge-r3")
        self.git("commit", "--allow-empty", "-m", "Fix status handling")
        self.second = self.git("rev-parse", "HEAD")

    def git(self, *args):
        return subprocess.check_output(
            ["git", "-C", str(self.root), *args], text=True, stderr=subprocess.PIPE
        ).strip()

    def notes(self, tags):
        return release_notes(
            self.root, "example/bridge", "v16.1.0-plum-bridge-r3",
            "v16.1.0", "a" * 40, tags,
        )

    def test_initial_release(self):
        notes = self.notes([])
        self.assertIn(self.first, notes)
        self.assertIn(self.second, notes)
        self.assertIn("Tasmota v16.1.0 release notes", notes)

    def test_incremental_release(self):
        notes = self.notes(["v15.3.0-plum-bridge-r3"])
        self.assertNotIn(self.first, notes)
        self.assertIn(self.second, notes)
        self.assertIn("Fix status handling.", notes)

    def test_upstream_only(self):
        self.git("tag", "v16.0.0-plum-bridge-r3")
        notes = self.notes(["v16.0.0-plum-bridge-r3"])
        self.assertIn("No PLUM Bridge code changes", notes)
        self.assertNotIn(self.second, notes)

    def test_numeric_tag_order(self):
        self.assertEqual(
            previous_tag(["v15.9.0-plum-bridge-r3", "v15.10.0-plum-bridge-r3",
                          "unrelated", "v16.2.0-plum-bridge-r3"],
                         "v16.1.0-plum-bridge-r3"),
            "v15.10.0-plum-bridge-r3",
        )

    def test_missing_published_tag_fails(self):
        with self.assertRaises(subprocess.CalledProcessError):
            self.notes(["v16.0.0-plum-bridge-r3"])


if __name__ == "__main__":
    unittest.main()
