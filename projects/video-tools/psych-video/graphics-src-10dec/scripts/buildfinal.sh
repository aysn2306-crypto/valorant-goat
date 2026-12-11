#!/bin/bash
# buildfinal.sh VAR NAME -> half-size final build (picture code frozen), -14 LUFS, into draft-v9/vfinal/
S=/tmp/claude-0/-home-user/34a3d96b-fb26-54b6-8d9f-75005aa1ec4b/scratchpad; R=$S/edit/projects/lol-second-goat/video; D=/mnt/project-files/psych-video/draft-v9/vfinal
V=$1; N=$2; cd /home/user/valorant-goat/projects/psych-edit
PSYCH_VAR=$V PSYCH_VO=draft-v9/vo11 PSYCH_SEQ=${SEQ:-seq_final.py} python3 plan_psych9.py $R 2>&1 | tail -1
cd $R && node scene_render.mjs --cache /mnt/project-files/psych-video/render-cache/half --out out/b.mp4 --scale 0.5 --crf 28 --concurrency 3 --code "src/psych/PsychDraft.picture-v99.tsx,src/draft/Overlays.tsx,src/theme.ts" > "$S/sw/bf-$N.log" 2>&1 || { echo BUILD FAILED $N; exit 1; }
rm -rf /tmp/remotion-*
grep -E "scenes,|joined" "$S/sw/bf-$N.log"
ffmpeg -loglevel error -y -i out/b.mp4 -af loudnorm=I=-14:TP=-1.5:LRA=11 -c:v copy -c:a aac -b:a 192k "$D/$N.mp4" && cp src/psych/timeline.json "$D/timeline-$N.json" && echo DONE $N
