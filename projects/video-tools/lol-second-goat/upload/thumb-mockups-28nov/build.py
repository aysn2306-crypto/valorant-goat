from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance
from rembg import remove, new_session
import os
C='cut/'
if not os.path.exists(C+'faker.png'):
  remove(Image.open('/mnt/project-files/lol-second-goat/upload/refs/faker.png').convert('RGB'),session=new_session('u2net_human_seg')).save(C+'faker.png')
ANTON='/home/user/valorant-goat/projects/valorant-goat/video/public/fonts/Anton-Regular.ttf'
TEAL=(63,208,181); RED=(225,35,45); GOLD=(240,190,60)
W,H=1280,720
def clean(im):
  a=im.split()[3].point(lambda v:0 if v<90 else (255 if v>200 else v)); im.putalpha(a); return im.crop(a.getbbox())
def L(k,h=None,w=None):
  im=clean(Image.open(C+k+'.png').convert('RGBA'))
  if h: im=im.resize((int(im.width*h/im.height),h),Image.LANCZOS)
  if w: im=im.resize((w,int(im.height*w/im.width)),Image.LANCZOS)
  return im
def sticker(im,stroke=7,col=(255,255,255),glow=None):
  pad=stroke*3+(30 if glow else 0)
  base=Image.new('RGBA',(im.width+2*pad,im.height+2*pad),(0,0,0,0))
  a=Image.new('L',base.size,0); a.paste(im.split()[3],(pad,pad))
  if glow:
    g=a.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(18))
    base.paste(Image.new('RGBA',base.size,glow+(255,)),(0,0),g.point(lambda v:min(255,int(v*1.4))))
  s=a.filter(ImageFilter.MaxFilter(stroke*2+1))
  base.paste(Image.new('RGBA',base.size,col+(255,)),(0,0),s)
  base.paste(im,(pad,pad),im); return base
def grey(im,dark=0.55):
  a=im.split()[3]; g=ImageEnhance.Brightness(ImageOps.grayscale(im.convert('RGB')).convert('RGB')).enhance(dark); g.putalpha(a); return g
def bg():
  b=Image.open('/mnt/project-files/lol-second-goat/action-photos/4-team-impact/keria-roars-at-desk-w24-sf.jpg').convert('RGB').crop((0,0,2048,700)).resize((W,H)).filter(ImageFilter.GaussianBlur(14))
  b=ImageEnhance.Brightness(b).enhance(0.35)
  v=Image.new('L',(W,H),0); d=ImageDraw.Draw(v); d.ellipse((-300,-250,W+300,H+250),fill=255); v=v.filter(ImageFilter.GaussianBlur(120))
  return Image.composite(b,Image.new('RGB',(W,H),(10,11,14)),v).convert('RGBA')
def put(c,im,cx,bottom): c.alpha_composite(im,(int(cx-im.width/2),int(bottom-im.height)))
def text(c,s,xy,size,fill,anchor='mm',stroke=6):
  d=ImageDraw.Draw(c); f=ImageFont.truetype(ANTON,size); d.text(xy,s,font=f,fill=fill,anchor=anchor,stroke_width=stroke,stroke_fill=(0,0,0))
def X(c,box,w=34):
  d=ImageDraw.Draw(c); x0,y0,x1,y1=box
  for (a,b) in [((x0,y0),(x1,y1)),((x0,y1),(x1,y0))]:
    d.line([a,b],fill=(0,0,0),width=w+14); 
  for (a,b) in [((x0,y0),(x1,y1)),((x0,y1),(x1,y0))]:
    d.line([a,b],fill=RED,width=w)
OUT='/mnt/project-files/lol-second-goat/upload/thumb-mockups-28nov/'; os.makedirs(OUT,exist_ok=True)

# V1: Jxmy layout, Faker in the middle crossed out, contenders around him lit up
c=bg()
put(c,sticker(L('keria',h=430),glow=TEAL),205,560)
put(c,sticker(L('ruler',h=470),glow=TEAL),1090,560)
fk=grey(L('faker',h=600)); fs=sticker(fk,stroke=5,col=(120,120,120)); put(c,fs,640,H+5)
X(c,(470,170,810,600))
put(c,sticker(L('chovy',w=380),glow=TEAL),300,H+10)
put(c,sticker(L('guma',h=420),glow=TEAL),990,H+10)
text(c,'#2?',(640,95),150,TEAL)
c.convert('RGB').save(OUT+'mockup-1-faker-crossed-out-centre.jpg',quality=92)

# V2: Faker on the left with his eyes covered, contenders big on the right
c=bg()
fk=grey(L('faker',h=640),0.6); fs=sticker(fk,stroke=5,col=(120,120,120)); put(c,fs,250,H+5)
d=ImageDraw.Draw(c); fx=250-fs.width/2; fy=H+5-fs.height
ey=fy+fs.height*0.335; d.rectangle((fx+fs.width*0.22,ey-34,fx+fs.width*0.80,ey+34),fill=(0,0,0)); 
d.rectangle((fx+fs.width*0.22,ey-34,fx+fs.width*0.80,ey-26),fill=RED)
put(c,sticker(L('keria',h=400),glow=TEAL),720,470)
put(c,sticker(L('ruler',h=450),glow=TEAL),1130,470)
put(c,sticker(L('chovy',w=400),glow=TEAL),700,H+10)
put(c,sticker(L('guma',h=430),glow=TEAL),1080,H+10)
text(c,"WHO'S #2?",(900,95),120,TEAL)
c.convert('RGB').save(OUT+'mockup-2-faker-eyes-covered.jpg',quality=92)

# V3: a row of five like Sky Sports' ranking, Faker first and struck out, the rest lit with a ?
c=bg(); ks=['faker','chovy','keria','ruler','guma']; xs=[150,395,640,885,1130]
for k,x in zip(ks,xs):
  im=L(k,h=470)
  if im.width>300: im=im.crop(((im.width-300)//2,0,(im.width-300)//2+300,im.height))
  if k=='faker': put(c,sticker(grey(im),stroke=5,col=(120,120,120)),x,H+8)
  else: put(c,sticker(im,glow=TEAL),x,H+8)
X(c,(40,250,265,690),26)
text(c,'#1',(150,215),80,GOLD); d=ImageDraw.Draw(c); d.line((105,215,195,215),fill=RED,width=12)
for x in xs[1:]: text(c,'?',(x,215),80,TEAL)
text(c,"WHO'S #2?",(640,90),120,(255,255,255))
c.convert('RGB').save(OUT+'mockup-3-row-faker-struck-out.jpg',quality=92)
