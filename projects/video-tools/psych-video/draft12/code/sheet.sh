#!/bin/bash
# sheet.sh clip.mp4 out.jpg [step_s=0.5] [n=24]
f=$1; o=$2; st=${3:-0.5}; n=${4:-24}
ffmpeg -v error -y -i "$f" -vf "fps=1/$st,scale=480:-1,drawtext=text='%{pts\:hms}':x=8:y=8:fontsize=22:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=6x$(( (n+5)/6 ))" -frames:v 1 "$o"
