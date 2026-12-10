#!/bin/bash
# r10.sh comp:suffix ... -> clips98/<comp><suffix>-clean.mp4 (concurrency 1, mosaic + stale check)
S=/tmp/claude-0/-home-user/34a3d96b-fb26-54b6-8d9f-75005aa1ec4b/scratchpad
O=/mnt/project-files/psych-video/draft-v9/clips98
cd $S/gfx/projects/psych-video/video
rm -rf $S/b10 && npx remotion bundle src/indexP9.ts --out-dir $S/b10 >/dev/null 2>&1 || { echo BUNDLEFAIL; exit 1; }
mkdir -p $S/r98err
for cs in "$@"; do c=${cs%:*}; sf=${cs#*:}
  npx remotion render $S/b10 $c /home/user/work/r10/$c$sf-clean.mp4 --props='{"sub":false}' --concurrency=1 --crf=23 --browser-executable=/opt/pw-browsers/chromium --log=error >/dev/null 2>$S/r98err/$c.err && cp /home/user/work/r10/$c$sf-clean.mp4 $O/ && echo "OK $c$sf $(python3 $S/mosaic.py $O/$c$sf-clean.mp4) $(python3 $S/stale.py $O/$c$sf-clean.mp4)" || echo "FAIL $c"
done
echo RENDERDONE
