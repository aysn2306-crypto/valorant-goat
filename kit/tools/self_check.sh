#!/usr/bin/env bash
# self_check.sh: prints what a thread is really running on, so ay can check any project with one paste.
# Shows: where the live rules on main stand (version and date), whether this session started inside the repo
# (only then does the .claude/settings.json start hook fire), which repo skills this session can load, and a
# form the thread fills in by hand (skills loaded with the Skill tool, rules files read). Read-only; never fails.
#   bash kit/tools/self_check.sh               # repo attached
#   curl -fsSL https://raw.githubusercontent.com/aysn2306-crypto/valorant-goat/main/kit/tools/self_check.sh | bash
repo=""
for d in "$PWD" /home/user/valorant-goat "$(dirname "$0")/../.."; do
  if [ -f "$d/rules/ALL.md" ] && git -C "$d" rev-parse >/dev/null 2>&1; then repo=$(cd "$d" && pwd); break; fi
done
echo "SELF-CHECK $(date -u +%Y-%m-%dT%H:%MZ)"
echo
echo "1. Live rules (repo rules/ on main)"
if [ -n "$repo" ] && timeout 10 git -C "$repo" fetch -q origin main 2>/dev/null; then
  git -C "$repo" log -1 --format='   rules version: %h, changed %cd (%s)' --date=format:'%d %b %H:%M' origin/main -- rules/
  echo "   repo clone: $repo"
  files=$(git -C "$repo" ls-tree --name-only origin/main rules/ | sed 's#rules/##; s/\.md$//' | grep -vx -e ALL -e README -e history | tr '\n' ' ')
  echo "   per-skill rules files: $files"
elif curl -fsSL -o /dev/null https://raw.githubusercontent.com/aysn2306-crypto/valorant-goat/main/rules/ALL.md 2>/dev/null; then
  echo "   repo NOT attached here; rules readable from GitHub (raw). Attach the repo for the full kit."
else
  echo "   FAIL: cannot read rules/ALL.md from main (no repo, no network). Work from the skills and say so."
fi
echo
echo "2. Start hook (prints rules/ALL.md into the session by itself)"
if [ -n "$repo" ] && [ "${CLAUDE_PROJECT_DIR:-}" = "$repo" ]; then
  echo "   this session started inside the repo: the hook fires; a LIVE RULES block should be in context."
else
  echo "   this session did NOT start inside the repo (start folder: ${CLAUDE_PROJECT_DIR:-not set}),"
  echo "   so the hook does not fire here. The repo CLAUDE.md start page is the route: the thread must read"
  echo "   rules/ALL.md itself (git -C <clone> show origin/main:rules/ALL.md)."
fi
echo
echo "3. Our skills (repo .claude/skills/, loaded by plain name; the saved anthropic-skills: copies are older)"
core="ay-project-workflow ay-video-rules ay-draft-fix-gate goat-script stats-graph-build stats-video-sound ay-voiceover overnight-run gpt-tandem"
if [ -n "$repo" ]; then
  for s in $core; do
    f="$repo/.claude/skills/$s/SKILL.md"
    if [ -f "$f" ]; then
      if git -C "$repo" show "origin/main:.claude/skills/$s/SKILL.md" 2>/dev/null | cmp -s - "$f"; then st="same as main"; else st="OLDER than main: read git show origin/main:.claude/skills/$s/SKILL.md"; fi
      printf '   ok   %-22s %6s chars, %s\n' "$s" "$(wc -c <"$f")" "$st"
    else printf '   MISS %-22s not in this clone (repo skills PR not merged when this session started?)\n' "$s"; fi
  done
  echo "   repo skills: $(ls "$repo/.claude/skills" | wc -l) (toolkit ones included)"
else
  echo "   repo not attached: load the saved anthropic-skills: copies and say so"
fi
echo
echo "4. Fill in by hand (honest: write NONE where nothing was done)"
echo "   Skills I loaded with the Skill tool this session: ..."
echo "   Rules files I read this session (rules/ALL.md, rules/<skill>.md): ..."
echo "   Project files I read first (INDEX.md, RULES.md, HANDOFF.md): ..."
echo "   Did a LIVE RULES block appear at the start of my context? yes / no"
exit 0
