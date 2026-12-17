"""렌더 PNG(<kg>_<체형>_<정면|옆>.png)를 한 장으로. python3 모으기.py <렌더폴더> <치수.json> <무게,…> <체형,…> <출력.png>"""
import sys, json, os
from PIL import Image, ImageDraw, ImageFont
R, J, W, N, OUT = sys.argv[1:6]
치수 = json.load(open(J, encoding="utf-8")); 무게들 = W.split(","); 열 = N.split(",")
f = ImageFont.truetype(os.environ.get("FONT_R", "/usr/share/fonts/truetype/nanum/NanumSquareR.ttf"), 20)
fb = ImageFont.truetype(os.environ.get("FONT_B", "/usr/share/fonts/truetype/nanum/NanumSquareB.ttf"), 24)
컵 = lambda d: 'AA A B C D E F G H I J K L'.split()[max(0, min(12, round((d - 7.5) / 2.5)))]
tw, th, hd, L = 300, 532, 78, 150
out = Image.new('RGB', (L + tw * 2 * len(열), (th + hd) * len(무게들)), (240, 237, 235)); d = ImageDraw.Draw(out)
for r, w in enumerate(무게들):
    y = r * (th + hd)
    d.rectangle([0, y, out.width, y + th + hd - 1], fill=(240, 237, 235) if r % 2 == 0 else (226, 221, 218))   # 줄마다 바탕을 번갈아
    d.line([0, y, out.width, y], fill=(150, 140, 140), width=4)
    kg = float(w.split('_')[0]); d.text((14, y + hd + th // 2 - 44), f'{kg:g}kg', font=fb, fill=(50, 44, 46)); d.text((14, y + hd + th // 2 - 10), f'BMI {kg / 1.67 ** 2:.1f}' + (f' · {w.split("_")[1]}' if '_' in w else ''), font=f, fill=(90, 82, 85))
    d.text((14, y + hd + th // 2 + 18), '(공복 몸무게)', font=f, fill=(90, 82, 85)); d.text((14, y + hd + th // 2 + 44), '배: 먹은 상태', font=f, fill=(90, 82, 85))
    for c, n in enumerate(열):
        m = 치수[f'{w}_{n}']; x = L + c * tw * 2
        if c: d.line([x, y, x, y + th + hd], fill=(205, 198, 196), width=2)
        d.text((x + 10, y + 6), f"{n}  가슴 {m['가슴']:.0f}/밑 {m['밑가슴']:.0f} ({round(m['밑가슴'] / 5) * 5}{컵(m['가슴'] - m['밑가슴'])})", font=f, fill=(50, 44, 46))
        허 = f"허리 {m['허리']:.0f}" + (f"(빈속 {m['공복허리']:.0f})" if '공복허리' in m else '')
        d.text((x + 10, y + 36), f"{m['kg']:.0f}kg · {허} · 엉덩이 {m['엉덩이']:.0f} · 허벅지 {m['허벅지']:.0f}", font=f, fill=(90, 82, 85))
        for j, v in enumerate(['정면', '옆']):
            p = os.path.join(R, f'{w}_{n}_{v}.png')
            if os.path.exists(p):
                im = Image.open(p).resize((tw, th)); out.paste(im, (x + j * tw, y + hd), im)
out.save(OUT); print("모음", OUT)
