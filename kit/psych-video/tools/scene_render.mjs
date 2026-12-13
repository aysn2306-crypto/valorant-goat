#!/usr/bin/env node
// scene_render.mjs: render a timeline-driven Remotion video one scene at a time, keep every scene in a cache,
// and build each draft as "render only the scenes that changed + join the rest without re-encoding".
//
// The editor idea (Premiere "render and replace" / smart rendering, CapCut replacing one clip): the finished
// video is a row of clips on a timeline. A fix changes one clip, so only that clip is made again.
//
// How it works
//   1. Each segment in timeline.json (one shot: a visual for N frames) gets a key = hash of what it SHOWS
//      (visual, tag, subtitles, fades, length), the media files it reads (size + first/last MB), the render
//      settings and the drawing code. Its start frame is NOT in the key, so a scene that only moved later
//      (because an earlier line got longer) is reused as it is.
//   2. Missing keys are rendered with Remotion's frameRange on the full composition (bundle once, one browser),
//      video only (muted), into <cache>/v/<key>.mp4. Writes go to a temp name first, so a killed run leaves
//      nothing half-written and the next run carries on from where it stopped.
//   3. The audio (voice + clip sound + music) is rendered once for the whole timeline (audio-only render, WAV, then
//      AAC once), alongside the scene renders, cached by its own key, so a picture-only fix doesn't redo it.
//      Video and audio are kept apart because AAC can't be joined without clicks (Remotion's own Lambda splits
//      them for the same reason); H.264 video segments join cleanly with ffmpeg's concat demuxer (-c copy).
//   4. ffmpeg joins the cached video segments and the soundtrack with -c copy (nothing re-encoded).
//
// Usage (run inside the Remotion project folder):
//   node scene_render.mjs --entry src/psych/index.ts --comp PsychDraft --timeline src/psych/timeline.json \
//        --cache /mnt/project-files/psych-video/render-cache/half --scale 0.5 --crf 28 --out out/draft.mp4
// Options: --dry-run (list what would render), --max-minutes N (stop starting new scenes after N minutes;
//   run again to carry on), --only A-B (only render segments overlapping frames A-B, still joins everything that
//   is cached), --code "src/psych/PsychDraft.tsx,src/draft/Overlays.tsx,src/theme.ts" (files whose change
//   invalidates every scene), --concurrency 4.
import { createHash } from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { bundle } from "@remotion/bundler";
import { renderMedia, selectComposition } from "@remotion/renderer";

const args = Object.fromEntries(process.argv.slice(2).reduce((a, x, i, all) => {
  if (x.startsWith("--")) a.push([x.slice(2), all[i + 1] && !all[i + 1].startsWith("--") ? all[i + 1] : true]);
  return a;
}, []));
const ENTRY = args.entry ?? "src/psych/index.ts";
const COMP = args.comp ?? "PsychDraft";
const TL = args.timeline ?? "src/psych/timeline.json";
const CACHE = args.cache ?? "render-cache";
const SCALE = Number(args.scale ?? 0.5);
const CRF = Number(args.crf ?? 28);
const OUT = args.out ?? "out/draft.mp4";
const CONC = Number(args.concurrency ?? 4);
const MAXMIN = args["max-minutes"] ? Number(args["max-minutes"]) : Infinity;
const CODE = (args.code ?? "src/psych/PsychDraft.tsx,src/draft/Overlays.tsx,src/theme.ts").split(",");
const ONLY = args.only ? args.only.split("-").map(Number) : null;
const BROWSER = args.browser ?? (fs.existsSync("/opt/pw-browsers") ? findShell() : undefined);
const t0 = Date.now();
const log = (...m) => console.log(`[${((Date.now() - t0) / 1000).toFixed(1)}s]`, ...m);

function findShell() {
  for (const d of fs.readdirSync("/opt/pw-browsers")) {
    const p = `/opt/pw-browsers/${d}/chrome-headless-shell-linux64/chrome-headless-shell`;
    if (fs.existsSync(p)) return p;
  }
  return undefined;
}

const T = JSON.parse(fs.readFileSync(TL, "utf8"));
const sha = (s) => createHash("sha1").update(s).digest("hex");
const fpCache = new Map();
function fileFp(rel) {  // size + first and last MB: fast, and changes whenever a clip is re-rendered or swapped
  if (fpCache.has(rel)) return fpCache.get(rel);
  const p = path.join("public", rel);
  if (!fs.existsSync(p)) { fpCache.set(rel, "MISSING"); return "MISSING"; }
  const st = fs.statSync(p), fd = fs.openSync(p, "r"), n = Math.min(1 << 20, st.size);
  const a = Buffer.alloc(n), b = Buffer.alloc(n);
  fs.readSync(fd, a, 0, n, 0); fs.readSync(fd, b, 0, n, st.size - n); fs.closeSync(fd);
  const v = `${st.size}:${sha(Buffer.concat([a, b]))}`;
  fpCache.set(rel, v); return v;
}
const srcsIn = (o) => JSON.stringify(o).match(/"(?:src|vo)":"([^"]+)"/g)?.map((m) => m.split('":"')[1].slice(0, -1)) ?? [];
const codeHash = sha(CODE.map((f) => fs.existsSync(f) ? fs.readFileSync(f) : "none:" + f).join("\n"));
const SETTINGS = { SCALE, CRF, codec: "h264", pix: "yuv420p", img: "jpeg92", w: 1920, h: 1080, fps: 30 };

// what a segment SHOWS (no start frame, no audio): this is its identity in the cache
const segKey = (s) => {
  const look = { dur: s.dur, visual: s.visual, tag: s.tag ?? null, subs: s.subs ?? null, fadeIn: s.fadeIn ?? 0, fadeOut: s.fadeOut ?? 0 };
  const media = srcsIn(look).map((r) => r + "=" + fileFp(r));
  return sha(JSON.stringify({ look, media, SETTINGS, codeHash })).slice(0, 20);
};
// the whole soundtrack: every audio placement with its start frame, and the audio files' fingerprints
const audioLook = { total: T.total, segs: T.segs.map((s) => ({ f: s.from, d: s.dur, vo: s.vo ?? null, voDur: s.voDur ?? null, clip: s.clipAudio ?? null, fi: s.fadeIn ?? 0, fo: s.fadeOut ?? 0 })), music: T.music, ducks: T.ducks ?? null, swells: T.swells ?? null, acode: fs.existsSync("src/psych/PsychDraft.tsx") ? sha(fs.readFileSync("src/psych/PsychDraft.tsx")) : null };  // final: the duck and the audio code are part of the soundtrack's identity
const audioKey = sha(JSON.stringify({ audioLook, media: srcsIn(audioLook).map((r) => r + "=" + fileFp(r)), v: 1 })).slice(0, 20);

fs.mkdirSync(path.join(CACHE, "v"), { recursive: true });
fs.mkdirSync(path.join(CACHE, "a"), { recursive: true });
const segs = T.segs.map((s, i) => ({ i, from: s.from, dur: s.dur, id: s.id, key: segKey(s) }));
// timeline must be a gap-free row of segments, or the join would drift
for (let k = 1; k < segs.length; k++) if (segs[k].from !== segs[k - 1].from + segs[k - 1].dur) throw new Error(`gap/overlap before segment ${k}`);
if (segs.at(-1).from + segs.at(-1).dur !== T.total) throw new Error("segments don't fill the timeline");

const vPath = (k) => path.join(CACHE, "v", k + ".mp4");
const aPath = path.join(CACHE, "a", audioKey + ".wav");
const mPathCheck = aPath.replace(/\.wav$/, ".m4a");
const todo = segs.filter((s) => !fs.existsSync(vPath(s.key)) && (!ONLY || (s.from <= ONLY[1] && s.from + s.dur - 1 >= ONLY[0])));
const todoFrames = todo.reduce((a, s) => a + s.dur, 0);
const missingMedia = [...fpCache].filter(([, v]) => v === "MISSING").map(([k]) => k);
log(`${segs.length} scenes, ${(T.total / 30 / 60).toFixed(2)} min. Cached: ${segs.length - todo.length}. To render: ${todo.length} scenes, ${todoFrames} frames (${(todoFrames / 30).toFixed(1)} s of video). Soundtrack ${fs.existsSync(mPathCheck) ? "cached" : "to render"}.`);
if (missingMedia.length) log("MISSING MEDIA (scenes using these show black):", missingMedia.join(", "));
for (const s of todo) log(`  render #${s.i} ${s.id} frames ${s.from}-${s.from + s.dur - 1} -> ${s.key}`);
fs.mkdirSync(path.dirname(OUT) || ".", { recursive: true });
fs.writeFileSync(path.join(path.dirname(OUT) || ".", path.basename(OUT, ".mp4") + ".scenes.json"),
  JSON.stringify({ audioKey, segs: segs.map((s) => ({ ...s, rendered: todo.includes(s) })) }, null, 0));
if (args["dry-run"]) process.exit(0);

let serve, comp;
async function ready() {
  if (serve) return;
  log("bundling once ...");
  serve = await bundle({ entryPoint: path.resolve(ENTRY), publicDir: path.resolve("public") });
  comp = await selectComposition({ serveUrl: serve, id: COMP, browserExecutable: BROWSER });
  log("bundle ready, composition", comp.durationInFrames, "frames");
}
const common = () => ({ composition: comp, serveUrl: serve, browserExecutable: BROWSER, concurrency: CONC, logLevel: "error", timeoutInMilliseconds: 180000 });

// the soundtrack renders alongside the scenes (it is mostly waiting on audio decoding), then is encoded to AAC once
const mPath = aPath.replace(/\.wav$/, ".m4a");
let audioJob = Promise.resolve();
if (!fs.existsSync(mPath)) {
  await ready();
  const ts = Date.now();
  audioJob = renderMedia({ ...common(), codec: "wav", imageFormat: "none", enforceAudioTrack: true, outputLocation: aPath + ".part.wav" })
    .then(() => {
      execFileSync("ffmpeg", ["-v", "error", "-y", "-i", aPath + ".part.wav", "-c:a", "aac", "-b:a", "192k", mPath + ".part.m4a"]);
      fs.renameSync(mPath + ".part.m4a", mPath); fs.unlinkSync(aPath + ".part.wav");
      log(`soundtrack rendered in ${((Date.now() - ts) / 1000).toFixed(1)} s`);
    });
}

let stopped = false;
for (const s of todo) {
  if ((Date.now() - t0) / 60000 > MAXMIN) { stopped = true; log(`time budget reached, ${todo.indexOf(s)} of ${todo.length} done; run again to carry on`); break; }
  await ready();
  const tmp = vPath(s.key) + ".part.mp4", ts = Date.now();
  await renderMedia({ ...common(), codec: "h264", crf: CRF, scale: SCALE, imageFormat: "jpeg", jpegQuality: 92, pixelFormat: "yuv420p",
    muted: true, frameRange: [s.from, s.from + s.dur - 1], outputLocation: tmp });
  fs.renameSync(tmp, vPath(s.key));
  log(`  done #${s.i} ${s.id} (${s.dur} frames) in ${((Date.now() - ts) / 1000).toFixed(1)} s`);
}
await audioJob;
if (stopped) process.exit(2);

// join: video segments as they are and the soundtrack as it is (-c copy both: nothing is re-encoded)
const list = path.join(CACHE, `join-${process.pid}.txt`);
fs.writeFileSync(list, segs.map((s) => `file '${path.resolve(vPath(s.key))}'`).join("\n") + "\n");
const tj = Date.now();
fs.mkdirSync(path.dirname(OUT) || ".", { recursive: true });
execFileSync("ffmpeg", ["-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", list, "-i", mPath, "-map", "0:v", "-map", "1:a",
  "-c", "copy", "-movflags", "+faststart", OUT], { stdio: "inherit" });  // no -shortest: it dropped the last frame (9.7, 9.8)
fs.unlinkSync(list);
const frames = Number(execFileSync("ffprobe", ["-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "default=nw=1:nk=1", OUT]).toString().trim());
log(`joined in ${((Date.now() - tj) / 1000).toFixed(1)} s -> ${OUT}: ${frames} frames (timeline ${T.total})${frames === T.total ? " OK" : " MISMATCH"}`);
log(`TOTAL ${((Date.now() - t0) / 60000).toFixed(2)} min, rendered ${todo.length} scene(s), reused ${segs.length - todo.length}`);
