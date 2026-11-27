# Synthesizes cutaway sound effects on the video timeline: whoosh at each cut, thud at the bearing impact, pop at the bubble collapse.
import sys, wave
import numpy as np
SR, DUR = 44100, 47.934
CUTS, D = [5, 10, 15, 20, 25, 30, 35, 40], 1.4
out = np.zeros((int(SR * DUR), 2)); rng = np.random.default_rng(5)

def place(sig, t, pan=0.0):
    i = int(t * SR); n = min(len(sig), len(out) - i)
    out[i:i + n, 0] += sig[:n] * (1 - pan); out[i:i + n, 1] += sig[:n] * (1 + pan)

def whoosh(length=0.75, f0=300, f1=2600):
    n = int(length * SR); t = np.arange(n) / SR; x = rng.standard_normal(n)
    fc = f0 + (f1 - f0) * np.sin(np.pi * t / length)  # sweep up then down
    y = np.zeros(n); lp = bp = 0.0; q = 0.35
    for i in range(n):  # state-variable band-pass, time-varying centre
        f = 2 * np.sin(np.pi * fc[i] / SR); hp = x[i] - lp - q * bp; bp += f * hp; lp += f * bp; y[i] = bp
    return y * np.sin(np.pi * t / length) ** 2

def thud():
    t = np.arange(int(0.6 * SR)) / SR
    return np.sin(2 * np.pi * (65 * t - 30 * t * t)) * np.exp(-t * 7) + 0.3 * rng.standard_normal(len(t)) * np.exp(-t * 60)

def pop():
    t = np.arange(int(0.12 * SR)) / SR
    return np.sin(2 * np.pi * (1500 * t - 5000 * t * t)) * np.exp(-t * 45)

for k, c in enumerate(CUTS):
    w = whoosh(); w /= np.abs(w).max(); place(0.55 * w, c - 0.3, pan=0.4 if k % 2 else -0.4)
place(0.9 * thud(), 25 + 0.35)
place(0.6 * pop(), 35 + 0.85)
place(0.6 * pop(), 0.43)  # teaser: bubble collapse flash-forward
assert np.isfinite(out).all()
out /= np.abs(out).max() / 0.5  # peak -6 dBFS
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype('<i2').tobytes())
