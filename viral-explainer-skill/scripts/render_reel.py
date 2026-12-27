"""Render a vertical 1080x1920 story-explainer reel from a JSON plan (see references/plan-format.md).
Still images get motion (camera moves + in-place effects), shots are joined by hard cuts or by built-in transitions
(zoom-through, whip, flash, wipe, dissolve), numbers become animated objects (counter, badges, tag) and captions are
the two-line colour-coded style. A shot can also be a video clip ("clip": "x.mp4", e.g. from an image-to-video AI).
Output is a silent MP4; add sound with mix_audio.py.

    python render_reel.py plan.json                    full render (uses 2 parallel jobs)
    python render_reel.py plan.json --stills 1.0,4.2   JPEG stills into <plan dir>/stills/ for checking
    python render_reel.py plan.json --jobs 1           single process
"""
import sys, json, math, argparse, subprocess, os
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).resolve().parent))
import reel_fx as R
from reel_fx import W, H, XX, YY, smooth, ease_sine_out, ease_p2out, ease_p3in, ease_p3out, back_out, blit, pil_rgba

ap = argparse.ArgumentParser(); ap.add_argument('plan'); ap.add_argument('--stills'); ap.add_argument('--part', nargs=3)
ap.add_argument('--jobs', type=int, default=2); args = ap.parse_args()
PLAN_PATH = Path(args.plan).resolve(); BASE = PLAN_PATH.parent
P = json.load(open(PLAN_PATH, encoding='utf-8'))
FPS = P.get('fps', 30); DUR = float(P['duration']); IMG = BASE / P.get('images_dir', 'img')
OUT = BASE / P.get('out', 'out/silent.mp4'); OUT.parent.mkdir(parents=True, exist_ok=True)
SHOTS = sorted(P['shots'], key=lambda s: s['t0']); CAPS = sorted(P.get('captions', []), key=lambda c: c['t'])
ENDS = [s['t0'] for s in SHOTS[1:]] + [DUR]


def load(name):
    im = cv2.imread(str(IMG / name))
    if im is None: raise SystemExit(f'missing image {IMG / name}')
    if im.shape[:2] != (H, W):   # cover-fit to 9:16
        s = max(W / im.shape[1], H / im.shape[0]); im = cv2.resize(im, (round(im.shape[1] * s), round(im.shape[0] * s)), interpolation=cv2.INTER_LANCZOS4)
        y0 = (im.shape[0] - H) // 2; x0 = (im.shape[1] - W) // 2; im = im[y0:y0 + H, x0:x0 + W]
    return im


# ---------------------------------------------------------------- video clips (e.g. from an image-to-video AI)
CLIPS = BASE / '.clipcache'
BASE_ONLY = {'fire', 'glow', 'pour', 'fade_bright', 'cutout', 'drop_in', 'highlight'}   # need a fixed image, not a moving clip


def clip_key(sh):
    import hashlib
    k = json.dumps([sh['clip'], sh.get('fit', 'cover'), sh.get('focus', [0.5, 0.5]), sh.get('crop')], sort_keys=True)
    return Path(sh['clip']).stem + '_' + hashlib.md5(k.encode()).hexdigest()[:8]


def prep_clip(sh):
    """decode a clip once into 9:16 JPEG frames at the reel's fps (cover crop around focus, or blurfill for a
    landscape clip: the whole clip across the width over a blurred, darkened copy)"""
    d = CLIPS / clip_key(sh); done = d / 'done.json'
    if done.exists(): return json.loads(done.read_text())
    src = IMG / sh['clip']
    if not src.exists(): raise SystemExit(f'missing clip {src}')
    d.mkdir(parents=True, exist_ok=True)
    pr = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                         '-of', 'csv=p=0', str(src)], capture_output=True, text=True, check=True).stdout.strip().split(',')
    w, h = int(pr[0]), int(pr[1]); pre = f'fps={FPS}'
    if sh.get('crop'):                                   # [x0, y0, x1, y1] in clip pixels, e.g. to cut off a watermark
        x0, y0, x1, y1 = sh['crop']; pre += f',crop={x1 - x0}:{y1 - y0}:{x0}:{y0}'; w, h = x1 - x0, y1 - y0
    fx, fy = sh.get('focus', [0.5, 0.5]); s = max(W / w, H / h); sw, shh = math.ceil(w * s / 2) * 2, math.ceil(h * s / 2) * 2
    cx = int(min(max(fx * sw - W / 2, 0), sw - W)); cy = int(min(max(fy * shh - H / 2, 0), shh - H))
    cover = f'scale={sw}:{shh}:flags=lanczos,crop={W}:{H}:{cx}:{cy}'
    if sh.get('fit', 'cover') == 'blurfill':
        fh = round(h * W / w / 2) * 2; yy = int(min(max(fy * H - fh / 2, 0), H - fh)) if fh < H else 0
        fc = (f'[0:v]{pre},split[a][b];[a]{cover},boxblur=36:2,eq=brightness=-0.10:saturation=0.85[bg];'
              f'[b]scale={W}:{fh}:flags=lanczos[fg];[bg][fg]overlay=0:{yy}')
        cmd = ['ffmpeg', '-v', 'error', '-y', '-i', str(src), '-filter_complex', fc, '-q:v', '2', str(d / 'f_%05d.jpg')]
    else:
        cmd = ['ffmpeg', '-v', 'error', '-y', '-i', str(src), '-vf', f'{pre},{cover}', '-q:v', '2', str(d / 'f_%05d.jpg')]
    subprocess.run(cmd, check=True)
    n = len(list(d.glob('f_*.jpg'))); meta = {'n': n, 'dir': str(d)}; done.write_text(json.dumps(meta)); return meta


FRAMECACHE = {}


def clip_read(d, i):
    key = (d, i)
    if key not in FRAMECACHE:
        if len(FRAMECACHE) > 6: FRAMECACHE.pop(next(iter(FRAMECACHE)))
        FRAMECACHE[key] = cv2.imread(f'{d}/f_{i + 1:05d}.jpg')
    return FRAMECACHE[key]


def clip_frame(sh, lt):
    """frame of a clip shot at local time lt: clip_start, speed (0.5 = slow motion, frames blended), end = hold|loop|pingpong"""
    meta = prep_clip(sh); n = meta['n']; f = (sh.get('clip_start', 0.0) + max(lt, 0.0) * sh.get('speed', 1.0)) * FPS
    i0 = int(math.floor(f)); w = f - i0; mode = sh.get('end', 'hold')
    def idx(i):
        if mode == 'loop': return i % n
        if mode == 'pingpong' and n > 1: p = 2 * n - 2; i %= p; return i if i < n else p - i
        return min(max(i, 0), n - 1)
    a = clip_read(meta['dir'], idx(i0))
    if w < 0.08 or idx(i0 + 1) == idx(i0): return a
    return cv2.addWeighted(a, 1 - w, clip_read(meta['dir'], idx(i0 + 1)), w, 0)


# ---------------------------------------------------------------- grade, dust
def make_grade(kind):
    x = np.arange(256) / 255.0; con = np.clip((x - 0.5) * 1.07 + 0.5, 0, 1); lut = np.zeros((256, 1, 3), np.uint8)
    if kind == 'neutral':
        for c in range(3): lut[:, 0, c] = np.clip(255 * con, 0, 255)
    else:   # warm golden
        lut[:, 0, 2] = np.clip(255 * (con ** 0.94) * 1.04, 0, 255); lut[:, 0, 1] = np.clip(255 * (con ** 0.98), 0, 255)
        lut[:, 0, 0] = np.clip(255 * (con ** 1.08) * 0.90, 0, 255)
    g = P.get('grade_opts', {}); vx = (XX - 540) / 540; vy = (YY - 1075) / 960.0
    vig = 1 - g.get('vignette', 0.62) * smooth(0.55, 1.25, np.sqrt((vx / 1.33) ** 2 + (vy / 1.24) ** 2))
    top = 1 - g.get('top_dark', 0.74) * (1 - smooth(0, 760, YY)) ** 1.15    # darker top third keeps captions readable
    return lut, (vig * top).astype(np.float32)[..., None]


LUT, MUL = make_grade(P.get('grade', 'warm'))
drng = np.random.default_rng(21); DUST = []
for _ in range(20 if P.get('dust', True) else 0):
    sz = int(drng.choice([5, 6, 8, 10, 13])); per = drng.uniform(5.5, 9.0)
    DUST.append(dict(x=drng.uniform(0, W), y=drng.uniform(200, 1900), sz=sz, per=per, st=drng.uniform(0, per),
                     rise=drng.uniform(220, 420), drift=drng.uniform(-60, 60), op=drng.uniform(0.3, 0.7)))
DOT = {}
for sz in (5, 6, 8, 10, 13):
    k = sz * 4 + 1; g = np.zeros((k, k), np.float32); cv2.circle(g, (k // 2, k // 2), sz // 2, 1.0, -1)
    g = cv2.GaussianBlur(g, (0, 0), sz * 0.45); g = np.clip(g / g.max() * 1.2, 0, 1)
    DOT[sz] = np.dstack([np.stack([g * 160, g * 226, g * 255], -1), g]).astype(np.float32)


# ---------------------------------------------------------------- overlays drawn as objects
FONT = R.FONT_PATH
_cache = {}


def text_panel(txt, size, last_red=True):
    key = ('panel', txt, size)
    if key in _cache: return _cache[key]
    f = ImageFont.truetype(FONT, size); cw = int(size * 0.62); sw = int(size * 0.26); n = len(txt); pad = int(size * 0.28)
    widths = [cw if ch.isdigit() else sw for ch in txt]; w = sum(widths) + 2 * pad; h = int(size * 1.35) + 2 * pad
    im = Image.new('RGBA', (w + 24, h + 24), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((12, 16, w + 12, h + 16), 22, fill=(0, 0, 0, 90))
    d.rounded_rectangle((12, 12, w + 12, h + 12), 22, fill=(235, 232, 224, 255), outline=(170, 170, 175, 255), width=5)
    x = 12 + pad
    for i, ch in enumerate(txt):
        wd = widths[i]
        if ch.isdigit():
            d.rounded_rectangle((x + 3, 12 + pad, x + wd - 3, 12 + h - pad), 8, fill=(252, 252, 250, 255), outline=(200, 200, 200, 255), width=2)
        col = (205, 30, 30, 255) if (last_red and i == n - 1) else (25, 25, 30, 255)
        bb = f.getbbox(ch); d.text((x + (wd - (bb[2] - bb[0])) / 2 - bb[0], 12 + (h - (bb[3] - bb[1])) / 2 - bb[1]), ch, font=f, fill=col)
        x += wd
    _cache[key] = pil_rgba(im); return _cache[key]


def fmt(v, group):
    v = int(round(v)); s = str(v)
    if group == 'indian' and len(s) > 3:
        head, tail = s[:-3], s[-3:]; parts = []
        while len(head) > 2: parts.insert(0, head[-2:]); head = head[:-2]
        if head: parts.insert(0, head)
        return ','.join(parts + [tail])
    return f'{v:,}' if group == 'intl' else s


def badge(num, size, color):
    color = tuple(color); key = ('badge', num, size, color)
    if key in _cache: return _cache[key]
    s = size * 3; im = Image.new('RGBA', (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = s // 2; r = size // 2
    gl = np.zeros((s, s), np.float32); cv2.circle(gl, (c, c), int(r * 1.15), 1.0, -1); gl = cv2.GaussianBlur(gl, (0, 0), r * 0.5)
    halo = Image.fromarray((np.clip(gl, 0, 1) * 200).astype(np.uint8)); glowc = Image.new('RGBA', (s, s), tuple(color) + (0,)); glowc.putalpha(halo)
    im = Image.alpha_composite(im, glowc); d = ImageDraw.Draw(im)
    for k in range(12):   # sun rays
        a = math.radians(k * 30); d.line((c + math.cos(a) * r * 0.9, c + math.sin(a) * r * 0.9, c + math.cos(a) * r * 1.45, c + math.sin(a) * r * 1.45), fill=tuple(color) + (230,), width=max(2, size // 14))
    d.ellipse((c - r, c - r, c + r, c + r), fill=(255, 236, 150, 255), outline=tuple(color) + (255,), width=max(2, size // 12))
    f = ImageFont.truetype(FONT, int(size * 0.62)); t = str(num); bb = f.getbbox(t)
    d.text((c - (bb[2] - bb[0]) / 2 - bb[0], c - (bb[3] - bb[1]) / 2 - bb[1]), t, font=f, fill=(120, 60, 0, 255))
    _cache[key] = pil_rgba(im); return _cache[key]


def tag(text, size):
    key = ('tag', text, size)
    if key in _cache: return _cache[key]
    f = ImageFont.truetype(FONT, size); bb = f.getbbox(text); r = int(max(bb[2] - bb[0], bb[3] - bb[1]) * 0.8 + size * 0.3)
    s = 2 * r + 20; im = Image.new('RGBA', (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((10, 14, s - 10, s - 6), fill=(0, 0, 0, 90)); d.ellipse((10, 10, s - 10, s - 10), fill=(214, 172, 70, 255), outline=(150, 110, 30, 255), width=4)
    d.text((s / 2 - (bb[2] - bb[0]) / 2 - bb[0], s / 2 - (bb[3] - bb[1]) / 2 - bb[1]), text, font=f, fill=(60, 35, 5, 255))
    _cache[key] = pil_rgba(im); return _cache[key]


def label_img(text):
    key = ('label', text)
    if key in _cache: return _cache[key]
    f = ImageFont.truetype(FONT, 30); bb = f.getbbox(text); w, h = bb[2] - bb[0] + 36, 50
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 25, fill=(10, 10, 10, 120), outline=(255, 240, 210, 70), width=2)
    d.text((18 - bb[0], (h - (bb[3] - bb[1])) // 2 - bb[1]), text, font=f, fill=(255, 238, 205, 235))
    _cache[key] = pil_rgba(im); return _cache[key]


def draw_overlays(G, ovs, lt):
    for o in ovs or []:
        k = o['type']
        if k == 'counter':
            t0, t1, en = o['t0'], o['t1'], o.get('enter', 0.35)
            if lt < t0 - en: continue
            yo = 520 * (1 - ease_p3out((lt - (t0 - en)) / en)) if lt < t0 else 0
            a, b = float(o.get('from', 1)), float(o['to']); p = min(1, max(0, (lt - t0) / (t1 - t0)))
            v = a * (b / a) ** p if a > 0 else a + (b - a) * p
            txt = fmt(v, o.get('group', 'indian')); img = text_panel(txt, o.get('size', 84))
            x, y = o['pos']; blit(G, img, x - img.shape[1] / 2, y - img.shape[0] / 2 + yo)
        elif k == 'badges':
            n, t0, step = o['n'], o['t0'], o.get('step', 0.3); cx, cy = o['c']; r = o.get('r', 420)
            a0, a1 = o.get('a0', 200), o.get('a1', 340); col = o.get('color', [255, 170, 40])
            for i in range(n):
                ti = t0 + i * step
                if lt < ti: break
                ang = math.radians(a0 + (a1 - a0) * (i / max(1, n - 1))); sc = back_out((lt - ti) / 0.25)
                img = badge(i + 1, o.get('size', 74), col); x = cx + r * math.cos(ang); y = cy + r * math.sin(ang)
                blit(G, img, x - img.shape[1] / 2, y - img.shape[0] / 2, min(1, (lt - ti) / 0.1), max(0.05, sc), (0.5, 0.5))
        elif k == 'tag':
            if lt < o['t0']: continue
            img = tag(o['text'], o.get('size', 54)); x, y = o['pos']
            blit(G, img, x - img.shape[1] / 2, y - img.shape[0] / 2, 1, max(0.05, back_out((lt - o['t0']) / 0.25)), (0.5, 0.5))


# ---------------------------------------------------------------- one shot at local time lt (camera applied, no grade)
CACHE = {}


def shot_state(si):
    if si not in CACHE:
        if len(CACHE) > 3: CACHE.pop(next(iter(CACHE)))
        sh = SHOTS[si]
        if 'clip' in sh:
            bad = [f['type'] for f in sh.get('fx') or [] if f['type'] in BASE_ONLY]
            if bad: raise SystemExit(f"shot at {sh['t0']}s: {bad} need a still image, not a clip")
            base = clip_frame(sh, 0.0)
        else:
            base = load(sh['img'])
        CACHE[si] = R.build_fx(base, sh.get('fx'), IMG, sh.get('cam', [1.0, 540, 960, 1.08, 540, 960]), ENDS[si] - sh['t0'])
    return CACHE[si]


def cam_xy(s, fx, fy):
    return min(0, max(W - W * s, 540 - fx * s)), min(0, max(H - H * s, 980 - fy * s))


def shot_frame(si, lt):
    sh = SHOTS[si]; plate, warps, posts, sprites, posts2, _ = shot_state(si)
    lt_c = max(lt, 0.0)
    if 'clip' in sh: plate = clip_frame(sh, lt_c)
    if warps:
        dx = np.zeros((H, W), np.float32); dy = np.zeros((H, W), np.float32)
        for w_ in warps:
            a, b = w_.disp(lt_c); dx += a; dy += b
        Fb = cv2.remap(plate, XX + dx, YY + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    else:
        Fb = plate
    F = Fb.astype(np.float32)
    for p in posts: p.apply(F, lt_c)
    for sp in sprites: sp.draw(F, lt_c)
    for p in posts2: p.apply(F, lt_c)
    F = np.clip(F, 0, 255).astype(np.uint8)
    cam = sh.get('cam', [1.0, 540, 960, 1.08, 540, 960]); dur = ENDS[si] - sh['t0']
    pp = ease_sine_out(min(1, max(0, lt) / dur)); ax, ay = cam_xy(*cam[:3]); bx, by = cam_xy(*cam[3:])
    s = cam[0] + (cam[3] - cam[0]) * pp; cx = ax + (bx - ax) * pp; cy = ay + (by - ay) * pp
    tin = sh.get('in', {'type': 'cut'})
    k = 1.0
    if si > 0 and tin.get('type', 'cut') == 'cut' and tin.get('punch', True): k = 1.045 - 0.045 * ease_p2out(max(lt, 0) / 0.3)
    shx = shy = 0.0
    if sh.get('shake'):
        amp0, d = sh['shake'][:2]; at = sh['shake'][2] if len(sh['shake']) > 2 else 0.0; tl = lt - at
        if 0 <= tl < d: amp = amp0 * (1 - tl / d); shx = amp * math.sin(tl * 85); shy = -0.5 * amp * math.sin(tl * 85 + 1)
    S = s * k; tx = k * (cx - 540) + 540 + shx; ty = k * (cy - 960) + 960 + shy
    return cv2.warpAffine(F, np.array([[S, 0, tx], [0, S, ty]], np.float32), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


# ---------------------------------------------------------------- transition helpers
def zoom_blur(F, focus, scale, strength):
    """scale about focus plus radial blur (several stacked zooms) of the given strength 0..1"""
    fx, fy = focus; out = None; n = 5 if strength > 0.05 else 1
    for i in range(n):
        sc = scale * (1 + 0.06 * strength * i)
        M = np.array([[sc, 0, fx * (1 - sc)], [0, sc, fy * (1 - sc)]], np.float32)
        z = cv2.warpAffine(F, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
        out = z if out is None else out + z
    return np.clip(out / n, 0, 255).astype(np.uint8)


DIRS = {'left': (-1, 0), 'right': (1, 0), 'up': (0, -1), 'down': (0, 1)}


def whip(F, d, shift, blur):
    ux, uy = DIRS[d]; M = np.array([[1, 0, ux * shift], [0, 1, uy * shift]], np.float32)
    G = cv2.warpAffine(F, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    L = int(blur)
    if L > 2:
        sm = cv2.resize(G, (W // 2, H // 2), interpolation=cv2.INTER_AREA); k = np.zeros((L, L), np.float32)
        if ux: k[L // 2, :] = 1
        else: k[:, L // 2] = 1
        sm = cv2.filter2D(sm, -1, k / k.sum()); G = cv2.resize(sm, (W, H), interpolation=cv2.INTER_LINEAR)
    return G


NOISE = cv2.resize(np.random.default_rng(4).random((H // 24, W // 24)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)


def composite(A, B, kind, p, d='left'):
    """mix outgoing A and incoming B at progress p (0..1) for wipe / dissolve"""
    if kind == 'dissolve':
        m = smooth(p * 1.3 - 0.15, p * 1.3 + 0.05, NOISE)[..., None]   # crumbly, grain-by-grain reveal
        return (A.astype(np.float32) * (1 - m) + B.astype(np.float32) * m).astype(np.uint8)
    ux, uy = DIRS[d]; coord = XX if ux else YY; size = W if ux else H; sgn = ux or uy
    edge = (p * (size + 400) - 200) if sgn > 0 else (size + 200 - p * (size + 400))
    m = (smooth(edge - 120, edge + 120, coord) if sgn < 0 else 1 - smooth(edge - 120, edge + 120, coord))[..., None]
    band = np.exp(-((coord - edge) / 160) ** 2)[..., None] * 0.55   # soft shadow like a hand passing the lens
    out = A.astype(np.float32) * (1 - m) + B.astype(np.float32) * m
    return (out * (1 - band)).astype(np.uint8)


def frame_at(t):
    si = max(i for i, s in enumerate(SHOTS) if s['t0'] <= t + 1e-6); sh = SHOTS[si]; lt = t - sh['t0']
    F = shot_frame(si, lt)
    nxt = SHOTS[si + 1] if si + 1 < len(SHOTS) else None; tb = ENDS[si]
    # outgoing half of the next shot's transition
    if nxt:
        tr = nxt.get('in', {'type': 'cut'}); k = tr.get('type', 'cut')
        if k == 'zoom':
            d = tr.get('dur', 0.28)
            if t > tb - d:
                p = ease_p3in((t - (tb - d)) / d); F = zoom_blur(F, tr.get('focus', (540, 960)), 1 + (tr.get('amount', 2.4) - 1) * p, p)
        elif k == 'whip':
            d = tr.get('dur', 0.16)
            if t > tb - d:
                p = ease_p3in((t - (tb - d)) / d); F = whip(F, tr.get('dir', 'left'), W * 0.55 * p, 80 * p)
        elif k == 'flash':
            d = tr.get('dur_out', 0.1)
            if t > tb - d:
                p = ((t - (tb - d)) / d) ** 2; F = (F.astype(np.float32) * (1 - p) + 255 * p).astype(np.uint8)
        elif k in ('wipe', 'dissolve'):
            d = tr.get('dur', 0.36 if k == 'wipe' else 0.6)
            if t > tb - d / 2:
                B = shot_frame(si + 1, t - tb); F = composite(F, B, k, (t - (tb - d / 2)) / d, tr.get('dir', 'left'))
    # incoming half of this shot's transition
    tr = sh.get('in', {'type': 'cut'}); k = tr.get('type', 'cut')
    if si > 0:
        if k == 'zoom':
            d = tr.get('dur_in', tr.get('dur', 0.28))
            if lt < d:
                q = ease_p3out(lt / d); a0 = tr.get('amount_in', 1.6)
                F = zoom_blur(F, tr.get('focus_in', (540, 960)), a0 - (a0 - 1) * q, 1 - q)
        elif k == 'whip':
            d = tr.get('dur_in', tr.get('dur', 0.16))
            if lt < d:
                q = ease_p3out(lt / d); dd = tr.get('dir', 'left'); opp = {'left': 'right', 'right': 'left', 'up': 'down', 'down': 'up'}[dd]
                F = whip(F, opp, W * 0.55 * (1 - q), 80 * (1 - q))
        elif k == 'flash':
            d = tr.get('dur_in', 0.25)
            if lt < d:
                q = ease_p2out(lt / d); F = (F.astype(np.float32) * q + 255 * (1 - q)).astype(np.uint8)
        elif k in ('wipe', 'dissolve'):
            d = tr.get('dur', 0.36 if k == 'wipe' else 0.6)
            if lt < d / 2:
                A = shot_frame(si - 1, t - SHOTS[si - 1]['t0']); F = composite(A, F, k, 0.5 + lt / d, tr.get('dir', 'left'))
    return si, lt, F


CAPIMG = R.build_caps(CAPS); CAP_ENDS = [c['t'] for c in CAPS[1:]] + [DUR]; CUTS = [s['t0'] for s in SHOTS[1:]]


def finish(si, lt, t, F):
    F = cv2.LUT(F, LUT); G = F.astype(np.float32) * MUL
    for d in DUST:
        if t < d['st']: continue
        ph = ((t - d['st']) % d['per']) / d['per']; op = d['op'] * (ph / 0.3 if ph < 0.3 else (1 - ph) / 0.7)
        img = DOT[d['sz']]; hh = img.shape[0]; x0 = int(d['x'] + d['drift'] * ph - hh / 2); y0 = int(d['y'] - d['rise'] * ph - hh / 2)
        if 0 <= x0 and 0 <= y0 and x0 + hh <= W and y0 + hh <= H: G[y0:y0 + hh, x0:x0 + hh] += img[..., :3] * op
    draw_overlays(G, SHOTS[si].get('overlays'), lt)
    if SHOTS[si].get('label'): blit(G, label_img(P.get('label_text', 'SAANKETIK CHITRA')), 74, 228, 0.9)
    if CAPS:
        ci = max([i for i, c in enumerate(CAPS) if c['t'] <= t + 1e-6], default=None)
        if ci is not None and t < CAP_ENDS[ci]:
            ts, a_img, s1, b_img, s2 = CAPIMG[ci]; te = CAP_ENDS[ci]
            marks = [c for c in CUTS if ts + 0.15 < c <= t + 1e-6 and c < te - 0.15]   # re-pop a caption after a cut
            start = (max(marks) + 0.06) if marks else ts
            if t >= start - 1e-6:
                u = t - start; first = (ci == 0 and not marks); y1 = 320; y2 = y1
                if a_img is not None:
                    img, pad, bb = a_img; op = 1 if first else min(1, u / 0.14); yo = 0 if first else 16 * (1 - ease_p2out(u / 0.14))
                    blit(G, img, 74 - pad, y1 - pad + yo, op); y2 = y1 + int(s1 * 1.02) - 4
                if b_img is not None:
                    img, pad, bb = b_img; u2 = u - 0.03
                    if first: op, sc, yo = 1, 1, 0
                    else: op = min(1, max(0, u2 / 0.2)); sc = 0.84 + 0.16 * back_out(u2 / 0.2); yo = 12 * (1 - ease_p2out(u2 / 0.2))
                    if op > 0: blit(G, img, 74 - pad, y2 - pad + yo, op, sc, (pad / img.shape[1], 0.6))
    return np.clip(G, 0, 255).astype(np.uint8)


def render(times, out_path):
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', str(out_path)], stdin=subprocess.PIPE)
    for i, t in enumerate(times):
        si, lt, F = frame_at(t); ff.stdin.write(finish(si, lt, t, F).tobytes())
        if i % 300 == 0: print(f'{t:6.2f}s  shot {si}', flush=True)
    ff.stdin.close(); ff.wait()


if __name__ == '__main__':
    for sh in SHOTS:
        if 'clip' in sh: prep_clip(sh)
    if args.stills:
        (BASE / 'stills').mkdir(exist_ok=True)
        for t in [float(v) for v in args.stills.split(',')]:
            si, lt, F = frame_at(t); cv2.imwrite(str(BASE / f'stills/f_{t:07.2f}.jpg'), finish(si, lt, t, F), [cv2.IMWRITE_JPEG_QUALITY, 85])
        print('stills ->', BASE / 'stills'); sys.exit()
    if args.part:
        a, b, name = float(args.part[0]), float(args.part[1]), args.part[2]
        render([i / FPS for i in range(round(a * FPS), round(min(b, DUR) * FPS))], OUT.parent / f'{name}.mp4'); sys.exit()
    n = max(1, args.jobs); edges = [DUR * i / n for i in range(n + 1)]
    edges = [round(e * FPS) / FPS for e in edges]
    procs = [subprocess.Popen([sys.executable, __file__, str(PLAN_PATH), '--part', str(edges[i]), str(edges[i + 1]), f'_part{i}'])
             for i in range(n)]
    if any(p.wait() for p in procs): raise SystemExit('a render job failed')
    lst = OUT.parent / '_parts.txt'; lst.write_text(''.join(f"file '_part{i}.mp4'\n" for i in range(n)))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(lst), '-c', 'copy', str(OUT)], check=True)
    for i in range(n): os.remove(OUT.parent / f'_part{i}.mp4')
    os.remove(lst); print('done ->', OUT)
