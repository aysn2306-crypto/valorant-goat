# Bed statistics per video (0.5 s frames): how much of the narration has a music bed under it, how often the bed is
# taken away under narration (6 s+), and how often music plays alone with no voice (3 s+ "breathers").
# usage: python bedstats.py <stems_dir> slug...
import sys, numpy as np, soundfile as sf, librosa
def db(x): return 20*np.log10(np.maximum(librosa.feature.rms(y=x, frame_length=8000, hop_length=8000)[0], 1e-6))
def runs(mask, minlen):
    out=[]; i=0; n=len(mask)
    while i<n:
        if mask[i]:
            j=i
            while j<n and mask[j]: j+=1
            if (j-i)*0.5>=minlen: out.append((i*0.5,(j-i)*0.5))
            i=j
        else: i+=1
    return out
print("| Video | Narration with a bed under it | Bed taken away under narration (6 s+) | Music alone, no voice (3 s+) |")
print("|---|---|---|---|")
for s in sys.argv[2:]:
    m,_=sf.read(f"{sys.argv[1]}/{s}_music.wav"); v,_=sf.read(f"{sys.argv[1]}/{s}_voice.wav")
    md,vd=db(m),db(v); n=min(len(md),len(vd)); md,vd=md[:n],vd[:n]; L=n*0.5/60
    von=vd>np.percentile(vd,90)-20; bed=md>-45
    off=runs(von&~bed,6); alone=runs(bed&~von,3)
    print(f"| {s} | {100*(von&bed).sum()/max(1,von.sum()):.0f}% | {len(off)} ({len(off)/L*10:.1f} per 10 min, median {np.median([d for _,d in off]) if off else 0:.0f} s) | {len(alone)} ({len(alone)/L*10:.1f} per 10 min, median {np.median([d for _,d in alone]) if alone else 0:.0f} s) |")
