# Pervane (9/30) - 3D short

Three.js scenes rendered to PNG frames with Playwright, composed with ffmpeg. Output: 1080x1920, 47.9 s, 30 fps.

## Pipeline

1. `npm install`, then render frames: `node render.cjs <panel|hook|cut> <from> <to> frames/<dir>` (30 fps frame numbers). `panel` = step scenes 119-1211, `hook` = opening 0-119, `cut` = eight full-screen cutaways 150-1241.
2. Voice: `voice/tts.py` (Chatterbox multilingual, cloned from a reference clip) reads `audio/script.json`. `audio/fit.py` fits each line to its window and aligns words with faster-whisper.
3. `audio/music.py` and `audio/sfx.py` synthesize the music bed and sound effects. `audio/captions.py` and `bands.py` draw captions and hook bands.
4. `compose.sh [out.mp4]` mixes everything.

## Not included

`node_modules`, rendered frames, model weights and the reference voice clip (`ref.wav`, cut from the original video). Fonts: Inter (SIL OFL), copy `Inter-Bold.otf` and `Inter-Black.otf` into `fonts/`. The original source video was an upload and is not stored.

The Python venvs used: `voice/cb` (chatterbox-tts 0.1.7, torch 2.6.0 CPU, setuptools<81) and `voice/fw` (faster-whisper).
