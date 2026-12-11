#!/bin/bash
# Refresh the code-only backup of our video tools from the shared folder into the valorant-goat repo clone, folder
# projects/video-tools/ (ay 11 Dec 14:13: no new repo, the public one is fine; first push: branch
# claude/project-thread-nd9glo, commit 1b83551). Run from a thread that has the repo:  bash backup-tools-repo.sh <repo-clone-dir>
# Then commit and push to that thread's branch. SKILL.md, notes and rule files stay out; Windows user paths are masked.
# Copies code (.py .sh .mjs .js .ts .tsx .ps1 .bat), tool READMEs/SKILL.md, small configs. Never footage, frames,
# renders, audio, indexes, vendored third-party code or keys (scripts read keys from env vars or local files).
set -e
SRC=/mnt/project-files; R=/tmp/tools-backup/repo; CLONE="${1:?repo clone dir}"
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
rm -f "$R"/skills/*/SKILL.md "$R/psych-video/draft-v5/README.md" "$R/psych-video/music/strudel/README.md"
grep -rIl "Jet Set" "$R" | xargs -r sed -i 's/Jet Set/<user>/g'
if grep -rIqE "(sk_[A-Za-z0-9]{20,}|AIza[0-9A-Za-z_-]{30,}|ghp_[A-Za-z0-9]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY)" "$R"; then echo "possible secret found, stopping"; exit 1; fi
rm -rf "$CLONE/projects/video-tools"; mkdir -p "$CLONE/projects/video-tools"; cp -a "$R/." "$CLONE/projects/video-tools/"
grep -q '^!projects/video-tools/' "$CLONE/.gitignore" || sed -i '/^projects\/\*$/a !projects/video-tools/' "$CLONE/.gitignore"
echo "copied $(find "$CLONE/projects/video-tools" -type f | wc -l) files; now git add, commit and push"
