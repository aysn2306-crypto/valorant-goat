import parselmouth, numpy as np, sys
for n in sys.argv[1:]:
    s=parselmouth.Sound(n+'.wav')
    p=s.to_pitch_ac(time_step=0.01,pitch_floor=70,pitch_ceiling=260,very_accurate=False,voicing_threshold=0.8)
    f=p.selected_array['frequency']; t=p.xs()
    v=f>0; fv=f[v]; med=np.median(fv)
    st=12*np.log2(fv/med)
    st=st[(st>-12)&(st<12)]
    # per 3s window range (p10-p90) where enough voiced
    rngs=[]
    for a in np.arange(0,t[-1],3):
        m=(t>=a)&(t<a+3)&v
        if m.sum()>60:
            w=12*np.log2(f[m]/med); rngs.append(np.percentile(w,90)-np.percentile(w,10))
    it=s.to_intensity(); iv=it.values[0]; iv=iv[iv>np.percentile(iv,40)]
    print(f"{n:6s} median {med:5.0f} Hz | sd {st.std():4.2f} st | p5-p95 {np.percentile(st,95)-np.percentile(st,5):4.1f} st | 3s-window range median {np.median(rngs):4.1f} st | loudness sd {iv.std():4.1f} dB | voiced {v.mean()*100:3.0f}%")
