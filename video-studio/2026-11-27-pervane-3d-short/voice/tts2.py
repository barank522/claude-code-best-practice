# Expressive TTS: per sentence, N takes with different seeds; keeps the take Whisper reads back correctly with the liveliest pitch.
# Usage: tts2.py script.json ref.wav outdir ids(comma) [takes]
import json, os, re, sys, unicodedata
import numpy as np, torch, torchaudio
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
from faster_whisper import WhisperModel
script, ref, out, ids = sys.argv[1], sys.argv[2], sys.argv[3], set(sys.argv[4].split(','))
TAKES = int(sys.argv[5]) if len(sys.argv) > 5 else 3
torch.set_num_threads(2); os.makedirs(out, exist_ok=True)
tts = ChatterboxMultilingualTTS.from_pretrained(device='cpu'); asr = WhisperModel('small', device='cpu', compute_type='int8', cpu_threads=2)
norm = lambda t: re.sub(r'[^a-zçğıöşü0-9 ]', '', unicodedata.normalize('NFC', t.lower().replace('İ', 'i').replace('I', 'ı'))).split()
def cer(a, b):  # character error rate: tolerant of ASR spelling slips like gemiyi/gemiği
    import difflib; a, b = ''.join(norm(a)), ''.join(norm(b)); return 1 - difflib.SequenceMatcher(None, a, b).ratio()
def wer(ref_t, hyp_t):
    r, h = norm(ref_t), norm(hyp_t); d = np.arange(len(h) + 1)
    for i in range(1, len(r) + 1):
        prev, d[0] = d[0], i
        for j in range(1, len(h) + 1): prev, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, prev + (r[i - 1] != h[j - 1]))
    return d[-1] / max(1, len(r))
def _active(w, sr):  # sample index range above -45 dBFS
    a = (w[0].abs() > 10 ** (-45 / 20)).nonzero()
    return (int(a[0]), int(a[-1])) if len(a) else (0, w.shape[1])
def trim(w, sr): s, e = _active(w, sr); return (e - s) / sr
def speech_end(w, sr): return (_active(w, sr)[1] + int(0.05 * sr)) / sr
def pitch_std(w, sr):  # semitone spread of voiced frames = how lively the delivery is
    f = torchaudio.functional.detect_pitch_frequency(w, sr, freq_low=70, freq_high=400)[0].numpy(); f = f[(f > 70) & (f < 400)]
    return float(np.std(12 * np.log2(f / np.median(f)))) if len(f) > 20 else 0.0
for line in json.load(open(script)):
    if line['id'] not in ids: continue
    sents = re.findall(r'[^.!?…]+[.!?…]*', line.get('tts', line['text'])); parts = []
    win = (line['end'] - line['start']) * 1.12 - 0.3 * (len(sents) - 1); total = sum(len(x) for x in sents)
    for si, sent in enumerate(sents):
        sent = sent.strip(); best = None
        for k in range(TAKES):
            torch.manual_seed(100 * si + k + 7)
            w = tts.generate(sent, language_id='tr', audio_prompt_path=ref, exaggeration=0.75, cfg_weight=0.5, temperature=0.8)
            tmp = f'{out}/_t.wav'; torchaudio.save(tmp, w, tts.sr)
            hyp = ' '.join(s.text for s in asr.transcribe(tmp, language='tr', beam_size=5)[0])
            speech = trim(w, tts.sr)
            share = win * len(sent) / total; c = cer(sent, hyp); over = speech > share * 1.15
            score = (c > 0.12, speech > share * 1.6, over, round(c, 2), -min(pitch_std(w, tts.sr), 4.5), speech)  # readable, no stray gaps, fits, accurate, lively
            torchaudio.save(f"{out}/{line['id']}_s{si}_t{k}.wav", w, tts.sr)
            print(f"{line['id']} s{si} take{k} cer={c:.2f} over={over} dur={speech:.2f} pitch={-score[4]:.2f} | {hyp}", flush=True)
            if best is None or score < best[0]: best = (score, w[:, :int(speech_end(w, tts.sr) * tts.sr)])
        gap = torch.zeros(1, int(tts.sr * (0.3 if sent[-1] in '.?!' else 0.15)))
        parts += [best[1], gap]
    torchaudio.save(f"{out}/{line['id']}.wav", torch.cat(parts[:-1], 1), tts.sr); print('DONE', line['id'], flush=True)
