---
name: ay-video-packaging
description: "Everything after the final render of a Mister Poppins video on any topic: title options from research (ay picks), description with sources, music credits and the publisher's fan-content line, chapters measured from the real render, pinned comment, tags, ChatGPT thumbnail prompts with 3+ real reference thumbnails, copy lint on all text, and the comments and stats review of the last upload. Use for any title, thumbnail, description, chapters, upload text or comments work."
---

> Lives in the repo at `.claude/skills/ay-video-packaging/`: load it as `ay-video-packaging` (the saved `anthropic-skills:ay-video-packaging` is older).
> Changes are PRs we merge ourselves, never uploads. Images, transcripts and audio it names: `/mnt/project-files/
> skills-private/ay-video-packaging/`, same paths. `%USERPROFILE%` = ay's Windows home (`~` in the device tools).

# ay-video-packaging: title, thumbnail and upload text

Paths under psych-video/ and lol-second-goat/ are worked examples from the first two videos; the pack carries them at the same paths (refs delta-03). Copy the method, not the content.

## Live rules (read before anything else in this skill)
This skill holds the stable steps. Newer rules for it live in the public repo `aysn2306-crypto/valorant-goat`, folder
`rules/`, on `main` (we merge every change ourselves). At the start of every thread that uses this skill, read `rules/ALL.md`
and `rules/ay-video-packaging.md` and follow them: where they and this file differ, the repo file wins; ay's newest message and
the project's own RULES.md win over both.
```bash
# with the repo clone (usually /home/user/valorant-goat), latest main even if the clone is older:
git -C /home/user/valorant-goat fetch -q origin main && git -C /home/user/valorant-goat show origin/main:rules/ALL.md origin/main:rules/ay-video-packaging.md
# no clone in this project:
curl -fsSL https://raw.githubusercontent.com/aysn2306-crypto/valorant-goat/main/rules/ALL.md https://raw.githubusercontent.com/aysn2306-crypto/valorant-goat/main/rules/ay-video-packaging.md
```
If neither works, say so in your first reply and work from this file; never carry on as if you had read them. Name
the rules files you read in your first reply. New rules go in the repo, not in this file (`rules/README.md` says how).

Load with `ay-video-rules` (its section 12, in `references/SOUND-BUILDS-PACKAGING.md`, holds the rules; this skill is the how). Opus 5.6, medium
effort for research and upload text. Everything is a draft until ay picks: never lock a title or a thumbnail for ay.

Why this exists: the packaging know-how lived in League and psych files (`lol-second-goat/upload/`,
`psych-video/packaging/`), and the repo's `/publish` and `/thumbnail` commands assume Ideogram thumbnails, which ay
replaced with ChatGPT images (RULES 21 Nov). Do not run the repo's `/thumbnail` for ay's videos.

## 1. Learn from the last upload first
Views, CTR, impressions, where views came from, retention (still watching at 0:30, the low stretch, where the curve
climbs), and the comments. First read what is saved: `research-13dec/` holds the League GOAT video's comments and
posting research, 13 Dec (`comments/`, `REPORT.md`, `posting/POST-DRAFTS.md`). The 13 Dec research read YouTube Studio
as text through the built-in browser on ay's PC (`Claude_Browser`, `get_page_text`; never ay's own Chrome, never a
video tab), nothing downloaded: that is the second route. YouTube is blocked in the cloud and a fresh project has no
stats token, so otherwise: comments come from ay's PC (`yt-dlp --write-comments --skip-download -o "%(id)s" <url>` in the background, a line inside the one
batched download ask that needs ay's typed OK, then staged into the video folder); numbers come from ay's YouTube
Studio CSV export (Analytics, Advanced mode, Export) dropped in Documents and staged, or screenshots. The repo's
`youtube-stats` skill only when its token is set up (`youtube_upload.py --auth` done once with ay). Write 3-5 lessons into `<video>/packaging/LESSONS.md`.
What the League video taught (Studio, 30 Nov): 91% of views came from the home page, so the thumbnail and title must
make a stranger curious; 5.4% CTR with a mystery thumbnail (real photos, a question in the viewer's head); the first
30 s lost 43% of viewers; the method stretch was the low point; the curve climbed into the reveal. Comments: quote real
ones with usernames; group them into liked, disliked, asked for; never invent one.

## 2. Titles (ay picks; once ay locks one, never propose others)
- Research the niche: 10-20 titles of the top videos on this topic and of the channels we copy, with views. Note the
  shapes that work (a short claim, a question, "I did the work": "I Ranked 527 League Pros To Find The Second Greatest
  Player Of All Time").
- Write 4-6 drafts, each under about 60 characters (phones cut longer ones), with why and its risk, and one
  recommendation. Never "AI" in a title. Name the subject AND give a reason to click (a question or a surprise).
- Every draft goes through `uv run tools/copy_lint.py --text "<title>"` from the repo root before ay sees it.

## 3. Thumbnails (ay makes the images in ChatGPT; Claude researches and writes the prompts)
- Gather 3+ real reference thumbnails per concept from the niche and from proven formats, saved as images under
  `<video>/packaging/thumb-refs/` and opened with Read. Put them on one labelled sheet for ay.
- Facts from the research we did (vidIQ, 500 breakout thumbnails, 2026): a human face in most breakouts; a real
  expression beats a staged scream; no text or 1-3 big words; avoid YouTube's own red, white and black as the main
  colours. Check what the niche already looks like: a concept that copies a look everyone just used gets lost.
- 2-3 concepts, each: its reference thumbnails, what is in it, the 1-3 words (or none), why it works, its risk, and
  one recommendation. The thumbnail and the first seconds of the video should match.
- Faces are real photos (event or press photos, products' real photos for gear). ChatGPT only adds effects, never
  makes faces of real people (ay 28 Nov). Write the ChatGPT prompt in full: what to attach (the real photo, the style
  reference), 16:9 1280x720, layout, colours, text if any, "keep the bottom-right corner clear for the timestamp",
  "readable on a phone", and a FALLBACK line that leaves an empty spot for a cut-out photo if ChatGPT refuses a real
  face. Keep each ChatGPT chat to 1-3 rounds.
- Suggest YouTube's Test and Compare with 2-3 thumbnails when the channel has it.
## 4. Description, chapters, pinned comment, tags (one file each in `<video>/upload/`)
- **DESCRIPTION.txt:** two or three lines that ask the video's question in ay's voice; an invite to comment ("if you
  spot a mistake in the data, call it out"); Chapters; Data (every source with its licence, e.g. "Leaguepedia
  (lol.fandom.com, CC BY-SA 3.0)", what was calculated by us); Music (title, artist, link and the credit line each
  licence asks for: Riot creator-safe tracks "Courtesy of Riot Games"; Epidemic needs an active plan at upload time;
  Suno free-plan songs can't be monetised); footage and photo credits; credit for any creator whose idea we used;
  the publisher's fan-content line where the game has one, word for word from its current policy (Riot: the "Legal
  Jibber Jabber" line, "Riot Games does not endorse or sponsor this project"); 2-3 hashtags. Channel name: Mister
  Poppins.
- **Chapters:** measured from the FINAL render (the timeline or scene list of that exact file, plus any cold-open
  offset), never from a plan. First chapter at 0:00, at least 3 chapters, each at least 10 s. Names promise what the
  part answers. Re-check them if any scene moves by a second or more.
- **PINNED-COMMENT.txt:** ay's own pick or opinion and a question that invites lists or corrections; what the
  channel should answer next.
- **TAGS.txt:** under 500 characters, the niche words people search.
- All of it through `uv run tools/copy_lint.py <files>`. No dashes, no stock phrases.

## 5. Before ay uploads
- The upload file is the final 1080p render (not a half-size draft), loudness -14 LUFS (`qc.py --render`).
- One `UPLOAD-CHECKLIST.md` for ay: title (locked), thumbnail file, description, chapters checked against the final,
  pinned comment, tags, music credits matching what is actually in the video, end screen.
- ay uploads unless ay asks us to; then the repo's `/publish` (`youtube_upload.py` refuses text that fails copy_lint).

## 6. After upload (when ay asks)
- Stats and comments review at about 48 hours and 7 days (same route as step 1: ay's Studio CSV and yt-dlp comments
  on the PC, or `youtube-stats` once its token is set up); lessons into the next video's plan.
- Shorts, Reddit, X and LinkedIn posts are drafted before the upload and ay posts them (ay 13 Dec); the repo's `docs/repurposing.md` covers cut-downs.
