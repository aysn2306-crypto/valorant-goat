import subprocess,sys,os
# usage: splice.py full.mp4 out.mp4 a-b:part.mp4 ...   (frame ranges inclusive, parts rendered at same size/fps)
full,out=sys.argv[1],sys.argv[2]; reps=[]
for x in sys.argv[3:]:
    r,p=x.split(':',1); a,b=map(int,r.split('-')); reps.append((a,b,p))
reps.sort(); d=os.path.dirname(out); parts=[]; cur=0; n=0
def enc(args,o): subprocess.run(['ffmpeg','-v','error','-y']+args+['-an','-c:v','libx264','-crf','26','-preset','veryfast','-pix_fmt','yuv420p',o],check=True)
for a,b,p in reps:
    if a>cur:
        o=f'{d}/sp_{n}.mp4'; enc(['-i',full,'-vf',f'trim=start_frame={cur}:end_frame={a},setpts=PTS-STARTPTS'],o); parts.append(o); n+=1
    o=f'{d}/sp_{n}.mp4'; enc(['-i',p],o); parts.append(o); n+=1; cur=b+1
o=f'{d}/sp_{n}.mp4'; enc(['-i',full,'-vf',f'trim=start_frame={cur},setpts=PTS-STARTPTS'],o); parts.append(o)
open(f'{d}/sp.txt','w').write(''.join(f"file '{x}'\n" for x in parts))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'{d}/sp.txt','-i',full,'-map','0:v','-map','1:a','-c','copy',out],check=True)
for x in parts: os.remove(x)
