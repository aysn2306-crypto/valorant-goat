# rules: the live rules every project reads

Since 20 Dec the skills themselves live in this repo (`.claude/skills/<name>/`, loaded by plain name in any project with
the repo attached), and the rules that change from week to week live here. A fix reaches every project as soon as the
PR merges, with no skill upload (`ALL.md`, "Skills live in this repo").

## How a thread reads them
- A start-of-session hook (`.claude/settings.json`, `kit/hooks/live-rules.sh`) prints `ALL.md` from main, but only
  in a session that starts inside the repo. Project threads on claude.ai start one folder up (17 Dec check: no thread
  got the block), so there the repo CLAUDE.md banner is the route and the thread reads the files itself.
- `bash kit/tools/self_check.sh` prints the rules version on main, whether the hook fired, which account skills the
  session can load, and a form the thread fills in (skills loaded, rules read). ay's one-paste check uses it.
- `ALL.md` first, in every thread and main chat of every project, then `<skill>.md` for each skill it loads.
- Always from `main`, never from a branch or an open pull request.
- The commands are at the top of every skill (section "Live rules"), and the repo's CLAUDE.md tells any session with
  this repo attached to read them:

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
- `ALL.md`: every project, every thread (talking to ay, downloads, real-person images, models, past mistakes).
- `<skill>.md`: one per skill (the skills are in `.claude/skills/`), named exactly like the skill. A skill with nothing new says so.
