# reference-video-frame-study: live rules

Read at the start of any thread that loads `reference-video-frame-study`, after `ALL.md`. Where this file and the skill
differ, this file wins. Add a new rule as a dated bullet at the end (`README.md` says how).

- **Look before you download** (tested 26 Dec from a cloud thread): `python3 kit/tools/yt_preview_frames.py <video id> <out>` gives time-labelled sheets, about
  one small frame a second, with nothing on ay's PC. Use it to pick the video and the seconds. Full-size frames still need the download.
- **Why does it work, and do we need that?** (ay 31 Dec: "so you actually have an understanding of what you're grabbing"). Before a reference is downloaded, copied
  or shown, write four lines beside it. Any no, or only half a match, and it's out: say "nothing yet" and keep looking.
  1. **What it is:** the game or video, the second, and what the player just did.
  2. **What it's there to do:** what the player should see, feel or do at that moment. No names, colours or style in this line.
  3. **Why it works:** the one or two things that do that job, such as the pause before the hit, one bright thing on a calm screen, or the size next to the body.
  4. **What ours needs:** the same line for our moment, then match or no match. The same look for another job is a no.
  Example: a shop card that shakes is there to make you open it now. Our settings page needs calm, so it's out, however good it looks.
  `video-reference-study`, section 1, has the longer version with ay's own examples.
- **Download only those seconds, and delete them the same day** (ay 31 Dec): `--download-sections "*m:ss-m:ss" --force-keyframes-at-cuts`. The steps are in
  `ay-project-workflow`, `references/pc-and-downloads.md`, "Deleting downloads".
