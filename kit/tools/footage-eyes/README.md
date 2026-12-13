# footage-eyes: let Claude see and search our footage (11 Dec 2026)

ay asked (11 Dec, 01:05-01:12) for the GitHub-style "eyes for video" setup. This tool is free and runs in the cloud.
Nothing runs on ay's PC. It does four jobs, and each was tested on the psych footage (results in
`tools-research/TOOLS-AUDIT-11DEC.md`):

| Command | What it does | Good at | Not good at |
|---|---|---|---|
| `index` | 1 frame a second of every clip, turned into a SigLIP2 "meaning" vector, plus rough shot changes | builds the library for `search` and `shots` | nothing to judge, ~2-5 frames/s on 4 CPUs |
| `search "words"` | finds the seconds whose picture best matches the words, with a frame sheet | kinds of scene: trophy lifts, Valorant, crying/losing players, desks, crowds, webcams | which champion or player, or which play. Champion art isn't in the model, so "Annie walking in the river" fails |
| `hud` / `clock` | reads the League broadcast HUD: game clock, "TEAM Player" name tags, kill/objective banners ("T1 Faker has slain BLG ON!") | exact plays: Riot match timelines give each kill's game time, and `clock` finds that second in the VOD | POV streams and odd layouts (the clock sits elsewhere); bad OCR spellings (BLC/BLG) |
| `shots` | the shot list for a draft: for every footage piece, the line under it, picture type, game clock range, players tagged and banners | screen-vs-speech checking, NAMED-PLAYS proof, the rules' sentence-by-sentence shot list | sources not indexed show `NOT INDEXED` |

## Run
```
bash /mnt/project-files/tools/footage-eyes/setup.sh          # new container: ~5 min
E="/tmp/eyes-venv/bin/python /mnt/project-files/tools/footage-eyes/eyes.py"
$E index /tmp/eyes-idx /mnt/project-files/psych-video/footage /mnt/project-files/psych-video/draft8-extras
$E search /tmp/eyes-idx "a team lifting a trophy" "players crying after losing" --top 6 --sheet /tmp/hits.jpg
$E clock "<clip.mp4>" 28:51            # video second where the game clock reads 28:51
$E shots /tmp/eyes-idx "<timeline.json>" --lines <LINE-MAP.csv or lines.json> --md SHOT-LIST.md
```
- Zipped clips (`*.zip.part00..`) must be joined and unzipped into /tmp first, then indexed too. The loop is in the audit.
- A saved index of the psych footage lives in `index-psych/`. Copy it to /tmp/eyes-idx to skip the hour of indexing. It
  holds catalog.json and one .npz per clip, ~20 MB. Clips that were unzipped into /tmp need unzipping again first.
- `script-screen-check/run.sh` now writes `SHOT-LIST.md` too whenever /tmp/eyes-idx exists.
- Look at the frames before acting on anything. The tool points, eyes decide (RULES: labels lie, and OCR does too).

## Sources
- Model: SigLIP2 ViT-B/16-256 (`timm/ViT-B-16-SigLIP2-256`, Apache-2.0) via open_clip (MIT), from Hugging Face.
- OCR: RapidOCR (Apache-2.0); its models ship inside the pip wheel.
- Ideas taken from the GitHub "video vision" MCPs (jordanrendric/claude-video-vision, guimatheus92/mcp-video-analyzer:
  frames + transcript + OCR). Both are MIT. Neither has meaning search or League HUD reading, which is why we wrote our own.
