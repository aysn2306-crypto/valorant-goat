# usage: chain.sh in.wav out.wav
IN="$1"; OUT="$2"
# temp file (11 Dec fix: was a hard-coded scratchpad path from an old session)
PRE=$(mktemp --suffix=.wav); trap 'rm -f "$PRE"' EXIT
AF="highpass=f=70:poles=2,\
equalizer=f=180:t=q:w=0.9:g=4,\
equalizer=f=550:t=q:w=1.2:g=-3,equalizer=f=900:t=q:w=1.5:g=3,\
equalizer=f=3200:t=q:w=1.0:g=3,\
highshelf=f=7000:t=q:w=0.7:g=9,\
deesser=i=0.4:m=0.5:f=0.5,\
acompressor=threshold=-24dB:ratio=3:attack=8:release=120:makeup=4dB:knee=4,\
alimiter=limit=0.89:attack=3:release=50:level=false"
ffmpeg -v error -y -i "$IN" -af "$AF" -ar 48000 "$PRE"
# two-pass loudnorm to -14 LUFS / -1 dBTP
J=$(ffmpeg -nostats -i "$PRE" -af loudnorm=I=-14:TP=-1.5:LRA=7:print_format=json -f null - 2>&1 | sed -n '/{/,/}/p')
g(){ echo "$J" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -v error -y -i "$PRE" -af "loudnorm=I=-14:TP=-1.5:LRA=7:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true" -ar 48000 "$OUT"
