import sys,numpy as np,soundfile as sf,librosa
SR=22050;HOP=220
for p in sys.argv[1:]:
    y,sr=sf.read(p,always_2d=True);y=librosa.resample(y.mean(1),orig_sr=sr,target_sr=SR)
    d=20*np.log10(np.maximum(librosa.feature.rms(y=y,frame_length=1024,hop_length=HOP)[0],1e-6))
    pk=int(np.argmax(d)); thr=d[pk]-11
    i=pk
    while i>0 and d[i-1]>thr: i-=1
    j=pk
    while j<len(d)-1 and d[j+1]>thr: j+=1
    seg=y[i*HOP:(j+1)*HOP]; fps=SR/HOP
    cen=np.median(librosa.feature.spectral_centroid(y=seg,sr=SR,hop_length=256)[0]) if len(seg)>512 else 0
    fl=np.median(librosa.feature.spectral_flatness(y=seg,hop_length=256)[0]) if len(seg)>512 else 0
    S=np.abs(np.fft.rfft(seg));f=np.fft.rfftfreq(len(seg),1/SR);low=(S[f<150]**2).sum()/(S**2).sum()
    print(f"{p.split('/')[-1]:12s} dur {(j-i+1)/fps:.2f} attack {(pk-i)/fps:.2f} peakpos {(pk-i)/max(1,j-i+1):.2f} centroid {int(cen)} low {low:.2f} noisy {fl:.3f} peak {d[pk]:.1f} dBFS")
