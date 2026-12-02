"""Score + SFX + voice mix for a Pikoship reel.

    python compose.py --dir <project>          (reads <project>/sound.json, voice.wav, timeline_beats.js, reel/titles.json)
    -> <project>/mix.wav  (stereo 48 kHz, not yet loudness-normalised; mux.py does -14 LUFS)

sound.json:
{
  "duration": 60.8,
  "sections": [                       # music beds, back to back
    {"type": "curious", "start": 0,     "end": 44.75, "prog": ["Am","F","C","G"]},
    {"type": "dark",    "start": 44.75, "end": 52.3,  "prog": ["Dm","E","Am","E"]},
    {"type": "calm",    "start": 52.3,  "end": 61.2,  "prog": ["C","G","Am","F"]}
  ],
  "accents": [                        # hand-placed sounds the timeline parser can't see
    {"t": 0.0, "sfx": "boom_impact", "gain": 0.45, "max_len": 1.8},
    {"t": 0.0, "sample": "timpani.A1", "gain": 0.25},
    {"riser": "riser_clean", "end": 26.6, "len": 2.0, "gain": 0.26},
    {"t": 57.4, "sfx": "metal_click", "gain": 0.45, "max_len": 0.5},
    {"t": 57.52, "sfx": "ding_bell", "gain": 0.38}
  ]
}
Bed types: "dark" (low strings + contrabass + taiko heartbeat: problem / danger / twist), "curious" (piano arpeggio + pizzicato:
explaining), "calm" (piano lo-fi: fix, verdict, debate, end). Chords available: dark Am F Dm E; curious/calm C G Am F.
Every drop/shake/pop/draw/arr/slideUp/slideIn/cut in timeline_beats.js gets an SFX automatically (numeric times only:
times computed in a JS loop must be added as accents). Pink/red titles get a low boom on line 2.
Music: FluidR3_GM samples (CC BY 3.0, assets/samples). SFX: code-made (assets/sfx, from the mm-reels skill).
"""
import argparse, subprocess, functools, wave, math, re, json
from pathlib import Path
import numpy as np
from pedalboard import Pedalboard, Reverb, HighpassFilter, LowpassFilter, Compressor

KIT = Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser(); ap.add_argument('--dir', required=True); args = ap.parse_args()
P = Path(args.dir); CFG = json.load(open(P / 'sound.json'))
SR = 48000; DUR = float(CFG['duration']); N = int(SR * DUR) + SR * 2
RAW = KIT / 'assets/samples'; SKSFX = KIT / 'assets/sfx'


def ffload(path, ch=2):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', str(path), '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, ch).astype(np.float64)


def _trimnorm(x):
    e = np.abs(x).max(axis=1); i = int(np.argmax(e > e.max() * 0.02)); x = x[max(0, i - 48):]
    return x / (np.abs(x).max() + 1e-9)


@functools.lru_cache(maxsize=None)
def S(name): return _trimnorm(ffload(RAW / f'{name}.mp3'))          # FluidR3 note, e.g. 'acoustic_grand_piano.C5'


@functools.lru_cache(maxsize=None)
def K(name): return _trimnorm(ffload(SKSFX / f'{name}.mp3'))         # code-made sfx, e.g. 'boom_impact'


def place(bus, x, t, gain=1.0, pan=0.0, fade_out=None, max_len=None):
    if max_len: x = x[:int(max_len * SR)]
    x = x.copy()
    if fade_out:
        L = min(len(x), int(fade_out * SR)); x[-L:] *= np.linspace(1, 0, L)[:, None]
    i0 = int(t * SR)
    if i0 < 0: x = x[-i0:]; i0 = 0
    L = min(len(x), N - i0)
    if L <= 0: return
    a = (pan + 1) * math.pi / 4; gl, gr = math.cos(a), math.sin(a)
    bus[i0:i0 + L, 0] += x[:L, 0] * gain * gl * 1.414
    bus[i0:i0 + L, 1] += x[:L, 1] * gain * gr * 1.414


def sustain(name, dur, ls=1.0, le=3.0, xf=0.45, rel=1.2, atk=0.0):
    x = S(name); le = min(le, len(x) / SR - 0.05)
    a, b = int(ls * SR), int(le * SR); X = int(xf * SR)
    out = x[:b].copy(); seg = x[a:b]; total = int((dur + rel) * SR)
    while len(out) < total:
        ramp = np.linspace(0, 1, X)[:, None]
        out = np.concatenate([out[:-X], out[-X:] * (1 - ramp) + seg[:X] * ramp, seg[X:]])
    out = out[:total]
    R = int(rel * SR); out[-R:] *= np.linspace(1, 0, R)[:, None] ** 1.5
    if atk > 0:
        A = int(atk * SR); out[:A] *= np.linspace(0, 1, A)[:, None]
    return out


DCH = {'Am': ['A2', 'E3', 'A3', 'C4'], 'F': ['F2', 'C3', 'F3', 'A3'], 'Dm': ['D3', 'F3', 'A3', 'D4'], 'E': ['E2', 'E3', 'B3', 'E4']}
DBASS = {'Am': 'A1', 'F': 'F1', 'Dm': 'D2', 'E': 'E1'}
DCEL = {'Am': 'A2', 'F': 'F2', 'Dm': None, 'E': 'E2'}
CCH = {'C': ['C5', 'E5', 'G5', 'E5'], 'G': ['B4', 'D5', 'G5', 'D5'], 'Am': ['A4', 'C5', 'E5', 'C5'], 'F': ['A4', 'C5', 'F5', 'C5']}
CPAD = {'C': ['C3', 'G3', 'E4'], 'G': ['G2', 'D4', 'B3'], 'Am': ['A2', 'E3', 'C4'], 'F': ['F2', 'C4', 'A3']}
CBASS = {'C': ('cello', 'C3'), 'G': ('contrabass', 'G1'), 'Am': ('contrabass', 'A1'), 'F': ('contrabass', 'F1')}
PIZ = {'C': ['C4', 'G3', 'E4', 'G3'], 'G': ['B3', 'D4', 'G3', 'D4'], 'Am': ['A3', 'E4', 'C4', 'E4'], 'F': ['F3', 'C4', 'A3', 'C4']}
CB = 2.4  # calm chord = 8 eighths at 100 bpm


def calm_bed(bus, t0, t1, prog, pizz=False, piano=0.32):
    t = t0; i = 0
    while t < t1:
        ch = prog[i % len(prog)]
        for k, n in enumerate(CPAD[ch]):
            place(bus, sustain(f'string_ensemble_1.{n}', CB + 0.3, rel=0.8, atk=0.15), t, 0.2, pan=[-0.4, 0.4, 0.0][k])
        inst, bn = CBASS[ch]; place(bus, sustain(f'{inst}.{bn}', CB, rel=0.5), t, 0.3)
        for j in range(8):
            place(bus, S(f'acoustic_grand_piano.{CCH[ch][j % 4]}'), t + j * CB / 8 + (0.012 if j % 2 else 0), piano * (1.0 if j % 4 == 0 else 0.7), pan=0.25, max_len=1.2, fade_out=0.5)
            if pizz and j % 2 == 0:
                try: place(bus, S(f'pizzicato_strings.{PIZ[ch][(j // 2) % 4]}'), t + j * CB / 8, 0.16, pan=-0.3, max_len=0.5, fade_out=0.2)
                except Exception: pass
        place(bus, S('taiko_drum.E3'), t, 0.16, max_len=0.35, fade_out=0.15)
        place(bus, S('taiko_drum.E3'), t + CB / 2, 0.12, max_len=0.35, fade_out=0.15)
        place(bus, S('woodblock.C5'), t + CB / 4, 0.05, max_len=0.2, fade_out=0.08, pan=0.3)
        place(bus, S('woodblock.C5'), t + 3 * CB / 4, 0.05, max_len=0.2, fade_out=0.08, pan=0.3)
        t += CB; i += 1


def dark_bed(bus, t0, t1, prog, bar=2.0):
    t = t0; i = 0
    while t < t1:
        ch = prog[i % len(prog)]
        for k, n in enumerate(DCH[ch]):
            place(bus, sustain(f'string_ensemble_1.{n}', bar + 0.4, rel=0.8, atk=0.06), t, 0.5 * (1.2 if k == 0 else 1.0), pan=[-0.5, 0.4, -0.2, 0.3][k])
        place(bus, sustain(f'contrabass.{DBASS[ch]}', bar + 0.3, rel=0.6), t, 0.45)
        if DCEL[ch]: place(bus, sustain(f'cello.{DCEL[ch]}', bar + 0.3, rel=0.6), t, 0.3, pan=-0.3)
        for hb in (0.0, bar / 2):
            place(bus, S('taiko_drum.C3'), t + hb, 0.22, max_len=0.5, fade_out=0.2)
            place(bus, S('taiko_drum.C3'), t + hb + 0.2, 0.13, max_len=0.5, fade_out=0.2)
        t += bar; i += 1


def window(bus, t0, t1, fin=0.1, fout=0.4):
    a, b = int(t0 * SR), min(int(t1 * SR), len(bus))
    bus[:a] = 0; bus[b:] = 0
    A = max(1, int(fin * SR)); bus[a:a + A] *= np.linspace(0, 1, A)[:, None]
    B = max(1, int(fout * SR)); bus[b - B:b] *= np.linspace(1, 0, B)[:, None] ** 1.3


# ---------------- music beds
voice = np.zeros(N); v = ffload(P / 'voice.wav', 1)[:, 0]; voice[:len(v)] = v[:N]
vr = float(np.sqrt(np.mean(voice[np.abs(voice) > 0.01] ** 2)))
fx_dark = Pedalboard([HighpassFilter(45), LowpassFilter(7000), Reverb(room_size=0.7, damping=0.5, wet_level=0.25, dry_level=0.85, width=1.0),
                      Compressor(threshold_db=-18, ratio=2.5, attack_ms=20, release_ms=250)])
fx_calm = Pedalboard([HighpassFilter(70), LowpassFilter(5500), Reverb(room_size=0.45, damping=0.55, wet_level=0.18, dry_level=0.9, width=1.0),
                      Compressor(threshold_db=-18, ratio=2.5, attack_ms=20, release_ms=250)])
music_dark = np.zeros((N, 2)); music_calm = np.zeros((N, 2))
for sec in CFG['sections']:
    t0, t1, kind = float(sec['start']), float(sec['end']), sec['type']
    bus = np.zeros((N, 2))
    if kind == 'dark': dark_bed(bus, t0, t1 + 0.5, sec.get('prog', ['Am', 'F', 'Dm', 'E']))
    else: calm_bed(bus, t0, t1 + 0.5, sec.get('prog', ['C', 'G', 'Am', 'F']), pizz=(kind == 'curious'), piano=0.28 if kind == 'curious' else 0.32)
    window(bus, t0, t1, 0.02 if t0 == 0 else 0.1, 0.45)
    fx = fx_dark if kind == 'dark' else fx_calm
    bus = fx(bus.T.astype(np.float32), SR).T.astype(np.float64)
    a, b = int((t0 + 0.5) * SR), int(max(t0 + 1.0, t1 - 0.5) * SR)
    r = float(np.sqrt(np.mean(bus[a:b] ** 2))) + 1e-12
    bus *= vr * (0.22 if kind == 'dark' else 0.24) / r
    if kind == 'dark': music_dark += bus
    else: music_calm += bus

# ---------------- SFX from the timeline
sfx = np.zeros((N, 2))
src = (P / 'timeline_beats.js').read_text()


def args_of(s):
    out, depth, cur = [], 0, ''
    for c in s:
        if c in '[({': depth += 1
        if c in '])}': depth -= 1
        if c == ',' and depth == 0: out.append(cur.strip()); cur = ''
        else: cur += c
    if cur.strip(): out.append(cur.strip())
    return out


def num(x):
    try: return float(eval(x, {}, {}))
    except Exception: return None


ev = []
for line in src.splitlines():
    if line.lstrip().startswith('function'): continue
    for m in re.finditer(r'\b(cut|drop|shake|pop|draw|arr|slideUp|slideIn)\(([^;]*?)\)\s*;', line):
        f, a = m.group(1), args_of(m.group(2))
        if f == 'cut': ev.append((num(a[2]), 'cut', a[3].strip('"'), None))
        elif f == 'shake': ev.append((num(a[1]), 'shake', a[0], num(a[2])))
        elif f == 'drop': ev.append(((num(a[1]) + 0.45) if num(a[1]) is not None else None, 'land', a[0], None))
        elif f == 'pop': ev.append((num(a[1]), 'pop', a[0], None))
        elif f in ('draw', 'arr'): ev.append((num(a[1]), 'draw', a[0], num(a[2]) if len(a) > 2 else 0.35))
        else: ev.append((num(a[1]), 'slide', a[0], None))
ev = sorted(e for e in ev if e[0] is not None)
shakes = [e[0] for e in ev if e[1] == 'shake']
for t0, kind, sel, x in ev:
    sel = sel.strip('"')
    if kind == 'cut':
        if sel == 'tilt': place(sfx, K('whoosh_soft'), t0 - 0.08, 0.42)
        else: place(sfx, K('swoosh_light'), t0 - 0.05, 0.45)
    elif kind == 'shake':
        place(sfx, K('boom_impact'), t0, 0.5 if (x or 0) >= 9 else 0.34, max_len=1.2, fade_out=0.5)
    elif kind == 'land':
        if any(abs(t0 - s) < 0.12 for s in shakes): continue
        if re.match(r'#c\d', sel) or 'coin' in sel: place(sfx, K('metal_click'), t0, 0.42, max_len=0.6, fade_out=0.2)
        else: place(sfx, K('boom_low'), t0, 0.32, max_len=1.0, fade_out=0.4)
    elif kind == 'pop':
        place(sfx, K('metal_click'), t0, 0.2, max_len=0.35, fade_out=0.15, pan=0.15)
    elif kind == 'draw':
        if sel.startswith('#tk'): place(sfx, K('ding_bell'), t0 + (x or 0.3), 0.34, fade_out=0.6)   # ticks ding
        else: place(sfx, K('swoosh_light'), t0, 0.22, max_len=0.6, fade_out=0.25)
    elif kind == 'slide':
        place(sfx, K('swoosh_light'), t0, 0.3, max_len=0.8, fade_out=0.3)
tj = P / 'reel/titles.json'
if tj.exists():
    for tid, l1, l2, col, tin, tl2, tout, inst in json.load(open(tj)):
        if col in ('pink',) and tl2 and float(tl2) > 0.5:
            place(sfx, K('boom_low'), float(tl2), 0.3, max_len=1.2, fade_out=0.5)
for a in CFG.get('accents', []):
    if 'riser' in a:
        L = float(a.get('len', 2.0)); place(sfx, K(a['riser'])[:int(L * SR)], float(a['end']) - L, a.get('gain', 0.25), fade_out=0.1)
    else:
        x = K(a['sfx']) if 'sfx' in a else S(a['sample'])
        place(sfx, x, float(a['t']), a.get('gain', 0.3), pan=a.get('pan', 0.0), fade_out=a.get('fade_out', 0.4), max_len=a.get('max_len'))
print(len(ev), 'timeline events +', len(CFG.get('accents', [])), 'accents')

# ---------------- mix
X = Pedalboard([HighpassFilter(35), Reverb(room_size=0.35, damping=0.5, wet_level=0.1, dry_level=0.95, width=1.0)])(sfx.T.astype(np.float32), SR).T.astype(np.float64)
X *= np.abs(voice).max() * 0.6
env = np.convolve(np.abs(voice), np.ones(int(0.12 * SR)) / int(0.12 * SR), mode='same')
env = np.clip(env / (np.percentile(env[env > 1e-4], 70) + 1e-9), 0, 1)
k = int(0.25 * SR); env = np.convolve(env, np.ones(k) / k, mode='same')
M = music_dark * (1 - 0.35 * env)[:, None] + music_calm * (1 - 0.55 * env)[:, None]     # ducking under the voice
mix = (np.column_stack([voice, voice]) + M + X)[:int(DUR * SR)]
L = int(1.5 * SR); mix[-L:] *= np.linspace(1, 0, L)[:, None] ** 1.2
mix = np.tanh(mix / (np.abs(mix).max() * 0.98) * 1.15) * 0.92
with wave.open(str(P / 'mix.wav'), 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())


def db(x): return 20 * np.log10(np.sqrt(np.mean(np.square(x))) + 1e-9)


print(' t   voice  music  sfx  (dB)   target: music ~13-15 dB under voice, sfx ~3-6 dB under')
for t0 in np.arange(0, DUR - 2, 6.0):
    a, b = int(t0 * SR), int((t0 + 4) * SR)
    print(f'{t0:5.0f} {db(voice[a:b]):6.1f} {db(M[a:b]):6.1f} {db(X[a:b]):6.1f}')
