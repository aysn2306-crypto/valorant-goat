import cv2,numpy as np
B3=cv2.imread('B3.png').astype(np.float32); W=cv2.imread('W.png').astype(np.float32); H,WD=B3.shape[:2]; W=np.roll(W,1,1)
W[:, :8]=W[:,8:9]; W[:8]=W[8:9]; W[-8:]=W[-9:-8]; W[:,-8:]=W[:,-9:-8]
P=np.array([[37,38],[347,168],[420,223],[493,170],[803,37],[657,369],[552,370],[602,219],[427,280],[236,214],[303,398],[423,552],[500,443],[402,398],[648,398],[423,650],[210,404]],float)+[500,320]
S=8; m=np.zeros((H,WD),np.uint8); cv2.fillPoly(m,[np.round(P*S).astype(np.int32)],255,cv2.LINE_AA,3)
for c in ((547,350),(1287,350)): cv2.circle(m,c,14,255,-1,cv2.LINE_AA); 
hole=np.zeros_like(m)
for c in ((547,350),(1287,350)): cv2.circle(hole,c,6,255,-1,cv2.LINE_AA)
m=cv2.subtract(m,hole); cv2.imwrite('crest_a.png',np.dstack([B3,m]).astype(np.uint8))
# light map: picture / bare wall away from every object, filled in behind them
obj=np.zeros((H,WD),np.uint8); [cv2.fillPoly(obj,[np.int32(P+[a_,b_])],255) for a_,b_ in ((14,18),(45,30),(75,40))]; obj=cv2.dilate(cv2.bitwise_or(obj,m),np.ones((75,75))); obj[:250,270:1660]=255
for a,b in zip([403,660,917,1170,1429],[547,713,917,1121,1287]): cv2.line(obj,(a+20,160),(b+20,440),255,90)
n=(obj==0).astype(np.float32)[...,None]; bl=lambda x,s:cv2.GaussianBlur(x,(0,0),s)
a=bl(np.minimum(B3,170)*n,9); b=bl(W*n,9); d=bl(n,9); r=np.where(d[...,None]>.02,a/np.maximum(b,1e-3),0).astype(np.float32); 
sm=cv2.resize(r,(230,130),interpolation=cv2.INTER_AREA); k=cv2.resize(cv2.erode((n[...,0]*255).astype(np.uint8),np.ones((9,9))),(230,130),interpolation=cv2.INTER_NEAREST)>0
x=sm.copy(); x[~k]=sm[k].mean(0)
for i in range(6000):
    y=cv2.blur(x,(3,3),borderType=cv2.BORDER_REPLICATE); x=np.where(k[...,None],sm,y)
L=cv2.resize(x,(WD,H),interpolation=cv2.INTER_CUBIC); BG=np.clip(W*L,0,255); cv2.imwrite('bg.png',BG)
# plates and bolts with their own shadows, soft edge
pm=np.zeros((H,WD),np.float32); cv2.rectangle(pm,(285,0),(1590,168),1,-1); pm=cv2.GaussianBlur(pm,(0,0),7); pm[170:]*=np.linspace(1,0,12).tolist()[0]
soft=pm.copy()
for y in range(H):
    if y>168: soft[y]=pm[168]*max(0,1-(y-168)/46)
cl=np.zeros((H,WD),np.uint8)
for a_,b_ in zip([403,660,917,1170,1429],[547,713,917,1121,1287]): cv2.line(cl,(a_,176),(int(a_+(b_-a_)*.35),260),255,30)
soft*=1-cv2.GaussianBlur(cl.astype(np.float32)/255,(0,0),3); np.save('plate.npy',soft); 
st=BG*(1-soft[...,None])+B3*soft[...,None]; cv2.imwrite('static.png',st)
# one flat and one side-on link, cut from the middle chain
c=B3[:, 895:942].copy(); g=c.mean(2); lo=cv2.GaussianBlur(BG[:,895:942].mean(2),(0,0),5)
def spr(cy,h=17):
    p=c[cy-h:cy+h+1]; al=np.clip((np.abs(p-BG[cy-h:cy+h+1,895:942]).max(2)-9)/14,0,1); al=cv2.morphologyEx(al.astype(np.float32),cv2.MORPH_CLOSE,np.ones((3,3))); xx=np.abs(np.arange(47)-24); al*=np.clip((16-xx)/2,0,1)[None]; return np.dstack([p,al*255]).astype(np.uint8)
A=spr(360,20); B=spr(338,18); cv2.imwrite('lf.png',A); cv2.imwrite('ls.png',B)
v=np.hstack([cv2.resize(q,None,fx=8,fy=8,interpolation=cv2.INTER_CUBIC)[:290,:,:3]*(cv2.resize(q,None,fx=8,fy=8)[:290,:,3:]/255.)+np.array([90,0,90])*(1-cv2.resize(q,None,fx=8,fy=8)[:290,:,3:]/255.) for q in (A,B)])
cv2.imwrite('lk.png',v); cv2.imwrite('lay.jpg',np.vstack([BG,st])[::1])
