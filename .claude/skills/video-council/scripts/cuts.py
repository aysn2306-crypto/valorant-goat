# Hard-cut counts for a council pack, same method for both videos (ffmpeg scdet score >= 8, cuts < 0.3 s apart merged).
# usage: python3 cuts.py A_cuts.txt A_seconds B_scdet.txt B_seconds out.txt
# B_scdet.txt: ffmpeg -i B.mp4 -vf "scdet=threshold=8,metadata=print:file=B_scdet.txt" -f null -
# A_cuts.txt: one cut time (s) per line, e.g. from an existing cut list
import sys, re, statistics
def load_scd(p):
    ts=[]; t=None
    for l in open(p):
        m=re.search(r'pts_time:([\d.]+)',l)
        if m: t=float(m.group(1))
        m=re.search(r'lavfi.scd.score=([\d.]+)',l)
        if m and t is not None and float(m.group(1))>=8: ts.append(t)
    return ts
def load_cuts(p): return [float(l.split()[0]) for l in open(p) if l.strip()]
def report(name, cuts, dur):
    cuts=sorted(set(round(c,2) for c in cuts))
    # merge cuts closer than 0.3s
    m=[]
    for c in cuts:
        if not m or c-m[-1]>0.3: m.append(c)
    b=[0]+m+[dur]; shots=[(b[i],b[i+1]-b[i]) for i in range(len(b)-1)]
    L=[s for _,s in shots]
    out=[f"{name}: length {int(dur//60)}:{dur%60:04.1f}, {len(m)} hard cuts, {len(m)/(dur/60):.1f} cuts per minute, median shot {statistics.median(L):.1f} s, mean shot {statistics.mean(L):.1f} s"]
    per5=[sum(1 for c in m if k*300<=c<(k+1)*300) for k in range(int(dur//300)+1)]
    out.append("cuts per 5 minutes: "+", ".join(map(str,per5)))
    long=[(s,d) for s,d in shots if d>20]
    out.append(f"shots over 20 s ({len(long)}): "+"; ".join(f"{int(s//60):02d}:{int(s%60):02d} ({d:.0f} s)" for s,d in long))
    return "\n".join(out)
a=report("Video A", load_cuts(sys.argv[1]), float(sys.argv[2]))
b=report("Video B", load_scd(sys.argv[3]), float(sys.argv[4]))
open(sys.argv[5],"w").write("Hard picture cuts, measured the same way for both (ffmpeg scene detection, score 8 or more; cuts under 0.3 s apart merged). Note: an animated graphic that changes slowly, or a camera pan, is not a cut, so long 'shots' can still have movement in them.\n\n"+a+"\n\n"+b+"\n")
print(a); print(); print(b)
