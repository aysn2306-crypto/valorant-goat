# Transcribe a whole video with ElevenLabs Scribe (scribe_v1, word times, speakers). One call works for a 20-min mp3.
# usage: ELEVENLABS_API_KEY in env (never printed); python3 scribe_full.py audio.mp3 out.json
# Make the mp3 small first: ffmpeg -i video.mp4 -vn -ac 1 -ar 16000 -b:a 48k audio.mp3
import json, os, sys, urllib.request, uuid
src, out = sys.argv[1], sys.argv[2]
key = os.environ["ELEVENLABS_API_KEY"]
b = uuid.uuid4().hex
parts = [("model_id", "scribe_v1"), ("timestamps_granularity", "word"), ("tag_audio_events", "false"), ("diarize", "true")]
body = b"".join(f"--{b}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode() for k, v in parts)
body += f"--{b}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"a.mp3\"\r\nContent-Type: audio/mpeg\r\n\r\n".encode()
body += open(src, "rb").read() + f"\r\n--{b}--\r\n".encode()
req = urllib.request.Request("https://api.elevenlabs.io/v1/speech-to-text", data=body, method="POST",
      headers={"xi-api-key": key, "Content-Type": f"multipart/form-data; boundary={b}"})
r = json.load(urllib.request.urlopen(req, timeout=900))
json.dump(r, open(out, "w"))
print(r.get("language_code"), len(r.get("words", [])))
