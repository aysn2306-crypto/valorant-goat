# checks every W/WA/L/scene-key cue in the Draft against a script (md) or a timing json
import re,glob,sys,json
arg=sys.argv[1]
lines={}
if arg.endswith('.json'):
    for l in json.load(open(arg))['lines']: lines[l['line']]=[re.sub(r'[^a-z0-9]','',w['w'].lower()) for w in l['words']]
else:
    for m in re.finditer(r'^(\d+[a-z]?)\.\s+(.*)$',open(arg).read(),re.M): lines[m.group(1)]=[re.sub(r'[^a-z0-9]','',w.lower()) for w in re.sub(r'\*\(.*?\)\*','',m.group(2)).split()]
files=['src/draft/Draft.tsx','src/samples/Climb.tsx','src/stills/Stills.tsx','src/samples/Samples.tsx','src/draft/Music.tsx']
src=''.join(open(f).read() for f in files)
bad=set()
for m in re.finditer(r'\bW\("([0-9]+[a-z]?)",\s*"([^"]+)"(?:,\s*(\d+))?\)',src):
    lid,w,n=m.group(1),m.group(2),int(m.group(3) or 0)
    if lid not in lines: bad.add(('noline',lid,w));continue
    if len([x for x in lines[lid] if x.startswith(w.lower())])<=n: bad.add(('W',lid,w,n))
for m in re.finditer(r'\bWA\("([0-9]+[a-z]?)",\s*\[([^\]]+)\]',src):
    lid=m.group(1); ws=tuple(re.findall(r'"([^"]+)"',m.group(2)))
    if lid not in lines: bad.add(('noline',lid,ws));continue
    if not any(x.startswith(w.lower()) for w in ws for x in lines[lid]): bad.add(('WA-fallback',lid,ws))
for m in re.finditer(r'\bL\("([0-9]+[a-z]?)"\)',src):
    if m.group(1) not in lines: bad.add(('L',m.group(1)))
for m in re.finditer(r'\["([0-9]+[a-z]?)(?:@([a-z0-9]+))?",',src):
    lid,w=m.group(1),m.group(2)
    if lid not in lines: bad.add(('key',lid,w))
    elif w and not any(x.startswith(w) for x in lines[lid]): bad.add(('keyword',lid,w))
for b in sorted(map(str,bad)): print(b)
print('checked',len(lines),'lines')
