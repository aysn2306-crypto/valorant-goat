# Gemini check of psych draft 10 parts (run on ay's PC). Reads the key straight from the local file, never prints it.
# Usage: python gem_draft.py <folder with d10_partN.mp4, lines_partN.txt, prompt.txt>
import sys, os, json, time, urllib.request, urllib.error
F = sys.argv[1]
KEY = open(r"C:\Users\<user>\Documents\GEMINIKEY.txt").read().strip()
B = "https://generativelanguage.googleapis.com"
def req(url, data=None, headers=None, method=None, timeout=600):
    h = {"x-goog-api-key": KEY}; h.update(headers or {})
    r = urllib.request.Request(url, data=data, headers=h, method=method)
    return urllib.request.urlopen(r, timeout=timeout)
models = [m["name"].split("/")[1] for m in json.load(req(B + "/v1beta/models?pageSize=200")).get("models", []) if "generateContent" in m.get("supportedGenerationMethods", [])]
pref = [m for m in ["gemini-4-hydrogen", "gemini-3.5-pro", "gemini-3.5-flash", "gemini-3-flash-preview", "gemini-2.5-flash"] if m in models]
print("models available:", ", ".join(models[:40])); print("trying:", pref, flush=True)
tmpl = open(os.path.join(F, "prompt.txt"), encoding="utf-8").read()
for p in range(4):
    out = os.path.join(F, f"gemini_part{p}.md")
    if os.path.exists(out): continue
    vid = os.path.join(F, f"d10_part{p}.mp4"); n = os.path.getsize(vid)
    r = req(B + "/upload/v1beta/files", data=json.dumps({"file": {"display_name": f"d10_part{p}"}}).encode(), method="POST",
            headers={"X-Goog-Upload-Protocol": "resumable", "X-Goog-Upload-Command": "start", "X-Goog-Upload-Header-Content-Length": str(n), "X-Goog-Upload-Header-Content-Type": "video/mp4", "Content-Type": "application/json"})
    up = r.headers["X-Goog-Upload-URL"]
    f = json.load(req(up, data=open(vid, "rb").read(), method="POST", headers={"X-Goog-Upload-Command": "upload, finalize", "X-Goog-Upload-Offset": "0", "Content-Length": str(n)}))["file"]
    while f.get("state") == "PROCESSING": time.sleep(5); f = json.load(req(B + "/v1beta/" + f["name"]))
    print("uploaded", p, f.get("state"), flush=True)
    text = tmpl.replace("{LINES}", open(os.path.join(F, f"lines_part{p}.txt"), encoding="utf-8").read())
    body = json.dumps({"contents": [{"parts": [{"file_data": {"mime_type": "video/mp4", "file_uri": f["uri"]}}, {"text": text}]}], "generationConfig": {"temperature": 0.2}}).encode()
    done = False
    for m in pref:
        for t in range(3):
            try:
                txt, use = [], {}
                with req(f"{B}/v1beta/models/{m}:streamGenerateContent?alt=sse", data=body, headers={"Content-Type": "application/json"}, timeout=1200) as r:
                    for line in r:
                        line = line.decode().strip()
                        if not line.startswith("data:"): continue
                        d = json.loads(line[5:])
                        for c in d.get("candidates", []):
                            for q in c.get("content", {}).get("parts", []): txt.append(q.get("text", ""))
                        use = d.get("usageMetadata", use)
                open(out, "w", encoding="utf-8").write(f"<!-- model {m} part {p} usage {json.dumps(use)} -->\n" + "".join(txt)); print("done", p, m, flush=True); done = True; break
            except urllib.error.HTTPError as e:
                print("HTTP", e.code, m, e.read().decode()[:150], flush=True)
                if e.code in (429, 404, 400): break
                time.sleep(40)
            except Exception as e:
                print("ERR", m, repr(e)[:200], flush=True); time.sleep(20)
        if done: break
    try: req(B + "/v1beta/" + f["name"], method="DELETE")
    except Exception: pass
print("ALL DONE")
