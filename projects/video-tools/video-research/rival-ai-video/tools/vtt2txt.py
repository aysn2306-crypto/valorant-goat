import re,sys
src,out=sys.argv[1],sys.argv[2]
txt=open(src,encoding='utf-8').read()
blocks=txt.split('\n\n')
lines=[];last=None
for b in blocks:
    m=re.search(r'(\d\d):(\d\d):(\d\d)\.\d+ -->',b)
    if not m: continue
    body=[l for l in b.split('\n')[1:] if l.strip()]
    for l in body:
        if '<c>' in l or '<' in l:
            clean=re.sub(r'<[^>]+>','',l).strip()
            if clean and clean!=last:
                t=int(m.group(1))*3600+int(m.group(2))*60+int(m.group(3))
                lines.append((t,clean)); last=clean
# join into paragraphs per ~30s
with open(out,'w') as f:
    cur=None;buf=[]
    for t,l in lines:
        if cur is None or t-cur>=30:
            if buf: f.write(f"[{cur//60:02d}:{cur%60:02d}] "+' '.join(buf)+'\n')
            cur=t;buf=[]
        buf.append(l)
    if buf: f.write(f"[{cur//60:02d}:{cur%60:02d}] "+' '.join(buf)+'\n')
