# Draws new step captions (badge, title, karaoke text) for 4.0-40.35 s as 1080x320 PNGs (frames 120..1210), placed at y=1170.
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__)); out = sys.argv[1]; os.makedirs(out, exist_ok=True)
script = {s['id']: s for s in json.load(open(f'{D}/script.json'))}; timing = json.load(open(f'{D}/timing.json'))
FD = '/usr/share/fonts/opentype/inter/'
fBadge, fTitle, fText = (ImageFont.truetype(FD + n, s) for n, s in (('Inter-Bold.otf', 26), ('Inter-ExtraBold.otf', 58), ('Inter-SemiBold.otf', 38)))
B = [4.0, 10.25, 16.55, 22.75, 28.85, 33.9, 40.35]; BG = (10, 18, 32, 255); X0, MAXW, LH = 80, 920, 50

def word_times(sid):
    s, tm = script[sid], timing[sid]; words = s['text'].split()
    if len(tm['words']) == len(words): return words, [tm['start'] + t for _, t in tm['words']]
    total = sum(len(w) + 1 for w in words); acc, out_t = 0, []  # fallback: spread by characters
    for w in words: out_t.append(tm['start'] + tm['dur'] * acc / total); acc += len(w) + 1
    return words, out_t

layouts = {}
for k, sid in enumerate(['s1', 's2', 's3', 's4', 's5', 's6']):
    words, times = word_times(sid); lines, cur = [], []
    for w, t in zip(words, times):
        trial = ' '.join(x for x, _ in cur + [(w, t)])
        if cur and fText.getlength(trial) > MAXW: lines.append(cur); cur = []
        cur.append((w, t))
    lines.append(cur); assert len(lines) <= 3, (sid, len(lines))
    layouts[k] = (script[sid], lines)

for n in range(120, 1211):
    t = n / 30; img = Image.new('RGBA', (1080, 320), BG); d = ImageDraw.Draw(img)
    k = max(0, min(5, next((j for j in range(6) if B[j] <= t < B[j + 1]), 0)))
    a = min(1.0, min(abs(t - b) for b in B) / 0.22); s, lines = layouts[k]
    al = lambda c: c[:3] + (round(255 * a),)
    badge = f"ADIM {s['step']} / 6"; bw = fBadge.getlength(badge)
    d.rounded_rectangle((X0, 14, X0 + bw + 28, 54), 8, fill=al((58, 44, 10)))
    d.text((X0 + 14, 34), badge, font=fBadge, fill=al((255, 194, 46)), anchor='lm')
    d.text((X0, 72), s['title'], font=fTitle, fill=al((241, 245, 249)))
    for i, line in enumerate(lines):
        x = X0
        for w, wt in line:
            d.text((x, 160 + i * LH), w, font=fText, fill=al((255, 255, 255) if t >= wt else (75, 90, 114)))
            x += fText.getlength(w + ' ')
    img.save(f'{out}/{n:05d}.png', compress_level=1)
