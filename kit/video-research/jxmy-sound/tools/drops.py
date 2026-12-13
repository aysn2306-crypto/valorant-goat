import sys, json, numpy as np, soundfile as sf, librosa
SR=16000; HOP=320  # 20 ms
def db(x): return 20*np.log10(np.maximum(x,1e-6))
def rms(y): return librosa.feature.rms(y=y, frame_length=1024, hop_length=HOP, center=True)[0]
def run(stem_dir, b):
    v,_=sf.read(f"{stem_dir}/{b}_voice.wav"); m,_=sf.read(f"{stem_dir}/{b}_music.wav"); d,_=sf.read(f"{stem_dir}/{b}_drums.wav")
    vd, md, dd = db(rms(v)), db(rms(m)), db(rms(d))
    n=min(len(vd),len(md)); vd,md,dd=vd[:n],md[:n],dd[:n]; t=np.arange(n)*HOP/SR
    # smooth music 100 ms
    k=5; ms=np.convolve(md,np.ones(k)/k,'same')
    # reference level: rolling 15 s 70th percentile
    W=750; ref=np.array([np.percentile(ms[max(0,i-W//2):i+W//2:5],70) for i in range(0,n,25)]); ref=np.repeat(ref,25)[:n]
    voice_on = vd > (np.percentile(vd,90)-25)
    low = ms < ref-18
    # runs
    drops=[]; i=0
    while i<n:
        if low[i]:
            j=i
            while j<n and low[j]: j+=1
            if (j-i)*0.02>=0.2: drops.append((i,j))
            i=j
        else: i+=1
    # merge drops separated by <0.15 s
    mg=[]
    for a,bb in drops:
        if mg and a-mg[-1][1] < 8: mg[-1]=(mg[-1][0],bb)
        else: mg.append((a,bb))
    # onset env for beat grid
    oenv=librosa.onset.onset_strength(y=m,sr=SR,hop_length=HOP)
    out=[]
    for a,bb in mg:
        pre = np.median(ms[max(0,a-150):max(1,a-10)])
        floor = np.median(ms[a:bb])
        post = np.median(ms[bb+10:bb+150]) if bb+10<n else np.nan
        # fade-out: from when music left pre-3 dB to a
        fo=a
        while fo>0 and ms[fo]<pre-3 and a-fo<250: fo-=1
        # re-entry rise: from bb until within 3 dB of post
        ri=bb
        while ri<n-1 and ms[ri]<post-3 and ri-bb<250: ri+=1
        # beat alignment: tempo from 8 s before drop
        seg=oenv[max(0,a-400):a]
        bpm=None; on_beat=None
        if len(seg)>100:
            tempo=librosa.feature.tempo(onset_envelope=seg,sr=SR,hop_length=HOP)[0]; bpm=float(tempo)
            # find nearest strong onset after bb (within 0.2 s)
            w=oenv[bb:bb+10]; 
            on_beat = bool(len(w) and w.max() > np.percentile(oenv[max(0,a-400):a],85))
        vfrac=float(voice_on[a:bb].mean())
        dfloor=np.median(dd[a:bb]); dpre=np.median(dd[max(0,a-150):max(1,a-10)])
        out.append(dict(start=round(t[a],2), end=round(t[bb-1]+0.02,2), dur=round((bb-a)*0.02,2),
            depth_db=round(float(pre-floor),1), fade_out_s=round((a-fo)*0.02,2), reentry_rise_s=round((ri-bb)*0.02,2),
            back_level_vs_before_db=round(float(post-pre),1) if not np.isnan(post) else None,
            voice_during=round(vfrac,2), bpm=round(bpm) if bpm else None, hits_on_strong_onset=on_beat))
    # levels: music under voice vs in voice gaps
    sl = (~low)
    lv = dict(voice_median_db=round(float(np.median(vd[voice_on])),1),
              music_under_voice_db=round(float(np.median(ms[voice_on & sl])),1),
              music_in_gaps_db=round(float(np.median(ms[(~voice_on) & sl])),1) if ((~voice_on)&sl).sum() else None,
              music_silent_pct=round(float(low.mean()*100),1), length_s=round(float(t[-1]),1))
    return dict(video=b, levels=lv, drops=out)
if __name__=="__main__":
    print(json.dumps([run(sys.argv[1],b) for b in sys.argv[2:]],indent=1))
