"""graph_check.py: the two graphs of 1 Jan 2027 must fail, the same graph with its numbers must pass."""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit/quality-bar/tools"))
try:
    import graph_check as gc
except ImportError:
    gc = None


def tok(x, y, t):
    return (x, y, x + 0.02, y + 0.02, t, gc.num(t))


def frame(up=(), text=(), bars=(), axes=None, t=1.0):
    return dict(t=t, w=1000, path="", text=list(text), box=[], up=list(up), along=[], axes=axes, bars=list(bars))


def run(f, script="", **row):
    class P:
        def __init__(self, *a): pass
        def __enter__(self): return self
        def __exit__(self, *a): pass
        def map(self, fn, jobs, chunksize=1): return [dict(f, t=j[1]) for j in jobs]
    with tempfile.TemporaryDirectory() as d, mock.patch.object(gc, "Pool", P), mock.patch.object(gc, "sheets"), mock.patch.object(gc, "small"), mock.patch.object(gc.subprocess, "run"):
        ref = Path(d) / "ref.jpg"; ref.write_text("x")
        r = dict(id="g", start=0, end=9, kind="bars", x="names", y="GAMES WON: 0 .. 100", lines="7", point="p", who="T1: logo", ref=str(ref), look='"GAMES WON"')
        r.update(row); return [m[:2] for lv, m in gc.check("x.mp4", [r], script, d) if lv == "FAIL"]


UP = [(0.2, 75.0), (0.4, 50.0), (0.6, 25.0)]
EVEN = [(100 + 20 * i, 10) for i in range(12)]


@unittest.skipIf(gc is None, "numpy is missing")
class GraphCheck(unittest.TestCase):
    def test_numbers(self):
        self.assertEqual([gc.num(x) for x in ("+1,200", "75%", "3K", "#4", "1ST", "T+377", "BLG")], [1200, 75, 3000, 4, 1, 377, None])

    def test_scale_finds_the_axis_and_not_a_few_labels(self):
        col = [tok(0.05, 0.2 + 0.1 * i, str(80 - 20 * i)) for i in range(4)]
        self.assertEqual(len(gc.scale([*col, tok(0.05, 0.9, "2013")], 1)), 4)
        self.assertEqual(gc.scale([tok(0.1, 0.2, "2013"), tok(0.2, 0.7, "2014"), tok(0.3, 0.9, "2018")], 1), [])

    def test_bare_axis_fails_and_numbers_pass(self):
        self.assertIn("R4", run(frame(text=["GAMES WON"], bars=EVEN), y="GAMES WON: 0 .. 100"))
        self.assertEqual(run(frame(UP, ["GAMES WON", "75%"], EVEN)), [])

    def test_wide_bar_and_gap(self):
        f = frame(UP, ["GAMES WON"], [(160, 30), *[(200 + 12 * i, 6) for i in range(20)]], axes=((0.05, 0.9, 0.2), (0.05, 0.9, 0.9)))
        self.assertEqual(run(f), ["R6", "R6"])

    def test_bars_lying_down_are_not_measured_along_the_bottom(self):
        f = frame(UP, ["GAMES WON"], [(160, 30), *[(200 + 12 * i, 6) for i in range(20)]], axes=((0.05, 0.9, 0.2), (0.05, 0.9, 0.9)))
        self.assertNotIn("R6", run(f, y="names"))

    def test_thrown_out_kinds_and_missing_reference(self):
        self.assertEqual(run(frame(), kind="dial"), ["R2"])
        self.assertIn("R7", run(frame(UP, ["GAMES WON"], EVEN), ref="none, searched"))

    def test_line_number_must_be_on_screen(self):
        s = "**7.** They won 69% of their games at 15 minutes in 2023.\n"
        self.assertEqual(run(frame(UP, ["GAMES WON"], EVEN), s), ["R5"])
        self.assertEqual(run(frame(UP, ["GAMES WON", "69%"], EVEN), s), [])

    def test_number_on_a_scene_that_is_no_graph_counts(self):
        s = "**7.** They won 69% of their games at 15 minutes in 2023.\n"
        class P:
            def __init__(self, *a): pass
            def __enter__(self): return self
            def __exit__(self, *a): pass
            def map(self, fn, jobs, chunksize=1): return [dict(frame(UP, ["GAMES WON"] if j[2] == "bars" else ["69%"], EVEN), t=j[1]) for j in jobs]
        with tempfile.TemporaryDirectory() as d, mock.patch.object(gc, "Pool", P), mock.patch.object(gc, "sheets"), mock.patch.object(gc, "small"), mock.patch.object(gc.subprocess, "run"):
            ref = Path(d) / "ref.jpg"; ref.write_text("x")
            g = dict(id="g", start=0, end=9, kind="bars", x="names", y="GAMES WON: 0 .. 100", lines="7", point="p", who="T1: logo", ref=str(ref), look='"GAMES WON"')
            self.assertEqual([m[:2] for lv, m in gc.check("x.mp4", [g, dict(id="m", start=10, end=19, kind="art", lines="7")], s, d) if lv == "FAIL"], [])

    def test_letters_under_the_axis_are_no_bars(self):
        try:
            import cv2
            import numpy as np
        except ImportError:
            self.skipTest("cv2 is missing")
        im = np.full((540, 960, 3), 230, np.uint8); cv2.line(im, (100, 400), (800, 400), (20, 20, 20), 3)
        for i in range(20):
            cv2.rectangle(im, (110 + 30 * i, 411 - 200), (124 + 30 * i, 398), (60, 60, 200), -1)
        for i in range(40):
            cv2.rectangle(im, (300 + 7 * i, 405), (302 + 7 * i, 418), (20, 20, 20), -1)
        box = (298 / 960, 404 / 540, 582 / 960, 419 / 540, "WINS IN A ROW")
        self.assertEqual({int(b[1]) for b in gc.bars(im, None, [box])}, {15})

    def test_slash_years(self):
        self.assertEqual([x[0] for x in gc.text_rules(frame(text=["T1 2022/23/24"]))], ["YEAR"])
        self.assertEqual(list(gc.text_rules(frame(text=["T1 2022-24"]))), [])

    def test_helpers_are_spawned(self):
        """Forked helpers hang inside qa_gate.py, which has the text reader loaded already"""
        self.assertEqual(gc.Pool.__self__.get_start_method(), "spawn")


if __name__ == "__main__":
    unittest.main()
