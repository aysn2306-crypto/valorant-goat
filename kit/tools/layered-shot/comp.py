"""The MIX for the chains shot: GPT drew the picture, it is cut into layers, our physics (sim2.npz) moves them. comp.py OUT.mp4 | comp.py still F OUT.png"""
import cv2,numpy as np,sys,subprocess
cv2.setNumThreads(4); H,WD=1035,1841; PX=150.; CX,CY=917.,600.
Z=np.load('sim.npz'); snap,cut=Z['snap'],Z['cut']; C=[Z['c%d'%k] for k in range(5)]; BD=Z['body']; N=len(BD); last=snap.max()
BG=cv2.imread('bg.png').astype(np.float32); B3=cv2.imread('B3.png').astype(np.float32); PM=np.load('plate.npy').astype(np.float32)[...,None]
ca=cv2.imread('crest_a.png',-1).astype(np.float32); ca[...,3]/=255; ca[...,:3]*=ca[...,3:]; cm=ca[...,3]
LF,LS=[cv2.imread(f,-1).astype(np.float32) for f in('lf.png','ls.png')]
for l in(LF,LS): l[...,3]/=255; l[...,:3]*=l[...,3:]
START=[3,0,9,6,12]; SP=PX*float(np.linalg.norm(C[2][0][1]-C[2][0][0]))
def at(a,t): i=int(min(max(t,0),N-1)); j=min(i+1,N-1); u=min(max(t,0),N-1)-i; return a[i]*(1-u)+a[j]*u
def blit(lay,s,cx,cy,ang,sc,sh):
    h,w=s.shape[:2]; R=int(np.hypot(h,w)*sc/2)+3; x0,y0=int(cx)-R,int(cy)-R
    if x0<0 or y0<0 or x0+2*R>WD or y0+2*R>H: return
    M=cv2.getRotationMatrix2D((w/2,h/2),ang,sc); M[0,2]+=cx-x0-w/2; M[1,2]+=cy-y0-h/2
    q=cv2.warpAffine(s,M,(2*R,2*R),flags=cv2.INTER_AREA if sc<1 else cv2.INTER_LINEAR); d=lay[y0:y0+2*R,x0:x0+2*R]; d*=1-q[...,3:]; d+=q
def one(t):
    # chains, drawn link by link: first the flat links, then the side-on ones
    ch=np.zeros((H,WD,4),np.float32); lk=[]
    for k in range(5):
        X=at(C[k],t); X=np.c_[CX+X[:,0]*PX,CY-X[:,1]*PX]; A=X[0]
        g=min(max((t-START[k])/7,0),1); g=1-(1-g)**2
        if g<=0: continue
        X=A+(X-A)*g
        for i in range(len(X)-1):
            if t>=snap[k] and i==cut[k]: continue
            a,b=X[i],X[i+1]; d=b-a; n=np.hypot(*d)
            if n<2: continue
            lk.append((i%2,(a+b)/2,np.degrees(np.arctan2(d[0],d[1])),k))
    for s,p,an,k in sorted(lk,key=lambda x:x[0]): blit(ch,LF if s==0 else LS,p[0],p[1],an,SP/22.,0)
    x,z,th=at(BD,t); e=max(0,t-last)/30; M=cv2.getRotationMatrix2D((CX,CY),np.degrees(th),1+.10*e*e); M[0,2]+=x*PX; M[1,2]-=z*PX
    cr=cv2.warpAffine(ca,M,(WD,H),flags=cv2.INTER_LINEAR); ca2=cr[...,3]
    # shadows fall down and to the right, further away once the crest leaves the wall
    off=1+1.6*e; a=cv2.resize(ca2,(WD//2,H//2),interpolation=cv2.INTER_AREA)
    T=lambda s,dx,dy,b:cv2.GaussianBlur(cv2.warpAffine(s,np.float32([[1,0,dx/2],[0,1,dy/2]]),(WD//2,H//2)),(0,0),b)
    s1=np.maximum(.88*T(a,20*off,20*off,5*off),.62*T(a,52*off,34*off,15*off)); s2=.6*T(cv2.resize(ch[...,3],(WD//2,H//2),interpolation=cv2.INTER_AREA),32,14,5)
    S=1-(1-s1)*(1-s2); S=cv2.resize(S,(WD,H))[...,None]
    im=BG*(1-S*.93); im=im*(1-PM)+B3*PM                                   # wall, shadow, then the plates that never move
    im=im*(1-ch[...,3:])+ch[...,:3]
    lit=1.+.35*min(abs(th)*4,1)*np.sign(th); im=im*(1-cr[...,3:])+cr[...,:3]*lit
    # the last links over the crest's eyelets come from the crest layer itself
    return im
def cam(im,t):
    u=min(t/215,1.15); s=1.012+.055*(u*u*(3-2*u)); sx=sy=ro=0
    for sn,am in [(q,1.) for q in snap]+[(q+7,.35) for q in START]+[(199,1.7)]:
        d=t-sn
        if 0<=d<14: A=am*9*np.exp(-d/3.6); sx+=A*np.sin(d*2.3+sn); sy+=A*np.cos(d*2.9+sn); ro+=A*.03*np.sin(d*2.1+sn)
    M=cv2.getRotationMatrix2D((WD/2,H*.47),ro,s*1920/WD); M[0,2]+=960-WD/2+sx; M[1,2]+=540-H*.5+sy
    return cv2.warpAffine(im,M,(1920,1080),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def frame(f):
    acc=0; fast=any(0<=f-s<14 for s in snap) or f<22 or last<f<180 or 198<=f<214; ts=[f-.4,f-.2,f,f+.2] if fast else [f]
    for t in ts: acc=acc+cam(one(t),t)/len(ts)
    fl=1.
    if f<10: acc=acc*(.35+.65*f/10)
    return np.clip(acc,0,255).astype(np.uint8)
if sys.argv[1]=='still':
    for i in range(2,len(sys.argv),2): cv2.imwrite(sys.argv[i+1],frame(int(sys.argv[i])))
    sys.exit()
q=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','30','-i','-','-c:v','libx264','-crf','8','-preset','fast','-pix_fmt','yuv420p',sys.argv[1]],stdin=subprocess.PIPE)
from multiprocessing import Pool
with Pool(4) as p:
    for b in p.imap(frame,range(N)): q.stdin.write(b.tobytes())
q.stdin.close(); q.wait(); print(N,'frames')
