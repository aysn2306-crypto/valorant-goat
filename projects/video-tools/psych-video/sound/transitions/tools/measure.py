# measure clip<->narration transitions. usage: measure.py slug vocals no_vocals mix outdir [manual.csv]
# manual.csv lines: kind(out|in),clip_start_s,clip_end_s  (clip span = where clip audio plays). If absent, use lab.txt runs.
import sys, json, numpy as np, librosa, pyloudnorm as pyln, soundfile as sf
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
slug,vp,mp,xp,out=sys.argv[1:6]; man=sys.argv[6] if len(sys.argv)>6 else None
SR=16000;HOP=160;FPS=100
ld=lambda p: librosa.load(p,sr=SR,mono=True)[0]
v,m=ld(vp),ld(mp); x,xsr=sf.read(xp); meter=pyln.Meter(xsr)
db=lambda a:20*np.log10(np.maximum(a,1e-6))
rv=db(librosa.feature.rms(y=v,frame_length=640,hop_length=HOP)[0]); rm=db(librosa.feature.rms(y=m,frame_length=640,hop_length=HOP)[0])
L=min(len(rv),len(rm)); rv,rm=rv[:L],rm[:L]
vthr=np.percentile(rv,90)-20
def lu(a,b):
    a=max(0,a); s=x[int(a*xsr):int(b*xsr)]
    try: r=meter.integrated_loudness(s); return round(r,1) if np.isfinite(r) else None
    except: return None
def seg(a,b,arr): a=max(0,int(a*FPS)); b=min(L,int(b*FPS)); return arr[a:b] if b>a else np.array([-120.])
def ts(s): return '%d:%04.1f'%(s//60,s%60)
rows=[]
spans=[]
if man:
    for l in open(man):
        l=l.strip()
        if not l or l.startswith('#'): continue
        p=l.split(','); spans.append((p[0],float(p[1]),float(p[2]),p[3] if len(p)>3 else ''))
for kind,cs,ce,note in spans:
    if kind=='out':
        # last clip speech/sound: last frame in [ce-3,ce+0.5] where mix voiced in vocals
        win=seg(ce-3,ce+1.0,rv); idx=np.where(win>vthr)[0]
        # narrator first word after ce: first voiced frame after ce + 0.05 that persists 150ms
        a=int(ce*FPS); ns=None
        for i in range(a, min(L,a+FPS*6)):
            if (rv[i:i+15]>vthr).mean()>0.8: ns=i/FPS; break
        # clip sound end: last frame before ns with total (v or m) above clip level -20
        mixdb=np.maximum(rv,rm)
        clipbody=np.median(seg(cs,ce,mixdb)); ce_s=None
        for i in range(int((ns or ce)*FPS)-1, int((ce-3)*FPS), -1):
            if mixdb[i]>clipbody-15: ce_s=i/FPS; break
        settled=np.median(seg((ns or ce)+6,(ns or ce)+20,rm))
        gapmin=float(seg(ce_s or ce, ns or ce+0.01, rm).min()) if ns and ce_s and ns>ce_s else None
        # music fade-in: time from clip sound end until music within 3 dB of settled (smoothed 100ms)
        sm=np.convolve(rm,np.ones(10)/10,'same'); fi=None
        for i in range(int((ce_s or ce)*FPS), min(L,int(((ns or ce)+12)*FPS))):
            if sm[i]>settled-3: fi=i/FPS; break
        r=dict(kind=kind,note=note,clip=f"{ts(cs)}-{ts(ce)}",clip_lufs=lu(cs,ce),clip_last3_lufs=lu(ce-3,ce),
               narr_first5_lufs=lu(ns or ce,(ns or ce)+5), narr_later_lufs=lu((ns or ce)+5,(ns or ce)+20),
               clip_sound_end=ts(ce_s) if ce_s else None, narr_start=ts(ns) if ns else None,
               gap_s=round(ns-ce_s,2) if ns and ce_s else None,
               music_in_clip_db=round(float(np.median(seg(cs,ce,rm))-settled),1),
               music_gap_min_vs_bed_db=round(gapmin-settled,1) if gapmin is not None else None,
               music_at_word_vs_bed=round(float(np.median(seg(ns,ns+0.3,sm))-settled),1) if ns else None,
               music_reaches_bed_after_word_s=round(fi-ns,2) if fi and ns else None,
               voice_over_bed_db=round(float(np.median(seg((ns or ce)+5,(ns or ce)+20,rv)[seg((ns or ce)+5,(ns or ce)+20,rv)>vthr]) - settled),1))
        t0=(ns or ce)-8
    else:
        # narration -> clip at cs: narrator last word before cs
        a=int(cs*FPS); ne=None
        for i in range(a, max(0,a-FPS*5), -1):
            if (rv[i-15:i]>vthr).mean()>0.8: ne=i/FPS; break
        before=np.median(seg(cs-15,cs-3,rm))
        sm=np.convolve(rm,np.ones(10)/10,'same')
        # music out: first time after narrator end the music falls 10 dB under bed
        mo=None
        for i in range(int(((ne or cs)-2)*FPS), int((cs+2)*FPS)):
            if sm[i]<before-10: mo=i/FPS; break
        r=dict(kind=kind,note=note,clip=f"{ts(cs)}-{ts(ce)}",narr_last5_lufs=lu((ne or cs)-5,ne or cs),clip_first5_lufs=lu(cs,cs+5),clip_lufs=lu(cs,ce),
               narr_end=ts(ne) if ne else None, gap_s=round(cs-ne,2) if ne else None,
               music_out_vs_narr_end_s=round(mo-ne,2) if mo and ne else None)
        t0=cs-8
    rows.append(r)
    # plot
    a=max(0,int(t0*FPS)); b=min(L,a+FPS*16); tt=np.arange(a,b)/FPS
    fig,ax=plt.subplots(figsize=(10,3)); ax.plot(tt,rv[a:b],lw=.6,label='voice stem'); ax.plot(tt,rm[a:b],lw=.6,label='music/other stem',color='r')
    ax.axvspan(cs,ce,color='orange',alpha=.12,label='clip')
    ax.set_ylim(-80,0); ax.set_title(f"{slug} {kind} {r['clip']} {note}"[:110],fontsize=8); ax.legend(fontsize=6,loc='lower left'); ax.grid(alpha=.3)
    fig.tight_layout(); fig.savefig(f"{out}/{slug}_{kind}_{int(cs)}.png",dpi=90); plt.close(fig)
json.dump(rows,open(f"{out}/{slug}_trans.json","w"),indent=1,default=float)
for r in rows: print(json.dumps(r,default=float))
