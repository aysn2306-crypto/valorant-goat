> Bundled copy in the expert-video-study skill. Setup (cloud, ~5 min, needs huggingface hosts; skill uploads can drop .sh files, so here it is): `python3 -m venv /tmp/eyes-venv && /tmp/eyes-venv/bin/pip install -q torch open_clip_torch pillow transformers sentencepiece protobuf rapidocr_onnxruntime opencv-python-headless scenedetect`. Run: `/tmp/eyes-venv/bin/python <skill>/scripts/optional/footage-eyes/eyes.py index <idx> <folder of videos>` then `search <idx> "a tier list on screen" --sheet hits.jpg`. The league/psych examples below come from the project it was built in; nothing here depends on that project.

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

## Run (cloud only; never on ay's PC)
```
bash <skill>/scripts/optional/footage-eyes/setup.sh       # new container, ~5 min, ~4 GB in /tmp
# if the upload dropped setup.sh, run the venv line at the top of this file instead
E="/tmp/eyes-venv/bin/python -I <skill>/scripts/optional/footage-eyes/eyes.py"
$E index /tmp/eyes-idx <folder of videos>                 # 1 frame a second, ~2-5 frames/s on 4 CPUs
$E search /tmp/eyes-idx "a tier list on screen" "a spec table" --top 6 --sheet /tmp/hits.jpg
```
- In an expert study the videos stay on ay's PC, so this only helps when a thread has a video in the cloud (for
  example a short span pulled with `fetch.py --sections`). Most studies never need it.
- `hud`, `clock` and `shots` are League-broadcast tools from the video work; ignore them for other topics.
- Look at the frames before acting on anything. The tool points, eyes decide (labels lie, and OCR does too).

## Sources
- Model: SigLIP2 ViT-B/16-256 (`timm/ViT-B-16-SigLIP2-256`, Apache-2.0) via open_clip (MIT), from Hugging Face.
- OCR: RapidOCR (Apache-2.0); its models ship inside the pip wheel.
- Ideas taken from the GitHub "video vision" MCPs (jordanrendric/claude-video-vision, guimatheus92/mcp-video-analyzer:
  frames + transcript + OCR). Both are MIT. Neither has meaning search or League HUD reading, which is why we wrote our own.
