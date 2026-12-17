"""SDXL(RealVisXL V5) on CPU: draw one picture (index) of a face job json. bf16 to fit 16 GB runners.
python3 faces/draw.py <job.json> <index> <outdir>"""
import sys, json, time, torch
from pathlib import Path
from diffusers import StableDiffusionXLPipeline, DPMSolverMultistepScheduler

job = json.load(open(sys.argv[1], encoding="utf-8")); g = job["그림"][int(sys.argv[2])]
out = Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True)
t0 = time.time()
pipe = StableDiffusionXLPipeline.from_pretrained("SG161222/RealVisXL_V5.0", torch_dtype=torch.bfloat16, variant="fp16", use_safetensors=True)
pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config, use_karras_sigmas=True)
pipe.vae.enable_tiling()
torch.set_num_threads(max(1, torch.get_num_threads()))
print("load", round(time.time() - t0), "s", flush=True)
neg = "cat ears, animal ears, headband, hair accessory, cartoon, anime, 3d render, doll, plastic skin, airbrushed, deformed, bad anatomy, blurry, lowres, watermark, text"
im = pipe(prompt=g["prompt"], negative_prompt=g.get("neg", neg), width=g.get("w", 832), height=g.get("h", 1024),
          num_inference_steps=g.get("steps", 25), guidance_scale=g.get("cfg", 5.0),
          generator=torch.Generator("cpu").manual_seed(g.get("seed", 0))).images[0]
im.save(out / f"{g['이름']}.png"); print("ok", g["이름"], round(time.time() - t0), "s")
