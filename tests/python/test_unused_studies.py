"""unused_studies.py: a study counts as used when a list names it or a folder it lies in."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOL = Path(__file__).resolve().parents[2] / "kit/tools/unused_studies.py"


class TestUnusedStudies(unittest.TestCase):
    def run_with(self, table):
        with tempfile.TemporaryDirectory() as folder:
            shared = Path(folder)
            for name in ("refs/a/STUDY.md", "refs/b/deep/NOTE.md", "refs/c/STUDY.md", "refs/old-c/STUDY.md"):
                (shared / name).parent.mkdir(parents=True, exist_ok=True)
                (shared / name).write_text("x")
            if table is not None:
                (shared / "KNOW-HOW.md").write_text(table)
            return subprocess.run([sys.executable, str(TOOL), "--shared", folder, "--lists", "KNOW-HOW.md", "--in", "refs"],
                                  capture_output=True, text=True, check=False)

    def test_names_only_what_nothing_leads_to(self):
        r = self.run_with("graphs: `refs/a/STUDY.md`, sound: `P/refs/b/`")
        self.assertEqual(r.returncode, 1)
        self.assertEqual(r.stdout.splitlines(), ["3 notes, 1 that nothing leads to", "refs/c/STUDY.md"])

    def test_a_whole_place_leads_nowhere(self):
        self.assertTrue(self.run_with("everything is in refs/").stdout.startswith("3 notes, 3 "))

    def test_a_missing_list_is_an_error(self):
        r = self.run_with(None)
        self.assertEqual(r.returncode, 1)
        self.assertIn("no such list", r.stderr)


if __name__ == "__main__":
    unittest.main()
