"""Animation library for the viral story-explainer edit: in-place warps that make still images move (smoke, fire,
breathing, sway, flow, streaming cells), glows, cut-out sprites, caption drawing and JSON helpers.
Imported by render_reel.py. Frames are 1080x1920 BGR (OpenCV); float32 maths only where needed."""
import math
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONT_PATH = str(ROOT / 'assets' / 'fonts' / 'Oswald-Bold.ttf')
W, H, FPS = 1080, 1920, 30
rng = np.random.default_rng(11)
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)

WARM = (90, 175, 255)      # BGR fire / lamp tint
COOL = (255, 215, 150)     # BGR cool light


# ---------------------------------------------------------------- easing and masks
def clamp01(x): return min(max(x, 0.0), 1.0)
def ease_sine_out(x): return math.sin(clamp01(x) * math.pi / 2)
def ease_sine_in(x): return 1 - math.cos(clamp01(x) * math.pi / 2)
def ease_p2out(x): x = clamp01(x); return 1 - (1 - x) ** 2
def ease_p3in(x): x = clamp01(x); return x ** 3
def ease_p3out(x): x = clamp01(x); return 1 - (1 - x) ** 3
def back_out(x, c1=2.2):
    x = clamp01(x); c3 = c1 + 1; return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def ell_mask(cx, cy, rx, ry, ang=0, soft=0.35):
    a = math.radians(ang); X = XX - cx; Y = YY - cy
    u = (X * math.cos(a) + Y * math.sin(a)) / rx; v = (-X * math.sin(a) + Y * math.cos(a)) / ry
    return (1 - smooth(1 - soft, 1.0, np.sqrt(u * u + v * v))).astype(np.float32)


def region(spec):
    """JSON region -> float32 weight map (1 = full effect). Accepts None/'all', a dict, or a list of dicts (union).
    {"ell":[cx,cy,rx,ry], "soft":0.4, "ang":0} | {"rect":[x0,y0,x1,y1], "blur":20} | {"poly":[[x,y],...], "blur":12}
    {"above": y, "feather": 150} | {"below": y} | {"left": x} | {"right": x}"""
    if spec is None or spec == 'all': return np.ones((H, W), np.float32)
    if isinstance(spec, list):
        out = np.zeros((H, W), np.float32)
        for s in spec: out = np.maximum(out, region(s))
        return out
    f = spec.get('feather', 150)
    if 'ell' in spec: return ell_mask(*spec['ell'], spec.get('ang', 0), spec.get('soft', 0.4))
    if 'rect' in spec:
        x0, y0, x1, y1 = spec['rect']; r = np.zeros((H, W), np.float32); r[int(y0):int(y1), int(x0):int(x1)] = 1
        return cv2.GaussianBlur(r, (0, 0), spec.get('blur', 20))
    if 'poly' in spec:
        r = np.zeros((H, W), np.float32); cv2.fillPoly(r, [np.array(spec['poly'], np.int32)], 1.0)
        return cv2.GaussianBlur(r, (0, 0), spec.get('blur', 12))
    if 'above' in spec: return (1 - smooth(spec['above'] - f / 2, spec['above'] + f / 2, YY)).astype(np.float32)
    if 'below' in spec: return smooth(spec['below'] - f / 2, spec['below'] + f / 2, YY).astype(np.float32)
    if 'left' in spec: return (1 - smooth(spec['left'] - f / 2, spec['left'] + f / 2, XX)).astype(np.float32)
    if 'right' in spec: return smooth(spec['right'] - f / 2, spec['right'] + f / 2, XX).astype(np.float32)
    raise ValueError(f'unknown region {spec}')


# ---------------------------------------------------------------- warps: disp(t) -> (dx, dy) sampling offsets
class Rot:
    """local rotation / sway around c (a head nod, a hand trembling, a whole room swaying)"""
    def __init__(s, c, r, deg, freq, phase=0.0, reg=None):
        s.c, s.deg, s.freq, s.ph = c, deg, freq, phase
        d = np.sqrt((XX - c[0]) ** 2 + (YY - c[1]) ** 2); s.w = (1 - smooth(0.55 * r, r, d)).astype(np.float32)
        if reg is not None: s.w *= reg
    def disp(s, t):
        a = math.radians(s.deg) * math.sin(2 * math.pi * s.freq * t + s.ph) * s.w
        X = XX - s.c[0]; Y = YY - s.c[1]; ca, sa = np.cos(-a), np.sin(-a)
        return (X * ca - Y * sa) - X, (X * sa + Y * ca) - Y


class Breath:
    """radial scale pulse (breathing chest, beating heart, pulsing button); prog=True: one steady squeeze/swell"""
    def __init__(s, c, r, amp, freq=1.0, prog=False, t0=0.0, dur=1.0):
        s.c, s.amp, s.freq, s.prog, s.t0, s.dur = c, amp, freq, prog, t0, dur
        d = np.sqrt((XX - c[0]) ** 2 + (YY - c[1]) ** 2); s.w = (1 - smooth(0.3 * r, r, d)).astype(np.float32)
    def disp(s, t):
        k = s.amp * (ease_p2out((t - s.t0) / s.dur) if s.prog else math.sin(2 * math.pi * s.freq * t)) * s.w
        return -(XX - s.c[0]) * k, -(YY - s.c[1]) * k


class Flow:
    """smooth drifting noise flow: fog, water, microscopic world, fabric"""
    def __init__(s, amp, cell=240, freq=0.22, reg=None):
        def field():
            g = rng.normal(0, 1, (H // cell + 3, W // cell + 3)).astype(np.float32)
            return cv2.resize(g, (W + 2 * cell, H + 2 * cell), interpolation=cv2.INTER_CUBIC)[cell:cell + H, cell:cell + W]
        s.f = [field() for _ in range(4)]; s.amp, s.freq, s.reg = amp, freq, reg
    def disp(s, t):
        c, sn = math.cos(2 * math.pi * s.freq * t), math.sin(2 * math.pi * s.freq * t)
        dx = s.amp * (s.f[0] * c + s.f[1] * sn); dy = s.amp * (s.f[2] * c + s.f[3] * sn)
        if s.reg is not None: dx *= s.reg; dy *= s.reg
        return dx, dy


class Rise:
    """turbulence that travels upwards: smoke, steam, heat shimmer, falling grains (speed<0 = travels down)"""
    def __init__(s, reg, amp, cell=110, speed=90, tmax=8.0):
        s.extra = int(abs(speed) * tmax) + 4 * cell; s.speed, s.amp, s.reg = speed, amp, reg
        def field():
            g = rng.normal(0, 1, ((H + s.extra) // cell + 3, W // cell + 3)).astype(np.float32)
            return cv2.resize(g, (W + 2 * cell, H + s.extra + 2 * cell), interpolation=cv2.INTER_CUBIC)[cell:cell + H + s.extra, cell:cell + W]
        s.fx, s.fy = field(), field()
    def disp(s, t):
        o = int(s.speed * t) % (s.extra - 1)
        return s.amp * s.fx[o:o + H] * s.reg, s.amp * s.fy[o:o + H] * s.reg


class Push:
    """things in a ring around c drift outwards (or inwards with amp<0)"""
    def __init__(s, c, r_in, r_out, amp, dur):
        s.c, s.amp, s.dur = c, amp, dur
        X = XX - c[0]; Y = YY - c[1]; d = np.sqrt(X * X + Y * Y) + 1e-3
        s.w = (smooth(r_in, r_in + 90, d) * (1 - smooth(r_out - 160, r_out, d))).astype(np.float32)
        s.ux, s.uy = (X / d).astype(np.float32), (Y / d).astype(np.float32)
    def disp(s, t):
        k = s.amp * ease_sine_out(t / s.dur) * s.w
        return -s.ux * k, -s.uy * k


# ---------------------------------------------------------------- posts: apply(F, t) on the float frame in place
class Glow:
    """brighten bright parts: flicker (fire, lamp), sine pulse, or a light band travelling along dirv (metal glint)"""
    def __init__(s, base, thresh, amp, freq=0.5, origin=None, dirv=None, wl=380, flicker=False, color=(170, 225, 255)):
        luma = cv2.cvtColor(base, cv2.COLOR_BGR2GRAY).astype(np.float32)
        s.m = cv2.GaussianBlur(smooth(thresh, thresh + 45, luma).astype(np.float32), (0, 0), 3)
        s.bloom = cv2.GaussianBlur(base.astype(np.float32) * s.m[..., None], (0, 0), 14)
        s.amp, s.freq, s.wl, s.flicker, s.color = amp, freq, wl, flicker, np.array(color, np.float32)
        s.proj = None
        if origin is not None:
            v = np.array(dirv, np.float32); v /= np.linalg.norm(v); s.proj = (XX - origin[0]) * v[0] + (YY - origin[1]) * v[1]
    def apply(s, F, t):
        if s.flicker:
            k = 0.5 + 0.5 * math.sin(2 * math.pi * 7.3 * t) * math.sin(2 * math.pi * 2.9 * t + 1.3)
            g = s.amp * (0.4 + 0.9 * k); F += s.bloom * g + (s.m * g * 60)[..., None] * (s.color / 255); return
        if s.proj is not None:
            band = 0.5 + 0.5 * np.sin(2 * math.pi * (s.freq * t - s.proj / s.wl)); g = s.amp * (0.35 + 0.9 * band ** 3)
            F += s.bloom * g[..., None] + (s.m * g * 70)[..., None] * (s.color / 255)
        else:
            F += s.bloom * (s.amp * (0.6 + 0.4 * math.sin(2 * math.pi * s.freq * t)))


class Pour:
    """content inside a region keeps moving (liquid pouring down, particles rising up): two cross-faded copies"""
    def __init__(s, base, reg, speed, period=180, up=False): s.base, s.r, s.speed, s.P, s.up = base, reg, speed, period, up
    def apply(s, F, t):
        o = (s.speed * t) % s.P; o2 = (o + s.P / 2) % s.P; sg = 1 if s.up else -1
        a = cv2.remap(s.base, XX, YY + sg * o, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
        b = cv2.remap(s.base, XX, YY + sg * o2, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
        wa = 1 - abs(o / s.P * 2 - 1); mix = a * wa + b * (1 - wa)
        F[:] = F * (1 - s.r[..., None]) + mix * s.r[..., None]


class ZoomLoop:
    """endless fly-forward about a vanishing point (blood cells streaming, tunnel, starfield)"""
    def __init__(s, c, period=3.0, smax=1.35): s.c, s.P, s.smax = c, period, smax
    def apply(s, F, t):
        ph = (t / s.P) % 1; out = 0
        for p in (ph, (ph + 0.5) % 1):
            sc = s.smax ** p; w = 1 - abs(2 * p - 1)
            M = np.array([[sc, 0, s.c[0] * (1 - sc)], [0, sc, s.c[1] * (1 - sc)]], np.float32)
            out = out + cv2.warpAffine(F, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT) * w
        F[:] = out


class Fade:
    """bright parts slowly lose their glow (organs dimming, a lamp dying)"""
    def __init__(s, base, thresh, k, dur, t0=0.3):
        luma = cv2.cvtColor(base, cv2.COLOR_BGR2GRAY).astype(np.float32)
        s.m = cv2.GaussianBlur(smooth(thresh, thresh + 50, luma).astype(np.float32), (0, 0), 6)[..., None]; s.k, s.dur, s.t0 = k, dur, t0
    def apply(s, F, t):
        F *= 1 - s.k * (ease_sine_out((t - s.t0) / s.dur) if t > s.t0 else 0) * s.m


class Ghost:
    """dizzy double vision with breathing blur"""
    def __init__(s, shift=26, freq=0.32, alpha=0.36, blur=3.5): s.sh, s.f, s.a, s.b = shift, freq, alpha, blur
    def apply(s, F, t):
        dx = s.sh * (0.55 + 0.45 * math.sin(2 * math.pi * s.f * t)); dy = 0.35 * dx * math.sin(2 * math.pi * 0.21 * t)
        G = cv2.warpAffine(F, np.array([[1, 0, dx], [0, 1, dy]], np.float32), (W, H), borderMode=cv2.BORDER_REFLECT)
        F[:] = F * (1 - s.a) + G * s.a
        sig = s.b * (0.5 + 0.5 * math.sin(2 * math.pi * 0.27 * t + 1.0))
        if sig > 0.6:
            sm = cv2.GaussianBlur(cv2.resize(F, (W // 2, H // 2), interpolation=cv2.INTER_AREA), (0, 0), sig / 2)
            F[:] = cv2.resize(sm, (W, H), interpolation=cv2.INTER_LINEAR) * 0.6 + F * 0.4


class Gain:
    def __init__(s, g): s.g = g
    def apply(s, F, t): F *= s.g


class Gate:
    """run a post only after t_on, ramping in"""
    def __init__(s, post, t_on, ramp=0.3): s.p, s.t_on, s.ramp = post, t_on, ramp
    def apply(s, F, t):
        if t < s.t_on: return
        amp = s.p.amp; s.p.amp = amp * min(1, (t - s.t_on) / s.ramp); s.p.apply(F, t); s.p.amp = amp


class Restore:
    """after a dropped sprite has landed, fade back to the untouched photo (hides the patched plate)"""
    def __init__(s, base, t_on, ramp=0.12): s.b, s.t_on, s.ramp = base.astype(np.float32), t_on, ramp
    def apply(s, F, t):
        if t >= s.t_on: a = min(1, (t - s.t_on) / s.ramp); F[:] = F * (1 - a) + s.b * a


# ---------------------------------------------------------------- cut-out sprite on a plain background
def cutout_on_plain(base, rect):
    """object on a plain studio background -> (full-frame RGBA sprite, dimmed empty plate). GrabCut seeded by the
    distance from a smooth surface fitted to the background outside rect."""
    x0, y0, x1, y1 = rect
    out = np.ones((H, W), bool); out[max(0, y0 - 30):y1 + 30, max(0, x0 - 30):x1 + 30] = False
    ys, xs = np.where(out); sel = np.random.default_rng(0).choice(len(ys), min(20000, len(ys)), replace=False); ys, xs = ys[sel], xs[sel]
    def feats(x, y, deg3=True):
        x = x / W; y = y / H; c = [np.ones_like(x), x, y, x * x, y * y, x * y]
        return np.stack(c + ([x ** 3, y ** 3] if deg3 else []), -1)
    bg = np.zeros(base.shape, np.float32); A = feats(xs.astype(np.float32), ys.astype(np.float32)); Fa = feats(XX, YY)
    for c in range(3):
        coef, *_ = np.linalg.lstsq(A, base[ys, xs, c].astype(np.float32), rcond=None); bg[..., c] = Fa @ coef
    d = np.sqrt(((base.astype(np.float32) - bg) ** 2).sum(-1))
    m = np.full((H, W), cv2.GC_BGD, np.uint8); m[y0:y1, x0:x1] = cv2.GC_PR_BGD
    m[(d > 45) & (m == cv2.GC_PR_BGD)] = cv2.GC_PR_FGD
    core = cv2.erode((d > 70).astype(np.uint8), np.ones((15, 15), np.uint8)); m[(core > 0) & (m != cv2.GC_BGD)] = cv2.GC_FGD
    bs = cv2.resize(base, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA); ms = cv2.resize(m, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_NEAREST)
    cv2.grabCut(bs, ms, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
    fg = cv2.resize(np.isin(ms, (1, 3)).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR)
    fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    k, cc, st, _ = cv2.connectedComponentsWithStats(fg)
    if k > 1: fg = (cc == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
    ff = np.pad(fg.copy(), 1); cv2.floodFill(ff, None, (0, 0), 2); fg[ff[1:-1, 1:-1] == 0] = 1
    alpha = cv2.GaussianBlur(fg.astype(np.float32), (0, 0), 1.2)
    hole = cv2.dilate(fg, np.ones((31, 31), np.uint8))
    band = (cv2.dilate(hole, np.ones((241, 241), np.uint8)) - cv2.dilate(hole, np.ones((21, 21), np.uint8))) > 0
    luma = cv2.cvtColor(base, cv2.COLOR_BGR2GRAY); band &= luma > np.percentile(luma[band], 35)
    by, bx = np.where(band); sel = np.random.default_rng(1).choice(len(by), min(20000, len(by)), replace=False); by, bx = by[sel], bx[sel]
    A2 = feats(bx.astype(np.float32), by.astype(np.float32), False); F2 = feats(XX, YY, False); bg2 = np.zeros(base.shape, np.float32)
    for c in range(3):
        coef, *_ = np.linalg.lstsq(A2, base[by, bx, c].astype(np.float32), rcond=None); bg2[..., c] = F2 @ coef
    soft = cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 14)[..., None]
    plate = bg2 * soft + base.astype(np.float32) * (1 - soft)
    plate = np.clip(cv2.GaussianBlur(plate, (0, 0), 5) * 0.55, 0, 255).astype(np.uint8)   # dim until the object lands
    return np.dstack([base, (alpha * 255).astype(np.uint8)]), plate


class Sprite:
    """full-frame RGBA sprite moved by motion(t) -> (dx, dy, deg, sx, sy, blur) about pivot"""
    def __init__(s, rgba, motion, pivot): s.rgba, s.motion, s.pivot = rgba, motion, pivot
    def draw(s, F, t):
        dx, dy, deg, sx, sy, blur = s.motion(t); px, py = s.pivot; a = math.radians(deg); ca, sa = math.cos(a), math.sin(a)
        M = np.array([[ca * sx, -sa * sy, 0], [sa * sx, ca * sy, 0]], np.float32)
        M[:, 2] = (M[:, :2] @ np.array([-px, -py], np.float32)) + np.array([px + dx, py + dy], np.float32)
        src = s.rgba
        if blur > 0.5: k = int(blur) * 2 + 1; src = cv2.blur(src, (max(1, k // 3), k))
        out = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
        al = out[..., 3:4].astype(np.float32) / 255; F[:] = F * (1 - al) + out[..., :3].astype(np.float32) * al


def drop_motion(fy=-1750, d=0.34, t0=0.04):
    def m(t):
        tt = t - t0
        if tt < 0: return 0, fy, 0, 1, 1, 0
        if tt < d: return 0, fy * (1 - ease_p3in(tt / d)), 0, 1, 1, 10 * (tt / d)
        return 0, 0, 0, 1, 1, 0
    return m


# ---------------------------------------------------------------- fx factory (JSON -> objects)
def _color(c, default):
    if c is None: return default
    if c == 'warm': return WARM
    if c == 'cool': return COOL
    return tuple(c)


def build_fx(base, specs):
    """returns (plate, warps, posts, sprites, posts2, landing_time) for one shot from its "fx" list"""
    plate, warps, posts, sprites, posts2, land = base, [], [], [], [], None
    for f in specs or []:
        k = f['type']; reg = region(f.get('region'))
        if k == 'fire':
            posts.append(Glow(base, f.get('thresh', 165), f.get('amp', 0.5), flicker=True, color=_color(f.get('color'), WARM)))
        elif k == 'glow':
            b = f.get('band'); posts.append(Glow(base, f.get('thresh', 200), f.get('amp', 0.3), f.get('freq', 0.5),
                                                  b['origin'] if b else None, b['dir'] if b else None, b.get('wl', 500) if b else 380,
                                                  f.get('flicker', False), _color(f.get('color'), COOL)))
        elif k == 'rise': warps.append(Rise(reg, f.get('amp', 10), f.get('cell', 100), f.get('speed', 90)))
        elif k == 'flow': warps.append(Flow(f.get('amp', 6), f.get('cell', 260), f.get('freq', 0.2), reg if 'region' in f else None))
        elif k == 'breath': warps.append(Breath(f['c'], f.get('r', 300), f.get('amp', 0.02), f.get('freq', 0.6), f.get('prog', False), f.get('t0', 0), f.get('dur', 1)))
        elif k in ('sway', 'rot'): warps.append(Rot(f['c'], f.get('r', 300), f.get('deg', 3), f.get('freq', 0.8), f.get('phase', 0)))
        elif k == 'push': warps.append(Push(f['c'], f.get('r_in', 300), f.get('r_out', 900), f.get('amp', 60), f.get('dur', 3)))
        elif k == 'pour': posts.append(Pour(base, reg, f.get('speed', 200), f.get('period', 160), f.get('dir', 'down') == 'up'))
        elif k == 'zoomloop': posts.append(ZoomLoop(f.get('c', (540, 960)), f.get('period', 3), f.get('smax', 1.3)))
        elif k == 'fade_bright': posts.append(Fade(base, f.get('thresh', 70), f.get('k', 0.6), f.get('dur', 3), f.get('t0', 0.3)))
        elif k == 'ghost': posts.append(Ghost(f.get('shift', 26), f.get('freq', 0.32), f.get('alpha', 0.36), f.get('blur', 3.5)))
        elif k == 'gain': posts.append(Gain(f.get('g', 1.2)))
        elif k == 'drop_in':
            rgba, plate = cutout_on_plain(base, f['rect']); d = f.get('dur', 0.34)
            sprites.append(Sprite(rgba, drop_motion(d=d), f.get('pivot', (540, 1100)))); land = 0.04 + d
            posts2.append(Restore(base, land))
            if f.get('fire_after'): posts2.append(Gate(Glow(base, f.get('thresh', 175), f.get('amp', 0.6), flicker=True, color=WARM), land + 0.1))
        else:
            raise ValueError(f'unknown fx type {k}')
    return plate, warps, posts, sprites, posts2, land


# ---------------------------------------------------------------- captions (two lines, colour-coded line 2)
GRAD = {'gold': ['#FFF6D2', '#FFD877', '#F0A92E', '#C27A16'], 'ice': ['#FFFFFF', '#EEF4FF', '#E4EEFF', '#A9C6F2'],
        'cyan': ['#E6FCFF', '#7FE3FF', '#2CA8EE', '#1673C4'], 'green': ['#F4FFD9', '#B6EE6E', '#6CC23A', '#3E8A22'],
        'red': ['#FFE9E4', '#FF9C86', '#E8452F', '#A8201A'], 'white': ['#FFFFFF', '#FFFFFF', '#F2F2F2', '#DADADA']}
GLOW = {'gold': (50, 176, 255), 'ice': (255, 210, 170), 'cyan': (255, 200, 60), 'green': (80, 220, 130),
        'red': (60, 80, 255), 'white': (230, 230, 230)}   # BGR


def hexbgr(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (4, 2, 0))


def render_line(text, size, fill_grad=None, glow=None):
    """premultiplied float RGBA image of one caption line: gradient (or cream) fill, drop shadow, soft glow"""
    f = ImageFont.truetype(FONT_PATH, size); pad = 40
    bb = f.getbbox(text); tw, th = bb[2] - bb[0] + 2 * pad, bb[3] + 2 * pad
    mask = Image.new('L', (tw, th), 0); ImageDraw.Draw(mask).text((pad - bb[0], pad), text, font=f, fill=255)
    m = np.array(mask, np.float32) / 255
    if fill_grad:
        stops = [np.array(hexbgr(c), np.float32) for c in fill_grad]; ys = np.linspace(0, 1, th)
        t0, t1 = (pad + bb[1]) / th, (pad + bb[3]) / th; yy = np.clip((ys - t0) / (t1 - t0), 0, 1)
        col = np.stack([np.interp(yy, [0, 0.42, 0.74, 1.0], [s[c] for s in stops]) for c in range(3)], -1)
        rgb = np.repeat(col[:, None, :], tw, axis=1)
    else:
        rgb = np.ones((th, tw, 3), np.float32) * np.array([232, 247, 255], np.float32)
    sh = cv2.GaussianBlur(np.roll(m, 5, axis=0), (0, 0), 5) * 0.75
    out_rgb = np.zeros((th, tw, 3), np.float32); out_a = np.zeros((th, tw), np.float32)
    if glow is not None:
        g = cv2.GaussianBlur(m, (0, 0), 16) * 0.45; out_rgb = np.array(glow, np.float32) * g[..., None]; out_a = g
    out_rgb = out_rgb * (1 - sh[..., None]); out_a = sh + out_a * (1 - sh)
    out_rgb = rgb * m[..., None] + out_rgb * (1 - m[..., None]); out_a = m + out_a * (1 - m)
    return np.dstack([out_rgb, out_a]).astype(np.float32), pad, bb


def fit_size(text, base, maxw=930):
    if not text: return base
    return int(min(base, 100 * maxw / ImageFont.truetype(FONT_PATH, 100).getlength(text)))


def build_caps(caps, l1_size=66, l2_size=120):
    out = []
    for c in caps:
        l1, l2, col = c.get('l1', ''), c.get('l2', ''), c.get('color', 'gold')
        s1 = fit_size(l1, l1_size); s2 = fit_size(l2, l2_size)
        a = render_line(l1, s1, None, (150, 214, 255)) if l1 else None
        b = render_line(l2, s2, GRAD[col], GLOW[col]) if l2 else None
        out.append((c['t'], a, s1, b, s2))
    return out


def blit(F, img, x, y, alpha=1.0, scale=1.0, origin=(0.0, 1.0)):
    """img: premultiplied float RGBA. origin: scaling anchor as a fraction of img"""
    if alpha <= 0.01: return
    h, w = img.shape[:2]
    if abs(scale - 1) > 0.01:
        nw, nh = max(1, int(w * scale)), max(1, int(h * scale)); x += (w - nw) * origin[0]; y += (h - nh) * origin[1]
        img = cv2.resize(img, (nw, nh), interpolation=cv2.INTER_LINEAR); h, w = nh, nw
    x, y = int(round(x)), int(round(y)); x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return
    sub = img[y0 - y:y1 - y, x0 - x:x1 - x]; a = sub[..., 3:4] * alpha
    F[y0:y1, x0:x1] = F[y0:y1, x0:x1] * (1 - a) + sub[..., :3] * alpha


def pil_rgba(im):
    """PIL RGBA -> premultiplied float BGR+A for blit"""
    a = np.array(im, np.float32) / 255; return np.dstack([a[..., [2, 1, 0]] * 255 * a[..., 3:4], a[..., 3]]).astype(np.float32)
