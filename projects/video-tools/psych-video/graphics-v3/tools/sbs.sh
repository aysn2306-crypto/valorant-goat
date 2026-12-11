#!/bin/bash
# usage: sbs.sh <ours.png> <ref.jpg> <out.jpg> "<label ours>" "<label ref>"
F=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf
ffmpeg -loglevel error -y -i "$1" -i "$2" -filter_complex "[0]scale=960:540,drawbox=x=0:y=0:w=960:h=34:color=black@0.75:t=fill,drawtext=fontfile=$F:text='$4':x=10:y=8:fontsize=18:fontcolor=white[a];[1]scale=960:540,drawbox=x=0:y=0:w=960:h=34:color=black@0.75:t=fill,drawtext=fontfile=$F:text='$5':x=10:y=8:fontsize=18:fontcolor=yellow[b];[a][b]hstack" "$3"
