#!/bin/bash
# usage: strip.sh <comp-id>  -> compare/v4/strips/<id>_pN.jpg (every 0.5 s, 8x6 tiles, time on each tile)
C=/mnt/project-files/psych-video/graphics-v3/clips/$1-clean.mp4; O=/mnt/project-files/psych-video/graphics-v3/compare/v4/strips; mkdir -p $O
F=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf
ffmpeg -loglevel error -y -i "$C" -vf "fps=2,scale=240:-2,drawtext=fontfile=$F:text='%{pts\:hms}':x=4:y=4:fontsize=14:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=8x6" -start_number 1 "$O/$1_p%d.jpg"
ls $O | grep "^$1_" | wc -l
