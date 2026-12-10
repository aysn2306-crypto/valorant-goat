# Psych graphics source and build scripts (from the draft 9.7-11 thread, 10 Dec 18:20)
- src/ = Remotion source as it rendered draft 11. Entry src/indexP9.ts, registry src/RootP9.tsx, graphics in src/g3/*.tsx
  (G97/G98/G99/G910/G911/G912/G10/G11 comps are registered there), voice clock data src/data/vo_p9.json (line id -> text, sec).
  voClock9(ids).wa(i, word) is a PREFIX match on the word.
- package.json / remotion.config.ts / tsconfig.json from the same project. Media in public/ is listed in PUBLIC-FILES-LIST.txt (not copied).
- Render: scripts/r10.sh comp:suffix -> `npx remotion bundle src/indexP9.ts`, then `npx remotion render <bundle> <comp> out.mp4
  --props='{"sub":false}' --concurrency=1 --crf=23 --browser-executable=/opt/pw-browsers/chromium`, output copied to
  draft-v9/clips98/<comp><suffix>-clean.mp4, then mosaic.py + stale.py checks (GLITCH flags on counters/morphs are false positives).
- Scratch voice: Kokoro ONNX v1.0 (kokoro-v1.0.onnx + voices-v1.0.bin, the kokoro-onnx release files), voice bm_george, speed 1.2,
  lang en-gb, via scripts/make_vo_kokoro.py (repo projects/psych-scratch-vo). scripts/vo11.py wraps it: `CH=<json {id:text}>
  python3 vo11.py ids` writes draft-v9/vo11/<id>.mp3, merges vo11/timing.csv, updates src/data/vo_p9.json and
  draft-v9/scratch-vo/lines-11.json. Edit the paths S/D at its top. Also add the line to work/lines11_all.json.
  Hand edit after voicing: vo11/R6b.mp3 has 1.0 s of silence inserted at 4.43 s (timing 8.363 -> 9.363).
- work/ = s10 (new_lines.json, build_script.py, voice_*.json), s11 (lines11.json, e5.json), lines11_all.json (every line's text).
- C31_w10.mp4: G10-E5 elder win-chance picture (clips98/G10-E5-elder-winchance-c1-clean) + the C31 download's audio (C31_half), stream copied, 77.0 s. Your rebuild is the same.
- Footage the planner reads from /home/user/work/p9d (F10 helper): all are in the shared folder (plan9dec zip parts, plan10dec/cuts,
  lol-second-goat/footage/07_close_win_final_g2_blg_vs_geng_end.mp4), except C31_w10 (rebuilt as above).
