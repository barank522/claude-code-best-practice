# Viewer-side QA for a finished short: audio clipping/clicks/loudness, speech vs script, A/V sync, black or frozen frames.
# Usage: fw/bin/python qa.py video.mp4   (run with the faster-whisper venv)
import json, os, re, subprocess, sys, tempfile, difflib, unicodedata
import numpy as np
V = sys.argv[1]; D = os.path.dirname(os.path.abspath(__file__))
script = json.load(open(f'{D}/audio/script.json')); timing = json.load(open(f'{D}/audio/timing.json'))
issues = []
def run(*a): return subprocess.run(a, capture_output=True, text=True).stderr
wav = tempfile.mktemp(suffix='.wav'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', V, '-ac', '1', '-ar', '48000', wav], check=True)
x = np.frombuffer(open(wav, 'rb').read()[44:], '<i2').astype(np.float32) / 32768; sr = 48000

# 1) clipping and peaks
clip = int((np.abs(x) > 0.985).sum()); peak = 20 * np.log10(np.abs(x).max() + 1e-9)
if clip: issues.append(f'clipping: {clip} samples near full scale')
# 2) clicks/pops: a sample-to-sample jump far above the local high-frequency energy
d = np.abs(np.diff(x)); win = 480; loc = np.sqrt(np.convolve(d ** 2, np.ones(win) / win, 'same')) + 1e-4
spikes = np.where((d > 12 * loc) & (d > 0.08))[0]
clicks = sorted({round(i / sr, 2) for i in spikes})
if clicks: issues.append(f'possible clicks at {clicks[:12]} s')
# 3) loudness
eb = run('ffmpeg', '-i', V, '-af', 'ebur128=peak=true', '-f', 'null', '-')
I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', eb)[-1]); TP = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', eb)[-1])
if not -17.5 <= I <= -14.5: issues.append(f'loudness {I} LUFS outside -17.5..-14.5')
if TP > -1.0: issues.append(f'true peak {TP} dBFS above -1.0')
# 4) black and frozen frames (cutaway dips are 0.12 s by design, so only longer runs count)
vf = run('ffmpeg', '-i', V, '-vf', 'blackdetect=d=0.3:pix_th=0.06,freezedetect=n=0.0005:d=1.2', '-an', '-f', 'null', '-')
for m in re.findall(r'black_start:[\d.]+ black_end:[\d.]+', vf): issues.append(f'video: {m}')
for t in map(float, re.findall(r'freeze_start: ([\d.]+)', vf)):
    if t < 40.3: issues.append(f'video: frozen picture from {t:.2f} s')  # summary and end card after 40.3 s are still cards by design
# 5) speech vs script and sync, per line, on the final mix (music and effects included)
from faster_whisper import WhisperModel
m = WhisperModel('large-v3', device='cpu', compute_type='int8')
norm = lambda t: ''.join(re.sub(r'[^a-zçğıöşü0-9]', '', unicodedata.normalize('NFC', t.lower().replace('İ', 'i').replace('I', 'ı'))))
num = {'2500': 'ikibinbeşyüz', '2.500': 'ikibinbeşyüz', '90': 'doksan', '3': 'üç', '5': 'beş'}
def spoken(t): return norm(' '.join(num.get(w.strip('.,?!'), w) for w in t.split()))
rows = []
for s in script:
    tm = timing[s['id']]; a, b = tm['start'] - 0.15, tm['start'] + tm['dur'] + 0.25
    seg = x[int(a * sr):int(b * sr)]; tmpw = tempfile.mktemp(suffix='.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(sr), '-ac', '1', '-i', '-', tmpw], input=(seg * 32767).astype('<i2').tobytes(), check=True)
    segs = list(m.transcribe(tmpw, language='tr', beam_size=5, word_timestamps=True)[0])
    heard = ' '.join(z.text.strip() for z in segs); words = [w for z in segs for w in z.words]
    cer = 1 - difflib.SequenceMatcher(None, spoken(s.get('tts', s['text'])), spoken(heard)).ratio()
    pairs = list(zip(words, tm['words']))[1:]  # whisper snaps the first word to the clip start, so skip it
    drift = float(np.median([(a + w.start) - (tm['start'] + t) for w, (_, t) in pairs]) * 1000) if pairs else float('nan')
    rows.append((s['id'], round(cer, 3), round(drift), heard))
    if cer > 0.08: issues.append(f"{s['id']}: speech differs from script (CER {cer:.2f}): {heard}")
    if abs(drift) > 120: issues.append(f"{s['id']}: first word {drift:.0f} ms off caption timing")
print(json.dumps({'video': V, 'loudness_LUFS': I, 'true_peak_dBFS': TP, 'sample_peak_dBFS': round(float(peak), 2), 'lines': rows, 'issues': issues}, ensure_ascii=False, indent=1))
