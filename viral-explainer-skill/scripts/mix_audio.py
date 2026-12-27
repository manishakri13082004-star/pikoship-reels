"""Sound for the reel: voice on top, continuous music ducked under it, a few sound effects on key beats, loudness
-14 LUFS, then mux with the silent video and (optionally) speed the whole thing up.
    python mix_audio.py --dir project --video out/silent.mp4 --music track.mp3 --speed 1.12 --out final.mp4
    --music auto   makes a soft royalty-free pad in code (mood from --mood: dark | curious | bright)
Sound effects come from the plan's "sfx" list: [{"t": 4.1, "name": "boom_low", "gain": 0.3}, ...] using the files in
assets/sfx (boom_low, boom_impact, whoosh_soft, swoosh_light, ding_bell, riser_clean) or a path."""
import argparse, json, subprocess, math
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent.parent; SR = 44100
ap = argparse.ArgumentParser(); ap.add_argument('--dir', required=True); ap.add_argument('--video', default='out/silent.mp4')
ap.add_argument('--voice', default='voice.wav', help="voice file, or 'none' for music only"); ap.add_argument('--music', default='auto'); ap.add_argument('--mood', default='curious')
ap.add_argument('--plan', default='plan.json'); ap.add_argument('--music_db', type=float, default=-17, help='music level under the voice, dB')
ap.add_argument('--speed', type=float, default=1.0); ap.add_argument('--out', default='final.mp4'); a = ap.parse_args()
D = Path(a.dir)


def load(p, sr=SR):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(p), '-f', 'f32le', '-ac', '2', '-ar', str(sr), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)


def rms(x): return float(np.sqrt(np.mean(x ** 2)) + 1e-12)


NOTES = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
PROGS = {'dark': ['Am', 'F', 'Dm', 'E'], 'curious': ['Am', 'F', 'C', 'G'], 'bright': ['C', 'G', 'Am', 'F']}


def chord_freqs(name, octave=3):
    root = NOTES[name[0]]; minor = name.endswith('m'); ints = [0, 3 if minor else 4, 7]
    return [440 * 2 ** ((root + i + 12 * (octave - 4) - 9) / 12) for i in ints]


def make_music(n, mood):
    """soft pad + gentle arpeggio + light pulse at 84 bpm, 2 bars per chord"""
    t = np.arange(n) / SR; out = np.zeros(n); bar = 4 * 60 / 84; prog = PROGS.get(mood, PROGS['curious'])
    for i in range(int(n / SR / (2 * bar)) + 1):
        c = prog[i % len(prog)]; s0 = int(i * 2 * bar * SR); s1 = min(n, int((i + 1) * 2 * bar * SR))
        if s0 >= n: break
        tt = t[s0:s1] - t[s0]; env = np.minimum(1, tt / 0.8) * np.minimum(1, (tt[-1] - tt + 1e-3) / 0.8)
        for f in chord_freqs(c, 3):
            out[s0:s1] += env * (np.sin(2 * math.pi * f * tt) + 0.5 * np.sin(2 * math.pi * f * 1.003 * tt)) * 0.12
        arp = chord_freqs(c, 5); step = bar / 8
        for k in range(int((s1 - s0) / SR / step)):
            a0 = s0 + int(k * step * SR); a1 = min(n, a0 + int(0.6 * SR)); f = arp[k % 3]
            ta = t[a0:a1] - t[a0]; out[a0:a1] += np.sin(2 * math.pi * f * ta) * np.exp(-ta * 6) * 0.06
        for k in range(int((s1 - s0) / SR / (bar / 4))):
            b0 = s0 + int(k * bar / 4 * SR); b1 = min(n, b0 + int(0.25 * SR)); tb = t[b0:b1] - t[b0]
            out[b0:b1] += np.sin(2 * math.pi * 55 * tb * (1 - tb)) * np.exp(-tb * 18) * 0.10
    k = int(0.004 * SR); out = np.convolve(out, np.ones(k) / k, mode='same')   # soften the highs
    return np.column_stack([out, np.roll(out, int(0.012 * SR))])


if a.voice == 'none':   # music-only (a demo or an intro without narration)
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(D / a.video)], capture_output=True, text=True).stdout)
    voice = np.zeros((int(dur * SR), 2)); VOICELESS = True
else:
    voice = load(D / a.voice); VOICELESS = False
N = len(voice) + int(1.0 * SR)
voice = np.vstack([voice, np.zeros((N - len(voice), 2))])
music = make_music(N, a.mood) if a.music == 'auto' else load(a.music)
if len(music) < N: music = np.tile(music, (int(N / len(music)) + 1, 1))
music = music[:N]; music *= (0.12 if VOICELESS else rms(voice[voice[:, 0] != 0]) * 10 ** (a.music_db / 20)) / rms(music)
if not VOICELESS:
    env = np.convolve(np.abs(voice[:, 0]), np.ones(int(0.12 * SR)) / int(0.12 * SR), mode='same')
    env = np.clip(env / (np.percentile(env[env > 1e-4], 70) + 1e-9), 0, 1); k = int(0.25 * SR); env = np.convolve(env, np.ones(k) / k, mode='same')
if not VOICELESS: music *= (1 - 0.35 * env)[:, None]
sfx = np.zeros((N, 2)); plan = D / a.plan
for s in (json.load(open(plan, encoding='utf-8')).get('sfx', []) if plan.exists() else []):
    p = Path(s['name']) if '/' in s['name'] else ROOT / 'assets' / 'sfx' / f"{s['name']}.mp3"
    x = load(p); x = x[:int(s.get('max_len', 1.5) * SR)]; f = int(s.get('fade_out', 0.4) * SR)
    if f and len(x) > f: x[-f:] *= np.linspace(1, 0, f)[:, None]
    i0 = int(s['t'] * SR); i1 = min(N, i0 + len(x))
    if i0 < N: sfx[i0:i1] += x[:i1 - i0] * s.get('gain', 0.3) * (0.5 if VOICELESS else np.abs(voice).max()) / (np.abs(x).max() + 1e-9)
mix = voice + music + sfx * 0.85
L = int(1.2 * SR); mix[-L:] *= np.linspace(1, 0, L)[:, None]
mix = np.tanh(mix / (np.abs(mix).max() * 0.98) * 1.1) * 0.92
pcm = (np.clip(mix, -1, 1) * 32767).astype('<i2').tobytes()
tmp = D / 'mix.wav'
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9,alimiter=limit=0.84:level=false', '-ar', str(SR), str(tmp)], input=pcm, check=True)
vf = ['-filter_complex', f'[0:v]setpts=PTS/{a.speed},fps=30[v];[1:a]atempo={a.speed}[a]', '-map', '[v]', '-map', '[a]'] if a.speed != 1 else ['-map', '0:v', '-map', '1:a']
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(D / a.video), '-i', str(tmp), *vf, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19',
                '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', str(D / a.out)], check=True)
print('->', D / a.out)
