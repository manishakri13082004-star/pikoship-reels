"""Check that the picture keeps moving: median frame change and the share of near-still moments, ignoring the
caption band. PASS needs median >= 3 and still <= 5 %, and no 2-second window below 0.8.
    python qc_motion.py out/final.mp4"""
import sys, subprocess, numpy as np
f = sys.argv[1]; Wd, Ht = 270, 480
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vf', f'fps=10,scale={Wd}:{Ht},format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
v = np.frombuffer(raw, np.uint8).reshape(-1, Ht, Wd).astype(np.float32)
d = np.abs(np.diff(v[:, 200:, :], axis=0)).mean((1, 2)); win = [d[i:i + 20].mean() for i in range(0, max(1, len(d) - 20), 20)]
med, still, low = float(np.median(d)), float((d < 0.35).mean() * 100), [round(i * 2.0, 1) for i, x in enumerate(win) if x < 0.8]
ok = med >= 3 and still <= 5 and not low
print(f'median {med:.2f}  still {still:.1f}%  slow 2-s windows at {low or "none"} s  ->  {"PASS" if ok else "CHECK"}')
