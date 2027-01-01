"""voice_check.py (goat-script): a script needs a true, up to date row for every line and every part. All text here is invented."""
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
**2.** Gardeners argue about tomatoes all summer, and the soil decides it before anyone plants a seed.
"""
GOOD = {"1": ("AY", "F01", "when you think of a morning", ""), "2": ("NEW", "-", "", "")}
PART = "tomatoes are decided before summer | that answers the gardening question | so what about the soil"


class VoiceCheck(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory(); self.p = Path(self.d.name)
        (self.p / "ay.md").write_text(CORPUS); (self.p / "s.md").write_text(SCRIPT)
        self.addCleanup(self.d.cleanup)

    def run_it(self, *args, corpus="ay.md"):
        env = {**os.environ, "AY_FREESTYLE": str(self.p / corpus), "PROJECT_FILES": str(self.p / "none")}
        r = subprocess.run([sys.executable, str(TOOL), str(self.p / "s.md"), *args], capture_output=True, text=True, env=env)
        return r.returncode, r.stdout + r.stderr

    def fill(self, rows, part=PART):
        self.run_it("--start"); t = (self.p / "s.voice.md").read_text().replace("| One |  |  |  |", f"| One | {part} |")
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

    def test_new_line_on_what_ay_said_warns(self):
        self.fill({**GOOD, "1": ("NEW", "-", "", "")}); code, out = self.run_it()
        self.assertEqual(code, 0, out); self.assertIn("ay talked about this in F01", out)

    def test_part_without_a_reason_fails(self):
        self.fill(GOOD, part=" |  | "); code, out = self.run_it(); self.assertEqual(code, 1); self.assertIn('part "One": what the viewer thinks', out)

    def test_number_without_a_source_fails(self):
        (self.p / "s.md").write_text(SCRIPT.replace("all summer", "for 90 days")); self.fill(GOOD); code, out = self.run_it()
        self.assertEqual(code, 1); self.assertIn("line 2: has a number and no source", out)
        self.fill({**GOOD, "2": ("NEW", "data/garden.csv", "", "")})
        code, out = self.run_it(); self.assertEqual(code, 0, out)

    def test_fillers_fail_and_plain_uses_pass(self):
        def out_for(text): (self.p / "s.md").write_text(SCRIPT + f"**3.** {text}\n"); self.fill({**GOOD, "3": ("NEW", "-", "", "")}); return self.run_it()
        for bad in ("It was, like, really cold in the shed.", "The shed is cold, you know.", "This ranking was made by a model, so it's not perfect."):
            self.assertEqual(out_for(bad)[0], 1, bad)
        for ok in ("Plants like basil need the warm side.", "Do you know how a greenhouse works?", "When a pot goes out, you know which plant it is for."):
            code, out = out_for(ok); self.assertEqual(code, 0, out)

    def test_same_words_in_three_lines_warn(self):
        (self.p / "s.md").write_text(SCRIPT + "".join(f"**{i}.** But then there is the {w} shed.\n" for i, w in ((3, "green"), (4, "old"), (5, "tall"))))
        self.fill({**GOOD, **{str(i): ("NEW", "-", "", "") for i in (3, 4, 5)}}); code, out = self.run_it()
        self.assertEqual(code, 0, out); self.assertIn("is in lines 3, 4, 5: say it once", out)

    def test_changed_line_needs_a_new_row(self):
        self.fill(GOOD); (self.p / "s.md").write_text(SCRIPT.replace("tomatoes", "carrots")); code, out = self.run_it()
        self.assertEqual(code, 1); self.assertIn("line 2: new or changed", out)
        self.run_it("--start"); t = (self.p / "s.voice.md").read_text(); self.assertIn("when you think of a morning", t)

    def test_sentence_length_is_not_scored(self):
        (self.p / "s.md").write_text("## One\n" + "\n".join(f"**{i}.** This plain sentence always keeps the same length." for i in range(1, 121)))
        self.fill({str(i): ("NEW", "-", "", "") for i in range(1, 121)}); code, out = self.run_it(); self.assertEqual(code, 0, out)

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
