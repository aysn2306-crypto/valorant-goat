# rules: the live rules every project reads

Since 20 Dec the skills themselves live in this repo (`.claude/skills/<name>/`, loaded by plain name in any project with
the repo attached), and the rules that change from week to week live here. A fix reaches every project as soon as the
PR merges, with no skill upload.

## How it is laid out (slimmed 22 Dec: ay "I agree to slim down rules")
- Each repo's `CLAUDE.md` is the start page: what to read, and which skill for which job. Under 200 lines, no rule text that lives elsewhere.
- `ALL.md` holds only what every thread needs. `ROBLOX.md` (roblox repo) and `VIDEO.md` (valorant-goat) add what every thread of that
  kind needs. Together with the start page they stay under about 20,000 characters: a new line replaces an old one or goes in a job's file.
- Each rule has one home. Other files point to it; they don't repeat it.
- `PAST-MISTAKES.md`: read before building when the project has no MISTAKES.md.
- `history/`: old wording, kept and never in force. When you replace a rule's wording, the old line goes there if git alone would hide it.

## How a thread reads them
- A start-of-session hook (`.claude/settings.json`, `kit/hooks/live-rules.sh`) prints `ALL.md` from main, but only
  in a session that starts inside the repo. Project threads on claude.ai start one folder up (17 Dec check: no thread
  got the block), so there the repo CLAUDE.md start page is the route and the thread reads the files itself.
- `bash kit/tools/self_check.sh` prints the rules version on main, whether the hook fired, which account skills the
  session can load, and a form the thread fills in (skills loaded, rules read). ay's one-paste check uses it.
- `ALL.md` first, in every thread and main chat of every project, then `<skill>.md` with each skill the job needs.
- Always from `main`, never from a branch or an open pull request.
- The repo's CLAUDE.md tells any session with this repo attached to read them:

```bash
# repo attached (latest main even if the clone is older)
git -C /home/user/valorant-goat fetch -q origin main && git -C /home/user/valorant-goat show origin/main:rules/ALL.md origin/main:rules/goat-script.md
# no clone
curl -fsSL https://raw.githubusercontent.com/aysn2306-crypto/valorant-goat/main/rules/ALL.md
```
- If neither works, the thread says so in its first reply and works from the skill. Its first reply names the rules
  files it read.

## Order when two rules differ
1. ay's newest message.
2. The project's own `RULES.md` (private, in the project's shared folder).
3. This folder on `main`.
4. The skill's own text.

## Adding or changing a rule
Skills and rules change by a small PR that we merge ourselves, never an upload, and ay hears of it only in an "update". If the session's
permission check refuses the merge, don't look for a way round it: give the PR link in the main chat and ask ay for "merge it". A
merged skill reaches the next fresh thread; a running thread reads `git show origin/main:.claude/skills/<name>/SKILL.md`.

1. Put ay's rule in the project's RULES.md the same turn (ay's words, date and time).
2. If it applies beyond one project and passes the public check below, add it here the same day: a dated bullet in
   `ALL.md` (cross-project) or `<skill>.md` (one job), under the section of the skill it changes. Change an old rule in
   place rather than adding a second one that contradicts it.
3. Open a small pull request, run `uv run tools/copy_lint.py rules/*.md`, and merge it ourselves (ay 15 Dec); mention
   it to ay only in an "update".
4. A rule that needs new or changed steps, scripts or reference files inside a skill changes the skill itself in
   `.claude/skills/<name>/` in the same kind of PR. Run `python3 kit/tools/skill_lint.py .claude/skills` first: zero
   FAIL (size under the 20,000-character compaction cut, description says when to use it, bundled files present).
   Images, transcripts and audio go in `/mnt/project-files/skills-private/<name>/`, never in the repo.

## The public check (this repo is public)
Never put in this folder: keys, tokens, passwords, email addresses, real names other than public figures, PC paths
with a user name, anything about ay's health, money or private life, unreleased scripts or narration lines, ledger
rows, third-party media or transcripts. Write `%USERPROFILE%\Documents` for a PC path. Run before every commit:

```bash
git diff origin/main | grep -E '^\+' | grep -vE 'private_hits|STOP: private' | grep -nE 'Users[\\/]+[A-Za-z]|@gmail|sk-[A-Za-z0-9]{10}|api[_-]?key *= *["'"'"'][A-Za-z0-9]' && echo "STOP: private text" || echo ok
```

## Files
- `ALL.md`: every project, every thread (talking to ay, asking, honesty, building, files, ay's PC, models).
- `<skill>.md`: one per skill (the skills are in `.claude/skills/`), named exactly like the skill. A skill with nothing new says so.
