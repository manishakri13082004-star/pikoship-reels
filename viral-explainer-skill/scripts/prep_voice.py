"""Prepare a voice-over: cut long silent pauses (keeps short natural gaps), speed it up, normalise it, and keep an
untrimmed copy at the same tempo for word alignment plus the exact time map between the two.
    python prep_voice.py --in voiceover.mp3 --dir project --tempo 1.15
-> project/voice.wav (final), project/align/voice.wav (for align_words.py), project/timemap.json"""
import argparse, re, json, subprocess, wave
from pathlib import Path
import numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('--in', dest='src', required=True); ap.add_argument('--dir', required=True)
ap.add_argument('--tempo', type=float, default=1.15, help='speed-up of the voice (1.10-1.20 keeps it natural)')
ap.add_argument('--short', type=float, default=0.12, help='longest pause kept inside a sentence (s)')
ap.add_argument('--long', type=float, default=0.20, help='longest pause kept between sentences (s)')
a = ap.parse_args(); D = Path(a.dir); (D / 'align').mkdir(parents=True, exist_ok=True); SR = 24000
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', a.src, '-ac', '1', '-ar', str(SR), str(D / 'raw.wav')], check=True)
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(D / 'raw.wav'), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
x = np.frombuffer(raw, np.float32).copy()
log = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(D / 'raw.wav'), '-af', 'silencedetect=noise=-38dB:d=0.15', '-f', 'null', '-'], capture_output=True, text=True).stderr
st = [float(v) for v in re.findall(r'silence_start: ([\d.]+)', log)]; en = [float(v) for v in re.findall(r'silence_end: ([\d.]+)', log)]
cuts, out, pos = [], [], 0
for s, e in zip(st, en):
    if s <= 0.05 or e >= len(x) / SR - 0.05: continue
    cap = a.long if e - s > 0.34 else a.short
    if e - s <= cap: continue
    ia, ib = int((s + cap / 2) * SR), int((e - cap / 2) * SR); cuts.append((ia / SR, ib / SR)); out.append(x[pos:ia]); pos = ib
out.append(x[pos:]); fd = int(0.01 * SR); y = out[0].copy()
for seg in out[1:]:
    seg = seg.copy(); y[-fd:] *= np.linspace(1, 0, fd); seg[:fd] *= np.linspace(0, 1, fd); y = np.concatenate([y, seg])
nz = np.nonzero(np.abs(y) > 0.01)[0]; lead = max(0, nz[0] - int(0.05 * SR)); y = y[lead: nz[-1] + int(0.2 * SR)]
with wave.open(str(D / 'trim.wav'), 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
af = f'atempo={a.tempo},loudnorm=I=-16:TP=-1.5:LRA=7'
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(D / 'trim.wav'), '-af', af, '-ar', '48000', str(D / 'voice.wav')], check=True)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(D / 'raw.wav'), '-af', f'atempo={a.tempo}', str(D / 'align' / 'voice.wav')], check=True)
json.dump(dict(tempo=a.tempo, lead=lead / SR, cuts=cuts), open(D / 'timemap.json', 'w'))
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(D / 'voice.wav')], capture_output=True, text=True).stdout)
print(f'{len(cuts)} pauses cut, {sum(b - a_ for a_, b in cuts):.1f} s removed: {len(x)/SR:.2f} s -> {dur:.2f} s at tempo {a.tempo}')
print(f'next: put the exact spoken script in {D}/align/script.txt (one paragraph per line; write numbers as words), then')
print(f'      python align_words.py --dir {D}/align   and   python map_words.py --dir {D}')
