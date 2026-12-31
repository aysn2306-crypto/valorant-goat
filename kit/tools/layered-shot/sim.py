"""Five chains hold a crest on a wall, they snap one by one, the crest swings and falls. 2D position-based sim (x,z), baked to sim.npz
Clock: 30 fps. Chains shoot in 0.0-1.0 s, hold, snaps, fall."""
import numpy as np
FPS=30; N=258; HIT=199; SUB=60; dt=1/FPS/SUB; g=9.8*0.9
PX=150.; CX,CY=917.,600.
ap=np.array([[403,166],[660,166],[917,166],[1170,166],[1429,166]],float); tp=np.array([[547,352],[713,438],[917,543],[1121,438],[1287,350]],float)
ANCH=np.c_[(ap[:,0]-CX)/PX,(CY-ap[:,1])/PX]; ATT=np.c_[(tp[:,0]-CX)/PX,(CY-tp[:,1])/PX]
SNAP={0:84,4:97,1:110,3:127,2:146}
LINK=0.150; C0=np.array([0.0,0.0])
nodes=[];
for a,p in zip(ANCH,ATT):
    d=np.linalg.norm(a-(p+C0)); n=int(round(d/LINK)); nodes.append(np.linspace(a,p+C0,n+1))
L=[np.linalg.norm(x[1]-x[0])*0.9999 for x in nodes]
X=[x.copy() for x in nodes]; P=[x.copy() for x in nodes]
c=C0.copy(); cp=c.copy(); th=0.; thp=0.; m=14.; I=m*1.5; mn=.10; w=1/mn
cut={}; out=[[] for _ in X]; body=[]
rng=np.random.default_rng(4)
def R(t): return np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]])
for f in range(N):
    for k,fr in SNAP.items():
        if fr==f:
            cut[k]=len(X[k])-3-int(rng.integers(0,3))       # breaks a few links from the crest
            j=cut[k]; n=(X[k][0]-X[k][-1]); n/=np.linalg.norm(n); q=np.array([-n[1],n[0]])
            for i in range(j+1): P[k][i]-= (n*4.5+q*rng.uniform(-2.5,2.5))*dt*(i/j)**2     # the long end whips back
            thp-=np.sign(ATT[k][0]+1e-6)*(0.55 if k!=2 else 0.2)*dt*(-1)
    if f==HIT:                                                 # the crest lands out of sight: the wall shudders, the loose ends jump
        for k in range(5):
            i=np.arange(len(X[k])); P[k][:,1]-=rng.uniform(.9,1.5)*dt*(i/len(i)); P[k][:,0]-=rng.uniform(-1.1,1.1)*dt*(i/len(i))
    for s in range(SUB):
        for k in range(5):
            v=(X[k]-P[k])*0.9996; P[k]=X[k].copy(); X[k]=X[k]+v; X[k][:,1]-=g*dt*dt; X[k][0]=ANCH[k]
        vc=(c-cp)*0.9999; vt=(th-thp)*0.9994; cp=c.copy(); thp=th; c=c+vc; c[1]-=g*dt*dt; th=th+vt
        for it in range(14):
            for k in range(5):
                x=X[k]; e=len(x)-1
                for par in (0,1):
                    i=np.arange(par,e,2)
                    if k in cut: i=i[i!=cut[k]]
                    d=x[i+1]-x[i]; l=np.linalg.norm(d,axis=1,keepdims=True); cor=d*(l-L[k])/l
                    wa=np.where(i==0,0.,.5)[:,None]; wb=1-wa
                    x[i]+=cor*wa; x[i+1]-=cor*wb
                r=R(th)@ATT[k]; q=c+r; d=x[-1]-q; l=np.linalg.norm(d)
                if l>1e-9:
                    n=d/l; rn=r[0]*n[1]-r[1]*n[0]; W=1/m+rn*rn/I; lam=l/(W+w); c=c+n*lam/m; th+=rn*lam/I; x[-1]=x[-1]-n*lam*w
                x[0]=ANCH[k]
    for k in range(5): out[k].append(X[k].copy())
    body.append([c[0],c[1],th])
B=np.array(body); print('at rest drift',B[:80].ptp(0) if hasattr(B,'ptp') else np.ptp(B[:80],axis=0)); print(B[::12].round(2))
np.savez('sim.npz',body=B,**{'c%d'%k:np.array(o) for k,o in enumerate(out)},cut=np.array([cut[k] for k in range(5)]),snap=np.array([SNAP[k] for k in range(5)]),anch=ANCH,att=ATT)
