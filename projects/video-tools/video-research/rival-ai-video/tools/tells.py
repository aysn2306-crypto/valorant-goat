import re,glob,statistics,json,sys
def load_txt(p):
    t=open(p,encoding='utf-8').read()
    t=re.sub(r'\[\d+:\d+(:\d+)?\]','',t); t=re.sub(r'\[(music|applause|laughter|clears throat)[^\]]*\]','',t,flags=re.I)
    return t
src={}
src['rival']=[load_txt('rival-ai-video/transcript.txt')]
jx=[]
for f in glob.glob('jxmy-graphs/transcripts/*.txt')+[f'transcripts/{x}.txt' for x in ['QF17UQYg65o','VCIKek1f-Hs','vx3KitEiaLU','lm5qYTd2Qi8']]:
    t=load_txt(f); w=len(t.split())
    if t.count('.')/max(w,1)>0.03: jx.append(t)
src['jxmy']=jx
src['machinelol']=[load_txt(f'transcripts/{x}.txt') for x in ['j7tOMY-HAsk','3t5dEYyLua0']]
src['thinkingbb']=[load_txt(f'transcripts/{x}.txt') for x in ['tPMzffc6ZSU','yvNpoXd3sRc']]
# ay recorded
ay=[]
for l in open('../lol-second-goat/voiceover/assembled/vo-1121c-transcript.txt',encoding='utf-8').read().splitlines()[2:]:
    m=re.match(r'\S+\s+\S+\s+(.*)',l)
    if m: ay.append(re.sub(r'\(re-recorded\)|\(silent beat\)','',m.group(1)).replace(' | ','. '))
src['ay']=[' '.join(ay)]
P={
 'same_x_same_y': r"\bsame [\w']+(?: [\w']+)?, same\b",
 'not_x_its_y': r"\b(?:isn't|is not|wasn't|aren't|doesn't|don't|not)\b[^.?!]{0,80}[.,;] (?:it's|it is|that's|they're|he's|she's|but it's|it|just)\b",
 'x_not_y_contrast': r"\b\w+, not (?:a |an |the )?\w+\b",
 'rhet_q_then_answer': r"\?\s+[A-Z][^.?!]{0,25}\.",
 'colon_reveal_words': r"\b(?:here's the thing|the answer|which raises|now the surprise|put those together|one idea ties|that's the trap|in other words|the catch)\b",
 'triad_list': r"\b\w+, \w+(?: \w+)?, (?:and )?\w+[.]",
}
def stats(texts):
    t=' '.join(texts); words=len(t.split())
    sents=[s for s in re.split(r'(?<=[.?!])\s+',t) if s.strip()]
    lens=[len(s.split()) for s in sents]
    r={'words':words,'sentences':len(sents),'median_len':statistics.median(lens),'pct_le4':round(100*sum(l<=4 for l in lens)/len(lens))}
    low=t.lower()
    for k,p in P.items():
        n=len(re.findall(p,t if k in('rhet_q_then_answer','triad_list') else low))
        r[k]=round(n*1000/words,2)
    for k,p in {'I/me/my':r"\b(i|i'm|i've|i'd|me|my)\b",'you/your':r"\b(you|your|you're|you've|you'll)\b",'we/let\'s':r"\b(we|we're|we've|us|let's|our)\b"}.items():
        r[k]=round(len(re.findall(p,low))*1000/words,1)
    return r
out={k:stats(v) for k,v in src.items()}
for k,v in out.items(): print(k,v)
if len(sys.argv)>1:
    t=src[sys.argv[1]][0]
    for k,p in P.items():
        print('==',k); [print('  ',m.group(0)) for m in re.finditer(p,t if k in('rhet_q_then_answer','triad_list') else t.lower())]
