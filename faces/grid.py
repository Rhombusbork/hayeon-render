"""Numbered grid of all PNGs in a folder (sorted). python3 grid.py <dir> <out.png> [cols=4] [title]"""
import sys, glob
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
fs = sorted(f for f in glob.glob(f"{sys.argv[1]}/*.png") if not f.endswith("_grid.png"))
cols = int(sys.argv[3]) if len(sys.argv) > 3 else 4; title = sys.argv[4] if len(sys.argv) > 4 else ""
ft = next(iter(glob.glob("/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf")), None)
F = ImageFont.truetype(ft, 26) if ft else ImageFont.load_default(); S = ImageFont.truetype(ft, 20) if ft else F
tw, th, top = 384, 472, (44 if title else 0)
out = Image.new("RGB", (tw * cols, th * ((len(fs) + cols - 1) // cols) + top), (20, 20, 22)); d = ImageDraw.Draw(out)
if title: d.text((10, 8), title, fill=(235, 235, 235), font=F)
for i, f in enumerate(fs):
    X, Y = (i % cols) * tw, (i // cols) * th + top
    out.paste(Image.open(f).convert("RGB").resize((tw, th)), (X, Y))
    d.rectangle((X, Y + th - 30, X + tw, Y + th), fill=(0, 0, 0)); d.text((X + 6, Y + th - 28), Path(f).stem, fill=(255, 230, 120), font=S)
out.save(sys.argv[2]); print("grid", sys.argv[2], len(fs))
