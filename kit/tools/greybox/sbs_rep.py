#!/usr/bin/env python3
"""Side-by-side of a real rep and its greybox, matched by action time (the proof sheet ay sees first).

  python3 sbs_rep.py --real clip.mp4 --offset 52.0 --greybox guide.mp4 --spec spec.json \
      --moments "0.3:size-up dribble,1.2:jab step,2.65:pickup,3.0:release" --title "..." --out sbs.jpg

--offset is the time in the real clip where action time 0 is. Each moment's greybox frame is found from the spec's
shots (a shot's src window maps action time to its frames, so slow-motion replays line up too); the first shot that
shows that action time wins, so the real-time shot is used when there is one.
Needs ffmpeg and Pillow. The sheet holds third-party frames: keep it in the shared folder, never in the repo.
"""
import argparse, json, os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont


def frame_for(spec, t, shot_id=None):
    fps = spec.get('fps', 24)
    for s in spec['shots']:
        if shot_id is not None and str(s['id']) != shot_id:
            continue
        a, b = s.get('src', [s['start'] / fps, s['end'] / fps])
        if a <= t < b:
            return s['start'] + round((t - a) / (b - a) * (s['end'] - s['start'])), s
    return spec['shots'][-1]['end'] - 1, spec['shots'][-1]


def grab(video, out, w, h, t=None, n=None):
    if n is None:
        cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', video, '-frames:v', '1', '-vf', f'scale={w}:{h}', out]
    else:
        cmd = ['ffmpeg', '-v', 'error', '-y', '-i', video, '-vf', f'select=eq(n\\,{n}),scale={w}:{h}', '-frames:v', '1', out]
    subprocess.run(cmd, check=True)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--real', required=True); p.add_argument('--offset', type=float, required=True)
    p.add_argument('--greybox', required=True); p.add_argument('--spec', required=True)
    p.add_argument('--moments', required=True, help='"t:label,t@shot:label"')
    p.add_argument('--title', default=''); p.add_argument('--out', required=True)
    p.add_argument('--cols', type=int, default=2); p.add_argument('--width', type=int, default=560)
    a = p.parse_args()
    spec = json.load(open(a.spec))
    W = a.width; H = round(W * 9 / 16)
    try:
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
    except OSError:
        font = ImageFont.load_default()
    tiles = []
    with tempfile.TemporaryDirectory() as tmp:
        for i, item in enumerate(a.moments.split(',')):
            t_s, label = item.split(':', 1)
            t_s, _, sid = t_s.partition('@'); t = float(t_s)  # "2.65@2:label" forces shot 2 (match the real camera)
            n, shot = frame_for(spec, t, sid or None)
            r, g = os.path.join(tmp, f'r{i}.jpg'), os.path.join(tmp, f'g{i}.jpg')
            grab(a.real, r, W, H, t=a.offset + t); grab(a.greybox, g, W, H, n=n)
            pair = Image.new('RGB', (W * 2 + 6, H + 34), (20, 20, 24))
            pair.paste(Image.open(r), (0, 34)); pair.paste(Image.open(g), (W + 6, 34))
            d = ImageDraw.Draw(pair)
            d.text((8, 5), f'REAL {a.offset + t:.2f}s | t={t:.2f} {label}', fill=(255, 255, 255), font=font)
            d.text((W + 14, 5), f'GREYBOX f{n} (shot {shot["id"]})', fill=(255, 210, 80), font=font)
            tiles.append(pair)
    pw, ph = tiles[0].size; rows = -(-len(tiles) // a.cols)
    sheet = Image.new('RGB', (pw * a.cols + 10 * (a.cols - 1), 60 + rows * (ph + 10)), (10, 10, 12))
    ImageDraw.Draw(sheet).text((10, 14), a.title, fill=(255, 255, 255), font=font)
    for i, tl in enumerate(tiles):
        sheet.paste(tl, ((i % a.cols) * (pw + 10), 60 + (i // a.cols) * (ph + 10)))
    sheet.save(a.out, quality=88)
    print(a.out, sheet.size)


if __name__ == '__main__':
    main()
