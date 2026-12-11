"""Find a phrase in a reference's captions and print its time. Usage: capfind.py <vtt> "phrase" ["phrase"...]
Used to spot-check Gemini quotes/timestamps (30 Nov 2026)."""
import re, sys
def load(p):
    txt=open(p,encoding='utf-8').read()
    cues=[]
    for m in re.finditer(r'(\d+):(\d+):([\d.]+) --> [^\n]+\n(.*?)(?:\n\n|\Z)', txt, re.S):
        t=int(m[1])*3600+int(m[2])*60+float(m[3])
        body=re.sub(r'<[^>]+>','',m[4]).replace('\n',' ').strip()
        cues.append((t,body))
    return cues
cues=load(sys.argv[1])
# build word stream with times
words=[]
seen=''
for t,b in cues:
    for w in b.split():
        words.append((t,w))
norm=lambda s: re.sub(r'[^a-z0-9 ]','',s.lower())
stream=[(t,norm(w)) for t,w in words]
for ph in sys.argv[2:]:
    pw=norm(ph).split()
    hits=[]
    for i in range(len(stream)-len(pw)+1):
        if all(stream[i+j][1]==pw[j] for j in range(len(pw))):
            t=stream[i][0]; hits.append(f"{int(t//60)}:{t%60:04.1f}")
    print(f"{ph!r}: {sorted(set(hits))[:5] or 'NOT FOUND'}")
