"""
Wan 2.1 VACE on Modal: a greybox control video (depth pass) + a reference image -> a styled video clip.

This is the open-model "skin" step of the AI 3D pipeline (kit/tools/greybox). The greybox gives the motion, the cuts
and the camera; the reference image gives the look (for example a stylised cartoon of the player being analysed).
Wan 2.1 VACE is Apache-2.0 and not gated, so no Hugging Face token is needed.

Setup once (the Modal token comes from the environment: MODAL_TOKEN_ID and MODAL_TOKEN_SECRET):
    pip install modal
    modal run docker/modal-wan-vace/app.py::download            # weights into a Modal Volume (CPU only, cheap)

A take (480p, 16 fps; 65 frames = about 4 s):
    node kit/tools/greybox/render.mjs spec.json depth.mp4 --pass depth
    modal run docker/modal-wan-vace/app.py --control depth.mp4 --ref character.png \
        --prompt-file prompt.txt --out take.mp4 [--start 0 --end 4] [--frames 65] [--steps 25] [--seed 7] \
        [--model 1.3B|14B] [--scale 1.0]

--start/--end pick the seconds of the control video to use (one shot at a time). The clip is resampled to 16 fps.
The entrypoint prints the GPU seconds and the estimated cost of the take (Modal's per-second GPU price).
"""

import io
import os
import time

import modal

MODELS = {"1.3B": "Wan-AI/Wan2.1-VACE-1.3B-diffusers", "14B": "Wan-AI/Wan2.1-VACE-14B-diffusers"}
GPU = os.environ.get("WAN_GPU", "L40S")
GPU_PRICE_PER_S = {"L4": 0.000206, "A10": 0.000275, "L40S": 0.000553, "A100-40GB": 0.000608,
                   "A100-80GB": 0.000747, "H100": 0.001192}  # modal.com/pricing, 14 Dec 2026

NEGATIVE = ("photorealistic, photo, live action, real footage, logo, watermark, text, subtitles, blurry, low quality, "
            "jpeg artifacts, deformed, extra limbs, extra fingers, fused fingers, poorly drawn hands, poorly drawn face, "
            "mannequin, robot, grey dummy, static, still picture, many people in the background")

app = modal.App("wan-vace")
weights = modal.Volume.from_name("wan-weights", create_if_missing=True)
image = (
    modal.Image.debian_slim(python_version="3.11")
    .apt_install("ffmpeg")
    .pip_install("torch==2.8.0", "diffusers==0.43.0", "transformers==5.27.1", "accelerate==1.16.0",
                 "ftfy", "sentencepiece", "imageio[ffmpeg]", "pillow", "huggingface_hub[hf_transfer]")
    .env({"HF_HUB_ENABLE_HF_TRANSFER": "1", "HF_HOME": "/weights/hf"})
)


@app.function(image=image, volumes={"/weights": weights}, timeout=3600, cpu=4, memory=8192)
def download(model: str = "1.3B"):
    from huggingface_hub import snapshot_download
    path = snapshot_download(MODELS[model], cache_dir="/weights/hf")
    weights.commit()
    return path


@app.function(image=image, gpu=GPU, volumes={"/weights": weights}, timeout=1800)
def generate(control_frames: list, ref_png: bytes, prompt: str, negative: str, frames: int, steps: int, seed: int,
             model: str, scale: float, width: int, height: int) -> dict:
    import numpy as np
    import torch
    from PIL import Image
    from diffusers import AutoencoderKLWan, WanVACEPipeline
    from diffusers.schedulers.scheduling_unipc_multistep import UniPCMultistepScheduler
    from diffusers.utils import export_to_video

    t0 = time.time()
    mid = MODELS[model]
    vae = AutoencoderKLWan.from_pretrained(mid, subfolder="vae", torch_dtype=torch.float32, cache_dir="/weights/hf")
    pipe = WanVACEPipeline.from_pretrained(mid, vae=vae, torch_dtype=torch.bfloat16, cache_dir="/weights/hf")
    pipe.scheduler = UniPCMultistepScheduler.from_config(pipe.scheduler.config, flow_shift=3.0)  # 3.0 for 480p
    pipe.to("cuda")
    t_load = time.time() - t0

    video = [Image.open(io.BytesIO(b)).convert("RGB").resize((width, height)) for b in control_frames]
    mask = [Image.new("L", (width, height), 255)] * len(video)  # generate every pixel, guided by the control video
    ref = Image.open(io.BytesIO(ref_png)).convert("RGB")
    out = pipe(video=video, mask=mask, reference_images=[ref], conditioning_scale=scale, prompt=prompt,
               negative_prompt=negative, height=height, width=width, num_frames=frames, num_inference_steps=steps,
               guidance_scale=5.0, generator=torch.Generator().manual_seed(seed)).frames[0]
    export_to_video(out, "/tmp/take.mp4", fps=16)
    t_all = time.time() - t0
    return {"mp4": open("/tmp/take.mp4", "rb").read(), "load_s": round(t_load, 1), "total_s": round(t_all, 1),
            "gpu": GPU, "frames": len(out)}


def control_frames_from(path: str, start: float, end: float | None, frames: int, width: int, height: int) -> list:
    """Cut [start, end) of the control video, resample to 16 fps, return `frames` JPEGs (last frame held if short)."""
    import subprocess, tempfile, glob
    tmp = tempfile.mkdtemp()
    cmd = ["ffmpeg", "-loglevel", "error", "-y", "-ss", str(start), "-i", path]
    if end is not None:
        cmd += ["-t", str(end - start)]
    cmd += ["-vf", f"fps=16,scale={width}:{height}", "-q:v", "2", f"{tmp}/f%04d.jpg"]
    subprocess.run(cmd, check=True)
    files = sorted(glob.glob(f"{tmp}/f*.jpg"))
    if not files:
        raise SystemExit("no frames cut from the control video")
    files = (files + [files[-1]] * frames)[:frames]
    return [open(f, "rb").read() for f in files]


@app.local_entrypoint()
def main(control: str, ref: str, out: str, prompt_file: str = "", prompt: str = "", start: float = 0.0,
         end: float = -1.0, frames: int = 65, steps: int = 25, seed: int = 7, model: str = "1.3B", scale: float = 1.0,
         width: int = 832, height: int = 480):
    if (frames - 1) % 4:
        raise SystemExit("--frames must be 4k+1 (Wan): 33, 49, 65, 81")
    text = open(prompt_file).read().strip() if prompt_file else prompt
    if not text:
        raise SystemExit("give --prompt-file or --prompt")
    ctrl = control_frames_from(control, start, None if end < 0 else end, frames, width, height)
    t0 = time.time()
    r = generate.remote(ctrl, open(ref, "rb").read(), text, NEGATIVE, frames, steps, seed, model, scale, width, height)
    open(out, "wb").write(r["mp4"])
    cost = r["total_s"] * GPU_PRICE_PER_S.get(r["gpu"], 0)
    print(f"{out}: {r['frames']} frames at 16 fps on {r['gpu']}; load {r['load_s']} s, GPU total {r['total_s']} s "
          f"(about ${cost:.3f} of credit, plus cold start); wall {time.time() - t0:.0f} s")
