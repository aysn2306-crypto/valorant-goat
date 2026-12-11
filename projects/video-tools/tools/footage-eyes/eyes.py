#!/usr/bin/env python3
"""footage-eyes: search our footage by meaning ("Annie walking through the river") with a free local model.

  index  <out_dir> <folder_or_file>...   1 frame a second -> SigLIP2 embeddings (+ shot cuts) per video, cached
  search <out_dir> "text" [...] [--top 8] [--sheet out.jpg] [--under PATH_SUBSTR]
  ocr    <out_dir> [--under PATH_SUBSTR]  on-screen text (RapidOCR) for one frame per shot, cached

Free and cloud-only: model timm/ViT-B-16-SigLIP2-256 from Hugging Face via open_clip (~375 MB, downloads once).
"""
import argparse, glob, json, os, subprocess, sys, hashlib
import numpy as np

MODEL = 'hf-hub:timm/ViT-B-16-SigLIP2-256'
W, H = 384, 216
_m = None

def model():
    global _m
    if _m is None:
        import torch, open_clip
        torch.set_num_threads(os.cpu_count())
        m, _, pre = open_clip.create_model_and_transforms(MODEL)
        m.eval(); tok = open_clip.get_tokenizer(MODEL)
        _m = (m, pre, tok, torch)
    return _m

def key(path):
    st = os.stat(path)
    return hashlib.md5(f'{os.path.abspath(path)}|{st.st_size}'.encode()).hexdigest()[:12]

def frames(path, fps=1.0):
    cmd = ['ffmpeg', '-v', 'error', '-i', path, '-vf', f'fps={fps},scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2',
           '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    n = W * H * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
    p.wait()

def embed_images(arrs):
    from PIL import Image
    m, pre, tok, torch = model()
    x = torch.stack([pre(Image.fromarray(a)) for a in arrs])
    with torch.no_grad():
        e = m.encode_image(x)
    e = e / e.norm(dim=-1, keepdim=True)
    return e.numpy().astype(np.float16)

def embed_text(texts):
    m, pre, tok, torch = model()
    with torch.no_grad():
        e = m.encode_text(tok(texts))
    e = e / e.norm(dim=-1, keepdim=True)
    return e.numpy().astype(np.float32)

def videos(paths):
    out = []
    for p in paths:
        if os.path.isdir(p):
            out += sorted(glob.glob(os.path.join(p, '**', '*.mp4'), recursive=True))
        elif p.endswith('.mp4'):
            out.append(p)
    return out

def cmd_index(a):
    os.makedirs(a.out, exist_ok=True)
    cat_p = os.path.join(a.out, 'catalog.json')
    cat = json.load(open(cat_p)) if os.path.exists(cat_p) else {}
    for v in videos(a.paths):
        k = key(v)
        if k in cat and os.path.exists(os.path.join(a.out, k + '.npz')):
            continue
        embs, buf = [], []
        for f in frames(v, a.fps):
            buf.append(f)
            if len(buf) == 32:
                embs.append(embed_images(buf)); buf = []
        if buf: embs.append(embed_images(buf))
        if not embs:
            print('skip (no frames)', v); continue
        E = np.concatenate(embs)
        t = np.arange(len(E)) / a.fps
        sim = (E[1:].astype(np.float32) * E[:-1].astype(np.float32)).sum(1)
        cuts = (t[1:][sim < a.cut]).tolist()   # rough shot changes: picture meaning jumps
        np.savez_compressed(os.path.join(a.out, k + '.npz'), t=t, e=E)
        cat[k] = {'path': os.path.abspath(v), 'frames': len(E), 'fps': a.fps, 'cuts': cuts}
        json.dump(cat, open(cat_p, 'w'), indent=1)
        print(f'{len(E):5d} frames {len(cuts):4d} cuts  {v}', flush=True)

def load(out, under=None):
    cat = json.load(open(os.path.join(out, 'catalog.json')))
    for k, c in cat.items():
        if under and under not in c['path']: continue
        if not os.path.exists(c['path']): continue
        d = np.load(os.path.join(out, k + '.npz'))
        yield k, c, d['t'], d['e'].astype(np.float32)

def hits_for(out, q, top, under=None, exclude=None):
    qe = embed_text([q])[0]
    hits = []
    for k, c, t, E in load(out, under):
        if exclude and any(x in c['path'] for x in exclude): continue
        s = E @ qe
        # merge neighbouring good seconds into one moment per shot
        order = np.argsort(-s)[:max(6, top * 8)]
        for i in order:
            hits.append((float(s[i]), c['path'], float(t[i])))
    hits.sort(reverse=True)
    keep = []
    for h in hits:
        if any(h[1] == g[1] and abs(h[2] - g[2]) < 6 for g in keep): continue
        keep.append(h)
        if len(keep) >= top: break
    return keep

def grab(path, t, w=W, h=H):
    cmd = ['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', path, '-frames:v', '1', '-vf',
           f'scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    b = subprocess.run(cmd, capture_output=True).stdout
    return np.frombuffer(b[:w*h*3], np.uint8).reshape(h, w, 3) if len(b) >= w*h*3 else np.zeros((h, w, 3), np.uint8)

def sheet(rows, outp):
    """rows: list of (title, [(path, t, score)])"""
    from PIL import Image, ImageDraw
    cols = max(len(r[1]) for r in rows)
    tw, th, lab = W, H, 34
    img = Image.new('RGB', (cols * tw, len(rows) * (th + lab) + 0), (20, 20, 20))
    d = ImageDraw.Draw(img)
    for ri, (title, hs) in enumerate(rows):
        y = ri * (th + lab)
        for ci, (p, t, s) in enumerate(hs):
            img.paste(Image.fromarray(grab(p, t)), (ci * tw, y + lab))
            name = os.path.basename(p)[:44]
            d.text((ci * tw + 3, y + 2), f'{ci+1}. {s:.3f} @{int(t//60)}:{t%60:04.1f}', fill=(255, 220, 80))
            d.text((ci * tw + 3, y + 16), name, fill=(200, 200, 200))
        d.text((3, y + lab + 3), title[:60], fill=(80, 255, 120))
    img.save(outp, quality=88)

def cmd_search(a):
    rows, res = [], []
    for q in a.queries:
        hs = hits_for(a.out, q, a.top, a.under, a.exclude)
        res.append({'query': q, 'hits': [{'score': round(s, 4), 'path': p, 't': round(t, 1)} for s, p, t in hs]})
        rows.append((q, [(p, t, s) for s, p, t in hs]))
        print(f'\n## {q}')
        for i, (s, p, t) in enumerate(hs, 1):
            print(f'{i}. {s:.3f}  {int(t//60)}:{t%60:04.1f}  {p.replace("/mnt/project-files/", "")}')
    if a.sheet: sheet(rows, a.sheet); print('sheet:', a.sheet)
    if a.json: json.dump(res, open(a.json, 'w'), indent=1)

def cmd_ocr(a):
    from rapidocr_onnxruntime import RapidOCR
    eng = RapidOCR()
    p = os.path.join(a.out, 'ocr.json')
    db = json.load(open(p)) if os.path.exists(p) else {}
    for k, c, t, E in load(a.out, a.under):
        if k in db: continue
        bounds = [0.0] + c['cuts'] + [float(t[-1]) + 1]
        shots = []
        for s0, s1 in zip(bounds[:-1], bounds[1:]):
            if s1 - s0 < 1.5: continue
            tm = (s0 + s1) / 2
            r, _ = eng(grab(c['path'], tm, 960, 540))
            txt = ' | '.join(x[1] for x in (r or []) if float(x[2]) > 0.6)
            shots.append({'t0': s0, 't1': s1, 'text': txt})
        db[k] = shots
        json.dump(db, open(p, 'w'), indent=1)
        print(len(shots), 'shots', c['path'], flush=True)

CLOCK = __import__('re').compile(r'(?<!\d)(\d{1,2})[:.](\d{2})(?!\d)')
TAG = __import__('re').compile(r'^([A-Z0-9]{2,4})\s?([A-Za-z0-9][\w.]{1,15})$')

def cmd_hud(a):
    """League HUD reader: game clock (top bar) + 'TEAM Player' name tags over champions, every --step s."""
    import cv2
    from rapidocr_onnxruntime import RapidOCR
    eng = RapidOCR()
    rows = []
    for v in videos(a.paths):
        dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', v],
                                   capture_output=True, text=True).stdout or 0)
        t = 0.0
        while t < dur:
            f = grab(v, t, 1920, 1080)[:, :, ::-1]
            top = np.ascontiguousarray(f[55:115, 820:1100])
            top = cv2.copyMakeBorder(cv2.resize(top, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC), 20, 20, 20, 20, cv2.BORDER_CONSTANT, value=(0, 0, 0))
            r, _ = eng(top)
            clock = ''
            for x in (r or []):
                m = CLOCK.search(x[1])
                if m and int(m.group(2)) < 60: clock = f'{int(m.group(1))}:{m.group(2)}'; break
            r, _ = eng(np.ascontiguousarray(f[115:800, :]))
            tags = sorted({x[1].strip() for x in (r or []) if float(x[2]) > 0.7 and TAG.match(x[1].strip())})
            rows.append({'file': v, 't': round(t, 2), 'clock': clock, 'tags': tags})
            print(f'{os.path.basename(v)[:40]:40s} {t:7.1f}s clock {clock:6s} {", ".join(tags)}', flush=True)
            t += a.step
    if a.json: json.dump(rows, open(a.json, 'w'), indent=1)

SCENES = {
    'gameplay': 'League of Legends gameplay seen from above with the game HUD',
    'valorant': 'first person shooter gameplay of Valorant',
    'trophy': 'a team lifting a trophy on stage with confetti',
    'player_face': 'close up of an esports player at a desk wearing a headset',
    'crowd': 'a big arena crowd cheering',
    'desk': 'analysts or casters at a broadcast desk',
    'webcam': 'a streamer talking to his webcam in his room',
    'bts': 'behind the scenes documentary footage of players in a room',
    'draft': 'the champion select draft screen of a League of Legends broadcast',
    'interview': 'a player being interviewed in front of a backdrop',
}

def find_src(cat, src):
    b = os.path.basename(src)
    for k, c in cat.items():
        if os.path.basename(c['path']) == b: return k, c
    return None, None

EVENT = __import__('re').compile(r'slain|shut ?down|destroyed|\bace\b|baron|elder|dragon|legendary|penta|quadra|triple', __import__('re').I)

def hud_at(path, t, eng, want_events=False):
    import cv2
    f = grab(path, t, 1920, 1080)[:, :, ::-1]
    top = np.ascontiguousarray(f[55:115, 820:1100])
    top = cv2.copyMakeBorder(cv2.resize(top, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC), 20, 20, 20, 20, cv2.BORDER_CONSTANT, value=(0, 0, 0))
    r, _ = eng(top); clock = ''
    for x in (r or []):
        m = CLOCK.search(x[1])
        if m and int(m.group(2)) < 60: clock = f'{int(m.group(1))}:{m.group(2)}'; break
    r, _ = eng(np.ascontiguousarray(f[115:800, :]))
    tags = sorted({x[1].strip().replace(' ', '') for x in (r or []) if float(x[2]) > 0.7 and TAG.match(x[1].strip())})
    ev = [x[1].strip() for x in (r or []) if EVENT.search(x[1])]
    return (clock, tags, ev) if want_events else (clock, tags)

def cmd_shots(a):
    """Shot list of a draft: for every footage piece, the line under it, what kind of picture it is,
    the League game clock and the players tagged on screen (read off the source clip at full size)."""
    import csv
    from rapidocr_onnxruntime import RapidOCR
    eng = RapidOCR()
    cat = json.load(open(os.path.join(a.out, 'catalog.json')))
    tl = json.load(open(a.timeline)); fps = a.fps
    lines = {}
    if a.lines and a.lines.endswith('.json'):
        L = json.load(open(a.lines)); lines = {x['id']: x['text'] for x in L} if isinstance(L, list) else dict(L)
    elif a.lines:
        for r in csv.DictReader(open(a.lines)): lines[r['line_id']] = r['text']
    names = list(SCENES); T = embed_text([SCENES[n] for n in names])
    out = ['| draft time | line | words under it | source clip (in-out s) | picture | game clock | players tagged on screen | kill/objective banners |', '|---|---|---|---|---|---|---|---|']
    rows = []
    for sg in tl['segs']:
        v = sg.get('visual', {})
        if v.get('type') != 'video': continue
        t0 = sg['from'] / fps; dur = sg['dur'] / fps
        s0 = v.get('start', 0.0); s1 = s0 + dur * v.get('rate', 1.0)
        k, c = find_src(cat, v['src'])
        kind, clock, tags, evs = '?', '', [], []
        if c:
            d = np.load(os.path.join(a.out, k + '.npz')); tt, E = d['t'], d['e'].astype(np.float32)
            sel = (tt >= s0 - 0.5) & (tt <= s1)
            if sel.any():
                sc = (E[sel] @ T.T).mean(0); kind = names[int(sc.argmax())]
            if kind == 'gameplay':
                evs = []
                c0, g0, e0 = hud_at(c['path'], s0 + 0.3, eng, True); c1, g1, e1 = hud_at(c['path'], max(s0, s1 - 0.5), eng, True)
                for tt_ in np.arange(s0 + 1.3, s1 - 0.5, 1.0):  # kill/objective banners inside the piece
                    evs += hud_at(c['path'], float(tt_), eng, True)[2]
                evs = list(dict.fromkeys(e0 + evs + e1))
                clock = f'{c0}-{c1}' if c0 or c1 else ''
                tags = sorted(set(g0) | set(g1))
        lid = sg.get('id', '')
        txt = lines.get(lid, '')
        row = dict(t=round(t0, 1), line=lid, text=txt, src=os.path.basename(v['src']), s0=round(s0, 1), s1=round(s1, 1),
                   found=bool(c), kind=kind, clock=clock, tags=tags, events=evs)
        rows.append(row)
        mm = f'{int(t0//60)}:{t0%60:04.1f}'
        out.append(f"| {mm} | {lid} | {txt[:90]} | {row['src'][:60]} ({row['s0']}-{row['s1']}){'' if c else ' NOT INDEXED'} | {kind} | {clock} | {', '.join(tags)} | {'; '.join(evs)} |")
        print(out[-1], flush=True)
    open(a.md, 'w').write('\n'.join(out) + '\n')
    if a.json: json.dump(rows, open(a.json, 'w'), indent=1)

def cmd_clock(a):
    """Find the video second where the League game clock reads <m:ss> (e.g. a kill time from Riot's match timeline).
    Reads the HUD clock every --step s, keeps live stretches where the clock runs at real speed, and interpolates."""
    from rapidocr_onnxruntime import RapidOCR
    eng = RapidOCR()
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', a.video],
                               capture_output=True, text=True).stdout or 0)
    tm, tg = [], []
    want = [int(x) for x in a.target.split(':')]; want = want[0] * 60 + want[1]
    t = a.start
    while t < (a.end or dur):
        c, _ = hud_at(a.video, t, eng)
        if c:
            m, s_ = c.split(':'); tm.append(t); tg.append(int(m) * 60 + int(s_))
        t += a.step
    # pairs whose clock advances like real time = live play (replays / pauses break it)
    best = None
    for (v0, g0), (v1, g1) in zip(zip(tm, tg), zip(tm[1:], tg[1:])):
        if abs((g1 - g0) - (v1 - v0)) <= 1.5 and g0 - 1 <= want <= g1 + 1:
            best = v0 + (want - g0); break
    print(json.dumps({'video': os.path.basename(a.video), 'target_clock': a.target, 'video_time': best,
                      'readings': list(zip([round(x, 1) for x in tm], [f'{g//60}:{g%60:02d}' for g in tg]))}))

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest='cmd', required=True)
    i = sp.add_parser('index'); i.add_argument('out'); i.add_argument('paths', nargs='+'); i.add_argument('--fps', type=float, default=1.0); i.add_argument('--cut', type=float, default=0.80)
    s = sp.add_parser('search'); s.add_argument('out'); s.add_argument('queries', nargs='+'); s.add_argument('--top', type=int, default=6)
    s.add_argument('--sheet'); s.add_argument('--json'); s.add_argument('--under'); s.add_argument('--exclude', nargs='*')
    o = sp.add_parser('ocr'); o.add_argument('out'); o.add_argument('--under')
    h = sp.add_parser('hud'); h.add_argument('paths', nargs='+'); h.add_argument('--step', type=float, default=2.0); h.add_argument('--json')
    sh = sp.add_parser('shots'); sh.add_argument('out'); sh.add_argument('timeline'); sh.add_argument('--lines'); sh.add_argument('--fps', type=float, default=30)
    sh.add_argument('--md', default='SHOT-LIST.md'); sh.add_argument('--json')
    ck = sp.add_parser('clock'); ck.add_argument('video'); ck.add_argument('target'); ck.add_argument('--step', type=float, default=5)
    ck.add_argument('--start', type=float, default=0); ck.add_argument('--end', type=float, default=0)
    a = ap.parse_args()
    {'index': cmd_index, 'search': cmd_search, 'ocr': cmd_ocr, 'hud': cmd_hud, 'shots': cmd_shots, 'clock': cmd_clock}[a.cmd](a)
