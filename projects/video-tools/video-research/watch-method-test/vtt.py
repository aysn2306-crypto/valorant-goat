import re,sys,json
# clean YouTube auto-caption vtt into timestamped lines (dedupe rolling captions)
def ts(s):
    h,m,r=s.split(':'); return int(h)*3600+int(m)*60+float(r)
src=open(sys.argv[1],encoding='utf-8').read()
blocks=re.split(r'\n\n+',src)
out=[];prev=''
for b in blocks:
    m=re.search(r'(\d\d:\d\d:\d\d\.\d+) --> (\d\d:\d\d:\d\d\.\d+)',b)
    if not m: continue
    lines=[re.sub(r'<[^>]+>','',l).strip() for l in b.split('\n')[1:] if '-->' not in l]
    lines=[l for l in lines if l]
    if not lines: continue
    t=lines[-1]
    if t==prev or (prev and t in prev): continue
    out.append((ts(m.group(1)),t)); prev=t
words=sum(len(t.split()) for _,t in out)
with open(sys.argv[2],'w') as f:
    for s,t in out: f.write(f"[{int(s//60)}:{s%60:05.2f}] {t}\n")
print(len(out),'lines',words,'words')
