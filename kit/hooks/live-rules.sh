#!/usr/bin/env bash
# SessionStart hook: puts the live rules (rules/ALL.md from main) into every session that has this repo,
# at start, after /clear and after every compaction, so no thread depends on remembering to read them.
# Same idea as obra/superpowers' session-start hook. Never fails the session: every step falls back.
cd "$(dirname "$0")/../.." 2>/dev/null || exit 0
src="main"
if timeout 8 git fetch -q origin main 2>/dev/null && txt=$(git show origin/main:rules/ALL.md 2>/dev/null); then
  :
elif txt=$(timeout 8 curl -fsSL https://raw.githubusercontent.com/aysn2306-crypto/valorant-goat/main/rules/ALL.md 2>/dev/null); then
  :
elif [ -r rules/ALL.md ]; then
  txt=$(cat rules/ALL.md); src="the local clone (could not reach main; say so in your first reply)"
else
  echo "Live rules: could not read rules/ALL.md. Say so in your first reply and work from the skills."; exit 0
fi
files=$(git ls-tree --name-only origin/main rules/ 2>/dev/null | sed 's#rules/##' | grep -v -e '^ALL.md$' -e '^README.md$' -e '^history$' | sed 's/\.md$//' | tr '\n' ' ')
cat <<MSG
LIVE RULES (rules/ALL.md, read from $src at session start; they win over the saved skills).
For a video also read rules/VIDEO.md. For every skill you load, also read its own file: git -C "$PWD" show origin/main:rules/<skill>.md
Skills with a rules file: ${files:-see rules/}
Name the rules files you read in your first reply.

$txt
MSG
exit 0
