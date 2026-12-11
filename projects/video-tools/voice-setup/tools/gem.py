import json,sys,base64,urllib.request,time,os
S=os.path.dirname(os.path.abspath(__file__))
key=open(S+'/.k').read().strip()
FALL=['gemini-4-hydrogen','gemini-3.8-flash','gemini-3.7-flash','gemini-3.6-flash','gemini-3.5-flash']
def ask(parts,model=None,tries=4):
  for model in ([model] if model else FALL):
    try: return ask1(parts,model,tries)
    except SystemExit as e: print('fallback after',model,file=sys.stderr)
  raise SystemExit('all models failed')
def ask1(parts,model,tries):
    body=json.dumps({"contents":[{"parts":parts}],"generationConfig":{"temperature":0.3}}).encode()
    for t in range(tries):
        req=urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",data=body,headers={"x-goog-api-key":key,"Content-Type":"application/json"})
        try:
            r=json.load(urllib.request.urlopen(req,timeout=600))
            txt=''.join(p.get('text','') for p in r['candidates'][0]['content']['parts'])
            return txt,r.get('usageMetadata',{}),model
        except urllib.error.HTTPError as e:
            msg=e.read().decode()[:200];print('HTTP',e.code,model,msg[:120],file=sys.stderr)
            if e.code in (503,500,429): time.sleep(45+30*t);continue
            raise
    raise SystemExit('gave up '+model)
def audio(p,mime='audio/mp3'):
    return {"inline_data":{"mime_type":mime,"data":base64.b64encode(open(p,'rb').read()).decode()}}
def yt(vid,start=None,end=None):
    d={"file_data":{"file_uri":f"https://www.youtube.com/watch?v={vid}"}}
    if start is not None: d["video_metadata"]={"start_offset":f"{start}s","end_offset":f"{end}s"}
    return d
