# Renders animated hook bands as a transparent PNG sequence (1080x320, 30 fps).
import math, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
FPS, DUR, W, H = 30, 47.933333, 1080, 320
FONT = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Black.otf', 64)
HOOKS = [(5,"BU BİR VİDA!"),(10,"SONRA NE OLUYOR?"),(15,"GÜÇ NEREYE GİDİYOR?"),(20,"KUVVET İÇERİ GİRİYOR"),
         (25,"GEMİYİ ASIL BU İTİYOR"),(30,"BÜYÜK PERVANE YAVAŞ!"),(35,"BU METALİ YER!"),(40,"ŞİMDİ SIRA SENDE")]
IN, HOLD, OUT = 0.45, 1.15, 0.35
out = sys.argv[1]; os.makedirs(out, exist_ok=True)

def back(x, s=1.9):  # easeOutBack: overshoots then settles
    x -= 1; return 1 + (s + 1) * x**3 + s * x**2
def cubic(x): return 1 - (1 - x)**3

def pill(text):
    tw = FONT.getbbox(text)[2]; pw, ph = tw + 90, 128
    size = (pw + 60, ph + 60)
    sh = Image.new('L', size, 0); ImageDraw.Draw(sh).rounded_rectangle((30, 40, 30 + pw, 40 + ph), 40, fill=150)
    img = Image.new('RGBA', size, (0, 0, 0, 0))
    img = Image.composite(Image.new('RGBA', size, (0, 0, 0, 255)), img, sh.filter(ImageFilter.GaussianBlur(14)))
    mask = Image.new('L', size, 0); ImageDraw.Draw(mask).rounded_rectangle((30, 30, 30 + pw, 30 + ph), 40, fill=255)
    img.paste((255, 194, 46, 255), (0, 0), mask)
    ImageDraw.Draw(img).text((30 + pw / 2, 30 + ph / 2 + 2), text, font=FONT, fill=(10, 18, 32, 255), anchor='mm')
    return img, mask

cache = {t: pill(t) for _, t in HOOKS}
blank = Image.new('RGBA', (W, H), (0, 0, 0, 0))
total = round(DUR * FPS)
for n in range(total):
    t = n / FPS; frame = blank
    for T, text in HOOKS:
        k = t - T
        if not 0 <= k < IN + HOLD + OUT: continue
        base, mask = cache[text]; img = base.copy()
        if k < IN: p = k / IN; scale, dy, a = 0.55 + 0.45 * back(p), 90 * (1 - cubic(p)), min(1, p * 2.5)
        elif k < IN + HOLD: q = k - IN; scale, dy, a = 1 + 0.025 * math.sin(q * 2 * math.pi / 0.9), 0, 1
        else: p = (k - IN - HOLD) / OUT; scale, dy, a = 1 - 0.12 * p, -30 * cubic(p), 1 - p
        sp = (k - IN + 0.05) / 0.55  # one shine sweep right after landing
        if 0 <= sp <= 1:
            g = Image.new('L', img.size, 0); x = -200 + sp * (img.width + 400)
            ImageDraw.Draw(g).polygon([(x, 0), (x + 70, 0), (x - 50, img.height), (x - 120, img.height)], fill=140)
            g = ImageChops.multiply(g.filter(ImageFilter.GaussianBlur(10)), mask)
            img = Image.composite(Image.new('RGBA', img.size, (255, 255, 255, 255)), img, g)
        img = img.resize((max(1, round(img.width * scale)), max(1, round(img.height * scale))), Image.LANCZOS)
        if a < 1: img.putalpha(img.getchannel('A').point(lambda v: round(v * a)))
        frame = blank.copy(); frame.alpha_composite(img, (round((W - img.width) / 2), round((H - img.height) / 2 + dy)))
    frame.save(f'{out}/{n:05d}.png', compress_level=1)
assert len(os.listdir(out)) >= total
