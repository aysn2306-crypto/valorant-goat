#!/usr/bin/env bash
# Installs the tools hear.py needs into /tmp/hear-venv, in the CLOUD container only (never on ay's PC). About 1 minute, 6 GB of disk.
# earshot is by Leon Lin, MIT, github.com/Leonxlnx/earshot. Pinned to version 1.0.0, whose code we read: it runs ffmpeg and downloads its two
# models from Hugging Face, nothing else. The name "earshot" on PyPI is another project.
set -e
V=/tmp/hear-venv
export EARSHOT_HOME=${EARSHOT_HOME:-/tmp/hear-models}
E="earshot[listen,images] @ git+https://github.com/Leonxlnx/earshot@7a7f7c5c70d4a763a1eca4b3666af7c77e313f97"
if ! $V/bin/python -c "import earshot, torch, transformers, matplotlib, faster_whisper, num2words" 2>/dev/null; then
  if command -v uv >/dev/null; then
    uv venv -q --clear $V
    # --no-sources: earshot asks for torch from download.pytorch.org, which our cloud blocks; PyPI has it too
    uv pip install -q --no-sources -p $V/bin/python "$E" faster-whisper num2words
  else
    python3 -m venv $V && $V/bin/pip install -q "$E" faster-whisper num2words
  fi
fi
$V/bin/earshot doctor --fetch 2>/dev/null | grep -E "looks healthy|^problems" || { echo "the listening models did not download: is huggingface.co allowed here?"; exit 1; }
# Whisper small (MIT) for the words, wav2vec2 (Apache 2.0) for their exact times; fixed versions, kept as plain folders so later runs need no network
$V/bin/python - <<'PY'
import os
from huggingface_hub import snapshot_download as get
home = os.environ["EARSHOT_HOME"]
for name, version, folder, files in (
    ("Systran/faster-whisper-small", "536b0662742c02347bc0e980a01041f333bce120", "whisper-small", None),
    ("facebook/wav2vec2-base-960h", "22aad52d435eb6dbaf354bdad9b0da84ce7d6156", "word-times", ["*.json", "model.safetensors"]),
):
    if not os.path.exists(f"{home}/{folder}/config.json"):
        get(name, revision=version, local_dir=f"{home}/{folder}", allow_patterns=files)
PY
echo "ready: /tmp/hear-venv/bin/python -I $(cd "$(dirname "$0")" && pwd)/hear.py FILE"
