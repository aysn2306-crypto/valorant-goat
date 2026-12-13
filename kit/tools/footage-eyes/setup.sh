#!/bin/bash
# One-time install for footage-eyes in a new cloud container (~5 min, ~4 GB in /tmp). Needs these hosts allowed in the
# cloud environment (done 11 Dec): huggingface.co, cdn-lfs.huggingface.co, cas-bridge.xethub.hf.co,
# cas-server.xethub.hf.co, us.aws.cdn.hf.co. The model (~375 MB) downloads on first use.
set -e
V=/tmp/eyes-venv
if [ -x $V/bin/python ] && $V/bin/python -c "import open_clip, rapidocr_onnxruntime, transformers" 2>/dev/null; then echo ready; exit 0; fi
python3 -m venv $V
$V/bin/pip install -q torch open_clip_torch pillow transformers sentencepiece protobuf rapidocr_onnxruntime opencv-python-headless scenedetect
$V/bin/python -c "import open_clip; open_clip.create_model_and_transforms('hf-hub:timm/ViT-B-16-SigLIP2-256')"
echo ready
