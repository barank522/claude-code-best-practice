# Synthesizes a calm royalty-free background bed: soft pad chords + bell-like arpeggio ("niy niy"). Output: stereo 44.1 kHz WAV.
import sys, wave
import numpy as np
SR, DUR, BPM = 44100, 48.5, 96
BEAT = 60 / BPM
t_all = np.arange(int(SR * DUR)) / SR
L = np.zeros_like(t_all); R = np.zeros_like(t_all)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
CHORDS = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]  # Am F C G
BAR = 4 * BEAT
rng = np.random.default_rng(3)

def add(sig, start, pan=0.0):
    i = int(start * SR); n = min(len(sig), len(L) - i)
    if n <= 0: return
    L[i:i + n] += sig[:n] * (1 - pan) / 2 * 2 ** 0.5; R[i:i + n] += sig[:n] * (1 + pan) / 2 * 2 ** 0.5

for b in range(int(DUR / BAR) + 1):
    ch, start = CHORDS[b % 4], b * BAR
    n = int((BAR + 1.0) * SR); t = np.arange(n) / SR
    env = np.minimum(t / 0.8, 1) * np.minimum(1, np.maximum(0, (BAR + 1.0 - t) / 1.0))  # slow attack, crossfade tail
    pad = sum(sum(np.sin(2 * np.pi * hz(m) * k * (1 + d) * t) / k ** 2 for k in (1, 2, 3) for d in (-0.0015, 0.0015)) for m in ch)
    add(0.06 * env * pad, start, pan=0)
    bass = np.sin(2 * np.pi * hz(ch[0] - 12) * t) * np.exp(-t * 1.2) * np.minimum(t / 0.02, 1)
    add(0.12 * bass, start)
    arp = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[1] + 24]
    for j in range(8):  # eighth-note bells
        m = arp[j % 4]; tn = np.arange(int(1.6 * SR)) / SR
        bell = (np.sin(2 * np.pi * hz(m) * tn) + 0.35 * np.sin(2 * np.pi * hz(m) * 2.01 * tn) * np.exp(-tn * 4)) * np.exp(-tn * 3.2) * np.minimum(tn / 0.004, 1)
        add(0.09 * (0.7 + 0.3 * rng.random()) * bell, start + j * BEAT / 2, pan=0.35 if j % 2 else -0.35)

ir = rng.standard_normal(int(1.8 * SR)) * np.exp(-np.arange(int(1.8 * SR)) / SR * 3.0)  # simple reverb tail
def verb(x):
    N = 1 << int(np.ceil(np.log2(len(x) + len(ir))))
    return np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(ir, N), N)[:len(x)]
L, R = L + 0.012 * verb(L), R + 0.012 * verb(R)
fade = np.minimum(1, np.minimum(t_all / 1.5, (DUR - t_all) / 2.5)).clip(0)
st = np.stack([L * fade, R * fade], 1); st /= np.abs(st).max() / 0.89
assert np.isfinite(st).all()
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype('<i2').tobytes())
