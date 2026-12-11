#!/bin/bash
# usage: run.sh slug ; splits refs/<slug>/audio.mp3 into 4 Demucs stems (44.1k) in /tmp/claude-0/sep/<slug>
S=$1; W=/tmp/claude-0/sep/$S; mkdir -p $W
[ -f $W/in.wav ] || ffmpeg -loglevel error -y -i /mnt/project-files/psych-video/refs/$S/audio.mp3 -ac 2 -ar 44100 $W/in.wav
OMP_NUM_THREADS=2 /tmp/claude-0/sv/bin/audio-separator $W/in.wav -m htdemucs.yaml --demucs_shifts 1 --model_file_dir /tmp/claude-0/sep/models --output_dir $W --output_format WAV > $W/log.txt 2>&1
echo "$S done $(date +%T)"
