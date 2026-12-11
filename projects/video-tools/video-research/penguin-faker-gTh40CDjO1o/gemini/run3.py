import sys,json,time,urllib.request,urllib.error
key=open('/home/user/work/gem/.k').read().strip()
vid,pf,out,models=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4].split(',')
seg=sys.argv[5:7] if len(sys.argv)>6 else None
fd={"file_data":{"file_uri":f"https://www.youtube.com/watch?v={vid}"}}
if seg: fd["video_metadata"]={"start_offset":seg[0]+"s","end_offset":seg[1]+"s"}
body=json.dumps({"contents":[{"parts":[fd,{"text":open(pf).read()}]}],"generationConfig":{"temperature":0.3}}).encode()
for m in models:
  for t in range(4):
    try:
      req=urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:streamGenerateContent?alt=sse",data=body,headers={"x-goog-api-key":key,"Content-Type":"application/json"})
      txt=[];use={}
      with urllib.request.urlopen(req,timeout=1200) as r:
        for line in r:
          line=line.decode().strip()
          if not line.startswith('data:'): continue
          d=json.loads(line[5:])
          for c in d.get('candidates',[]):
            for p in c.get('content',{}).get('parts',[]): txt.append(p.get('text',''))
          use=d.get('usageMetadata',use)
      open(out,'w').write(f"<!-- model {m} usage {json.dumps(use)} -->\n"+''.join(txt)); print('done',m,use,flush=True); sys.exit(0)
    except urllib.error.HTTPError as e:
      print('HTTP',e.code,m,e.read().decode()[:150],flush=True)
      if e.code==429: break
      time.sleep(40)
    except Exception as e:
      print('ERR',m,repr(e)[:200],flush=True); time.sleep(20)
