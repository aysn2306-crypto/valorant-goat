import re,glob,collections
W='/mnt/project-files/psych-video/ledger-work/'
st={}
for f in sorted(glob.glob(W+'status-*.tsv')):
    for line in open(f):
        line=line.rstrip('\n')
        if not line: continue
        i,s,p=line.split('\t',2); st[i]=(s,p)
rows=[];sec=None
for line in open(W+'raw-asks.md'):
    line=line.rstrip('\n')
    if line.startswith('## '): sec=line[3:]; rows.append(('SEC',sec)); continue
    m=re.match(r'^([ATCGR]\d{3}) \| ',line)
    if not m: continue
    parts=line.split(' | ')
    i,t,mid,where=parts[:4]; applies=parts[-1]; words=' | '.join(parts[4:-1])
    rows.append((i,t,where,words,applies))
esc=lambda s:s.replace('|','\\|')
cnt=collections.Counter(v[0] for v in st.values())
out=[]
out.append('# ay master ledger: every psych video ask (to T237 checked against draft 9.2; T238-T458 added 10 Dec)\n')
out.append('Built 4 Dec 2026 after ay\'s message at 11:55: "You also need to follow all the messages I\'ve sent in the past and all the changes I\'ve asked you to make, and they can\'t be forgotten."\n')
out.append('**This ledger is the gate.** No psych draft goes to ay unless every row below is DONE or SUPERSEDED. A row only changes to DONE with a proof (draft time + frame, or the script line). New ay messages get new rows the same day.\n')
out.append('## How this was checked (shortcuts stated up front)\n')
out.append('- Source of asks: every message ay wrote about the psych/choke video in the project chat (30 Nov to 4 Dec 11:55) and in the rebuild, chess and graphics threads, plus the 30 Nov research download OK. Each long message is split into its separate asks; ay\'s words are quoted as written (cut with "..." only for length, never reworded). Working file: `ledger-work/raw-asks.md`.')
out.append('- Status is against the **latest render, draft 9.2** (`render/timeline-9.2-final.json`, 47,703 frames) and the **current script**: `draft-v9/SCRIPT-10-as-9.2.md` (what 9.2 says) and `draft-v9/SCRIPT-10.md` (the 9.3 script, not rendered yet).')
out.append('- Proof comes from the timeline (what is on screen for each line), the scripts, the frame proofs in `draft-v9/PAST-NOTES-AUDIT-9-2.md`, `NAMED-PLAYS-9-2.md`, the 9.2 QA report, and my own black-frame and freeze scan of the 9.2 render. **Not every row has its own new frame.** Where nothing proves it either way, the row says UNVERIFIED and counts as not passed.')
out.append('- PARTLY usually means "fixed in SCRIPT-10 but not rendered yet" or "half of the ask is on screen". Both block the gate.')
out.append('- I did not change the video or any script. Read-only.')
out.append('- **10 Dec update:** rows T238-T265 (5 Dec 9.5b notes, never given a status) and T266-T458 (every ay note from draft 9.6 to draft 10: AY-NOTES-DRAFT9-6/9-7/9-8/9-9, AY-NOTES-FINAL-8DEC, AY-NOTES-9DEC, AY-NOTES-DRAFT10) were added. The draft 10 rows (BB1-BB26) are checked against draft 11. Rows for cut sections are SUPERSEDED. The rest say UNVERIFIED until someone checks them against draft 11 frame by frame. Their words are the notes files\' summaries; ay\'s verbatim words are in each source message.\n')
out.append('- **10 Dec fix audit (evening):** every row not DONE/SUPERSEDED, plus rows that hid regressions, re-checked against **draft 11** (`draft-v9/vfinal/Psych draft 11 - half size.mp4`) with line sheets, frame grabs, scene-cut/black/graph-hold/clip-tail scans (status-8-draft11.tsv). 46 asks never logged before were added from ay\'s chat 4-10 Dec and the 9.3/9.4 notes (T459-T504, ay\'s exact words). New status **AWAITING AY** = cut or unplaced in draft 11 without ay\'s OK; it blocks the gate until ay decides. Report: `psych-video/fix-audit-10dec/`.\n')
out.append('## Counts\n')
out.append('| Status | Rows |\n|---|---|')
for k in ['DONE','SUPERSEDED','AWAITING AY','PARTLY','NOT DONE','UNVERIFIED']: out.append(f'| {k} | {cnt[k]} |')
out.append(f'| **Total asks** | **{sum(cnt.values())}** |\n')
open(W+'../AY-MASTER-LEDGER.body.tmp','w').write('')
# gate list
gate=[r for r in rows if r[0]!='SEC' and st[r[0]][0] in ('NOT DONE','PARTLY','AWAITING AY','UNVERIFIED')]
G=[]
G.append('## Gate list: every row that is not DONE or SUPERSEDED\n')
G.append('| ID | When (UK) | ay\'s words | Applies to | Status | Where it stands |\n|---|---|---|---|---|---|')
for i,t,where,words,applies in gate:
    s,p=st[i]; G.append(f'| {i} | {t} | {esc(words)} | {esc(applies)} | **{s}** | {esc(p)} |')
open(W+'gate.md','w').write('\n'.join(G)+'\n')
F=['## Full ledger (every ask, in the order ay sent them)\n']
for r in rows:
    if r[0]=='SEC':
        F.append(f'\n### {r[1]}\n'); F.append('| ID | When (UK) | Where | ay\'s words | Applies to | Status | Proof / what superseded it |\n|---|---|---|---|---|---|---|'); continue
    i,t,where,words,applies=r; s,p=st[i]
    F.append(f'| {i} | {t} | {esc(where)} | {esc(words)} | {esc(applies)} | {s} | {esc(p)} |')
open(W+'head.md','w').write('\n'.join(out)+'\n')
open(W+'full.md','w').write('\n'.join(F)+'\n')
print(cnt, len(gate))
# assemble: head + hand-written mid.md (repeated asks, conflicts) + gate + full
import subprocess
open(W+'../AY-MASTER-LEDGER.md','w').write(open(W+'head.md').read()+open(W+'mid.md').read()+open(W+'gate.md').read()+'\n'+open(W+'full.md').read())
