#!/usr/bin/env bash
# Test media for the demo cut (all made by ffmpeg, nothing downloaded): two 3 s voice lines (tones), a 3 s test video
# with its own sound, a 20 s music bed. Writes demo/media/ (git-ignored).
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p media/vo media/clips media/music
ffmpeg -v error -y -f lavfi -i "sine=frequency=440:sample_rate=48000:duration=3" -af "tremolo=f=4:d=0.5,volume=0.5" -ac 2 media/vo/L1.wav
ffmpeg -v error -y -f lavfi -i "sine=frequency=550:sample_rate=48000:duration=3" -af "tremolo=f=5:d=0.5,volume=0.5" -ac 2 media/vo/L2.wav
ffmpeg -v error -y -f lavfi -i "testsrc2=size=1920x1080:rate=30:duration=3" -f lavfi -i "sine=frequency=880:sample_rate=48000:duration=3" \
  -map 0:v -map 1:a -c:v libx264 -pix_fmt yuv420p -crf 23 -preset veryfast -c:a aac -b:a 128k -af volume=0.4 -shortest media/clips/test.mp4
ffmpeg -v error -y -f lavfi -i "sine=frequency=220:sample_rate=48000:duration=20" -af "volume=0.8" -ac 2 -c:a libmp3lame -b:a 128k media/music/bed_a.mp3
ls -la media/*
