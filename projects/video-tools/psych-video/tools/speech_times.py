"""Speech segments for a clip (Silero VAD, model ships in the pip package; no download).
usage: python speech_times.py <video> <out.json>
Cut rule: a speaker's sentence ends at the end of the last speech segment before the next line starts
(transcript line starts), never inside a segment."""
import sys, json, subprocess, numpy as np, torch
from silero_vad import load_silero_vad, get_speech_timestamps
src, out = sys.argv[1], sys.argv[2]
raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", src, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
wav = torch.from_numpy(np.frombuffer(raw, np.int16).astype(np.float32) / 32768)
m = load_silero_vad(onnx=True)
ts = get_speech_timestamps(wav, m, sampling_rate=16000, return_seconds=True, min_silence_duration_ms=250, speech_pad_ms=60)
json.dump([[round(t["start"], 2), round(t["end"], 2)] for t in ts], open(out, "w"))
print(len(ts), "segments")
