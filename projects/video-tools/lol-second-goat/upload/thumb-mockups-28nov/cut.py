from PIL import Image
from rembg import remove, new_session
import sys
A='/mnt/project-files/lol-second-goat/action-photos/'
# (file, box as fractions x0,y0,x1,y1) upper body around the player
J={
 'chovy':('2-skill/chovy-competes-w26-sf.jpg',(0.25,0.0,1.0,1.0)),
 'ruler':('3-clutch/ruler-fists-up-w26-sf.jpg',(0.2,0.0,0.75,1.0)),
 'keria':('4-team-impact/keria-roars-at-desk-w24-sf.jpg',(0.1,0.05,0.65,1.0)),
 'guma':('3-clutch/gumayusi-competes-w24-final.jpg',(0.38,0.02,0.8,0.85)),
 'fakertrophy':('1-trophies/faker-holds-trophy-w24.jpg',(0,0,1,1)),
}
s=new_session('u2net_human_seg')
for k,(f,b) in J.items():
  im=Image.open(A+f).convert('RGB'); W,H=im.size
  c=im.crop((int(b[0]*W),int(b[1]*H),int(b[2]*W),int(b[3]*H)))
  c.save(f'cut/{k}-crop.jpg',quality=85)
  o=remove(c,session=s); o.save(f'cut/{k}.png'); print(k,o.size)
