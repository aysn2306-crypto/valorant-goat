// Watch a YouTube video from a cloud thread: every caption line and a frame at any second, muted and paused, nothing downloaded.
// Run the steps one by one with Claude in Chrome's javascript_tool. README.md beside this file says when and how.

// STEP 1. On https://www.youtube.com/results?search_query=<channel and title>, BEFORE the video opens. Keeps this tab silent, also after the click.
const play = HTMLMediaElement.prototype.play;
HTMLMediaElement.prototype.play = function () {
  this.muted = true;
  this.volume = 0;
  return play.apply(this, arguments);
};
setInterval(() => document.querySelectorAll('video,audio').forEach((m) => { m.muted = true; m.volume = 0; }), 50);
window.guard = 1;
window.volumeBefore = localStorage.getItem('yt-player-volume');

// STEP 2. Open the video by clicking its link in the results (typing the address loads a new page and the guard is gone).
// Replace VIDEO_ID. guard must come back as 1 and paused as true. Never return the page address: the browser tool blocks it.
[...document.querySelectorAll('a[href*="VIDEO_ID"]')].find((a) => a.id === 'video-title').click();
await new Promise((r) => setTimeout(r, 6000));
window.v = document.querySelector('#movie_player video');
v.pause();
JSON.stringify({ guard: window.guard, paused: v.paused, muted: v.muted, seconds: v.duration });

// STEP 3. The words. Then read them with: window.words.slice(0, 7000).match(/[\s\S]{1,950}/g)   (one string stops at 1,000 characters)
document.querySelector('#description #expand, tp-yt-paper-button#expand')?.click();
await new Promise((r) => setTimeout(r, 800));
[...document.querySelectorAll('button')].find((b) => /show transcript/i.test(b.innerText + b.ariaLabel))?.click();
await new Promise((r) => setTimeout(r, 4000));
window.words = [...document.querySelectorAll('ytd-transcript-segment-renderer, transcript-segment-view-model')]
  .map((s) => s.innerText.replace(/\s+/g, ' ').trim()
    .replace(/^((?:\d+:)?\d+:\d\d) (?:\d+ hours?,? ?)?(?:\d+ minutes?,? ?)?(?:\d+ seconds?)? ?/, '$1 '))
  .join('\n');
window.words.length;

// STEP 4. The picture. Draws frames with their times over the page; take a screenshot after each grid() call.
window.sheet = document.createElement('canvas');
sheet.style.cssText = 'position:fixed;inset:0;width:100vw;height:100vh;z-index:99999;background:#000';
sheet.width = innerWidth * devicePixelRatio;
sheet.height = innerHeight * devicePixelRatio;
document.body.appendChild(sheet);
window.seek = (t) => new Promise((done) => {
  let over = false;
  const end = () => { if (!over) { over = true; setTimeout(done, 120); } };
  v.addEventListener('seeked', end, { once: true });
  v.currentTime = t;
  setTimeout(end, 6000);
});
window.grid = async (times, columns) => {
  const g = sheet.getContext('2d');
  g.fillStyle = '#000';
  g.fillRect(0, 0, sheet.width, sheet.height);
  const rows = Math.ceil(times.length / columns);
  const w = Math.min(sheet.width / columns, (sheet.height / rows) * (16 / 9));
  const h = (w * 9) / 16;
  for (let i = 0; i < times.length; i++) {
    await seek(times[i]);
    const x = (i % columns) * w;
    const y = Math.floor(i / columns) * h;
    g.drawImage(v, x, y, w, h);
    g.fillStyle = '#000';
    g.fillRect(x, y, 90, 30);
    g.fillStyle = '#ff0';
    g.font = '24px sans-serif';
    g.fillText(Math.floor(times[i] / 60) + ':' + String(Math.floor(times[i] % 60)).padStart(2, '0'), x + 6, y + 24);
  }
  return 'ok';
};
// The whole video, 20 frames a sheet, 5 seconds apart: await grid(Array.from({ length: 20 }, (_, i) => 1 + i * 5), 5)
// A second to read closely: await grid([13.6, 17.2], 2), then zoom.

// STEP 5. Put the volume back as it was, then close the tab.
window.volumeBefore === null ? localStorage.removeItem('yt-player-volume') : localStorage.setItem('yt-player-volume', window.volumeBefore);
