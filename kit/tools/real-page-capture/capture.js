// real-page-capture: grab the REAL source page (not a rebuilt fake), clean of clutter,
// with the exact box of the quote being read, so Remotion can scroll/zoom/highlight it
// as a pure function of the frame. Idea from the Ian Tang reel (11 Dec): "Claude uses
// fake UI, so it looks AI. Connect it to OBS, it can record the real interface."
// Free, cloud only. Works on hosts the cloud allows (vlr.gg, liquipedia.net, gol.gg,
// lol.fandom.com, oracleselixir.com); other sites need ay's PC.
//
// Usage: node capture.js <url> "<quote text>" <outdir> [--width 1280] [--scale 2] [--hide "<css selectors>"]
// Output: <outdir>/page.png (full page, clutter hidden), <outdir>/quote.json
//   { url, captured_at, viewport, scale, page: {w,h}, quote, boxes:[{x,y,w,h}] (CSS px),
//     line_boxes: one box per rendered line of the quote, title_box }
// The quote match is case/space-insensitive; if not found, quote.json says so (exit 2).
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const args = process.argv.slice(2);
if (args.length < 3) { console.error('usage: node capture.js <url> "<quote>" <outdir> [--width 1280] [--scale 2]'); process.exit(1); }
const [url, quote, outdir] = args;
const opt = (k, d) => { const i = args.indexOf(k); return i > -1 ? Number(args[i + 1]) : d; };
const width = opt('--width', 1280), scale = opt('--scale', 2);

// Clutter to hide: cookie/consent banners, sign-in nags, sticky headers, ads, popups.
const HIDE_CSS = `
  [id*="cookie" i],[class*="cookie" i],[id*="consent" i],[class*="consent" i],
  [class*="gdpr" i],[id*="onetrust" i],[class*="onetrust" i],[class*="cmp" i][class*="banner" i],
  [class*="newsletter" i],[class*="signup" i],[class*="sign-in" i],[class*="login-prompt" i],
  [class*="popup" i],[class*="modal" i],[role="dialog"],[aria-modal="true"],
  [id*="ad-" i],[class*="advert" i],[class*="ad-slot" i],iframe[src*="ads" i],
  .fandom-sticky-header,.global-navigation,#WikiaBar,.notifications-placeholder {
    display:none !important; }
  * { animation:none !important; transition:none !important; caret-color:transparent !important; }
  html,body { overflow:visible !important; }
`;

(async () => {
  fs.mkdirSync(outdir, { recursive: true });
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width, height: 900 }, deviceScaleFactor: scale,
    userAgent: 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36' });
  const page = await ctx.newPage();
  await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 60000 });
  await page.waitForTimeout(2500);
  await page.addStyleTag({ content: HIDE_CSS });
  // Images the network refused show as broken icons: hide them (they keep their space).
  await page.evaluate(() => { for (const im of document.images) if (!im.complete || im.naturalWidth === 0) im.style.visibility = 'hidden'; });
  const extra = (() => { const i = args.indexOf('--hide'); return i > -1 ? args[i + 1] : ''; })();
  if (extra) await page.addStyleTag({ content: `${extra} { display:none !important; }` });
  // Fixed/sticky elements would repeat down a full-page shot: un-stick them.
  await page.evaluate(() => { for (const el of document.querySelectorAll('*')) {
    const p = getComputedStyle(el).position; if (p === 'fixed' || p === 'sticky') el.style.position = 'static'; } });

  const found = await page.evaluate((q) => {
    const norm = s => s.toLowerCase().replace(/[‘’]/g, "'").replace(/[“”]/g, '"').replace(/\s+/g, ' ');
    const want = norm(q).trim();
    // Build one string of all visible text nodes, with a map back to (node, offset).
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    let text = '', map = [];
    for (let n; (n = walker.nextNode());) {
      if (!n.parentElement || n.parentElement.closest('script,style,noscript')) continue;
      const raw = n.nodeValue;
      for (let i = 0; i < raw.length; i++) {
        const ch = /\s/.test(raw[i]) ? ' ' : raw[i];
        if (ch === ' ' && text.endsWith(' ')) continue;
        text += ch; map.push([n, i]);
      }
    }
    const at = norm(text).indexOf(want);
    if (at < 0) return null;
    const [sn, so] = map[at], [en, eo] = map[at + want.length - 1];
    const r = document.createRange(); r.setStart(sn, so); r.setEnd(en, eo + 1);
    const sx = scrollX, sy = scrollY;
    const boxes = [...r.getClientRects()].filter(b => b.width > 1 && b.height > 1)
      .map(b => ({ x: Math.round(b.x + sx), y: Math.round(b.y + sy), w: Math.round(b.width), h: Math.round(b.height) }));
    // merge rects on the same line into one line box
    const lines = [];
    for (const b of boxes) { const l = lines.find(l => Math.abs(l.y - b.y) < b.h / 2);
      if (l) { const x2 = Math.max(l.x + l.w, b.x + b.w); l.x = Math.min(l.x, b.x); l.w = x2 - l.x; l.h = Math.max(l.h, b.h); }
      else lines.push({ ...b }); }
    if (!lines.length) return null; // text exists but is hidden (e.g. by --hide)
    const h1 = document.querySelector('h1');
    const tb = h1 && h1.getBoundingClientRect();
    return { boxes, line_boxes: lines,
      title_box: tb ? { x: Math.round(tb.x + sx), y: Math.round(tb.y + sy), w: Math.round(tb.width), h: Math.round(tb.height) } : null };
  }, quote);

  const pageSize = await page.evaluate(() => ({ w: document.documentElement.scrollWidth, h: document.documentElement.scrollHeight }));
  await page.screenshot({ path: path.join(outdir, 'page.png'), fullPage: true });
  const out = { url, captured_at: new Date().toISOString(), viewport: { width, height: 900 }, scale, page: pageSize,
    quote, found: !!found, ...(found || {}) };
  fs.writeFileSync(path.join(outdir, 'quote.json'), JSON.stringify(out, null, 2));
  await browser.close();
  console.log(found ? `ok: ${found.line_boxes.length} line(s) at y=${found.line_boxes[0].y}` : 'quote NOT found on page');
  process.exit(found ? 0 : 2);
})().catch(e => { console.error(e.message); process.exit(1); });
