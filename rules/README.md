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
permission check refuses the merge, don't look for a way round it: give the PR link in the main chat and say what blocked it. A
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
5. Rewriting or trimming a whole skill or rules file: try the old and the new text on two or three past jobs that went wrong, at least one of them
   not the reason for the rewrite. A new text can fix its own case and break another. A one-line change doesn't need this.

## Shared by both repos (ay 26 Dec: "how do I make sure stuff gets added to both when both need it?")
- `kit/SHARED.txt` lists what valorant-goat and roblox both hold. valorant-goat has the master copy. The roblox repo takes every
  change by itself, four times a day, with a check first. Nobody copies by hand, and ay does nothing.
  Needed sooner: `gh api -X POST repos/aysn2306-crypto/roblox/actions/workflows/shared.yml/dispatches -f ref=main` takes them within a minute.
- **Changing a shared thing:** a PR in valorant-goat. Found the improvement while working in roblox? `bash kit/tools/sync_shared.sh to-goat <path>`
  copies it over (it refuses private text), then the PR in valorant-goat. A roblox PR that changes a shared thing only there stays red.
- **Something new:** ask "would a thread in the other repo need this?" before the PR is opened. Yes, and nothing private or
  Roblox-only in it: put it in valorant-goat with a line in `kit/SHARED.txt`. Files it calls go on the list with it.
- Private or Roblox-only things stay in roblox; video-only things stay in valorant-goat.

## Writing a recipe (ay 22 Dec: "how is it being contained so it can be replicated and used?")
A recipe is how we made something good, as steps a fresh thread can follow. The thread that made it writes it, in the same piece of work.
1. **When:** ay likes a result; a method worked and will be needed again; or ay rejects one, which changes what the recipe says.
2. **Where:** first look for a recipe or skill that covers this kind of work and improve it. Only a new kind of work gets a new skill,
   `.claude/skills/<kind>-recipe/SKILL.md`, with a row in the start page's table. A one-off gets a few lines in its HANDOFF.md, no skill.
3. **From what:** the real files (brief, code, film, handoff), opened again. Measure the good result. Don't write it from memory.
4. **What is in it:** the approved example and where it is; what stays the same and what changes next time; the steps in order; the numbers;
   what ay rejected and why (point to MISTAKES.md); the checks; an empty card to plan the next one.
5. **How sure:** mark each part as proven (ay said yes), suggested or untested. A method nobody has finished yet says DRAFT at the top.
6. **Try it:** plan a new case from the recipe alone and fix what is unclear. A fresh thread does it best.
7. **Keep it alive:** the thread that owns the work changes it with everything ay likes or turns down. HANDOFF.md has a line `Recipe: <path>`,
   or `Recipe: nothing new`. When the main chat passes on that ay likes something, it asks for that line.
8. Pictures, footage, other people's characters and anything private stay in the shared folder. The recipe only points to them.

## The public check (this repo is public)
Never put in this folder: keys, tokens, passwords, email addresses, real names other than public figures, PC paths
with a user name, anything about ay's health, money or private life, unreleased scripts or narration lines, ledger
rows, third-party media or transcripts. Write `%USERPROFILE%\Documents` for a PC path. Run before every commit:

```bash
git diff origin/main | grep -E '^\+' | grep -vE 'private_hits|STOP: private' | grep -nE 'Users[\\/]+[A-Za-z]|@gmail|sk-[A-Za-z0-9]{10}|api[_-]?key *= *["'"'"'][A-Za-z0-9]' && echo "STOP: private text" || echo ok
```

## Files
- `ALL.md`: every project, every thread (talking to ay, deciding without asking, honesty, building, files, ay's PC, models).
- `<skill>.md`: one per skill (the skills are in `.claude/skills/`), named exactly like the skill. A skill with nothing new says so.
