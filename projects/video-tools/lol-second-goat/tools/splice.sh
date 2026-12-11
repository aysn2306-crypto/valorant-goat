#!/bin/bash
# splice2.sh base out a-b:seg ... ; piecewise re-encode, then concat copy (low memory)
base=$1; out=$2; shift 2; D=$(mktemp -d); cur=0; n=0; : > $D/list.txt
enc() { ffmpeg -v error -y "$@" -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -ar 48000 -ac 2; }
for a in "$@"; do r=${a%%:*}; p=${a#*:}; x=${r%-*}; y=${r#*-}
  enc -i $base -vf "trim=start_frame=$cur:end_frame=$x,setpts=PTS-STARTPTS" -af "atrim=$(echo "$cur/30"|bc -l):$(echo "$x/30"|bc -l),asetpts=PTS-STARTPTS" $D/p$n.mp4; echo "file '$D/p$n.mp4'" >> $D/list.txt; n=$((n+1))
  enc -i $p $D/p$n.mp4; echo "file '$D/p$n.mp4'" >> $D/list.txt; n=$((n+1)); cur=$((y+1)); done
enc -i $base -vf "trim=start_frame=$cur,setpts=PTS-STARTPTS" -af "atrim=start=$(echo "$cur/30"|bc -l),asetpts=PTS-STARTPTS" $D/p$n.mp4; echo "file '$D/p$n.mp4'" >> $D/list.txt
ffmpeg -v error -y -f concat -safe 0 -i $D/list.txt -c copy $out; rm -rf $D
