# Series cover: a 3D frame from the episode, darkened top and bottom, series label and a three-line hook (white / yellow / white).
# Usage: python3 cover_frame.py --frame frames_tall/00090.png --no 9 --hook "BİNLERCE TON|TEK PERVANE|NASIL İTİYOR?" --out kapak.jpg
import argparse
from PIL import Image, ImageDraw, ImageFont

FD = '/usr/share/fonts/opentype/inter/'
YEL, WHITE = (255, 194, 46), (255, 255, 255)

def cover(frame, no, total, hook, out, series='MAKİNE DAİRESİ'):
    img = Image.open(frame).convert('RGBA').resize((1080, 1920))
    W, H = img.size; shade = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(shade)
    for y in range(H):  # darken top and bottom so the text reads, keep the subject bright
        a = int(150 * max(0, 1 - y / 700) ** 1.4 + 190 * max(0, (y - 1150) / 770) ** 1.2); d.line([(0, y), (W, y)], fill=(5, 10, 20, a))
    img.alpha_composite(shade); d = ImageDraw.Draw(img)
    def t(y, s, size, fill, stroke=8, weight='Inter-Black.otf'):
        f = ImageFont.truetype(FD + weight, size)
        while f.getlength(s) > 980: size -= 4; f = ImageFont.truetype(FD + weight, size)
        d.text((W / 2, y), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0, 210), anchor='ma')
    t(330, f'{series}  ·  {no}/{total}', 40, YEL, 5, 'Inter-Bold.otf')
    lines = hook.split('|')
    assert 1 <= len(lines) <= 3, 'hook takes one to three lines'
    for i, (s, size) in enumerate(zip(lines, [132, 132, 112])):  # line 2 is the yellow accent
        t(1180 + i * 150, s, size, YEL if i == 1 else WHITE)
    img = img.convert('RGB'); img.save(out, quality=95)
    img.crop((0, 285, 1080, 1635)).save(out.replace('.jpg', '_profil_1080x1350.jpg'), quality=92)

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--frame', required=True); p.add_argument('--no', type=int, required=True); p.add_argument('--total', type=int, default=30)
    p.add_argument('--hook', required=True, help='up to three lines separated by |'); p.add_argument('--out', default='kapak.jpg')
    a = p.parse_args(); assert 1 <= a.no <= a.total
    cover(a.frame, a.no, a.total, a.hook, a.out)
