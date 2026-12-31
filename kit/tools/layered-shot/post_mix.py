# post pass for the chains shot: post.py IN.mp4 OUT.mp4   or  post.py still IN.png FRAME OUT.png
import sys,subprocess,numpy as np,cv2
W,H=1920,1080; SN=[84,97,110,127,146,199]; r=np.random.default_rng(7)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); d=np.hypot((xx-W/2)/(W/2),(yy-H/2)/(H/2))
edge=np.clip((d-.86)/.5,0,1)[...,None]; vig=(1-.55*np.clip((d-.45)/.95,0,1)**1.6)[...,None]
lamp=np.exp(-(((xx-W*.42)/900)**2+((yy-H*.35)/620)**2))
N=150; P=np.c_[r.uniform(0,W,N),r.uniform(0,H,N),r.choice([1.2,2,3.5,9],N,p=[.5,.3,.15,.05]),r.uniform(-.5,.5,N),r.uniform(-.75,-.1,N),r.uniform(0,6.3,N)]
def dust(f):
    a=np.zeros((H,W),np.float32)
    for x,y,s,vx,vy,ph in P:
        kick=sum(14*(1-np.exp(-(f-k)/9)) for k in SN if f>k)*(.4+s/6)          # every snap shoves the dust
        X=(x+vx*f*(1+s/4)+18*np.sin(f/40+ph)+kick*np.cos(ph))%W; Y=(y+vy*f*(1+s/4)+kick*np.sin(ph))%H
        R=int(s*3)+2; x0,y0=int(X)-R,int(Y)-R
        if x0<0 or y0<0 or x0+2*R+1>W or y0+2*R+1>H: continue
        g=np.exp(-(((xx[y0:y0+2*R+1,x0:x0+2*R+1]-X)**2+(yy[y0:y0+2*R+1,x0:x0+2*R+1]-Y)**2)/(s*s)))
        a[y0:y0+2*R+1,x0:x0+2*R+1]+=g*(.75 if s<5 else .16)*(.65+.35*np.sin(f/11+ph))
    return a*(.25+.75*lamp)
def go(im,f):
    im=im.astype(np.float32)/255
    im=im*(1-edge)+cv2.GaussianBlur(im,(0,0),9)*edge
    hi=np.clip(im-.55,0,1); im=im+.35*cv2.GaussianBlur(hi,(0,0),22)
    im=im+dust(f)[...,None]*np.array([.80,.80,.72],np.float32)*.55
    fl=1+sum(.16*np.exp(-(f-k)/2.2)*np.cos((f-k)*2.4) for k in SN if 0<=f-k<14)
    im=im*(vig**.45)*fl
    g=np.random.default_rng(f).normal(0,.016,(H//2,W//2)).astype(np.float32); im=im+cv2.resize(g,(W,H))[...,None]
    fade=np.clip((258-f)/14,0,1) if f>243 else 1
    return (np.clip(im*fade,0,1)*255).astype(np.uint8)
if sys.argv[1]=='still': i=cv2.resize(cv2.imread(sys.argv[2]),(W,H)); cv2.imwrite(sys.argv[4],go(i,int(sys.argv[3]))); sys.exit()
p=subprocess.Popen(['ffmpeg','-v','error','-i',sys.argv[1],'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
q=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','30','-i','-','-c:v','libx264','-crf','14','-preset','medium','-pix_fmt','yuv420p',sys.argv[2]],stdin=subprocess.PIPE)
f=0
while len(b:=p.stdout.read(W*H*3))==W*H*3: q.stdin.write(go(np.frombuffer(b,np.uint8).reshape(H,W,3),f).tobytes()); f+=1
q.stdin.close(); q.wait(); print(f,'frames')
