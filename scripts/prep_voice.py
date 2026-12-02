"""Tighten an AI Studio voice: cap long pauses (0.42 s for >0.6 s gaps, 0.30 s otherwise), speed up a little, loudness -16 LUFS.
    python prep_voice.py --dir <project> [--tempo 1.04]      reads <project>/raw.wav -> writes trim.wav, voice.wav (48 kHz mono)
Use tempo 1.00-1.07: 1.04 for normal AI Studio voices, 1.06-1.07 when the voice came out ~30% too long."""
import argparse, numpy as np, subprocess, re, wave
ap = argparse.ArgumentParser(); ap.add_argument('--dir', required=True); ap.add_argument('--tempo', type=float, default=1.04); args = ap.parse_args()
SR = 24000; OUT = args.dir.rstrip('/'); A = OUT + '/raw.wav'
def load(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()
def save(p, y):
    with wave.open(p, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
x = load(A)
log = subprocess.run(['ffmpeg', '-hide_banner', '-i', A, '-af', 'silencedetect=noise=-38dB:d=0.17', '-f', 'null', '-'], capture_output=True, text=True).stderr
st = [float(v) for v in re.findall(r'silence_start: ([\d.]+)', log)]; en = [float(v) for v in re.findall(r'silence_end: ([\d.]+)', log)]
gaps = [(s, e) for s, e in zip(st, en) if s > 0.05 and e < len(x) / SR - 0.05]
out = []; pos = 0
for s, e in gaps:
    cap = 0.42 if e - s > 0.6 else 0.30
    if e - s <= cap: continue
    ia, ib = int((s + cap / 2) * SR), int((e - cap / 2) * SR); out.append(x[pos:ia]); pos = ib
out.append(x[pos:])
fd = int(0.01 * SR); y = out[0].copy()
for seg in out[1:]:
    seg = seg.copy(); y[-fd:] *= np.linspace(1, 0, fd); seg[:fd] *= np.linspace(0, 1, fd); y = np.concatenate([y, seg])
nz = np.nonzero(np.abs(y) > 0.01)[0]; y = y[max(0, nz[0] - int(0.05 * SR)): nz[-1] + int(0.2 * SR)]
save(OUT + '/trim.wav', y)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', OUT + '/trim.wav', '-af', f'atempo={args.tempo},loudnorm=I=-16:TP=-1.5:LRA=7', '-ar', '48000', OUT + '/voice.wav'], check=True)
d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', OUT + '/voice.wav'], capture_output=True, text=True).stdout)
print(round(len(x) / SR, 2), '->', round(len(y) / SR, 2), '-> tempo', round(d, 3))
