#!/bin/bash
# Build the v19 scratch voice + timing (run from video/): old takes keep their (name-fixed) words, new lines keep the script text
set -e
T=/mnt/project-files/lol-second-goat/polish-v19/tools
python3 $T/build_scratch_vo.py /mnt/project-files/lol-second-goat/polish-v19/final-words.json src/data/vo-timing.json public/vo/vo-v19-scratch.wav
cp src/data/vo-timing.json /tmp/vo-timing-raw.json
python3 /mnt/project-files/lol-second-goat/tools/name_fix.py src/data/vo-timing.json
python3 - <<'PY'
import json
raw={l['line']:l for l in json.load(open('/tmp/vo-timing-raw.json'))['lines']}
d=json.load(open('src/data/vo-timing.json'))
for l in d['lines']:
    if l['sub']: l['words']=raw[l['line']]['words']
json.dump(d,open('src/data/vo-timing.json','w'),indent=1)
PY
