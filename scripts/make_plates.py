"""Turn the owner's AI photos (Gemini, usually 572x1024) into reel assets.

    python make_plates.py --dir <project> plate yolk.png yolk.jpg            full-frame 1080x1920 plate (cover crop + unsharp)
    python make_plates.py --dir <project> polaroid bowl.png print_bowl.jpg 286 510 262
                                         square crop centred at (x, y) with half-size r, on a 960x1080 white polaroid
    python make_plates.py --dir <project> egg egg_brown.png [seed]            3D-shaded brown egg cut-out (520x680 RGBA)
Sources are read from <project>/img/, outputs go to <project>/reel/assets/img/.
Plate coordinates: a 572x1024 photo maps to the 1080x1920 plate as X = x*1.8875, Y = y*1.8875 - 6 (use it to place rings).
"""
import argparse
import numpy as np
from pathlib import Path
from PIL import Image, ImageFilter

ap = argparse.ArgumentParser(); ap.add_argument('--dir', required=True); ap.add_argument('cmd'); ap.add_argument('rest', nargs='*')
a = ap.parse_args()
SRC = Path(a.dir) / 'img'; OUT = Path(a.dir) / 'reel/assets/img'; OUT.mkdir(parents=True, exist_ok=True)


def plate(src, out):
    im = Image.open(SRC / src).convert('RGB')
    s = 1920 / im.height
    im = im.resize((round(im.width * s), 1920), Image.LANCZOS)
    if im.width < 1080:
        im = im.resize((1080, round(im.height * 1080 / im.width)), Image.LANCZOS)
    l = (im.width - 1080) // 2; t = (im.height - 1920) // 2
    im = im.crop((l, t, l + 1080, t + 1920)).filter(ImageFilter.UnsharpMask(radius=2.2, percent=70, threshold=2))
    im.save(OUT / out, quality=92); print(out, im.size)


def polaroid(src, out, cx, cy, r):
    im = Image.open(SRC / src).convert('RGB')
    sq = im.crop((cx - r, cy - r, cx + r, cy + r)).resize((900, 900), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
    pol = Image.new('RGB', (960, 1080), (250, 247, 240)); pol.paste(sq, (30, 30)); pol.save(OUT / out, quality=92); print(out)


def egg(out, W=520, H=680, ss=2, seed=3):
    """Surface of revolution (narrower top), Lambert + soft specular + rim, low-frequency mottling and speckles."""
    w, h = W * ss, H * ss
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)
    b = h * 0.48; av = w * 0.46; cy = h * 0.5
    Y = (cy - yy) / b; Yc = np.clip(Y, -1, 1)
    R = av * np.sqrt(np.clip(1 - Yc ** 2, 0, 1)) * (1 - 0.13 * Yc)
    X = xx - w / 2
    inside = (np.abs(Y) <= 1) & (np.abs(X) < R)
    Z = np.sqrt(np.clip(R ** 2 - X ** 2, 0, None))

    def Rf(v):
        v = np.clip(v, -0.9999, 0.9999); return av * np.sqrt(1 - v ** 2) * (1 - 0.13 * v)
    dR = (Rf(Yc + 1e-3) - Rf(Yc - 1e-3)) / 2e-3 / b
    n = np.stack([X, -R * dR, Z], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9
    L = np.array([-0.45, 0.55, 0.70]); L /= np.linalg.norm(L)
    Hh = (L + np.array([0, 0, 1.0])); Hh /= np.linalg.norm(Hh)
    lam = np.clip((n * L).sum(-1), 0, 1); spec = np.clip((n * Hh).sum(-1), 0, 1) ** 22
    rim = (1 - np.clip(n[..., 2], 0, 1)) ** 2.5
    rng = np.random.default_rng(seed)
    nz = rng.normal(size=(h // 24 + 2, w // 24 + 2))
    nz = np.array(Image.fromarray(((nz - nz.min()) / np.ptp(nz) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)) / 255.0
    col = np.array([0.74, 0.50, 0.32])[None, None, :] * (0.92 + 0.16 * nz[..., None])
    rgb = col * (0.30 + 0.78 * lam[..., None]) + 0.22 * spec[..., None] + np.array([0.35, 0.22, 0.12]) * 0.25 * rim[..., None]
    sp = np.zeros((h, w))
    for _ in range(int(w * h / 9000)):
        sp[rng.integers(0, h), rng.integers(0, w)] = rng.uniform(0.15, 0.4)
    sp = np.array(Image.fromarray((sp * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2 * ss))) / 255.0
    rgb = np.clip(rgb * (1 - sp[..., None] * 1.6), 0, 1)
    img = np.dstack([rgb * 255, inside * 255.0]).astype(np.uint8)
    Image.fromarray(img, 'RGBA').resize((W, H), Image.LANCZOS).save(OUT / out); print(out)


if a.cmd == 'plate': plate(a.rest[0], a.rest[1])
elif a.cmd == 'polaroid': polaroid(a.rest[0], a.rest[1], *map(int, a.rest[2:5]))
elif a.cmd == 'egg': egg(a.rest[0], seed=int(a.rest[1]) if len(a.rest) > 1 else 3)
else: raise SystemExit('cmd must be plate | polaroid | egg')
