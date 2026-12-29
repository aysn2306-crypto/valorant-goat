// One labelled sheet of frames from the video on an open page (Instagram reel, YouTube, TikTok), no download.
// Paste the whole file into the browser's JavaScript tool with your own last line, wait, then take one screenshot.
//   await sheet({n: 18, cols: 9})                       upright video, spread over the whole clip
//   await sheet({at: [183, 186, 292], cols: 4})         wide video, exact seconds (4 columns, 12 frames fill a screen)
// It mutes, pauses, steps through the video and covers the page with the sheet. Reload the page to get rid of it.
// It returns the title and length. A tile that says "late" may show the frame before it: run that second again.
setInterval(() => document.querySelectorAll('video,audio').forEach(v => { v.muted = true; }), 50);
window.sheet = async ({n = 18, at = null, cols = 9} = {}) => {
  const wait = ms => new Promise(r => setTimeout(r, ms));
  const area = v => { const b = v.getBoundingClientRect(); return b.width * b.height; };
  let v;
  for (let i = 0; i < 40 && !(v && v.videoWidth && v.duration); i++) {
    await wait(250);
    v = [...document.querySelectorAll('video')].sort((a, b) => area(b) - area(a))[0];
  }
  if (!v || !v.videoWidth) return 'no video on this page';
  if (document.querySelector('.ad-showing')) return 'an ad is playing, try again when it has ended';
  v.pause();
  const times = at || Array.from({length: n}, (_, i) => v.duration * (i + 0.3) / n);
  const rows = Math.ceil(times.length / cols), W = innerWidth, H = innerHeight, w = W / cols, h = H / rows, bar = 16;
  const c = document.createElement('canvas');
  c.width = W; c.height = H; c.style.cssText = 'position:fixed;inset:0;z-index:2147483647;background:#000';
  const g = c.getContext('2d');
  g.fillStyle = '#000'; g.fillRect(0, 0, W, H); g.font = 'bold 13px sans-serif';
  for (let i = 0; i < times.length; i++) {
    const t = times[i], x = (i % cols) * w, y = Math.floor(i / cols) * h;
    const ok = await new Promise(r => { v.onseeked = () => r(true); v.currentTime = t; setTimeout(() => r(false), 5000); });
    await wait(150);
    const s = Math.min(w / v.videoWidth, (h - bar) / v.videoHeight);
    g.drawImage(v, x, y + bar, v.videoWidth * s, v.videoHeight * s);
    g.fillStyle = '#ff0';
    g.fillText(`${Math.floor(t / 60)}:${(t % 60).toFixed(1).padStart(4, '0')}${ok ? '' : ' late'}`, x + 3, y + 13);
  }
  document.body.appendChild(c);
  return `${document.title} | ${v.duration.toFixed(1)} s`;
};
