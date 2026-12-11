import sys,numpy as np,librosa,librosa.display
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
slug,vp,mp,out=sys.argv[1:5]; pts=sys.argv[5:]  # each "t|label"
SR=16000;HOP=160;FPS=100
v=librosa.load(vp,sr=SR)[0]; m=librosa.load(mp,sr=SR)[0]
db=lambda a:20*np.log10(np.maximum(a,1e-6))
rv=db(librosa.feature.rms(y=v,frame_length=640,hop_length=HOP)[0]); rm=db(librosa.feature.rms(y=m,frame_length=640,hop_length=HOP)[0])
fig,axs=plt.subplots(len(pts),2,figsize=(18,2.4*len(pts)),gridspec_kw={'width_ratios':[1,1]})
axs=np.atleast_2d(axs)
for k,p in enumerate(pts):
    t,lab=p.split('|',1); t=float(t); a,b=t-5,t+7
    i,j=int(a*FPS),int(b*FPS); tt=np.arange(i,j)/FPS
    ax=axs[k,0]; ax.plot(tt,rv[i:j],lw=.6,label='voice'); ax.plot(tt,rm[i:j],lw=.6,color='r',label='music/crowd/game'); ax.axvline(t,color='k',lw=.5)
    ax.set_ylim(-80,0); ax.set_xticks(np.arange(int(a),int(b)+1,0.5)); ax.tick_params(labelsize=5); ax.grid(alpha=.3)
    ax.set_title(f'{slug} {int(t//60)}:{t%60:04.1f} {lab}'[:100],fontsize=7)
    S=librosa.amplitude_to_db(np.abs(librosa.stft(m[int(a*SR):int(b*SR)],n_fft=1024,hop_length=256)),ref=1.0)
    ax2=axs[k,1]; ax2.imshow(S[:256],origin='lower',aspect='auto',extent=[a,b,0,4000],vmin=-70,vmax=10,cmap='magma'); ax2.axvline(t,color='w',lw=.5)
    ax2.set_xticks(np.arange(int(a),int(b)+1,1)); ax2.tick_params(labelsize=5); ax2.set_title('music/other stem spectrogram 0-4 kHz',fontsize=7)
fig.tight_layout(); fig.savefig(out,dpi=75)
