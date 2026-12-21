#!/usr/bin/env bash
# Run bash kit/tools/blender-moves/install.sh first. Use an output folder outside the checkout.
# bash rebuild.sh KIT CLIPS OUTPUT
set -euo pipefail
K=$(realpath "$1")
CLIPS=$(realpath "$2")
mkdir -p "$3"
O=$(realpath "$3")
if [[ -e "$O/curry_three.blend" || -d "$O/frames" ]]; then
    echo "Use a fresh destination to avoid mixing frames from different takes." >&2
    exit 2
fi
cd "$(dirname "$0")"
P="$K/.venv-blender-moves/bin/python"
export PYTHONPATH="$K" OPENBLAS_NUM_THREADS=1 MPLBACKEND=Agg
mkdir -p "$O/logs"
"$P" survey.py "$CLIPS" "$O/calibration" > "$O/logs/survey.log"
"$P" marks.py > "$O/logs/measure.log"
"$P" calibration_check.py "$O" "$K" > "$O/logs/roundtrip.log"
"$P" motion.py "$O/track.json" > "$O/logs/solve.log"
"$P" build.py "$O" > "$O/logs/build.log" 2>&1
test -s "$O/curry_three.blend"
bash gate.sh "$K" "$O"
"$P" diagnostics.py "$O" > "$O/logs/diagnostics.log"
"$P" render.py "$O" Broadcast=145:445 A1=255:340 A4=255:340 > "$O/logs/render.log" 2>&1
if grep -n Traceback "$O"/logs/*.log; then exit 1; fi
bash encode.sh "$K" "$CLIPS" "$O"
