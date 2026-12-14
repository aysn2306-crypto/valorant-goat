#!/usr/bin/env node
// Free finish: a greybox rendered with --look toon, plus the broadcast overlay kit (scorebug, stat cards, captions).
//   node finish.mjs overlay.json base.mp4 out.mp4
// overlay.json holds the scorebug, cards and captions (frames are the base video's frames); size, fps and length are
// read from base.mp4. Needs `npm install` in finish/ once (Remotion 4.0.544, same as the edit engine).
import { createRequire } from 'node:module';
import { execFileSync } from 'node:child_process';
import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path';
import { fileURLToPath } from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url));
const req = createRequire(path.join(HERE, 'finish', 'package.json'));
const { bundle } = req('@remotion/bundler');
const { renderMedia, selectComposition } = req('@remotion/renderer');
const [ov, base, out] = process.argv.slice(2);
if (!out) { console.error('usage: node finish.mjs overlay.json base.mp4 out.mp4'); process.exit(2); }
const pr = JSON.parse(execFileSync('ffprobe', ['-v', 'error', '-select_streams', 'v:0', '-count_packets', '-show_entries',
  'stream=width,height,r_frame_rate,nb_read_packets', '-of', 'json', base]).toString()).streams[0];
const [n, d] = pr.r_frame_rate.split('/').map(Number);
const pub = fs.mkdtempSync(path.join(os.tmpdir(), 'finish-')); fs.copyFileSync(base, path.join(pub, 'base.mp4'));
const props = { ...JSON.parse(fs.readFileSync(ov, 'utf8')), video: 'base.mp4', frames: +pr.nb_read_packets, fps: n / d, width: pr.width, height: pr.height };
const findShell = () => { const r = '/opt/pw-browsers'; if (!fs.existsSync(r)) return undefined;
  for (const x of fs.readdirSync(r)) { const p = `${r}/${x}/chrome-headless-shell-linux64/chrome-headless-shell`; if (fs.existsSync(p)) return p; } };
const browserExecutable = findShell();
const serveUrl = await bundle({ entryPoint: path.join(HERE, 'finish', 'src', 'index.ts'), publicDir: pub });
const composition = await selectComposition({ serveUrl, id: 'Finish', inputProps: props, browserExecutable });
await renderMedia({ composition, serveUrl, codec: 'h264', outputLocation: out, inputProps: props, browserExecutable, crf: 18, logLevel: 'error' });
fs.rmSync(pub, { recursive: true, force: true });
console.log(`${out}: ${props.frames} frames ${props.width}x${props.height} @ ${props.fps}`);
