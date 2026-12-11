#!/bin/bash
# Same as run_ref.sh, but splits long audio into 8-minute pieces for Demucs (a 55-minute file runs out of memory).
set -e
SLUG=$1; AUD=$2; CAP=$3
VENV=${VENV:-/tmp/claude-0/snd}; MODELS=${MODELS:-/tmp/claude-0/sepmodels}; WORK=${WORK:-/tmp/claude-0/work}
T=$(dirname "$0"); OUT=$(cd "$T/.." && pwd)/data; W="$WORK/$SLUG"
mkdir -p "$W/parts" "$WORK/stems"
[ -f "$W/in.wav" ] || ffmpeg -loglevel error -y -i "$AUD" -ac 2 -ar 44100 "$W/in.wav"
if [ ! -f "$W/in_(Vocals)_htdemucs.wav" ]; then
  ffmpeg -loglevel error -y -i "$W/in.wav" -f segment -segment_time 480 -c copy "$W/parts/p%03d.wav"
  for p in "$W"/parts/p[0-9][0-9][0-9].wav; do
    b=$(basename "$p" .wav); [ -f "$W/parts/${b}_(Vocals)_htdemucs.wav" ] && continue
    "$VENV/bin/audio-separator" "$p" -m htdemucs.yaml --model_file_dir "$MODELS" --output_dir "$W/parts" --output_format WAV >/dev/null 2>&1
  done
  for k in Vocals Drums Bass Other; do
    ls "$W"/parts/p[0-9][0-9][0-9]_\(${k}\)_htdemucs.wav | sort | sed "s/^/file '/;s/$/'/" > "$W/list_$k.txt"
    ffmpeg -loglevel error -y -f concat -safe 0 -i "$W/list_$k.txt" -c copy "$W/in_(${k})_htdemucs.wav"
  done
fi
"$VENV/bin/python" -I - "$W" "$WORK/stems" "$SLUG" <<'PY'
import sys, soundfile as sf, librosa
d, o, s = sys.argv[1:4]; g = lambda k: librosa.load(f"{d}/in_({k})_htdemucs.wav", sr=16000)[0]
v, dr = g("Vocals"), g("Drums"); m = dr + g("Bass") + g("Other")
sf.write(f"{o}/{s}_voice.wav", v, 16000); sf.write(f"{o}/{s}_music.wav", m, 16000); sf.write(f"{o}/{s}_drums.wav", dr, 16000)
PY
"$VENV/bin/python" -I "$T/analyse.py" "$WORK/stems" "$SLUG" "$W/in.wav" "$CAP" "$OUT"
"$VENV/bin/python" -I "$T/music_character.py" "$WORK/stems" "$SLUG" "$OUT/$SLUG.json" "$OUT"
