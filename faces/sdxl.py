"""SDXL picture maker shared by every backend (Kaggle GPU, local Intel Arc, GitHub Actions CPU).
# kgpu-pip: -U diffusers peft
python sdxl.py <job.json> <outdir> [only_index]
job.json: {"model": HF id (default RealVisXL V5), "mode": "lightning"|"quality", "n": pictures per prompt,
           "w","h","neg", "prompts": [{"name","prompt","seed"?}]}
- lightning: SDXL-Lightning 8-step LoRA, Euler trailing, cfg 1.5 (~8x faster; for exploring)
- quality:   25 steps DPM++ 2M Karras, cfg 5 (for the final pick)
Device: cuda > xpu > cpu. fp16 on GPU with the fp16-fix VAE (plain SDXL VAE turns NaN/noise in fp16), bf16 on CPU.
Writes <outdir>/<name>_<k>.png and skips files that already exist."""
import sys, json, time, torch
from pathlib import Path
from diffusers import StableDiffusionXLPipeline, AutoencoderKL, EulerDiscreteScheduler, DPMSolverMultistepScheduler

job = json.load(open(sys.argv[1], encoding="utf-8")); out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
only = int(sys.argv[3]) if len(sys.argv) > 3 else None
dev = "cuda" if torch.cuda.is_available() else "xpu" if hasattr(torch, "xpu") and torch.xpu.is_available() else "cpu"
dt = torch.bfloat16 if dev == "cpu" else torch.float16
mode = job.get("mode", "lightning"); t0 = time.time()
vae = AutoencoderKL.from_pretrained("madebyollin/sdxl-vae-fp16-fix", torch_dtype=dt)
pipe = StableDiffusionXLPipeline.from_pretrained(job.get("model", "SG161222/RealVisXL_V5.0"), vae=vae, torch_dtype=dt,
                                                 variant="fp16", use_safetensors=True)
if mode == "lightning":
    pipe.load_lora_weights("ByteDance/SDXL-Lightning", weight_name="sdxl_lightning_8step_lora.safetensors"); pipe.fuse_lora()
    pipe.scheduler = EulerDiscreteScheduler.from_config(pipe.scheduler.config, timestep_spacing="trailing")
    steps, cfg = 8, 1.5
else:
    pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config, use_karras_sigmas=True)
    steps, cfg = job.get("steps", 25), job.get("cfg", 5.0)
if dev == "xpu": pipe.enable_model_cpu_offload(device="xpu")   # integrated Arc: ~8 GB shared
else: pipe.to(dev)
pipe.vae.enable_tiling()
print("load", dev, mode, round(time.time() - t0), "s", flush=True)
neg = job.get("neg", "cartoon, anime, 3d, doll, plastic skin, deformed, cat ears, headband, watermark")
todo = [(p, k) for p in job["prompts"] for k in range(job.get("n", 4))]
for i, (p, k) in enumerate(todo):
    if only is not None and i != only: continue
    f = out / f"{p['name']}_{k}.png"
    if f.exists(): continue
    t = time.time()
    g = torch.Generator("cpu").manual_seed(p.get("seed", 1000) + k)
    im = pipe(prompt=p["prompt"], negative_prompt=neg, width=job.get("w", 832), height=job.get("h", 1024),
              num_inference_steps=steps, guidance_scale=cfg, generator=g).images[0]
    im.save(f); print("ok", f.name, round(time.time() - t, 1), "s", flush=True)
    if dev == "xpu": torch.xpu.empty_cache()
