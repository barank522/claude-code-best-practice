# Ten alternative cover styles for the series. Each takes the same episode data; text stays inside the 1080x1350 grid crop.
# Usage: python3 styles.py --no 9 --title PERVANE --question "Binlerce tonu ne itiyor?" --icon pervane --outdir covers [--only 3]
import argparse, math, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S, W0, H0 = 2, 1080, 1920
W, H = W0 * S, H0 * S
INTER = '/usr/share/fonts/opentype/inter/'; DJ = '/usr/share/fonts/truetype/dejavu/'
def F(name, size): return ImageFont.truetype((DJ if name.startswith('DejaVu') else INTER) + name, int(size * S))
def fit(name, size, text, maxw):
    f = F(name, size)
    while f.getlength(text) > maxw * S and size > 20: size -= 4; f = F(name, size)
    return f
P = lambda *v: tuple(int(x * S) for x in v)  # scale coordinates

def propeller(d, cx, cy, r, color, lw=7, fill=None):
    """Three-blade propeller in line art (optionally filled)."""
    for k in range(3):
        a = math.radians(-90 + k * 120); pts = []
        for i in range(41):
            u = i / 40 * 2 * math.pi
            rr = r * 0.22 + r * 0.72 * (0.5 - 0.5 * math.cos(u)); w = math.sin(u) * r * 0.2 * (1 - 0.25 * math.cos(u))
            x, y = rr, w + 0.18 * rr * math.sin(u / 2)
            pts.append((cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)))
        if fill: d.polygon(pts, fill=fill)
        d.line(pts + [pts[0]], fill=color, width=int(lw * S), joint='curve')
    d.ellipse((cx - r * .2, cy - r * .2, cx + r * .2, cy + r * .2), fill=fill, outline=color, width=int(lw * S))
    d.ellipse((cx - r * .07, cy - r * .07, cx + r * .07, cy + r * .07), fill=color)
ICONS = {'pervane': propeller}
def icon(e, d, cx, cy, r, color, **k): ICONS.get(e['icon'], lambda *a, **b: None)(d, cx, cy, r, color, **k)

def glow(img, draw_fn, radius=18, strength=2):
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0)); draw_fn(ImageDraw.Draw(layer))
    blur = layer.filter(ImageFilter.GaussianBlur(radius * S))
    for _ in range(strength): img.alpha_composite(blur)
    img.alpha_composite(layer)

def noise(img, amount, seed=3):
    rnd = random.Random(seed); px = img.load()
    for _ in range(img.width * img.height // 18):
        x, y = rnd.randrange(img.width), rnd.randrange(img.height); r, g, b, a = px[x, y]; n = rnd.randint(-amount, amount)
        px[x, y] = (max(0, min(255, r + n)), max(0, min(255, g + n)), max(0, min(255, b + n)), a)

def dots(d, e, x0, y, gap, r, on, off, outline=False):
    for i in range(e['total']):
        x = x0 + i * gap
        if i < e['no']: d.ellipse((x - r, y - r, x + r, y + r), fill=on)
        else: d.ellipse((x - r, y - r, x + r, y + r), fill=None if outline else off, outline=off if outline else None, width=int(2 * S))

# ---------------------------------------------------------------- 1 Swiss poster
def swiss(e):
    img = Image.new('RGBA', (W, H), (242, 239, 232, 255)); d = ImageDraw.Draw(img)
    RED, BLK = (226, 35, 26), (17, 17, 17)
    d.text(P(70, 300), f"{e['no']:02d}", font=F('Inter-Black.otf', 420), fill=RED)
    d.text(P(760, 330), f"/{e['total']}", font=F('Inter-Bold.otf', 60), fill=BLK)
    d.line(P(70, 820, 1010, 820), fill=BLK, width=6 * S)
    d.text(P(70, 845), 'MAKİNE DAİRESİ', font=F('Inter-Bold.otf', 34), fill=BLK)
    icon(e, d, 820 * S, 1060 * S, 170 * S, BLK, lw=8)
    d.text(P(70, 1180), e['title'], font=fit('Inter-Black.otf', 150, e['title'], 940), fill=BLK)
    d.text(P(70, 1380), e['question'], font=fit('Inter-Bold.otf', 52, e['question'], 940), fill=RED)
    d.line(P(70, 1500, 1010, 1500), fill=BLK, width=2 * S)
    d.text(P(70, 1530), e['handle'], font=F('Inter-SemiBold.otf', 32), fill=BLK)
    dots(d, e, 560 * S, 1550 * S, 15 * S, 5 * S, RED, BLK, outline=True)
    return img

# ---------------------------------------------------------------- 2 Neon night
def neon(e):
    img = Image.new('RGBA', (W, H), (6, 6, 14, 255)); d = ImageDraw.Draw(img)
    for y in range(0, H, 6 * S): d.line([(0, y), (W, y)], fill=(12, 12, 26))   # scanlines
    CY, MG = (0, 240, 255, 255), (255, 46, 160, 255)
    glow(img, lambda g: (g.ellipse(P(240, 560, 840, 1160), outline=MG, width=6 * S), icon(e, g, 540 * S, 860 * S, 250 * S, CY, lw=8)))
    glow(img, lambda g: g.text(P(540, 300), f"BÖLÜM {e['no']:02d}/{e['total']}", font=F('Inter-Bold.otf', 44), fill=MG, anchor='ma'), 12)
    glow(img, lambda g: g.text(P(540, 1220), e['title'], font=fit('Inter-Black.otf', 150, e['title'], 960), fill=(255, 255, 255, 255), anchor='ma'), 14)
    glow(img, lambda g: g.text(P(540, 1420), e['question'], font=fit('Inter-Bold.otf', 54, e['question'], 960), fill=CY, anchor='ma'), 10)
    d = ImageDraw.Draw(img); d.text(P(540, 1560), 'MAKİNE DAİRESİ  ·  ' + e['handle'], font=F('Inter-SemiBold.otf', 30), fill=(140, 140, 190), anchor='ma')
    return img

# ---------------------------------------------------------------- 3 Retro nautical
def retro(e):
    img = Image.new('RGBA', (W, H), (240, 228, 202, 255)); noise(img, 14); d = ImageDraw.Draw(img)
    NAVY, RED = (24, 43, 77), (178, 42, 38)
    for i, c in enumerate([NAVY, RED, NAVY]): d.rectangle(P(40 + i * 14, 300 + i * 14, 1040 - i * 14, 1640 - i * 14), outline=c, width=(6 if i != 1 else 3) * S)
    for x in range(80, 1010, 28):  # rope pattern along the top and bottom
        for y in (330, 1610): d.arc(P(x, y - 10, x + 28, y + 10), 200, 340, fill=NAVY, width=3 * S)
    d.text(P(540, 380), 'MAKİNE DAİRESİ', font=F('DejaVuSerif-Bold.ttf', 58), fill=NAVY, anchor='ma')
    d.text(P(540, 460), '— GEMİNİN SIRRI —', font=F('DejaVuSerif-Bold.ttf', 30), fill=RED, anchor='ma')
    d.ellipse(P(330, 560, 750, 980), fill=NAVY); d.ellipse(P(350, 580, 730, 960), outline=(240, 228, 202), width=3 * S)
    icon(e, d, 540 * S, 770 * S, 150 * S, (240, 228, 202), lw=7)
    d.ellipse(P(700, 540, 860, 700), fill=RED); d.text(P(780, 575), 'No.', font=F('DejaVuSerif-Bold.ttf', 30), fill=(240, 228, 202), anchor='ma')
    d.text(P(780, 610), f"{e['no']:02d}", font=F('DejaVuSerif-Bold.ttf', 56), fill=(240, 228, 202), anchor='ma')
    d.text(P(540, 1060), e['title'], font=fit('DejaVuSerif-Bold.ttf', 140, e['title'], 880), fill=NAVY, anchor='ma')
    d.text(P(540, 1250), e['question'], font=fit('DejaVuSerif-Bold.ttf', 46, e['question'], 860), fill=RED, anchor='ma')
    d.text(P(540, 1500), f"SERİ {e['no']} / {e['total']}  ·  {e['handle']}", font=F('DejaVuSerif-Bold.ttf', 28), fill=NAVY, anchor='ma')
    return img

# ---------------------------------------------------------------- 4 Diagonal split
def split(e):
    img = Image.new('RGBA', (W, H), (12, 26, 48, 255)); d = ImageDraw.Draw(img)
    YEL = (255, 196, 0)
    d.polygon([(0, 0), (W, 0), (W, 760 * S), (0, 1120 * S)], fill=YEL)
    d.text(P(-20, 260), f"{e['no']:02d}", font=F('Inter-Black.otf', 560), fill=(12, 26, 48))
    d.text(P(980, 330), f"/{e['total']}", font=F('Inter-Black.otf', 56), fill=(12, 26, 48), anchor='ra')
    d.text(P(980, 400), 'MAKİNE\nDAİRESİ', font=F('Inter-Black.otf', 44), fill=(12, 26, 48), anchor='ra', align='right')
    icon(e, d, 800 * S, 1080 * S, 190 * S, (255, 255, 255), lw=9)
    d.text(P(70, 1240), e['title'], font=fit('Inter-Black.otf', 150, e['title'], 940), fill=(255, 255, 255))
    d.text(P(70, 1420), e['question'], font=fit('Inter-Bold.otf', 54, e['question'], 940), fill=YEL)
    d.rectangle(P(70, 1540, 70 + 940 * e['no'] // e['total'], 1552), fill=YEL); d.rectangle(P(70 + 940 * e['no'] // e['total'], 1540, 1010, 1552), fill=(40, 60, 90))
    d.text(P(70, 1572), e['handle'], font=F('Inter-SemiBold.otf', 30), fill=(170, 185, 210))
    return img

# ---------------------------------------------------------------- 5 Minimal black
def minimal(e):
    img = Image.new('RGBA', (W, H), (8, 8, 8, 255)); d = ImageDraw.Draw(img)
    d.text(P(540, 330), f"{e['no']:02d} — {e['total']}", font=F('Inter-SemiBold.otf', 30), fill=(140, 140, 140), anchor='ma')
    icon(e, d, 540 * S, 830 * S, 230 * S, (240, 240, 240), lw=3)
    d.text(P(540, 1240), ' '.join(e['title']), font=fit('Inter-SemiBold.otf', 96, ' '.join(e['title']), 960), fill=(245, 245, 245), anchor='ma')
    d.text(P(540, 1390), e['question'], font=fit('Inter-Medium.otf', 40, e['question'], 900), fill=(150, 150, 150), anchor='ma')
    d.line(P(500, 1500, 580, 1500), fill=(212, 175, 55), width=2 * S)
    d.text(P(540, 1540), 'MAKİNE DAİRESİ', font=F('Inter-SemiBold.otf', 24), fill=(212, 175, 55), anchor='ma')
    return img

# ---------------------------------------------------------------- 6 Magazine cover
def magazine(e):
    img = Image.new('RGBA', (W, H), (250, 250, 247, 255)); d = ImageDraw.Draw(img)
    RED, BLK = (200, 16, 46), (20, 20, 20)
    d.text(P(540, 290), 'MAKİNE', font=F('Inter-Black.otf', 190), fill=RED, anchor='ma')
    d.text(P(540, 470), 'D A İ R E S İ', font=F('Inter-Bold.otf', 54), fill=BLK, anchor='ma')
    d.text(P(70, 560), f"SAYI {e['no']:02d}", font=F('Inter-Black.otf', 34), fill=BLK); d.text(P(1010, 560), e['handle'], font=F('Inter-SemiBold.otf', 30), fill=BLK, anchor='ra')
    d.line(P(70, 610, 1010, 610), fill=BLK, width=3 * S)
    icon(e, d, 650 * S, 900 * S, 240 * S, BLK, lw=6, fill=(255, 205, 0))
    for i, l in enumerate(e.get('lines') or []): d.text(P(70, 700 + i * 70), '•  ' + l, font=F('Inter-Bold.otf', 38), fill=BLK)
    d.rectangle(P(70, 1180, 1010, 1360), fill=BLK)
    d.text(P(540, 1195), e['title'], font=fit('Inter-Black.otf', 140, e['title'], 900), fill=(255, 255, 255), anchor='ma')
    d.text(P(540, 1395), e['question'], font=fit('Inter-Black.otf', 56, e['question'], 940), fill=RED, anchor='ma')
    d.text(P(540, 1530), f"{e['total']} BÖLÜMLÜK SERİNİN {e['no']}. BÖLÜMÜ", font=F('Inter-Bold.otf', 28), fill=BLK, anchor='ma')
    return img

# ---------------------------------------------------------------- 7 Brutalist
def brutal(e):
    img = Image.new('RGBA', (W, H), (255, 255, 255, 255)); d = ImageDraw.Draw(img)
    BLK, YEL, BLU = (0, 0, 0), (255, 222, 0), (36, 94, 255)
    def block(box, fill, shadow=True):
        if shadow: d.rectangle(P(box[0] + 14, box[1] + 14, box[2] + 14, box[3] + 14), fill=BLK)
        d.rectangle(P(*box), fill=fill, outline=BLK, width=6 * S)
    block((60, 300, 1020, 470), YEL); d.text(P(90, 330), 'MAKİNE DAİRESİ', font=fit('Inter-Black.otf', 88, 'MAKİNE DAİRESİ', 900), fill=BLK)
    block((60, 530, 640, 1110), BLU); icon(e, d, 350 * S, 820 * S, 220 * S, (255, 255, 255), lw=10)
    block((690, 530, 1020, 830), BLK, False); d.text(P(855, 560), f"{e['no']:02d}", font=F('Inter-Black.otf', 190), fill=YEL, anchor='ma')
    d.text(P(855, 770), f"/{e['total']}", font=F('Inter-Black.otf', 44), fill=(255, 255, 255), anchor='ma')
    block((690, 880, 1020, 1110), YEL); d.text(P(855, 950), 'YENİ\nBÖLÜM', font=F('Inter-Black.otf', 52), fill=BLK, anchor='ma', align='center')
    d.text(P(60, 1170), e['title'], font=fit('Inter-Black.otf', 170, e['title'], 960), fill=BLK)
    block((60, 1390, 1020, 1500), BLK, False); d.text(P(540, 1412), e['question'], font=fit('Inter-Black.otf', 54, e['question'], 920), fill=YEL, anchor='ma')
    d.text(P(60, 1550), e['handle'], font=F('Inter-Black.otf', 36), fill=BLK)
    return img

# ---------------------------------------------------------------- 8 Ocean glass
def glass(e):
    img = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(img)
    for y in range(H): t = y / H; d.line([(0, y), (W, y)], fill=(int(20 + 10 * t), int(170 - 130 * t), int(190 - 110 * t)))
    for cx, cy, r, c in [(200, 500, 340, (80, 230, 220, 110)), (900, 1400, 420, (40, 90, 200, 120))]:
        blob = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(blob).ellipse(P(cx - r, cy - r, cx + r, cy + r), fill=c); img.alpha_composite(blob.filter(ImageFilter.GaussianBlur(90 * S)))
    card = Image.new('RGBA', (W, H), (0, 0, 0, 0)); cd = ImageDraw.Draw(card)
    cd.rounded_rectangle(P(90, 340, 990, 1580), 70 * S, fill=(255, 255, 255, 46), outline=(255, 255, 255, 120), width=3 * S); img.alpha_composite(card)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(P(150, 400, 470, 466), 33 * S, fill=(255, 255, 255, 230)); d.text(P(310, 412), 'MAKİNE DAİRESİ', font=F('Inter-Bold.otf', 30), fill=(10, 60, 90), anchor='ma')
    d.text(P(930, 405), f"{e['no']:02d}/{e['total']}", font=F('Inter-Black.otf', 52), fill=(255, 255, 255), anchor='ra')
    icon(e, d, 540 * S, 820 * S, 240 * S, (255, 255, 255), lw=7)
    d.text(P(540, 1170), e['title'], font=fit('Inter-Black.otf', 140, e['title'], 820), fill=(255, 255, 255), anchor='ma')
    d.text(P(540, 1350), e['question'], font=fit('Inter-SemiBold.otf', 50, e['question'], 820), fill=(220, 250, 255), anchor='ma')
    d.text(P(540, 1490), e['handle'], font=F('Inter-SemiBold.otf', 30), fill=(230, 245, 255), anchor='ma')
    return img

# ---------------------------------------------------------------- 9 Infographic
def info(e):
    img = Image.new('RGBA', (W, H), (16, 20, 28, 255)); d = ImageDraw.Draw(img)
    GRN, AMB = (62, 207, 142), (255, 170, 40)
    cx, cy, R = 540 * S, 820 * S, 300 * S
    d.arc((cx - R, cy - R, cx + R, cy + R), 0, 360, fill=(40, 48, 62), width=28 * S)
    d.arc((cx - R, cy - R, cx + R, cy + R), -90, -90 + 360 * e['no'] / e['total'], fill=GRN, width=28 * S)
    icon(e, d, cx, cy, 200 * S, (255, 255, 255), lw=6)
    d.text(P(70, 300), 'MAKİNE DAİRESİ', font=F('Inter-Bold.otf', 32), fill=GRN)
    d.text(P(1010, 290), f"{e['no']}/{e['total']}", font=F('Inter-Black.otf', 60), fill=(255, 255, 255), anchor='ra')
    d.text(P(1010, 365), 'BÖLÜM', font=F('Inter-Bold.otf', 26), fill=(130, 140, 160), anchor='ra')
    for i, (k, v) in enumerate(e.get('stats') or []):
        x = 70 + i * 320; d.text(P(x, 1180), k, font=F('Inter-Bold.otf', 26), fill=(130, 140, 160)); d.text(P(x, 1215), v, font=fit('Inter-Black.otf', 52, v, 300), fill=AMB)
    d.line(P(70, 1310, 1010, 1310), fill=(40, 48, 62), width=3 * S)
    d.text(P(70, 1340), e['question'], font=fit('Inter-Black.otf', 64, e['question'], 940), fill=(255, 255, 255))
    d.text(P(70, 1450), e['handle'], font=F('Inter-SemiBold.otf', 30), fill=(130, 140, 160))
    return img

# ---------------------------------------------------------------- 10 Engineer ID card
def idcard(e):
    img = Image.new('RGBA', (W, H), (30, 34, 42, 255)); d = ImageDraw.Draw(img)
    for x in range(-H // 3, W, 40 * S): d.line([(x, 0), (x + H // 3, H)], fill=(36, 40, 50), width=10 * S)
    d.rounded_rectangle(P(460, 250, 620, 300), 20 * S, fill=(90, 96, 110))                   # lanyard slot
    d.rounded_rectangle(P(110, 300, 970, 1620), 50 * S, fill=(246, 244, 238))
    d.rounded_rectangle(P(110, 300, 970, 470), 50 * S, fill=(232, 120, 44)); d.rectangle(P(110, 420, 970, 470), fill=(232, 120, 44))
    d.text(P(160, 335), 'MAKİNE DAİRESİ', font=F('Inter-Black.otf', 54), fill=(255, 255, 255)); d.text(P(160, 405), 'GİRİŞ KARTI', font=F('Inter-Bold.otf', 24), fill=(255, 230, 210))
    d.rounded_rectangle(P(160, 530, 500, 900), 24 * S, fill=(220, 226, 235)); icon(e, d, 330 * S, 715 * S, 150 * S, (30, 50, 80), lw=6)
    for i, (k, v) in enumerate([('BÖLÜM', f"{e['no']:02d} / {e['total']}"), ('KONU', e['title']), ('YETKİ', 'TAM ERİŞİM')]):
        d.text(P(540, 545 + i * 120), k, font=F('Inter-Bold.otf', 24), fill=(120, 120, 120)); d.text(P(540, 575 + i * 120), v, font=fit('Inter-Black.otf', 48, v, 400), fill=(25, 30, 40))
    d.text(P(540, 1010), e['title'], font=fit('Inter-Black.otf', 130, e['title'], 780), fill=(25, 30, 40), anchor='ma')
    d.text(P(540, 1190), e['question'], font=fit('Inter-Bold.otf', 46, e['question'], 760), fill=(232, 120, 44), anchor='ma')
    rnd = random.Random(e['no']); x = 200
    while x < 880: w = rnd.choice([3, 3, 6, 9]); d.rectangle(P(x, 1320, x + w, 1460), fill=(25, 30, 40)); x += w + rnd.choice([4, 6, 9])
    d.text(P(540, 1490), f"GS-{e['no']:03d}-{e['total']}  ·  {e['handle']}", font=F('DejaVuSansMono-Bold.ttf', 28), fill=(80, 80, 80), anchor='ma')
    return img

STYLES = [('isvicre', swiss), ('neon', neon), ('retro', retro), ('capraz', split), ('minimal', minimal),
          ('dergi', magazine), ('brutalist', brutal), ('okyanus_cam', glass), ('infografik', info), ('kimlik_karti', idcard)]

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--no', type=int, required=True); p.add_argument('--total', type=int, default=30)
    p.add_argument('--title', required=True); p.add_argument('--question', required=True)
    p.add_argument('--icon', default=''); p.add_argument('--handle', default='@gemininsirri')
    p.add_argument('--lines', default='', help='magazine cover lines, comma separated')
    p.add_argument('--stats', default='', help='infographic facts as LABEL=value pairs, comma separated')
    p.add_argument('--outdir', default='covers'); p.add_argument('--only', type=int, default=0)
    a = p.parse_args(); assert 1 <= a.no <= a.total
    e = vars(a); e['lines'] = [x.strip() for x in a.lines.split(',') if x.strip()]
    e['stats'] = [tuple(x.split('=', 1)) for x in a.stats.split(',') if '=' in x][:3]
    os.makedirs(a.outdir, exist_ok=True)
    for i, (name, fn) in enumerate(STYLES, 1):
        if a.only and a.only != i: continue
        fn(e).convert('RGB').resize((W0, H0), Image.LANCZOS).save(f'{a.outdir}/{i:02d}_{name}.jpg', quality=94)
