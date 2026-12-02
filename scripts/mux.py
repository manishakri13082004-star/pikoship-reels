"""Loudness (two-pass loudnorm, -14 LUFS, TP -1.0) + mux the rendered silent video with mix.wav.
    python mux.py --dir <project> --out <final.mp4>      reads <project>/out/silent.mp4 and <project>/mix.wav
Re-encodes video at CRF 19 veryfast (the HyperFrames render is ~2-3x bigger than needed)."""
import argparse, json, subprocess, os
ap = argparse.ArgumentParser(); ap.add_argument('--dir', required=True); ap.add_argument('--out', required=True); a = ap.parse_args()
V = os.path.join(a.dir, 'out/silent.mp4'); A = os.path.join(a.dir, 'mix.wav'); OUT = a.out
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', A, '-af', 'loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json', '-f', 'null', '-'],
                   capture_output=True, text=True).stderr
m = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
af = (f"loudnorm=I=-14:TP=-1.0:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
      f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000")
tmp = OUT[:-4] + '.part.mp4'
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', V, '-i', A, '-map', '0:v', '-map', '1:a',
                '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p',
                '-af', af, '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', tmp], check=True)
os.replace(tmp, OUT)
print('measured', m['input_i'], 'LUFS ->', OUT)
