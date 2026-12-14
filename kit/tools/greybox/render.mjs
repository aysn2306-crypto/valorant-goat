#!/usr/bin/env node
// Render a greybox motion guide from a shot spec: Three.js in headless Chromium, the page's clock stepped one frame
// at a time, each frame a JPEG piped to ffmpeg. Free, cloud only, nothing installed on ay's PC.
//
//   node render.mjs spec.json out.mp4 [--shot 3] [--look toon] [--hud] [--stills 0,24,48 --stills-dir dir]
//                                     [--width 854 --height 480] [--check]
//                                     [--pass depth]  (near white, far black; control video for Wan VACE)
// --check only validates the shot list (whole frames, contiguous, total exact) and prints the table.
import { createRequire } from 'node:module';
import { spawn } from 'node:child_process';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
// playwright: the copy beside this tool if installed, otherwise the machine's global one (cloud containers ship it)
const { chromium } = createRequire(import.meta.url)('playwright');
const args = process.argv.slice(2);
const flag = (n, d) => { const i = args.indexOf(n); return i >= 0 ? (args[i + 1] && !args[i + 1].startsWith('--') ? args[i + 1] : true) : d; };
const [specPath, outPath] = args.filter((a, i) => !a.startsWith('--') && !(i > 0 && args[i - 1].startsWith('--') && !['--hud', '--check'].includes(args[i - 1])));
if (!specPath) { console.error('usage: node render.mjs spec.json out.mp4 [--shot N] [--look toon] [--hud] [--stills f1,f2 --stills-dir d] [--check]'); process.exit(2); }

const spec = JSON.parse(fs.readFileSync(specPath, 'utf8'));
if (flag('--look')) spec.look = flag('--look');
if (flag('--hud')) spec.hud = true;
if (flag('--pass')) spec.pass = flag('--pass'); // depth: control video for an open video model
if (flag('--width')) spec.width = +flag('--width');
if (flag('--height')) spec.height = +flag('--height');
const fps = spec.fps || 24;

// ---- shot list check (Chase's rule: cuts in whole frames, total exact) ----
function check() {
  const errs = []; let prev = 0;
  for (const s of spec.shots) {
    if (!Number.isInteger(s.start) || !Number.isInteger(s.end)) errs.push(`shot ${s.id}: start/end must be whole frames`);
    if (s.start !== prev) errs.push(`shot ${s.id}: starts at ${s.start}, previous shot ended at ${prev} (gap or overlap)`);
    if (s.end <= s.start) errs.push(`shot ${s.id}: end must be after start`);
    prev = s.end;
  }
  if (spec.frames && prev !== spec.frames) errs.push(`total ${prev} frames, spec says ${spec.frames}`);
  console.log(`| shot | start | end | frames | seconds | lens | label |`);
  console.log(`|---|---|---|---|---|---|---|`);
  for (const s of spec.shots) console.log(`| ${s.id} | ${s.start} | ${s.end} | ${s.end - s.start} | ${((s.end - s.start) / fps).toFixed(2)} | ${s.cam?.lens ?? 35}${s.cam?.to?.lens ? '>' + s.cam.to.lens : ''} | ${s.label || ''} |`);
  console.log(`total ${prev} frames = ${(prev / fps).toFixed(3)} s at ${fps} fps`);
  return errs;
}
const errs = check();
if (errs.length) { console.error('SHOT LIST ERRORS:\n  ' + errs.join('\n  ')); process.exit(1); }
if (flag('--check')) process.exit(0);

// ---- tiny static server for the module imports (file:// blocks ES modules) ----
const server = http.createServer((req, res) => {
  const p = path.join(HERE, decodeURIComponent(req.url.split('?')[0]));
  if (!p.startsWith(HERE) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': p.endsWith('.js') ? 'text/javascript' : 'text/html' });
  fs.createReadStream(p).pipe(res);
});
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const port = server.address().port;

const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const page = await browser.newPage({ viewport: { width: spec.width || 854, height: spec.height || 480 } });
page.on('pageerror', (e) => console.error('page error:', e.message));
await page.goto(`http://127.0.0.1:${port}/page.html`);
const info = await page.evaluate(async (s) => { const m = await import('./engine.js'); window.gb = m.build(s); return { total: window.gb.total, shots: window.gb.shots }; }, spec);

let frames = [...Array(info.total).keys()];
if (flag('--shot')) { const s = info.shots.find((x) => String(x.id) === String(flag('--shot'))); if (!s) throw new Error('no such shot'); frames = frames.filter((f) => f >= s.start && f < s.end); }
const grab = async (f) => Buffer.from((await page.evaluate((ff) => window.gb.renderFrame(ff), f)).split(',')[1], 'base64');

if (flag('--stills')) { // single frames for a look check, no video
  const dir = flag('--stills-dir', 'stills'); fs.mkdirSync(dir, { recursive: true });
  for (const f of String(flag('--stills')).split(',').map(Number)) fs.writeFileSync(path.join(dir, `f${String(f).padStart(4, '0')}.jpg`), await grab(f));
  console.log(`stills written to ${dir}`);
} else {
  if (!outPath) throw new Error('give an output .mp4');
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', String(fps), '-i', '-',
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'medium', '-movflags', '+faststart', outPath], { stdio: ['pipe', 'inherit', 'inherit'] });
  const t0 = Date.now();
  for (const f of frames) { if (!ff.stdin.write(await grab(f))) await new Promise((r) => ff.stdin.once('drain', r)); }
  ff.stdin.end(); await new Promise((r) => ff.on('close', r));
  console.log(`${outPath}: ${frames.length} frames (${(frames.length / fps).toFixed(2)} s) in ${((Date.now() - t0) / 1000).toFixed(1)} s`);
}
await browser.close(); server.close();
