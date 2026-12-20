#!/usr/bin/env bash
# Voice/music split of one or more videos for a sound map, the way that works in the cloud container (12 Dec, 14 Dec).
# usage: sep_chunks.sh <workdir> <label>=<media file> [<label>=<media file> ...]
# Run it detached:  setsid nohup bash sep_chunks.sh /tmp/sep A=ours.mp4 B=ref.m4a > /tmp/sep/sep.log 2>&1 &
# One-time setup:   python3 -m venv /tmp/sepvenv && /tmp/sepvenv/bin/pip install "audio-separator[cpu]" audioread librosa
# Why this shape: two full-length htdemucs runs at once were OOM-killed; Kim_Vocal_2 on 5-minute chunks, ONE process
# at a time, takes about 2.5 min per chunk on a few CPU cores. Output: <workdir>/sep/<label>_NN_voc.wav and _inst.wav.
set -e
W=$1; shift; mkdir -p "$W/chunks" "$W/sep" "$W/models"; cd "$W"
for pair in "$@"; do
  L=${pair%%=*}; F=${pair#*=}
  ffmpeg -nostdin -v error -y -i "$F" -vn -ac 2 -ar 44100 "$L.wav"
  ffmpeg -nostdin -v error -y -i "$L.wav" -f segment -segment_time 300 -c copy "chunks/${L}_%02d.wav"
done
for f in chunks/*.wav; do
  n=$(basename "$f" .wav); [ -f "sep/${n}_inst.wav" ] && continue
  /tmp/sepvenv/bin/audio-separator -m Kim_Vocal_2.onnx --model_file_dir "$W/models" --output_dir sep --output_format WAV \
    --custom_output_names "{\"Vocals\": \"${n}_voc\", \"Instrumental\": \"${n}_inst\"}" "$f" > "sep/${n}.log" 2>&1
  echo "done $n $(date +%T)"
done
# join chunks back per label for soundmap.py
for pair in "$@"; do
  L=${pair%%=*}
  for k in voc inst; do
    ls sep/${L}_*_${k}.wav | sort | sed "s/^/file '/; s/$/'/" > list_${L}_${k}.txt
    ffmpeg -nostdin -v error -y -f concat -safe 0 -i list_${L}_${k}.txt -c copy "${L}_${k}.wav"
  done
done
echo ALLDONE
