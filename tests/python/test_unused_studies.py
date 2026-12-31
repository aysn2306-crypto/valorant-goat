"""unused_studies.py: a study counts as used when a list names it or a folder it lies in."""
import subprocess
import sys
from pathlib import Path

TOOL = Path(__file__).resolve().parents[2] / "kit/tools/unused_studies.py"


def run(shared, *more):
    return subprocess.run([sys.executable, str(TOOL), "--shared", str(shared), "--lists", "KNOW-HOW.md", "--in", "refs", *more],
                          capture_output=True, text=True)


def make(tmp_path, table):
    for name in ("refs/a/STUDY.md", "refs/b/deep/NOTE.md", "refs/c/STUDY.md", "refs/old-c/STUDY.md"):
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text("x")
    (tmp_path / "KNOW-HOW.md").write_text(table)
    return tmp_path


def test_names_only_what_nothing_leads_to(tmp_path):
    r = run(make(tmp_path, "graphs: `refs/a/STUDY.md`, sound: `P/refs/b/`"))
    assert r.returncode == 1
    assert r.stdout.splitlines() == ["3 notes, 1 that nothing leads to", "refs/c/STUDY.md"]


def test_a_whole_place_leads_nowhere(tmp_path):
    assert run(make(tmp_path, "everything is in refs/")).stdout.startswith("3 notes, 3 ")


def test_a_missing_list_is_an_error(tmp_path):
    r = run(tmp_path)
    assert r.returncode == 1 and "no such list" in r.stderr
