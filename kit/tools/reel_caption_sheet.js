// reel_caption_sheet.js: read a video's burned-in captions from the open page, with nothing downloaded and no sound.
// Paste the whole file into the browser's JavaScript tool on instagram.com/<account>/reels/, then:
//   await reelOpen('<reel code>'); reelSheet();      // the code is the part after /reel/ in the link
//   await reelWait();                                // repeat until it says "done", then take a screenshot
//   reelTitles(['<code>', '<code>', ...]);           // up to 30 title cards on one sheet, to pick from; reelWait() the same way
// Left of the sheet: every caption in reading order. Right: 12 frames with their second.
// ym and yh say where the caption line sits, as parts of the picture height: look at one frame first and change them if needed.
// It only looks: no like, follow, comment or message. Lines are read off a picture, so check a name or number on the full frame.
(() => {
  const nap = (ms) => new Promise((r) => setTimeout(r, ms));
  if (!window.reelMute) window.reelMute = setInterval(() => document.querySelectorAll('video').forEach((v) => { v.muted = true; }), 50);
  const video = () => document.querySelector('[role=dialog] video, article video') || document.querySelector('video');
  const seek = (v, t) => new Promise((r) => {
    let over = false;
    const end = () => { if (over) return; over = true; v.removeEventListener('seeked', end); r(); };
    v.addEventListener('seeked', end);
    v.currentTime = t;
    setTimeout(end, 1500);
  });
  const ready = async () => {
    const v = video();
    if (!v) throw new Error('no video on the page');
    for (let i = 0; i < 30 && !(v.duration > 0); i++) await nap(300);
    if (!(v.duration > 0)) throw new Error('the video did not load');
    v.muted = true;
    v.pause();
    return v;
  };
  const board = () => {
    let s = document.getElementById('reel-sheet');
    if (!s) { s = document.createElement('canvas'); s.id = 'reel-sheet'; document.body.appendChild(s); }
    s.width = 2320; s.height = 1170;
    s.style.cssText = 'position:fixed;left:0;top:0;z-index:2147483647;width:2320px;height:1170px;max-width:none;pointer-events:none';
    const c = s.getContext('2d');
    c.fillStyle = '#000'; c.fillRect(0, 0, 2320, 1170);
    c.fillStyle = '#ff0'; c.font = '16px sans-serif';
    return c;
  };
  const run = (job) => {
    window.reelState = 'running';
    job().then((x) => { window.reelState = 'done ' + x; }, (e) => { window.reelState = 'failed ' + e.message; });
    return 'started';
  };
  let gridY = 0;

  window.reelOpen = async (code) => {
    const old = document.getElementById('reel-sheet');
    if (old) old.style.display = 'none';
    const close = document.querySelector('svg[aria-label="Close"]')?.closest('[role=button],button');
    if (close) { close.click(); await nap(1200); }
    const find = () => document.querySelector(`a[href*="/reel/${code}"]`);
    let a = find();
    if (!a) { gridY = 0; window.scrollTo(0, 0); await nap(900); a = find(); }
    // the grid only keeps the rows near the screen, so walk down until the reel is there
    for (let i = 0; i < 28 && !a; i++) { gridY += 700; window.scrollTo(0, gridY); await nap(900); a = find(); }
    if (!a) throw new Error('reel not found: ' + code);
    a.click();
    await nap(3500);
    if (!location.pathname.includes(code)) throw new Error('opened something else: ' + location.pathname);
    return location.pathname;
  };

  window.reelSheet = (ym = 0.715, yh = 0.062, step = 0.33) => run(async () => {
    const v = await ready();
    const c = board();
    const D = v.duration;
    for (let i = 0; i < 12; i++) {
      const t = D * (i + 0.4) / 12, x = 1545 + (i % 4) * 193, y = Math.floor(i / 4) * 388;
      v.pause(); await seek(v, t);
      c.drawImage(v, x, y, 191, 340);
      c.fillText(t.toFixed(0) + 's', x + 3, y + 357);
    }
    c.fillText(location.pathname + ' ' + D.toFixed(0) + 's', 1850, 1166);
    const W = 250, H = 26, k = document.createElement('canvas');
    k.width = W; k.height = H;
    const kc = k.getContext('2d', { willReadFrequently: true });
    let n = -1, prev = null, before = 0;
    for (let t = 0; t < D; t += step) {
      v.pause(); await seek(v, t);
      kc.drawImage(v, 0, v.videoHeight * ym, v.videoWidth, v.videoHeight * yh, 0, 0, W, H);
      const p = kc.getImageData(0, 0, W, H).data, m = new Uint8Array(W * H);
      let lit = 0;
      for (let i = 0; i < m.length; i++) if (p[i * 4] > 205 && p[i * 4 + 1] > 205 && p[i * 4 + 2] > 205) { m[i] = 1; lit++; }
      if (lit < 60) continue;                                  // no caption on screen
      let same = false;
      if (prev) {
        let both = 0;
        for (let i = 0; i < m.length; i++) both += m[i] & prev[i];
        const hi = Math.max(lit, before), lo = Math.min(lit, before);
        same = hi > 2600 ? lit + before - 2 * both < 160 : both / lo > 0.6 && hi / lo < 3;   // white background, else dark
      }
      if (!same) n++;
      if (n >= 258) return `sheet full at ${t.toFixed(0)}s of ${D.toFixed(0)}s: raise step or split`;
      if (!same || lit >= before) { c.drawImage(k, (n % 6) * 255, Math.floor(n / 6) * 27); prev = m; before = lit; }
    }
    return `${D.toFixed(0)}s, ${n + 1} captions`;
  });

  window.reelTitles = (codes, at = 2) => run(async () => {
    const missed = [], shots = [];
    for (const code of codes.slice(0, 30)) {
      try {
        await window.reelOpen(code);
        const v = await ready();
        await seek(v, at);
        const k = document.createElement('canvas');
        k.width = 228; k.height = 348;
        k.getContext('2d').drawImage(v, 0, 0, v.videoWidth, v.videoHeight * 0.86, 0, 0, 228, 348);
        shots.push([k, `${code} ${v.duration.toFixed(0)}s`]);
      } catch (e) { missed.push(code); }
    }
    const c = board();
    shots.forEach(([k, label], i) => {
      const x = (i % 10) * 231, y = Math.floor(i / 10) * 390;
      c.drawImage(k, x, y); c.fillText(label, x + 2, y + 366);
    });
    return `${shots.length} titles` + (missed.length ? ', missed: ' + missed.join(' ') : '');
  });

  window.reelWait = async () => {
    for (let i = 0; i < 38 && window.reelState === 'running'; i++) await nap(1000);
    return window.reelState;
  };
  return 'ready';
})();
