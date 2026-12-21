#!/usr/bin/env python3
"""Fix only the broken seconds of a generated video (Chase AI step 5), with ffmpeg.

  ends   VIDEO START END OUTDIR      first and last good frames around a broken span, as PNG stills, for a
                                     first/last-frame pickup in the video model (START/END in seconds)
  splice BASE FIX START [--fix-in S] [--len S] OUT
                                     replace BASE from START for --len seconds (default: FIX's length from --fix-in)
                                     with FIX, re-encoded once at BASE's size and fps; BASE's audio is kept
  sheet  VIDEO OUT.jpg [--every S] [--cols N]
                                     contact sheet with the time on every tile, to find the broken seconds

Everything is measured in BASE's frames so a splice never drifts: the cut points are rounded to whole frames and the
output frame count is checked against BASE's.
"""
import argparse, json, subprocess, sys, os, tempfile


def probe(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-count_packets', '-show_entries',
                          'stream=width,height,r_frame_rate,nb_read_packets:format=duration', '-of', 'json', path],
                         capture_output=True, text=True, check=True).stdout
    j = json.loads(out); s = j['streams'][0]; num, den = map(int, s['r_frame_rate'].split('/'))
    has_audio = bool(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a', '-show_entries', 'stream=index',
                                     '-of', 'csv=p=0', path], capture_output=True, text=True).stdout.strip())
    return dict(w=s['width'], h=s['height'], fps=num / den, fr=s['r_frame_rate'], frames=int(s['nb_read_packets']),
                dur=float(j['format']['duration']), audio=has_audio)


def run(cmd):
    subprocess.run(cmd, check=True)


def ends(a):
    os.makedirs(a.outdir, exist_ok=True)
    v = probe(a.video)
    for name, t in (('first', a.start), ('last', a.end)):
        f = round(t * v['fps'])
        out = os.path.join(a.outdir, f'{name}_f{f}.png')
        run(['ffmpeg', '-v', 'error', '-y', '-i', a.video, '-vf', f'select=eq(n\\,{f})', '-frames:v', '1', out])
        print(out)


def splice(a):
    b, x = probe(a.base), probe(a.fix)
    fps = b['fps']
    f0 = round(a.start * fps)
    n = round((a.len if a.len else x['dur'] - a.fix_in) * fps)
    if f0 + n > b['frames']:
        sys.exit(f'span {f0}..{f0 + n} runs past the end of BASE ({b["frames"]} frames)')
    fi0 = round(a.fix_in * fps)
    flt = (f"[0:v]trim=start_frame=0:end_frame={f0},setpts=PTS-STARTPTS[a];"
           f"[1:v]fps={b['fr']},scale={b['w']}:{b['h']}:force_original_aspect_ratio=increase,crop={b['w']}:{b['h']},"
           f"trim=start_frame={fi0}:end_frame={fi0 + n},setpts=PTS-STARTPTS,setsar=1[f];"
           f"[0:v]trim=start_frame={f0 + n},setpts=PTS-STARTPTS[c];"
           f"[a][f][c]concat=n=3:v=1:a=0[v]")
    cmd = ['ffmpeg', '-v', 'error', '-y', '-i', a.base, '-i', a.fix, '-filter_complex', flt, '-map', '[v]']
    if b['audio']:
        cmd += ['-map', '0:a', '-c:a', 'copy']
    cmd += ['-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-r', b['fr'], a.out]
    run(cmd)
    o = probe(a.out)
    ok = o['frames'] == b['frames']
    print(f'{a.out}: frames {f0}..{f0 + n - 1} replaced ({n} frames, {n / fps:.3f} s); '
          f'{o["frames"]} frames vs base {b["frames"]} -> {"OK" if ok else "FRAME COUNT CHANGED"}')
    sys.exit(0 if ok else 1)


def sheet(a):
    v = probe(a.video)
    import math
    rows = max(1, math.ceil(math.floor(v['dur'] / a.every + 1e-6) / a.cols))
    vf = (f"fps=1/{a.every},scale=320:-2,drawtext=text='%{{pts\\:hms}}':x=6:y=6:fontsize=18:fontcolor=white:"
          f"box=1:boxcolor=black@0.6,tile={a.cols}x{rows}")
    run(['ffmpeg', '-v', 'error', '-y', '-i', a.video, '-vf', vf, '-frames:v', '1', a.out])
    print(a.out)


p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
sp = p.add_subparsers(dest='cmd', required=True)
e = sp.add_parser('ends'); e.add_argument('video'); e.add_argument('start', type=float); e.add_argument('end', type=float); e.add_argument('outdir')
s = sp.add_parser('splice'); s.add_argument('base'); s.add_argument('fix'); s.add_argument('start', type=float)
s.add_argument('--fix-in', type=float, default=0.0); s.add_argument('--len', type=float); s.add_argument('out')
h = sp.add_parser('sheet'); h.add_argument('video'); h.add_argument('out'); h.add_argument('--every', type=float, default=0.5); h.add_argument('--cols', type=int, default=6)
a = p.parse_args()
{'ends': ends, 'splice': splice, 'sheet': sheet}[a.cmd](a)
