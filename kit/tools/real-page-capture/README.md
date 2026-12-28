# real-page-capture (11 Dec 2026)

Shows a source as the REAL page, never a rebuilt fake (tip 3 of the Ian Tang reel, see
video-research/instagram-reels/withian-claude-edits-feel-ai/VERDICT.md). Free, runs in the cloud with the
pre-installed Playwright Chromium.

```bash
node /mnt/project-files/tools/real-page-capture/capture.js <url> "<quote words>" <outdir> [--scale 2] [--width 1280] [--hide "<css>"]
```

Writes `page.png` (whole page, cookie/sign-in/popup/ad clutter hidden, sticky headers un-stuck, broken images hidden)
and `quote.json`: page size, `line_boxes` (one box per rendered line of the quote, CSS px; multiply by `scale` for
page.png pixels) and `title_box` (the h1, so the shot can open on whose work it is). Exit 2 if the quote is not on
the page or is hidden.

Remotion use (graphics stay a pure function of the frame): put page.png in an `<Img>`, translate/scale it with
`interpolate` from the title_box to the first line_box, and draw the highlight rectangles from `line_boxes`, widening
each one on the frames where ay says those words. That is the Jxmy order from video-research/sources-quotes/STUDY.md:
title, one quick scroll to the line, highlight only the words being said, hold.

Tested: vlr.gg TenZ interview, quote found on 2 lines, sample-vlr-tenz-check.png (boxes drawn over the real page).
Limits: cloud reaches vlr.gg, liquipedia.net (rate-limits with 429), gol.gg, lol.fandom.com, oracleselixir.com only;
vlr.gg photos are blocked (owcdn.net) and left blank. Other sites would need the script on ay's PC (Node + Playwright there, installed in the background as part of the job).
