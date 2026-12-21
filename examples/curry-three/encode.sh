#!/usr/bin/env bash
set -euo pipefail
K=$(realpath "$1")
CLIPS=$(realpath "$2")
O=$(realpath "$3")
P="$K/.venv-blender-moves/bin/python"
export PYTHONPATH="$K" OPENBLAS_NUM_THREADS=1
cd "$(dirname "$0")"
if [[ "${4:-all}" != reviews ]]; then
    ffmpeg -nostdin -loglevel error -y -framerate 60 -start_number 145 -i "$O/frames/Broadcast/%04d.png" \
        -frames:v 300 -vf scale=1920:1080:flags=neighbor -c:v libx264 -crf 15 -preset veryfast -threads 2 \
        -pix_fmt yuv420p -movflags +faststart "$O/curry_three.mp4"
fi
if [[ "${4:-all}" != hero ]]; then
    "$P" edit.py "$CLIPS" "$O"
    "$P" edit.py "$CLIPS" "$O" sheets
fi
