# Fits each voiced line into its time window, aligns words with Whisper, writes voice.wav (full timeline) + timing.json.
import json, subprocess, sys, os
from faster_whisper import WhisperModel
D = os.path.dirname(os.path.abspath(__file__))
script = json.load(open(f'{D}/script.json')); src = os.environ.get('FIT_SRC', f'{D}/../voice/out'); tmp = f'{D}/fit'; os.makedirs(tmp, exist_ok=True)
MAX_TEMPO = 1.15  # above this the voice sounds rushed; shorten the text instead
dur = lambda f: float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))
ff = lambda *a: subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)
model = WhisperModel('small', device='cpu', compute_type='int8')
timing, inputs, delays, problems = {}, [], [], []
for s in script:
    a, b = f"{tmp}/{s['id']}_a.wav", f"{tmp}/{s['id']}.wav"
    # trim edges, shorten long internal pauses to 0.25 s
    ff('-i', f"{src}/{s['id']}.wav", '-af', 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,'
       'silenceremove=stop_periods=-1:stop_duration=0.5:stop_threshold=-45dB,'
       'highpass=f=70,acompressor=threshold=-21dB:ratio=2.5:attack=8:release=120:makeup=2,equalizer=f=3200:t=q:w=1.2:g=1.5,aecho=0.8:0.85:18|29:0.07|0.05', '-ar', '44100', '-ac', '1', a)
    win = s['end'] - s['start']; tempo = max(1.0, dur(a) / win)
    if tempo > MAX_TEMPO: problems.append(f"{s['id']}: needs x{tempo:.2f} (> {MAX_TEMPO}), shorten text"); tempo = MAX_TEMPO
    ff('-i', a, '-af', f'atempo={tempo:.4f}', b)
    words = [w for seg in model.transcribe(b, language='tr', word_timestamps=True)[0] for w in seg.words]
    timing[s['id']] = {'start': s['start'], 'dur': round(dur(b), 3), 'tempo': round(tempo, 3),
                       'heard': ''.join(w.word for w in words).strip(), 'words': [[w.word.strip(), round(w.start, 3)] for w in words]}
    inputs += ['-i', b]; delays.append(int(s['start'] * 1000))
    print(s['id'], 'dur', timing[s['id']]['dur'], 'win', round(win, 2), 'tempo', round(tempo, 2), '|', timing[s['id']]['heard'], flush=True)
n = len(delays)
graph = ';'.join(f'[{i}]adelay={d}|{d}[d{i}]' for i, d in enumerate(delays)) + ';' + ''.join(f'[d{i}]' for i in range(n)) + f'amix=inputs={n}:normalize=0,apad=whole_dur=47.934,atrim=0:47.934,loudnorm=I=-16:TP=-1.5:LRA=11[v]'
ff(*inputs, '-filter_complex', graph, '-map', '[v]', '-ar', '44100', '-ac', '2', f'{D}/voice.wav')
json.dump(timing, open(f'{D}/timing.json', 'w'), ensure_ascii=False, indent=1)
print('PROBLEMS:', problems or 'none')
