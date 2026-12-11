#!/bin/bash
# Script-vs-screen check on one draft. Usage:
#   bash run.sh RENDER.mp4 TIMELINE.json LINES.json VO_DIR OUT_DIR [--skip T1,T1b] [--words sphinx|elevenlabs|import:F]
# First run in a new container installs the tools into /tmp/ssc-venv (about 2 minutes). Runs from anywhere.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
VENV=/tmp/ssc-venv
if [ ! -x $VENV/bin/python ] || ! $VENV/bin/python -c "import scenedetect, rapidocr_onnxruntime, pocketsphinx, num2words, earshot" 2>/dev/null; then
  python3 -m venv $VENV
  $VENV/bin/pip install -q "scenedetect[opencv-headless]" rapidocr-onnxruntime opencv-python-headless pocketsphinx num2words numpy pillow
  # Earshot: install from GitHub (the name on PyPI is another project); pinned to the commit we read on 10 Dec 2026
  $VENV/bin/pip install -q "earshot[measure] @ git+https://github.com/Leonxlnx/earshot@7a7f7c5c70d4a763a1eca4b3666af7c77e313f97"
fi
R="$1"; T="$2"; L="$3"; VO="$4"; OUT="$5"; shift 5
mkdir -p "$OUT"
$VENV/bin/python "$HERE/ssc.py" --render "$R" --timeline "$T" --lines "$L" --vo "$VO" --out "$OUT" "$@"
$VENV/bin/python "$HERE/sound_check.py" "$R" "$T" "$OUT/words.json" "$OUT"
echo "Read $OUT/REPORT.md (picture) and $OUT/SOUND.md (sound); frame sheets in $OUT/sheets/"
# Footage eyes (11 Dec): shot list with picture type, League game clock, players tagged and kill banners per footage
# piece. Runs only when a footage index exists (build it with tools/footage-eyes, see its README).
EYES=/mnt/project-files/tools/footage-eyes
IDX="${EYES_INDEX:-/tmp/eyes-idx}"
if [ -f "$IDX/catalog.json" ] && [ -x /tmp/eyes-venv/bin/python ]; then
  /tmp/eyes-venv/bin/python "$EYES/eyes.py" shots "$IDX" "$T" --lines "$L" --md "$OUT/SHOT-LIST.md" --json "$OUT/shots.json" 2>/dev/null >/dev/null \
    && echo "Shot list: $OUT/SHOT-LIST.md"
else
  echo "(no footage index at $IDX: skipped the shot list; see $EYES/README.md)"
fi
