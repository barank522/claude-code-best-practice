# Clones the narrator from ref.wav and voices each script line (Chatterbox Multilingual, MIT). Writes out/<id>.wav + durations.json.
import json, sys, os, torch, torchaudio
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
script, ref, out = sys.argv[1], sys.argv[2], sys.argv[3]
only = set(sys.argv[4].split(',')) if len(sys.argv) > 4 else None
os.makedirs(out, exist_ok=True); torch.manual_seed(1)
model = ChatterboxMultilingualTTS.from_pretrained(device='cpu')
durs = json.load(open(f'{out}/durations.json')) if os.path.exists(f'{out}/durations.json') else {}
for s in json.load(open(script)):
    if only and s['id'] not in only: continue
    wav = model.generate(s['text'], language_id='tr', audio_prompt_path=ref, exaggeration=0.55, cfg_weight=0.5, temperature=0.7)
    torchaudio.save(f"{out}/{s['id']}.wav", wav, model.sr)
    durs[s['id']] = round(wav.shape[-1] / model.sr, 2)
    print(s['id'], durs[s['id']], 'window', round(s['end'] - s['start'], 2), flush=True)
json.dump(durs, open(f'{out}/durations.json', 'w'), indent=1)
