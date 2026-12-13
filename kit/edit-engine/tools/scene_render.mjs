#!/usr/bin/env node
// scene_render.mjs: render a timeline-driven Remotion video one scene at a time, keep every scene in a cache, and
// build each draft as "render only the scenes that changed + join the rest without re-encoding".
//
// The editor idea (Premiere smart rendering, CapCut replacing one clip): the video is a row of clips on a timeline.
// A fix changes one clip, so only that clip is made again.
//
// How it works
//   1. Each segment in timeline.json gets a key = hash of what it SHOWS (visual, tag, subtitles, fades, length), the
//      media files it reads (size + first/last MB), the render settings and the picture code (--code). Its start frame
//      is NOT in the key, so a scene that only moved (an earlier line got longer) is reused as it is.
//   2. Missing keys are rendered with Remotion's frameRange on the full composition (bundle once), picture only
//      (muted), into <cache>/v/<key>.mp4. Writes go to a temp name first, so a killed run leaves nothing half-written
//      and the next run carries on.
//   3. The soundtrack (voice + clip sound + music) is rendered once for the whole timeline (audio-only WAV, then AAC
//      once), alongside the scenes, keyed on every audio placement and the sound code (--audio-code). Picture and sound
//      stay apart because AAC can't be joined in pieces without drift (each piece adds ~43 ms of padding).
//   4. ffmpeg joins the cached scene files and the soundtrack with -c copy (nothing re-encoded) and checks the frame
//      count against the timeline.
//
// Usage (inside the Remotion project folder, e.g. kit/edit-engine):
//   node tools/scene_render.mjs --dry-run                         list what would render, render nothing
//   node tools/scene_render.mjs --scale 0.5 --crf 28 --out out/draft.mp4
//   node tools/scene_render.mjs --scale 1 --crf 18 --cache render-cache/full --out out/final.mp4 --max-minutes 100
// Options: --entry src/index.ts --comp Edit --timeline src/timeline.json --cache render-cache/half
//   --code "src/Picture.tsx,src/theme.ts,src/types.ts,src/graphics,src/Edit.tsx"  (files/folders whose change re-renders every scene)
//   --audio-code "src/Sound.tsx"  (files whose change re-renders the soundtrack)
//   --concurrency 2 (footage scenes)  --graphic-concurrency 1 (scenes drawn in Remotion: kinds graphic and card)
//   --max-minutes N (stop starting new scenes after N minutes; run again to carry on; exit code 2)
//   --only A-B (only render scenes overlapping frames A-B)  --browser <chrome-headless-shell>  --keep-bundle
// Concurrency: Chromium can paint a tiled "mosaic" frame (the top-left third repeated) at concurrency 2+. Drawn scenes
// render at 1; every new scene is scanned and one with mosaic frames is rendered again at 1.
import { createHash } from "node:crypto";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { bundle } from "@remotion/bundler";
import { renderMedia, selectComposition } from "@remotion/renderer";

const args = Object.fromEntries(process.argv.slice(2).reduce((a, x, i, all) => {
  if (x.startsWith("--")) a.push([x.slice(2), all[i + 1] && !all[i + 1].startsWith("--") ? all[i + 1] : true]);
  return a;
}, []));
if (args.help) {
  console.log(fs.readFileSync(new URL(import.meta.url)).toString().split("\n").filter((l) => l.startsWith("//")).map((l) => l.slice(3)).join("\n"));
  process.exit(0);
}
const ENTRY = args.entry ?? "src/index.ts";
const COMP = args.comp ?? "Edit";
const TL = args.timeline ?? "src/timeline.json";
const CACHE = args.cache ?? "render-cache/half";
const SCALE = Number(args.scale ?? 0.5);
const CRF = Number(args.crf ?? 28);
const OUT = args.out ?? "out/draft.mp4";
const CONC = Number(args.concurrency ?? 2);
const GCONC = Number(args["graphic-concurrency"] ?? 1);
const MAXMIN = args["max-minutes"] ? Number(args["max-minutes"]) : Infinity;
const CODE = (args.code ?? "src/Picture.tsx,src/theme.ts,src/types.ts,src/graphics,src/Edit.tsx").split(",");
const ACODE = (args["audio-code"] ?? "src/Sound.tsx").split(",");
const ONLY = args.only ? args.only.split("-").map(Number) : null;
const BROWSER = args.browser ?? findShell();
const t0 = Date.now();
const log = (...m) => console.log(`[${((Date.now() - t0) / 1000).toFixed(1)}s]`, ...m);

function findShell() {  // the pre-installed Playwright headless shell in cloud containers; elsewhere Remotion finds its own
  const root = "/opt/pw-browsers";
  if (!fs.existsSync(root)) return undefined;
  for (const d of fs.readdirSync(root)) {
    const p = `${root}/${d}/chrome-headless-shell-linux64/chrome-headless-shell`;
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
function codeHash(list) {  // files and folders (folders: every file inside, sorted)
  const files = [];
  const walk = (p) => {
    if (!fs.existsSync(p)) { files.push("none:" + p); return; }
    if (fs.statSync(p).isDirectory()) for (const f of fs.readdirSync(p).sort()) walk(path.join(p, f));
    else files.push(p + "\n" + fs.readFileSync(p));
  };
  list.forEach(walk);
  return sha(files.join("\n"));
}
const srcsIn = (o) => JSON.stringify(o).match(/"(?:src|vo)":"([^"]+)"/g)?.map((m) => m.split('":"')[1].slice(0, -1)) ?? [];
const PCODE = codeHash(CODE);
const SETTINGS = { SCALE, CRF, codec: "h264", pix: "yuv420p", img: "jpeg92", w: 1920, h: 1080, fps: 30 };

// what a segment SHOWS (no start frame, no audio): its identity in the cache
const segKey = (s) => {
  const look = { dur: s.dur, visual: s.visual, tag: s.tag ?? null, subs: s.subs ?? null, fadeIn: s.fadeIn ?? 0, fadeOut: s.fadeOut ?? 0 };
  const media = srcsIn(look).map((r) => r + "=" + fileFp(r));
  return sha(JSON.stringify({ look, media, SETTINGS, PCODE })).slice(0, 20);
};
// the whole soundtrack: every audio placement with its start frame, the audio files' fingerprints and the sound code
const audioLook = { total: T.total, segs: T.segs.map((s) => ({ f: s.from, d: s.dur, vo: s.vo ?? null, voDur: s.voDur ?? null, clip: s.clipAudio ?? null, fi: s.fadeIn ?? 0, fo: s.fadeOut ?? 0 })),
  music: T.music, ducks: T.ducks ?? null, swells: T.swells ?? null, duckLevel: T.duckLevel ?? null, acode: codeHash(ACODE) };
const audioKey = sha(JSON.stringify({ audioLook, media: srcsIn(audioLook).map((r) => r + "=" + fileFp(r)), v: 2 })).slice(0, 20);

const drawn = (s) => s.kind === "graphic" || s.kind === "card" || !["video", "image", "graphic"].includes(s.visual?.type);
fs.mkdirSync(path.join(CACHE, "v"), { recursive: true });
fs.mkdirSync(path.join(CACHE, "a"), { recursive: true });
const segs = T.segs.map((s, i) => ({ i, from: s.from, dur: s.dur, id: s.id, kind: s.kind, conc: drawn(s) ? GCONC : CONC, key: segKey(s) }));
// the timeline must be a gap-free row of segments, or the join would drift
for (let k = 1; k < segs.length; k++) if (segs[k].from !== segs[k - 1].from + segs[k - 1].dur) throw new Error(`gap/overlap before segment ${k} (${segs[k].id})`);
if (segs.at(-1).from + segs.at(-1).dur !== T.total) throw new Error("segments don't fill the timeline");

const vPath = (k) => path.join(CACHE, "v", k + ".mp4");
const aPath = path.join(CACHE, "a", audioKey + ".wav");
const mPath = aPath.replace(/\.wav$/, ".m4a");
const todo = segs.filter((s) => !fs.existsSync(vPath(s.key)) && (!ONLY || (s.from <= ONLY[1] && s.from + s.dur - 1 >= ONLY[0])));
const todoFrames = todo.reduce((a, s) => a + s.dur, 0);
const missingMedia = [...fpCache].filter(([, v]) => v === "MISSING").map(([k]) => k);
log(`${segs.length} scenes, ${(T.total / 30).toFixed(2)} s. Cached: ${segs.length - todo.length}. To render: ${todo.length} scenes, ${todoFrames} frames (${(todoFrames / 30).toFixed(1)} s of video). Soundtrack ${fs.existsSync(mPath) ? "cached" : "to render"}.`);
if (missingMedia.length) log("MISSING MEDIA (scenes using these show black):", missingMedia.join(", "));
for (const s of todo) log(`  render #${s.i} ${s.id} (${s.kind}) frames ${s.from}-${s.from + s.dur - 1} at concurrency ${s.conc} -> ${s.key}`);
fs.mkdirSync(path.dirname(OUT) || ".", { recursive: true });
const scenesJson = path.join(path.dirname(OUT) || ".", path.basename(OUT, ".mp4") + ".scenes.json");
fs.writeFileSync(scenesJson, JSON.stringify({ audioKey, segs: segs.map((s) => ({ ...s, rendered: todo.includes(s) })) }, null, 0));
if (args["dry-run"]) process.exit(0);

let serve, comp;
async function ready() {
  if (serve) return;
  log("bundling once ...");
  serve = await bundle({ entryPoint: path.resolve(ENTRY), publicDir: path.resolve("public") });
  comp = await selectComposition({ serveUrl: serve, id: COMP, browserExecutable: BROWSER });
  log("bundle ready, composition", comp.durationInFrames, "frames");
}
function cleanup() {  // each bundle is a copy of public/ in the temp folder (GBs on a long video)
  if (serve && !args["keep-bundle"] && serve.startsWith(os.tmpdir())) { fs.rmSync(serve, { recursive: true, force: true }); log("removed bundle", serve); }
}
const common = (conc) => ({ composition: comp, serveUrl: serve, browserExecutable: BROWSER, concurrency: conc, logLevel: "error", timeoutInMilliseconds: 180000 });

// mosaic scan: frames whose top-left third repeats below and to the right (a Chromium tiling bug at concurrency 2+)
function mosaicFrames(file) {
  const W = 192, H = 108;
  const raw = execFileSync("ffmpeg", ["-v", "error", "-i", file, "-vf", `scale=${W}:${H},format=gray`, "-f", "rawvideo", "-"], { maxBuffer: 1 << 30 });
  const n = Math.floor(raw.length / (W * H)), bad = [];
  for (let i = 0; i < n; i++) {
    const o = i * W * H, px = (y, x) => raw[o + y * W + x];
    for (const [th, tw] of [[36, 64], [38, 78]]) {  // a 3x3 tiling, and the tile size measured on the first bad clip
      let sum = 0, sq = 0, dB = 0, dC = 0, c = 0;
      for (let y = 0; y < th; y++) for (let x = 0; x < tw; x++) {
        const a = px(y, x); sum += a; sq += a * a; dB += Math.abs(a - px(y + th, x)); dC += Math.abs(a - px(y, x + tw)); c++;
      }
      const sd = Math.sqrt(Math.max(0, sq / c - (sum / c) ** 2));
      if (sd > 8 && dB / c < 4 && dC / c < 4) { bad.push(i); break; }
    }
  }
  return bad;
}

let audioJob = Promise.resolve();
if (!fs.existsSync(mPath)) {
  await ready();
  const ts = Date.now();
  audioJob = renderMedia({ ...common(CONC), codec: "wav", imageFormat: "none", enforceAudioTrack: true, outputLocation: aPath + ".part.wav" })
    .then(() => {
      execFileSync("ffmpeg", ["-v", "error", "-y", "-i", aPath + ".part.wav", "-c:a", "aac", "-b:a", "192k", mPath + ".part.m4a"]);
      fs.renameSync(mPath + ".part.m4a", mPath); fs.unlinkSync(aPath + ".part.wav");
      log(`soundtrack rendered in ${((Date.now() - ts) / 1000).toFixed(1)} s`);
    });
}

async function renderScene(s, conc) {
  const tmp = vPath(s.key) + ".part.mp4";
  await renderMedia({ ...common(conc), codec: "h264", crf: CRF, scale: SCALE, imageFormat: "jpeg", jpegQuality: 92, pixelFormat: "yuv420p",
    muted: true, frameRange: [s.from, s.from + s.dur - 1], outputLocation: tmp });
  return tmp;
}
let stopped = false;
const warnings = [];
for (const s of todo) {
  if ((Date.now() - t0) / 60000 > MAXMIN) { stopped = true; log(`time budget reached, ${todo.indexOf(s)} of ${todo.length} done; run again to carry on`); break; }
  await ready();
  const ts = Date.now();
  let tmp = await renderScene(s, s.conc);
  let bad = mosaicFrames(tmp);
  if (bad.length && s.conc > 1) { log(`  #${s.i} ${s.id}: ${bad.length} mosaic frame(s) at concurrency ${s.conc}, rendering again at 1`); tmp = await renderScene(s, 1); bad = mosaicFrames(tmp); }
  if (bad.length) warnings.push(`#${s.i} ${s.id}: ${bad.length} frame(s) look tiled (first ${bad.slice(0, 5).join(", ")}); look at them`);
  const got = Number(execFileSync("ffprobe", ["-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "default=nw=1:nk=1", tmp]).toString().trim());
  if (got !== s.dur) throw new Error(`scene #${s.i} ${s.id} rendered ${got} frames, expected ${s.dur}`);
  fs.renameSync(tmp, vPath(s.key));
  log(`  done #${s.i} ${s.id} (${s.dur} frames) in ${((Date.now() - ts) / 1000).toFixed(1)} s`);
}
await audioJob;
if (stopped) { cleanup(); process.exit(2); }

// join: scene files as they are and the soundtrack as it is (-c copy both: nothing re-encoded). No -shortest: when
// the soundtrack ends a fraction of a frame early it drops the last frame.
const list = path.join(CACHE, `join-${process.pid}.txt`);
fs.writeFileSync(list, segs.map((s) => `file '${path.resolve(vPath(s.key))}'`).join("\n") + "\n");
const tj = Date.now();
execFileSync("ffmpeg", ["-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", list, "-i", mPath, "-map", "0:v", "-map", "1:a",
  "-c", "copy", "-movflags", "+faststart", OUT], { stdio: "inherit" });
fs.unlinkSync(list);
const frames = Number(execFileSync("ffprobe", ["-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "default=nw=1:nk=1", OUT]).toString().trim());
log(`joined in ${((Date.now() - tj) / 1000).toFixed(1)} s -> ${OUT}: ${frames} frames (timeline ${T.total})${frames === T.total ? " OK" : " MISMATCH"}`);
for (const w of warnings) log("WARNING", w);
log(`TOTAL ${((Date.now() - t0) / 60000).toFixed(2)} min, rendered ${todo.length} scene(s), reused ${segs.length - todo.length}`);
cleanup();
process.exit(frames === T.total ? 0 : 1);
