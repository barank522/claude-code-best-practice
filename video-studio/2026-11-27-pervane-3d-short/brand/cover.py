# "Makine Dairesi" series cover: blueprint poster. Same layout every episode; only number, title, question and icon change.
# Usage: python3 cover.py --no 9 --title PERVANE --question "Binlerce tonu ne itiyor?" --icon pervane --out kapak.jpg
import argparse, math
from PIL import Image, ImageDraw, ImageFont

NAVY, GRID, GRID2, YEL, ORANGE, WHITE, DIM = (11, 22, 38), (22, 44, 72), (30, 62, 100), (255, 194, 46), (224, 132, 95), (255, 255, 255), (150, 170, 196)
S = 2                    # draw at 2x, downsample for clean anti-aliased lines
W, H = 1080 * S, 1920 * S
FD = '/usr/share/fonts/opentype/inter/'
font = lambda name, size: ImageFont.truetype(FD + name, size * S)

def icon_pervane(d, cx, cy, r):
    """Three-blade propeller seen from behind, in line art."""
    lw = 7 * S
    for k in range(3):
        a = math.radians(-90 + k * 120)
        pts = []
        for i in range(41):  # blade outline: a skewed teardrop from the hub out to the tip
            u = i / 40 * 2 * math.pi
            rr = r * 0.22 + (r * 0.72) * (0.5 - 0.5 * math.cos(u))
            w = math.sin(u) * r * 0.20 * (1 - 0.25 * math.cos(u))
            x, y = rr, w + 0.18 * rr * math.sin(u / 2)
            pts.append((cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)))
        d.line(pts + [pts[0]], fill=YEL, width=lw, joint='curve')
        mx, my = cx + r * 0.6 * math.cos(a), cy + r * 0.6 * math.sin(a)  # blade centre line
        d.line([(cx + r * 0.3 * math.cos(a), cy + r * 0.3 * math.sin(a)), (mx, my)], fill=YEL + (140,), width=3 * S)
    d.ellipse((cx - r * 0.2, cy - r * 0.2, cx + r * 0.2, cy + r * 0.2), outline=YEL, width=lw)
    d.ellipse((cx - r * 0.07, cy - r * 0.07, cx + r * 0.07, cy + r * 0.07), fill=YEL)

ICONS = {'pervane': icon_pervane}

def cover(no, total, title, question, icon, out, series='MAKİNE DAİRESİ', handle='@gemininsirri'):
    img = Image.new('RGBA', (W, H), NAVY + (255,)); d = ImageDraw.Draw(img, 'RGBA')
    for x in range(0, W, 30 * S): d.line([(x, 0), (x, H)], fill=GRID, width=1 * S)       # fine blueprint grid
    for y in range(0, H, 30 * S): d.line([(0, y), (W, y)], fill=GRID, width=1 * S)
    for x in range(0, W, 150 * S): d.line([(x, 0), (x, H)], fill=GRID2, width=2 * S)     # major grid
    for y in range(0, H, 150 * S): d.line([(0, y), (W, y)], fill=GRID2, width=2 * S)
    m = 70 * S
    # top: series label and rule
    f_lab = font('Inter-Bold.otf', 34); x = m
    for ch in series: d.text((x, 318 * S), ch, font=f_lab, fill=YEL); x += f_lab.getlength(ch) + 6 * S
    d.line([(x + 20 * S, 340 * S), (W - m, 340 * S)], fill=YEL, width=3 * S)
    # episode number: hollow, big
    f_no = font('Inter-Black.otf', 230); num = f'{no:02d}'
    d.text((m - 10 * S, 370 * S), num, font=f_no, fill=NAVY, stroke_width=5 * S, stroke_fill=YEL)
    d.text((m + f_no.getlength(num) + 10 * S, 520 * S), f'/{total}', font=font('Inter-Bold.otf', 56), fill=DIM)
    # centre: technical-drawing frame around the icon
    cx, cy, R = W / 2, 940 * S, 250 * S
    d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=DIM + (120,), width=2 * S)
    d.ellipse((cx - R * 1.12, cy - R * 1.12, cx + R * 1.12, cy + R * 1.12), outline=ORANGE + (150,), width=2 * S)
    for k in range(72):  # tick marks on the outer ring
        a = math.radians(k * 5); r0, r1 = R * 1.12, R * (1.17 if k % 6 else 1.24)
        d.line([(cx + r0 * math.cos(a), cy + r0 * math.sin(a)), (cx + r1 * math.cos(a), cy + r1 * math.sin(a))], fill=ORANGE + (170,), width=2 * S)
    d.line([(cx - R * 1.35, cy), (cx + R * 1.35, cy)], fill=DIM + (90,), width=2 * S)   # crosshair
    d.line([(cx, cy - R * 1.35), (cx, cy + R * 1.35)], fill=DIM + (90,), width=2 * S)
    ICONS.get(icon, lambda *a: None)(d, cx, cy, R * 0.88)
    # bottom: title, question, series progress, handle
    f_t = font('Inter-Black.otf', 150)
    while f_t.getlength(title) > W - 2 * m: f_t = ImageFont.truetype(FD + 'Inter-Black.otf', f_t.size - 4 * S)
    d.text((W / 2, 1250 * S), title, font=f_t, fill=WHITE, anchor='ma')
    d.text((W / 2, 1440 * S), question, font=font('Inter-Bold.otf', 56), fill=YEL, anchor='ma')
    r, gap = 9 * S, 30 * S; x0 = W / 2 - gap * (total - 1) / 2
    for i in range(total):
        x, y = x0 + i * gap, 1560 * S
        d.ellipse((x - r, y - r, x + r, y + r), fill=YEL if i < no else None, outline=YEL if i < no else DIM, width=2 * S)
    d.text((W / 2, 1596 * S), handle, font=font('Inter-SemiBold.otf', 34), fill=DIM, anchor='ma')
    img = img.convert('RGB').resize((W // S, H // S), Image.LANCZOS)
    img.save(out, quality=95)
    img.crop((0, 285, 1080, 1635)).save(out.replace('.jpg', '_profil_1080x1350.jpg'), quality=92)

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--no', type=int, required=True); p.add_argument('--total', type=int, default=30)
    p.add_argument('--title', required=True); p.add_argument('--question', required=True)
    p.add_argument('--icon', default=''); p.add_argument('--out', default='kapak.jpg')
    a = p.parse_args()
    assert 1 <= a.no <= a.total
    cover(a.no, a.total, a.title, a.question, a.icon, a.out)
