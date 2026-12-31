# A video link comes in: watch it, hear it, use it

For any project. ay sends a link ("check this out"), or a job needs what a video says. No question back to ay: watch it, answer, use it.

| What you have | Words | Picture | Sound |
|---|---|---|---|
| A YouTube link | `watch.js` steps 1 to 3: every caption line, no download | `watch.js` step 4 | needs the file |
| An Instagram reel or TikTok | the page text; words burned into the picture: `kit/tools/reel_caption_sheet.js` | `kit/tools/page_video_sheet.js` | needs the file |
| The file | `hear-video` (words with exact times) | `hear-video`, plus frames | `hear-video` for the times; GPT for what the sounds are, only when they are the point (`gpt-tandem`, 2c) |

The words and pictures of a 12 minute video took about four minutes. The cloud itself is refused by YouTube and Instagram: the browser part runs in ay's Chrome.

## Steps
1. **Silent first.** Mute before the video opens and keep it paused; it never plays. Your own tab, closed before the turn ends. ay may be gaming: the first tab can come up as a window.
2. **Reel, the way that worked twice:** open `instagram.com/robots.txt`, put `/reel/CODE/embed/` in an iframe, mute and pause its video, draw frames on a canvas, screenshot.
3. **Read all the words, look at all the sheets,** then go close wherever numbers, pages or small text show. Overlays last 1 to 3 seconds: second by second through the first 20 seconds.
4. **ay sent it, or the sound matters: get the file** (GPT hears it only when effects or music are the point: `gpt-tandem`, 2c): a Remote Control session on ay's PC runs the installed yt-dlp in the background into `Documents\hear-video\`
   (no sign-in, no cookies; an Instagram reel worked on 31 Dec). Folder tools are off while that session runs, so the file comes over after it has ended. Delete the copy on the PC after the study.
   Then `hear-video`. No file: write "I didn't hear it" and go on.
5. **Write it in six parts** (`ASTRA-PROMPT.txt`): said, only on screen, only heard, proof, for our project, not sure. Keep what the video shows apart from what its maker claims.
6. **A tool or repo it recommends:** do we have it already (search both repos)? Read its code and licence before running anything, try it on something with a known answer,
   then link it, or copy only the part we use with its source and licence. "Comment WORD and I'll send it" is an advert: say so and leave it.
7. **Use it, or it isn't finished.** One line in the list your project opens before that kind of job, with the point in our own words and the path. `kit/tools/unused_studies.py` finds notes that no list
   leads to. No job would use it: no file, the answer to ay is enough. Other people's words and pictures stay in the shared folder, never in a repo.

ay asks for GPT's view of a video too: `ASTRA-PROMPT.txt` with the video FILE (with only a link it saw nothing, 12 and 29 Dec). Write your own version first, then check at least five of its points on the video.

## Traps
- YouTube's embed refuses this (errors 152 and 153), and a typed video address plays with sound: only steps 1 and 2 of `watch.js`.
- A video without captions: get the file.
- JavaScript answers in the browser stop at about 1,000 characters a string: read long text in pieces.
