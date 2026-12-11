#!/bin/bash
# Rebuild the code-only backup of our video tools from the shared folder and push it to the PRIVATE repo
# aysn2306-crypto/mr-poppins-video-tools (11 Dec 2026, ay approved item 7). ay creates the empty private repo once;
# a thread attaches it with add_repo (access push), then runs:  bash backup-tools-repo.sh [branch]
# Copies code (.py .sh .mjs .js .ts .tsx .ps1 .bat), tool READMEs/SKILL.md, small configs. Never footage, frames,
# renders, audio, indexes, vendored third-party code or keys (scripts read keys from env vars or local files).
set -e
SRC=/mnt/project-files; R=/tmp/tools-backup/repo; BR="${1:-main}"
rm -rf /tmp/tools-backup; mkdir -p "$R"; cd "$SRC"
find . -path ./uploads -prune -o \( -name node_modules -o -name __pycache__ -o -name .git -o -name cache -o -name render-cache -o -name footage \) -prune \
  -o -type f \( -name "*.py" -o -name "*.sh" -o -name "*.mjs" -o -name "*.js" -o -name "*.ts" -o -name "*.tsx" -o -name "*.ps1" -o -name "*.bat" \) -size -2M -print \
  | grep -v -E "^\./valorant-goat/vendor/|^\./skills/remotion-best-practices/|\.bak|/out/|/tmp/" > /tmp/tools-backup/list.txt
for d in tools/footage-eyes tools/script-screen-check tools/real-page-capture know-how skills/goat-script skills/video-council; do
  find "$d" -maxdepth 1 -type f \( -name README.md -o -name SKILL.md -o -name "*.json" \) -size -200k -printf "./%p\n"; done >> /tmp/tools-backup/list.txt
for f in $(xargs -n1 dirname < /tmp/tools-backup/list.txt | sort -u); do for c in package.json tsconfig.json remotion.config.ts README.md config.json; do
  [ -f "$f/$c" ] && echo "$f/$c"; done; done | grep -v -E "vendor|remotion-best-practices" >> /tmp/tools-backup/list.txt
sort -u /tmp/tools-backup/list.txt | tar -cf - -T - | tar -xf - -C "$R"
cp "$SRC/tools-research/tools-backup-README.md" "$R/README.md"
if grep -rIqE "(sk_[A-Za-z0-9]{20,}|AIza[0-9A-Za-z_-]{30,}|ghp_[A-Za-z0-9]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY)" "$R"; then echo "possible secret found, not pushing"; exit 1; fi
cd "$R"; git init -q -b "$BR"; git add -A; git commit -q -m "Back up video tools code from the shared folder ($(date -u +%Y-%m-%d))"
git remote add origin https://github.com/aysn2306-crypto/mr-poppins-video-tools.git
git push -u origin "$BR"
echo "pushed $(git ls-files | wc -l) files"
