#!/usr/bin/env bash
# swap_scene.sh: replace ONE scene in a finished video, like dropping a new clip onto a CapCut / Premiere timeline.
# Everything outside the scene is copied byte for byte from the master (no re-render, no re-encode). Only the
# few frames between the scene and the nearest keyframes on each side are re-encoded, at near-lossless quality.
#
#   swap_scene.sh MASTER.mp4 SCENE NEW.mp4 OUT.mp4
#     SCENE   first-last frame of the scene in MASTER, inclusive (e.g. 4971-5542), or
#             line:<id>[,<id>...] with TIMELINE=<timeline.json> (and OFFSET=<first frame of MASTER in the
#             timeline> when MASTER is a part of the video, e.g. OFFSET=24000 when MASTER is a second part that starts at frame 24000)
#     NEW     the replacement picture (any size/rate; scaled to the master's size and 30 fps). Its length:
#             - same as the scene, or longer (cut to fit): sound stays the master's own, byte for byte;
#             - LENGTH=new  keeps NEW's own length: the rest of the video moves, sound is rebuilt around it
#               (master sound before + NEW's sound or silence + master sound after).
#     SOUND=new  use NEW's sound inside the scene even at the same length (the master's sound elsewhere).
# Writes OUT.mp4 and OUT.swap.json (what was copied, what was re-encoded, timings).
# Check it with check_swap.py MASTER OUT FIRST-LAST.
set -euo pipefail
MASTER=$1; SCENE=$2; NEW=$3; OUT=$4
T0=$(date +%s.%N)
W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
FPS=30
read -r WID HEI < <(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 "$MASTER" | tr ',' ' ')
RANGE=$(ffprobe -v error -select_streams v:0 -show_entries stream=color_range -of csv=p=0 "$MASTER" | tr -d ,)
N=$(ffprobe -v error -select_streams v:0 -count_packets -show_entries stream=nb_read_packets -of csv=p=0 "$MASTER" | tr -d ,)

if [[ $SCENE == line:* ]]; then
  SCENE=$(python3 - "$TIMELINE" "${SCENE#line:}" "${OFFSET:-0}" <<'EOF'
import json, sys
T = json.load(open(sys.argv[1])); ids = sys.argv[2].split(","); off = int(sys.argv[3])
s = [x for x in T["segs"] if x["id"] in ids]
if not s: sys.exit("no such line id")
a = min(x["from"] for x in s) - off; b = max(x["from"] + x["dur"] for x in s) - 1 - off
print(f"{a}-{b}")
EOF
)
fi
A=${SCENE%-*}; B=${SCENE#*-}
(( A >= 0 && B < N && A <= B )) || { echo "scene $A-$B is outside the master (0-$((N-1)))"; exit 1; }

# keyframes of the master, as frame numbers in display order
ffprobe -v error -select_streams v:0 -show_entries stream=time_base -of csv=p=0 "$MASTER" > "$W/tb"
ffprobe -v error -select_streams v:0 -skip_frame nokey -show_entries frame=best_effort_timestamp -of csv=p=0 "$MASTER" > "$W/keys"
read -r K1 K2 < <(python3 - "$W/tb" "$W/keys" "$A" "$B" "$N" <<'EOF'
import sys
from fractions import Fraction
tb = Fraction(open(sys.argv[1]).read().strip().strip(",")); ks = [int(x.strip().strip(",")) for x in open(sys.argv[2]) if x.strip()]
a, b, n = map(int, sys.argv[3:6]); p0 = ks[0]
fr = sorted({round((k - p0) * tb * 30) for k in ks})
k1 = max(f for f in fr if f <= a); after = [f for f in fr if f > b]
print(k1, after[0] if after else n)
EOF
)

# new scene picture, frame-exact
NEWN=$(( B - A + 1 ))
if [[ ${LENGTH:-same} == new ]]; then
  NEWN=$(ffprobe -v error -select_streams v:0 -count_packets -show_entries stream=nb_read_packets -of csv=p=0 "$NEW" | tr -d ,)
fi
SHIFT=$(( NEWN - (B - A + 1) ))

# 1) cut the master at the two keyframes without re-encoding: [0,K1) and [K2,N) are the master's own bytes
SPLITS=""; [[ $K1 -gt 0 ]] && SPLITS="$K1"; [[ $K2 -lt $N ]] && SPLITS="${SPLITS:+$SPLITS,}$K2"
if [[ -n $SPLITS ]]; then
  ffmpeg -v error -y -i "$MASTER" -map 0:v -c copy -bsf:v h264_mp4toannexb -f segment -segment_frames "$SPLITS" \
    -reset_timestamps 1 -segment_format mpegts "$W/cut%d.ts"
fi
# segment numbering: with K1=0 the first piece is the middle one
PIECES=()
[[ $K1 -gt 0 ]] && PIECES+=("$W/cut0.ts")

# 2) the middle: master frames K1..A-1, the new scene, master frames B+1..K2-1, encoded near-lossless
PIX=yuv420p; [[ $RANGE == pc ]] && PIX=yuvj420p
ffmpeg -v error -y -i "$MASTER" -i "$NEW" -filter_complex "
  [0:v]trim=start_frame=$K1:end_frame=$A,setpts=PTS-STARTPTS,format=$PIX[pre];
  [1:v]fps=$FPS,scale=$WID:$HEI:flags=lanczos,setsar=1,format=$PIX,trim=end_frame=$NEWN,setpts=PTS-STARTPTS[mid];
  [0:v]trim=start_frame=$((B + 1)):end_frame=$K2,setpts=PTS-STARTPTS,format=$PIX[post];
  [pre][mid][post]concat=n=3:v=1:a=0[v]" -map "[v]" -an -c:v libx264 -profile:v high -preset medium -crf 8 \
  -color_range "$RANGE" -colorspace bt470bg -r $FPS -bsf:v h264_mp4toannexb -f mpegts "$W/mid.ts"
PIECES+=("$W/mid.ts")
LAST=$(ls "$W"/cut*.ts 2>/dev/null | sort -V | tail -1 || true)
[[ $K2 -lt $N ]] && PIECES+=("$LAST")

# 3) join the pieces (stream copy) and lay the sound
: > "$W/list.txt"; for p in "${PIECES[@]}"; do echo "file '$p'" >> "$W/list.txt"; done
ffmpeg -v error -y -f concat -safe 0 -i "$W/list.txt" -c copy -r $FPS "$W/video.mp4"
if [[ $SHIFT -eq 0 && ${SOUND:-master} == master ]]; then
  ffmpeg -v error -y -i "$W/video.mp4" -i "$MASTER" -map 0:v -map 1:a -c copy -movflags +faststart "$OUT"
  SOUNDNOTE="master sound copied byte for byte"
else
  SA=$(python3 -c "print($A/$FPS)"); SB=$(python3 -c "print(($B+1)/$FPS)"); SN=$(python3 -c "print($NEWN/$FPS)")
  if ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "$NEW" | grep -q .; then NA="[1:a]aresample=48000,atrim=0:$SN,apad=whole_dur=$SN,asetpts=PTS-STARTPTS[na]"
  else NA="anullsrc=r=48000:cl=stereo,atrim=0:$SN[na]"; fi
  ffmpeg -v error -y -i "$MASTER" -i "$NEW" -i "$W/video.mp4" -filter_complex "
    [0:a]atrim=0:$SA,asetpts=PTS-STARTPTS,aresample=48000[a0];$NA;[0:a]atrim=start=$SB,asetpts=PTS-STARTPTS,aresample=48000[a2];
    [a0][na][a2]concat=n=3:v=0:a=1[a]" -map 2:v -map "[a]" -c:v copy -c:a aac -b:a 192k -movflags +faststart "$OUT"
  SOUNDNOTE="sound rebuilt: master before + new scene sound + master after (AAC re-encoded)"
fi
OUTN=$(ffprobe -v error -select_streams v:0 -count_packets -show_entries stream=nb_read_packets -of csv=p=0 "$OUT" | tr -d ,)
SECS=$(python3 -c "import time; print(round(time.time()-$T0,1))")
cat > "${OUT%.mp4}.swap.json" <<EOF
{"master": "$MASTER", "scene": [$A, $B], "new": "$NEW", "new_frames": $NEWN, "shift_frames": $SHIFT,
 "copied_untouched": [[0, $((K1 - 1))], [$K2, $((N - 1))]], "reencoded_crf8": [$K1, $((K2 - 1 + SHIFT))],
 "sound": "$SOUNDNOTE", "frames_out": $OUTN, "frames_expected": $((N + SHIFT)), "seconds": $SECS}
EOF
echo "swapped frames $A-$B ($(( B - A + 1 )) frames) -> $NEWN frames; copied untouched: 0-$((K1-1)) and $K2-$((N-1)) of the master;"
echo "re-encoded near-lossless: $K1-$((K2-1+SHIFT)) (scene + $((A-K1)) frames before, $((K2-B-1)) after, to the nearest keyframes); $SOUNDNOTE"
echo "frames out $OUTN (expected $((N + SHIFT))); took ${SECS} s -> $OUT"
