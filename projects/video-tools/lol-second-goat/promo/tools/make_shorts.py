"""Cut 9:16 Shorts from the final League video (half size 540x960).
Captions = ay's recorded words (draft-v26/vo-timing.json 'said' words, +6.57 s offset measured
against the final's audio by envelope correlation, constant across the video), with fixes for
words the transcriber misheard. Run: python3 make_shorts.py [--full] (full = 1080x1920)."""
import json, subprocess, sys, os, re
ROOT='/mnt/project-files/lol-second-goat'
SRC=f'{ROOT}/final/I Ranked 527 League Pros - FINAL 28 Nov 1080p.mp4'
OUT=f'{ROOT}/promo/shorts'
OFF=6.57
FULL='--full' in sys.argv
K=2 if FULL else 1
W,H=540*K,960*K
FONT='Inter ExtraBold'
NAMES=set("Faker Canyon Ruler Chovy Knight Zeus Bin Zeka Gumayusi Creme JackeyLove Doran 369 Uzi Uzi's Bengi Bengi's MSI LPL LCK Worlds Summoner's Cup ADC Hall Fame Intimidator I I'm Faker's 2020 2018 14th. 700 714 705. 1,509 182nd 22 43. 5. 10 40 8 GOAT".split())
FIX={'Serious':'series','World':'were','Gumayushi':'Gumayusi','1509':'1,509','worlds':'Worlds',"World's":'a Worlds','Trophy':'trophy','Benji':'Bengi'}
DROP=set()

SHORTS=[
 dict(id='1-faker-14th', t0=103.30, t1=132.10, hook='My model put\\NFaker 14th',
      title='My model put Faker 14th. Here is what went wrong'),
 dict(id='2-trophy-gap', t0=395.45, t1=423.10, hook='Faker vs everyone\\Nin trophies',
      title='Faker has more than double the trophy points of anyone else'),
 dict(id='3-clutch-bin', t0=458.80, t1=514.40, hook='Who is the most\\Nclutch pro ever?',
      title='Who is the most clutch League player ever? (by the numbers)',
      over=[(490.60,496.10,['Zeka.','And','Bin,','with','about','one','extra','series','for','every','10','he','plays.'])]),
 dict(id='4-uzi-bengi', t0=776.90, t1=818.60, hook='Why is Uzi\\Nonly 22nd?',
      title='Why my model has Uzi at 22 and Bengi at 43'),
]
d=json.load(open(f'{ROOT}/draft-v26/vo-timing.json'))
words=[(x['start']+OFF,x['end']+OFF,x['w']) for l in d['lines'] for x in l['words']]

def ts(t):
    t=max(t,0); h=int(t//3600); m=int(t%3600//60); s=t%60
    return f'{h}:{m:02d}:{s:05.2f}'

def caption_words(s):
    ws=[w for w in words if w[0]>=s['t0']-0.05 and w[1]<=s['t1']+0.3]
    for a,b,new in s.get('over',[]):
        ws=[w for w in ws if not (a<=w[0]<b)]
        step=(b-a)/len(new)
        ws+= [(a+i*step,a+(i+1)*step,n) for i,n in enumerate(new)]
    ws.sort()
    out=[];prev_end=True
    for a,b,w in ws:
        w=FIX.get(w,w)
        core=w.rstrip('.,?!')
        if core not in NAMES and w not in NAMES:
            w=w[0].upper()+w[1:].lower() if prev_end else w.lower()
        elif prev_end: w=w[0].upper()+w[1:]
        if w.lower()=='i': w='I'
        out.append([a-s['t0'],b-s['t0'],w]); prev_end=w.endswith(('.','?','!'))
    return out

def chunks(ws):
    cs=[];cur=[]
    for w in ws:
        cur.append(w)
        if len(cur)>=4 or w[2].endswith(('.','?','!',',')) or len(' '.join(x[2] for x in cur))>18:
            cs.append(cur);cur=[]
    if cur: cs.append(cur)
    return cs

def ass(s):
    dur=s['t1']-s['t0']
    hdr=f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Hook,{FONT},{46*K},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,0,0,8,{30*K},{30*K},{110*K},1
Style: Link,Inter SemiBold,{19*K},&H00B4B4B4,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,8,{30*K},{30*K},{252*K},1
Style: Cap,{FONT},{38*K},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,{3*K},0,8,{30*K},{30*K},{625*K},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev=[f"Dialogue: 0,{ts(0)},{ts(dur)},Hook,,0,0,0,,{s['hook']}",
        f"Dialogue: 0,{ts(0)},{ts(dur)},Link,,0,0,0,,Full video on my channel: I Ranked 527 League Pros"]
    cs=chunks(caption_words(s))
    for ci,c in enumerate(cs):
        end_c = cs[ci+1][0][0] if ci+1<len(cs) else dur
        end_c=min(end_c, c[-1][1]+0.8) if ci+1<len(cs) else dur
        for wi,w in enumerate(c):
            a=w[0]; b=c[wi+1][0] if wi+1<len(c) else end_c
            txt=' '.join(('{\\c&H2BC8F5&}'+x[2]+'{\\c&HFFFFFF&}') if j==wi else x[2] for j,x in enumerate(c))
            ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},Cap,,0,0,0,,{txt}")
    return hdr+'\n'.join(ev)+'\n'

os.makedirs(OUT,exist_ok=True)
only=[a for a in sys.argv[1:] if not a.startswith('--')]
for s in SHORTS:
    if only and s['id'] not in only: continue
    a=f'{OUT}/{s["id"]}.ass'; open(a,'w').write(ass(s))
    vw,vh=W,W*9//16; vy=290*K
    suffix='-1080x1920' if FULL else '-halfsize'
    vf=(f"[0:v]scale={vw}:{vh}:flags=lanczos,setsar=1[v];"
        f"color=c=0x0E0E11:s={W}x{H}:r=30[bg];[bg][v]overlay=0:{vy}:shortest=1,"
        f"ass={a}:fontsdir=/usr/share/fonts/opentype/inter[o]")
    cmd=['ffmpeg','-v','error','-y','-ss',str(s['t0']),'-t',f"{s['t1']-s['t0']:.2f}",'-i',SRC,
         '-filter_complex',vf,'-map','[o]','-map','0:a','-c:v','libx264','-crf','20','-preset','medium',
         '-pix_fmt','yuv420p','-r','30','-c:a','aac','-b:a','160k',
         '-af','afade=t=out:st=%.2f:d=0.4'%(s['t1']-s['t0']-0.4), f'{OUT}/{s["id"]}{suffix}.mp4']
    subprocess.run(cmd,check=True); print('made',s['id'])
