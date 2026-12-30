"""voice_check.py (goat-script): a script can't pass without a true, up to date row for every line. All text here is invented."""
import os, re, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOOL = ROOT / ".claude/skills/goat-script/scripts/voice_check.py"
CORPUS = """# test corpus

## F01 | 1 Jan | test | TALK
Yes, the red kettle boils faster, and yes, it looks nicer on the shelf, but when you think of a morning you go for the old copper one.

## F02 | 1 Jan | test | TALK
It made me wonder why nobody ever repairs a bicycle in winter, because the snow ruins every chain in town.
"""
SCRIPT = """## One
**1.** Yes, the red kettle boils faster, but when you think of a morning you go for the old copper one.
**2.** Gardeners argue about tomatoes all summer, and honestly the soil decides it before anyone plants a seed.
"""
GOOD = {"1": ("AY", "F01", "when you think of a morning", ""), "2": ("NEW", "F01", "but when you think of", "gives the usual argument first, then turns")}


class VoiceCheck(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory(); self.p = Path(self.d.name)
        (self.p / "ay.md").write_text(CORPUS); (self.p / "s.md").write_text(SCRIPT)
        self.addCleanup(self.d.cleanup)

    def run_it(self, *args, corpus="ay.md"):
        env = {**os.environ, "AY_FREESTYLE": str(self.p / corpus), "PROJECT_FILES": str(self.p / "none")}
        r = subprocess.run([sys.executable, str(TOOL), str(self.p / "s.md"), *args], capture_output=True, text=True, env=env)
        return r.returncode, r.stdout + r.stderr

    def fill(self, rows):
        self.run_it("--start"); t = (self.p / "s.voice.md").read_text()
        for i, (kind, src, words, note) in rows.items():
            t = re.sub(rf"^\| {i} \| (\w+) \|.*$", lambda m: f"| {i} | {m.group(1)} | {kind} | {src} | {words} | {note} |", t, flags=re.M)
        (self.p / "s.voice.md").write_text(t)

    def test_no_table_or_empty_rows_fail(self):
        code, out = self.run_it(); self.assertEqual(code, 1); self.assertIn("no voice table", out)
        self.run_it("--start"); code, out = self.run_it(); self.assertEqual(code, 1); self.assertIn("kind is empty", out)

    def test_filled_table_passes(self):
        self.fill(GOOD); code, out = self.run_it(); self.assertEqual(code, 0, out)

    def test_made_up_quote_fails(self):
        self.fill({**GOOD, "1": ("AY", "F01", "a purple kettle sings", "")}); code, out = self.run_it()
        self.assertEqual(code, 1); self.assertIn("is not in F01", out)

    def test_calling_our_line_ays_fails(self):
        self.fill({**GOOD, "2": ("AY", "F01", "but when you think of", "")}); code, out = self.run_it()
        self.assertEqual(code, 1); self.assertIn("marked AY", out)

    def test_new_line_on_what_ay_said_fails(self):
        self.fill({**GOOD, "1": ("NEW", "F02", "it made me wonder", "says the thought before the point")}); code, out = self.run_it()
        self.assertEqual(code, 1); self.assertIn("ay already talked about this in F01", out)

    def test_changed_line_needs_a_new_row(self):
        self.fill(GOOD); (self.p / "s.md").write_text(SCRIPT.replace("tomatoes", "carrots")); code, out = self.run_it()
        self.assertEqual(code, 1); self.assertIn("line 2: new or changed", out)
        self.run_it("--start"); t = (self.p / "s.voice.md").read_text(); self.assertIn("when you think of a morning", t)

    def test_even_script_fails(self):
        (self.p / "s.md").write_text("## One\n" + "\n".join(f"**{i}.** This plain sentence number {i} always has exactly ten words." for i in range(1, 121)))
        self.run_it("--start"); code, out = self.run_it(); self.assertEqual(code, 1); self.assertIn("FAIL sentences are too even", out)

    def test_missing_corpus_says_so(self):
        code, out = self.run_it(corpus="gone.md"); self.assertEqual(code, 1); self.assertIn("AY-FREESTYLE.md not found", out)

    def test_gate_blocks_a_script_without_the_check(self):
        try: import numpy  # noqa: F401
        except ImportError: self.skipTest("qa_gate.py needs numpy")
        for gate in ("kit/quality-bar/tools/qa_gate.py", ".claude/skills/ay-draft-fix-gate/scripts/qa_gate.py"):
            def run():
                env = {**os.environ, "AY_FREESTYLE": str(self.p / "ay.md"), "PROJECT_FILES": str(self.p / "none")}
                subprocess.run([sys.executable, str(ROOT / gate), "--script", str(self.p / "s.md"), "--out", str(self.p / "out")], capture_output=True, text=True, env=env)
                return (self.p / "out/QA-REPORT.md").read_text()
            (self.p / "s.voice.md").unlink(missing_ok=True)
            self.assertRegex(run().split("## INFO")[0], r"\*\*V1\*\* 1 voice problems", gate)
            self.fill(GOOD); self.assertIn("**V1** Voice check passes", run(), gate)

    def test_two_homes_are_the_same_file(self):
        for n in ("voice_check.py", "check.py"):
            self.assertEqual((ROOT / "kit/skills/goat-script" / n).read_text(), (TOOL.parent / n).read_text(), n)


if __name__ == "__main__":
    unittest.main()
