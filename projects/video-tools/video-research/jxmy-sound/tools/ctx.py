import json,re,sys
T="/mnt/project-files/video-research/jxmy-graphs/transcripts/"
def tr(b):
    L=[]
    for l in open(T+b+".txt"):
        m=re.match(r"\[(\d+):(\d+)\] (.*)",l.strip())
        if m: L.append((int(m[1])*60+int(m[2]),m[3]))
    return L
for v in json.load(open(sys.argv[1])):
    b=v['video']
    if b=="IVdJ6Z9jluc": continue
    L=tr(b)
    for d in v['drops']:
        if d['depth_db']>=20 and d['dur']>=0.4:
            s=d['start']; print(f"\n## {b} {int(s//60)}:{s%60:05.2f} dur {d['dur']} depth {d['depth_db']} fadeout {d['fade_out_s']} rise {d['reentry_rise_s']} back {d['back_level_vs_before_db']}")
            for t,x in L:
                if s-9<=t<=s+7: print(f"   [{t//60}:{t%60:02d}] {x}")
