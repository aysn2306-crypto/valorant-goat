#!/bin/bash
# Full sound map for one reference: split (Demucs htdemucs via audio-separator), make 16 kHz voice/music/drums stems,
# then analyse.py + music_character.py. usage: run_ref.sh <slug> <audio_file> <captions_or_->
# Needs the cloud venv at $VENV (default /tmp/claude-0/snd) and models in $MODELS.
set -e
SLUG=$1; AUD=$2; CAP=$3
VENV=${VENV:-/tmp/claude-0/snd}; MODELS=${MODELS:-/tmp/claude-0/sepmodels}; WORK=${WORK:-/tmp/claude-0/work}
T=$(dirname "$0"); OUT=$(cd "$T/.." && pwd)/data
mkdir -p "$WORK/$SLUG" "$WORK/stems"
[ -f "$WORK/$SLUG/in.wav" ] || ffmpeg -loglevel error -y -i "$AUD" -ac 2 -ar 44100 "$WORK/$SLUG/in.wav"
[ -f "$WORK/$SLUG/in_(Vocals)_htdemucs.wav" ] || "$VENV/bin/audio-separator" "$WORK/$SLUG/in.wav" -m htdemucs.yaml --model_file_dir "$MODELS" --output_dir "$WORK/$SLUG" --output_format WAV >/dev/null 2>&1
"$VENV/bin/python" -I - "$WORK/$SLUG" "$WORK/stems" "$SLUG" <<'EOF'
import sys, soundfile as sf, librosa
d, o, s = sys.argv[1:4]; g = lambda k: librosa.load(f"{d}/in_({k})_htdemucs.wav", sr=16000)[0]
v, dr = g("Vocals"), g("Drums"); m = dr + g("Bass") + g("Other")
sf.write(f"{o}/{s}_voice.wav", v, 16000); sf.write(f"{o}/{s}_music.wav", m, 16000); sf.write(f"{o}/{s}_drums.wav", dr, 16000)
EOF
"$VENV/bin/python" -I "$T/analyse.py" "$WORK/stems" "$SLUG" "$WORK/$SLUG/in.wav" "$CAP" "$OUT"
"$VENV/bin/python" -I "$T/music_character.py" "$WORK/stems" "$SLUG" "$OUT/$SLUG.json" "$OUT"
