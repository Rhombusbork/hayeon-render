"""4-column numbered grid of a face job. python3 faces/grid.py <job.json> <imgdir> <out.png>"""
import sys, json, glob
from PIL import Image, ImageDraw, ImageFont
job = json.load(open(sys.argv[1], encoding="utf-8")); src = sys.argv[2]
f = (glob.glob("/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf") or [None])[0]
font = ImageFont.truetype(f, 30) if f else ImageFont.load_default()
tw, th = 416, 512; g = job["그림"]
out = Image.new("RGB", (tw * 4, th * ((len(g) + 3) // 4)), (20, 20, 22)); d = ImageDraw.Draw(out)
for i, x in enumerate(g):
    try: im = Image.open(f"{src}/{x['이름']}.png").convert("RGB").resize((tw, th))
    except OSError: continue
    X, Y = (i % 4) * tw, (i // 4) * th
    out.paste(im, (X, Y)); d.rectangle((X, Y, X + 54, Y + 40), fill=(0, 0, 0)); d.text((X + 8, Y + 4), str(i + 1), fill=(255, 230, 120), font=font)
out.save(sys.argv[3]); print("saved", sys.argv[3])
