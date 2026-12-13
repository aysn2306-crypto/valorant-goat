import sys, time, os, torch, soundfile as sf
from pathlib import Path
from demucs.pretrained import get_model
from demucs.apply import apply_model
import torchaudio.functional as F
m = get_model("htdemucs", repo=Path(sys.argv[1])); m.eval(); torch.set_num_threads(4)
out_dir = sys.argv[2]
for inp in sys.argv[3:]:
    t=time.time(); x, sr = sf.read(inp, dtype="float32"); x = torch.from_numpy(x.T.copy())
    ref = x.mean(0); mu, sd = ref.mean(), ref.std(); xn = (x-mu)/sd
    with torch.no_grad(): out = apply_model(m, xn[None], shifts=0, split=True, overlap=0.1, progress=False)[0]
    out = out*sd+mu; b = os.path.basename(inp)[:-4]
    src = dict(zip(m.sources, out))
    for name, s in (("voice", src["vocals"]), ("music", src["drums"]+src["bass"]+src["other"]), ("drums", src["drums"])):
        sf.write(f"{out_dir}/{b}_{name}.wav", F.resample(s.mean(0), 44100, 16000).numpy(), 16000)
    print(b, round(time.time()-t,1), flush=True)
