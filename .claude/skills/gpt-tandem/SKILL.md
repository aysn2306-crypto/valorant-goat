---
name: gpt-tandem
description: "How to work with GPT-6.3 Astra (ChatGPT) next to Claude on ay's videos, games and other projects, with ay never in the middle: fill a ChatGPT Project with our best frames, references, taste and the current video, open a new chat in it from ay's Chrome, read and check the answer. Use at every fixed GPT step in the workflow (sound, draft checks, references, motion, pictures), whenever a job needs something watched or listened to, or when ay mentions GPT, ChatGPT or Astra."
---

> Lives in the repo at `.claude/skills/gpt-tandem/`: load it as `gpt-tandem` (the saved `anthropic-skills:gpt-tandem` is older).
> Changes are PRs we merge ourselves, never uploads.

# gpt-tandem: GPT as our eyes, ears and second opinion

Claude can't hear and sees only the frames it opens. GPT-6.3 Astra watches video, listens to sound and makes pictures. ay pays for it and
wants it used wherever it makes the result better (31 Dec: "don't get too stingy on GPT"), and does not want to be the messenger (26 Dec: "can you not make me be the middleman? Just do it yourself").
So Claude does every step: files, prompt, sending, reading. GPT is never proof: each point it makes is checked before it counts.

Which jobs go to GPT every time is the table in `rules/gpt-tandem.md`. Read that file with this one; where they differ, it wins.

## 1. How GPT gets our files
| What | Way in | ay's part |
|---|---|---|
| Pictures and text we use again and again | the Sources of a ChatGPT Project, put there by Claude (section 2) | none |
| Pictures and text for one job | the same way, into the composer of the new chat | none |
| Any file, video with its sound included | pushed to `gpt-library`, the ask names branch and path, GPT opens it through its GitHub connection (section 1b), proven 1 Jan with 5 MB | none |
| Motion | a frame sheet with the time on every frame, as a picture | none |
| Sound or video over about 5 MB, or when section 1b fails | a Remote Control session on ay's PC uploads the files into a new chat (section 2b), proven with sound 30 Dec | none |

`aysn2306-crypto/gpt-library` (private) is where the originals of
every page and text live and where the browser loads them from. Attach it with `add_repo` (push), then clone. `python3 kit/tools/gpt_library.py` keeps it tidy: `note` describes
a file, `index` rewrites `FILES.md`, `job` makes an ask, `check` must say ok before a push. No keys, no private life, nothing ay hasn't agreed to share.

## 1b. GPT opens our repos itself (tested 1 Jan)
Its GitHub connection reads `valorant-goat`, `gpt-library` and `roblox`. Test: seven of seven answers right, the private repo only through the connection (its browser and code get a 404).
A 20 s test video came over whole: GPT found a square we had planted in the picture and a beep in the sound, both to the tenth of a second. Nothing for ay to click.
- **Sound or video for GPT:** push it to `gpt-library`, `jobs/<date>-<name>/`, give branch and path, ask for "the real file, all of its bytes" and its size in the answer. Over 5 MB is not tried yet: half size first.
- **A whole long draft by ear (36 minutes, 1 Jan):** cut it in pieces of about 3 minutes under 5 MB (640 wide, sound at 96 kbps), six pieces a chat, two chats, 16 to 20 minutes each. Ask for a list with the second in the piece.
  Plant one quiet beep in each half: both were found, the best to 0.01 s. Then measure every point on the sound. Of its last 17, 13 were used, 2 broke a rule of ay's and 2 were wrong.
- **About five heavy jobs in a day used up its limit** (1 Jan, back after some hours). Hearing and judging first, extra rounds last.
- **The folder stays true by itself:** `NOW` in the Project sends GPT to `league/` on main first. So the newest text has to be MERGED, not only pushed.
- **Blind tests:** GPT can read our notes too. Never write a planted fault, an expected answer or our own verdict in that repo before GPT has answered, `FILES.md` and `notes.json` included.
- Say "don't open our repos" when GPT should come up with its own idea.

## 2. The folder: one ChatGPT Project per kind of video
Proven 30 Dec with the Project "League videos" (folder `league/` in the library). A Project holds 25 files on Plus, so pictures are joined into pages.

**What is in it, best things first**
1. `00_READ-FIRST`: how to work, the look in short, the hard no's, the file list. `NOW`: today's truth in ten lines, it beats every other file.
2. Our own best frames, a few big ones on each page. They teach the style better than words or someone else's work.
3. The world's real parts: colours, fonts, trophies, badges, icons, team photos. What isn't there is left empty, never invented.
4. Pairs: the professional's frame on top, ours under it. Then a page of references for big moments.
5. One page of turned down work with ay's words under each picture, kept apart so it is never copied.
6. Taste (liked and turned down, ay's words), facts a fan knows, and the only numbers GPT may use.
7. `20_THIS-VIDEO` and `21_THIS-VIDEO-SCRIPT`: the only files swapped for the next video.

Every picture has a code (A1, REF4, X8), printed big. Asks, answers and corrections use the code. Codes that look like numbers get misread (P1o became P10).

**Putting a picture page in (no file path, no server, no focus taken)**
1. Make the page 2240 x 1064, so it fits the tab whole. `league/build.py` in the library makes ours. Push it.
2. In a tab of your own: `https://github.com/aysn2306-crypto/gpt-library/raw/<branch>/<path>.jpg?v=N`. The jump to raw.githubusercontent.com is normal: read the tab list, then act.
3. `computer` screenshot at full scale. In the Project's Sources tab: `find` "project-source-files file input", then `upload_image` with the screenshot id, the ref and the file name.
   Ids die after a few minutes. Four tabs, four pages at a time works. ChatGPT blocks its page from loading GitHub or a local server, so don't try `fetch`.

**Putting text in:** `javascript_tool` on the Sources tab: a `DataTransfer` of `new File([text], name)` set on `input[name="project-source-files"]`, then a `change` event; several files at once is fine.
Compare a SHA-256 of the text with the file first: a retyped line that lost a word looks right.

**Keep it true** (ay 1 Jan: GPT "needs as much of an understanding there as we do here"). What must go in and when: `rules/gpt-tandem.md`, "The folder GPT works from". How:
1. Read the real list first: the Project's Sources tab, file names and how many of the 25 are used. The library alone doesn't show what is in there.
2. Change the originals in the library, push. `NOW` gets today's date, the script version, what is built, what GPT is asked for now. Two files with one name confuse GPT, so a page is replaced, never added beside itself.
3. Old ones out: a file's menu, "Select files", tick by name, look at the ticks, "Delete selected". Only ours, and only once git has the old text. Then the new ones in.
4. Reload the tab and compare the names with the list in `00_READ-FIRST`. Then tell the threads that build the video which codes are new.
The whole round took 15 minutes for 7 texts and 4 picture pages (1 Jan).

## 2b. Sound files, with nothing for ay to do (30 Dec: six mp3s, first try)
A cloud thread's browser tools can only upload screenshots. A session running on ay's PC also has `file_upload`, which takes a file path there.
1. Make mp3s (192 kbps, tags stripped) and `PROMPT.txt` in the shared folder. Copy them to `Documents\astra-inbox\<job>` with `device_commit_files` BEFORE
   the next step: folder tools are off while a session runs on the PC. Put a second round's files in the same copy if you can.
2. `start_remote_control` on Documents. Tell it: load Claude in Chrome with `file_upload`, new tab, the Project's page, all files into the composer's file input,
   check every chip, the full prompt, send, then give the answer back word for word and close its own tab. No other route if `file_upload` is missing.
3. Hearing check inside the same prompt, answers known only to us: name an instrument, the last words of a clip, and **a fault we planted in our own mix**
   (music 14 dB up for four seconds). GPT got all three, seconds included. A beep goes in a gap between words, no more than 12 dB under the voice: one at 27 dB under it was missed (1 Jan), which told us nothing.
4. Add two short reference pieces and ask "HEARD or MEASURED" for each point. Then check each point on the stems before fixing it.

## 2c. ay sends a video link or file: GPT is the ears (ay 31 Dec), in every project
ay sends the link and gets ONE answer. No ask to go to GPT, nothing to carry over. Only a link pasted as a source for a fact needs no listening.
1. Get the file and the frames: `kit/tools/watch-video/README.md`. The same Remote Control session on ay's PC does the download and step 3.
2. Claude, in the cloud: frames, words, cuts and times (`hear-video`). Write this down before reading GPT.
3. GPT, a new chat (section 2b): the sound as mp3 with a quiet beep planted at a second only we know, plus one frame a second. Ask for the effects, the music, the mood and
   how the voice sounds, HEARD or GUESS for each. It needs no story about our project: it reports, Claude decides what it means for us. Longer than 5 minutes: only the parts that matter.
4. It names the beep and the last words right, or its answer doesn't count. Check its times on the sound, then write one answer: what is said, what is heard, what we do with it.

**When a part is missing, say so in the first line and send what there is:** "Words and timing are from the sound itself. GPT hasn't listened yet, so I can't say what the effects are."
- ChatGPT at its limit (the model menu shows until when): Claude's part goes to ay now, GPT's part follows after that time without ay asking (`send_later`). Never use a smaller model instead, never press Upgrade or Add credits.
- PC off or Chrome not reachable: words and pictures from what the cloud or the page gives, and the file is fetched when the PC is back.
- Never guess at a sound, and never fill the gap from the caption or the pictures.

## 3. One job, start to finish
1. Pick the exact moment (the script line) and the codes that fit it. No fitting reference: hunt for one first (`reference-hunt`); none exists: ask GPT for ideas (section 5).
2. A NEW chat in the Project (`anthropic-skills:chrome-browser`), 6.3 Astra, effort High. Write: the line, the real numbers, what a viewer must get in one second, "work the way
   00_READ-FIRST says", and two questions whose answers are only in the pictures.
3. GPT says back which files it opened and which codes it follows. Wrong or missing: stop there, nothing it draws counts.
4. ONE sample first. Hold it beside the codes yourself, list what differs by code, one round of fixes. Still wrong: another idea, don't polish.
5. Look again after a few minutes instead of waiting in a loop. Read the answer with `get_page_text` (JavaScript results stop at 1,000 characters).
6. Save the picture, the ask, the answer and your check in the library's `jobs/<date>-<name>/`, and the picture in the shared folder. Close every tab you opened.

In ay's Chrome: never touch ay's other chats, unsent drafts or settings, never play media. Take a fresh screenshot before a click, the layout moves.

## 4. Check every answer before it is used
- A file GPT didn't open was not looked at, so nothing said about it counts.
- Each point gets USE (seen on the frame, in the transcript, or measured, with file and second) or REJECT (why). Picture: frame strip at that time.
  Sound: onset or level within 0.5 s. Fact: a real source.
- A point that breaks one of ay's rules goes on the conflicts list, never into a draft. Taste is labelled as GPT's.
- What we know: its times are reliable; its general taste is ordinary and about half its level advice failed our own measurements (12 Dec). Ask it what happens and
  where it differs from the reference, more than what it would like.

## 5. Pictures from GPT
- Never a words-only ask. The pages are in Sources: tell it to hand them to its image tool as references, and to say if the tool really got them.
- **No reference to be found (ay 30 Dec: "we might have to just make GPT cook something up"):** GPT draws a few ideas from the folder, we keep the one that fits, and Claude
  rebuilds it in our own code or Blender in higher quality. GPT's picture is a design. Numbers, faces, logos and trophies come from our real files at the rebuild.
- Real people come only from sharp real photos, and the result is compared with the photo before ay sees it.
- Getting the picture back: open it large in ay's Chrome, zoom screenshot with `save_to_disk`, copy the saved file. Ask for a flat background if it must be cut out.
