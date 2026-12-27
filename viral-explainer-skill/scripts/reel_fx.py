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
    """RGBA sprite moved by motion(t) -> (dx, dy, deg, sx, sy, blur) about pivot (frame coords).
    rgba is full-frame, or a crop whose top-left sits at origin"""
    def __init__(s, rgba, motion, pivot, origin=(0, 0)): s.rgba, s.motion, s.pivot, s.origin = rgba, motion, pivot, origin
    def draw(s, F, t):
        dx, dy, deg, sx, sy, blur = s.motion(t); px, py = s.pivot; a = math.radians(deg); ca, sa = math.cos(a), math.sin(a)
        M = np.array([[ca * sx, -sa * sy, 0], [sa * sx, ca * sy, 0]], np.float32); ox, oy = s.origin
        M[:, 2] = (M[:, :2] @ np.array([ox - px, oy - py], np.float32)) + np.array([px + dx, py + dy], np.float32)
        src = s.rgba
        if blur > 0.5: k = int(blur) * 2 + 1; src = cv2.blur(src, (k, max(1, k // 3)))
        out = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
        al = out[..., 3:4].astype(np.float32) / 255; F[:] = F * (1 - al) + out[..., :3].astype(np.float32) * al


def cut_plain_any(img, crop=True):
    """an object on a plain studio background (any image size) or an RGBA PNG -> (RGBA crop, alpha area).
    The background is a smooth surface fitted to the image border; GrabCut does the edge."""
    if img.ndim == 3 and img.shape[2] == 4:
        a = img[..., 3]
    else:
        bgr = img[..., :3]; h, w = bgr.shape[:2]; sc = 640 / max(h, w)
        sm = cv2.resize(bgr, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA); sh, sw = sm.shape[:2]
        lab = cv2.cvtColor(sm, cv2.COLOR_BGR2LAB).astype(np.float32)
        b = 10; edge = np.zeros((sh, sw), bool); edge[:b] = edge[-b:] = True; edge[:, :b] = edge[:, -b:] = True
        gy, gx = np.mgrid[0:sh, 0:sw].astype(np.float32); gx /= sw; gy /= sh
        G = np.stack([np.ones_like(gx), gx, gy, gx * gx, gy * gy, gx * gy], -1); A = G[edge]; bg = np.zeros_like(lab)
        for c in range(3):
            coef, *_ = np.linalg.lstsq(A, lab[..., c][edge], rcond=None); bg[..., c] = G @ coef
        d = np.sqrt((((lab - bg) * np.array([0.55, 1.6, 1.6], np.float32)) ** 2).sum(-1))
        d8 = np.clip(d * 3, 0, 255).astype(np.uint8); thr, _ = cv2.threshold(d8, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        thr = max(thr / 3, 9.0)
        m = np.full((sh, sw), cv2.GC_PR_BGD, np.uint8); m[d > thr * 0.75] = cv2.GC_PR_FGD
        m[cv2.erode((d > thr * 1.5).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0] = cv2.GC_FGD; m[edge] = cv2.GC_BGD
        cv2.grabCut(sm, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 5, cv2.GC_INIT_WITH_MASK)
        fg = np.isin(m, (cv2.GC_FGD, cv2.GC_PR_FGD)).astype(np.uint8)
        fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        k, cc, st, _ = cv2.connectedComponentsWithStats(fg)
        if k > 1:
            big = st[1:, cv2.CC_STAT_AREA].max(); keep = [i + 1 for i in range(k - 1) if st[i + 1, cv2.CC_STAT_AREA] >= 0.06 * big]
            fg = np.isin(cc, keep).astype(np.uint8)
        ff = np.pad(fg.copy(), 1); cv2.floodFill(ff, None, (0, 0), 2); fg[ff[1:-1, 1:-1] == 0] = 1
        a = cv2.resize(cv2.GaussianBlur(fg.astype(np.float32), (0, 0), 0.8), (w, h), interpolation=cv2.INTER_LINEAR)
        a = np.clip((a - 0.5) * 2.2 + 0.5, 0, 1); a = (cv2.GaussianBlur(a, (0, 0), 1.0) * 255).astype(np.uint8)
        img = np.dstack([bgr, a])
    img = _defringe(img)
    a = img[..., 3]; ys, xs = np.where(a > 60)
    if len(ys) == 0: raise SystemExit('no object found in an image (use a plain background)')
    if not crop: return img, float((a > 127).sum())
    y0, y1, x0, x1 = max(0, ys.min() - 4), ys.max() + 5, max(0, xs.min() - 4), xs.max() + 5
    return img[y0:y1, x0:x1].copy(), float((a > 127).sum())


def _defringe(rgba):
    """remove the light/dark halo of the old background: edge pixels take the colour of the object just inside,
    and the alpha is pulled in by about a pixel"""
    a = rgba[..., 3].astype(np.float32) / 255; hard = (a > 0.92).astype(np.float32)
    hard = cv2.erode(hard, np.ones((3, 3), np.uint8)); col = rgba[..., :3].astype(np.float32); out = col.copy()
    for sg in (2.0, 5.0):
        num = cv2.GaussianBlur(col * hard[..., None], (0, 0), sg); den = cv2.GaussianBlur(hard, (0, 0), sg)[..., None]
        fill = num / np.maximum(den, 1e-4); edge = (a < 0.92) & (den[..., 0] > 0.02) & (out.sum(-1) == col.sum(-1))
        out[edge] = fill[edge]
    a2 = np.clip((a - 0.18) / 0.82, 0, 1)
    return np.dstack([np.clip(out, 0, 255).astype(np.uint8), (a2 * 255).astype(np.uint8)])


def _match_lab(rgba, ref_stats):
    m = rgba[..., 3] > 160
    if m.sum() < 50: return rgba
    lab = cv2.cvtColor(rgba[..., :3], cv2.COLOR_BGR2LAB).astype(np.float32); mu = lab[m].mean(0); sd = lab[m].std(0) + 1e-3
    rmu, rsd = ref_stats; lab = (lab - mu) * np.clip(rsd / sd, 0.7, 1.4) + rmu
    out = rgba.copy(); out[..., :3] = cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR); return out


def _soft_disc(r, color, sigma=0.45):
    s = int(r * 2.6) | 1; c = s // 2; yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
    a = np.exp(-(((xx - c) ** 2 + (yy - c) ** 2) / (2 * (sigma * r) ** 2))); img = np.zeros((s, s, 4), np.float32)
    img[..., :3] = color; img[..., 3] = a; return img


class Flipbook:
    """a run cycle (or any pose cycle) from 1..n pose images: each pose is cut from its plain background, scaled to
    one size, colour-matched to the first pose, anchored at its feet, and the poses are switched at `fps` while the
    motion moves it. Adds a ground shadow and dust puffs behind the feet."""
    def __init__(s, imgs, fps, pos, height, mot, flip=False, pingpong=False, match=True, shadow=0.35, dust=True,
                 dust_color=(150, 170, 190), t0=0.0, cycle_when_still=False):
        cuts = [cut_plain_any(im) for im in imgs]
        hs = [c.shape[0] for c, _ in cuts]; areas = [ar for _, ar in cuts]; gs = height / float(np.median(hs)); ma = float(np.median(areas))
        ref = None; s.frames = []
        for c, ar in cuts:
            k = gs * float(np.clip(math.sqrt(ma / max(ar, 1)), 0.85, 1.18))
            c = cv2.resize(c, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
            if flip: c = c[:, ::-1].copy()
            if match:
                if ref is None:
                    mm = c[..., 3] > 160; lab = cv2.cvtColor(c[..., :3], cv2.COLOR_BGR2LAB).astype(np.float32)
                    ref = (lab[mm].mean(0), lab[mm].std(0) + 1e-3)
                else: c = _match_lab(c, ref)
            al = c[..., 3].astype(np.float32) / 255; cols = al.sum(0); ax = float((cols * np.arange(len(cols))).sum() / max(cols.sum(), 1))
            rows = np.where(al.max(1) > 0.5)[0]; ay = float(rows.max()) if len(rows) else c.shape[0] - 1
            s.frames.append((c.astype(np.float32), ax, ay))
        s.n = len(s.frames); s.fps, s.pos, s.m, s.pp, s.t0 = fps, pos, mot, pingpong, t0
        s.shadow, s.dust, s.always = shadow, dust, cycle_when_still
        s.w = float(np.median([f[0].shape[1] for f in s.frames])); s.h = height
        s.sh_img = _soft_disc(60, (0, 0, 0), 0.5); s.puff = _soft_disc(40, dust_color, 0.42)

    def _idx(s, lt):
        if s.n == 1: return 0
        moving = getattr(s.m, 'moving', None)
        if moving is not None and not moving(lt) and not s.always: return 0
        i = int(max(lt, 0) * s.fps)
        if s.pp and s.n > 2: p = 2 * s.n - 2; i %= p; return i if i < s.n else p - i
        return i % s.n

    def _paste(s, F, img, x0, y0):
        h, w = img.shape[:2]; X0, Y0 = max(0, int(x0)), max(0, int(y0)); X1, Y1 = min(W, int(x0) + w), min(H, int(y0) + h)
        if X1 <= X0 or Y1 <= Y0: return
        sub = img[Y0 - int(y0):Y1 - int(y0), X0 - int(x0):X1 - int(x0)]; al = sub[..., 3:4]
        F[Y0:Y1, X0:X1] = F[Y0:Y1, X0:X1] * (1 - al) + sub[..., :3] * al

    def draw(s, F, t):
        lt = t - s.t0; dx, dy, deg, sx, sy, blur = s.m(max(lt, 0.0))
        gx, gy = s.m.ground(max(lt, 0.0)) if hasattr(s.m, 'ground') else (dx, dy)
        px, py = s.pos[0] + gx, s.pos[1] + gy; bob = max(0.0, gy - dy)
        if s.shadow > 0:                                                    # ground shadow, fainter while airborne
            sw_ = s.w * 0.62 * sx; shh = max(12.0, s.w * 0.07); k = 1 - 0.45 * min(1, bob / max(s.h * 0.12, 1))
            img = cv2.resize(s.sh_img, (int(sw_), int(shh * 2))); img[..., 3] *= s.shadow * k
            s._paste(F, img, px - sw_ / 2, py - shh)
        if s.dust and hasattr(s.m, 'ground'):                                 # puffs kicked up behind the feet
            rate = max(s.fps / max(s.n, 1), 2.0); ddir = getattr(s.m, 'dir', 1)
            for j in range(int(lt * rate) - 4, int(lt * rate) + 1):
                ts = j / rate; age = lt - ts
                if ts < 0 or not (0 <= age < 0.6) or (hasattr(s.m, 'moving') and not s.m.moving(ts)): continue
                qx, qy = s.m.ground(ts); r = (0.10 + 0.22 * ease_p2out(age / 0.6)) * s.h; a = 0.42 * (1 - age / 0.6)
                img = cv2.resize(s.puff, (int(r * 2.6) | 1, int(r * 1.6) | 1)); img[..., 3] *= a
                cx = s.pos[0] + qx - ddir * (s.w * 0.38 + 40 * age); cy = s.pos[1] + qy - 0.35 * r - 30 * age
                s._paste(F, img, cx - img.shape[1] / 2, cy - img.shape[0] / 2)
        img, ax, ay = s.frames[s._idx(lt)]
        a = math.radians(deg); ca, sa = math.cos(a), math.sin(a)
        M = np.array([[ca * sx, -sa * sy, 0], [sa * sx, ca * sy, 0]], np.float32)
        tx, ty = s.pos[0] + dx, s.pos[1] + dy; M[:, 2] = np.array([tx, ty], np.float32) - M[:, :2] @ np.array([ax, ay], np.float32)
        h, w = img.shape[:2]; corners = np.array([[0, 0, 1], [w, 0, 1], [0, h, 1], [w, h, 1]], np.float32) @ M.T
        X0, Y0 = np.floor(corners.min(0)).astype(int) - 2; X1, Y1 = np.ceil(corners.max(0)).astype(int) + 2
        X0, Y0, X1, Y1 = max(0, X0), max(0, Y0), min(W, X1), min(H, Y1)
        if X1 <= X0 or Y1 <= Y0: return
        M2 = M.copy(); M2[:, 2] -= (X0, Y0)
        out = cv2.warpAffine(img, M2, (X1 - X0, Y1 - Y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
        if blur > 0.5: k = int(blur) * 2 + 1; out = cv2.blur(out, (k, 1))
        al = out[..., 3:4] / 255.0; F[Y0:Y1, X0:X1] = F[Y0:Y1, X0:X1] * (1 - al) + out[..., :3] * al


class Highlight:
    """glowing outline around one object of a still (the 'look here' moment): a bright rim just outside the object's
    edge plus a soft glow, fading in at t0, optionally pulsing, optionally brightening the object itself"""
    def __init__(s, alpha, color=(110, 255, 120), width=9, glow=22, t0=0.0, ramp=0.18, pulse=0.25, fill=0.0):
        m = (alpha > 0.5).astype(np.uint8); k = max(3, int(width) | 1)
        band = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))).astype(np.float32) - m
        band = cv2.GaussianBlur(band, (0, 0), 1.6)
        small = cv2.resize(band, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA)
        halo = cv2.resize(cv2.GaussianBlur(small, (0, 0), glow / 4), (W, H), interpolation=cv2.INTER_LINEAR)
        halo *= 1.0 / max(halo.max(), 1e-3)
        s.add = ((band * 1.0 + halo * 0.7)[..., None] * np.array(color, np.float32)).astype(np.float32)
        s.inner = (alpha.astype(np.float32) * fill)[..., None]; s.t0, s.ramp, s.pulse = t0, ramp, pulse
    def apply(s, F, t):
        if t < s.t0: return
        k = min(1.0, (t - s.t0) / s.ramp) * (1 - s.pulse + s.pulse * (0.5 + 0.5 * math.cos(2 * math.pi * 1.4 * (t - s.t0))))
        if s.inner.any(): F += (255 - F) * s.inner * k
        F += s.add * k


class Stream:
    """air, water or light flowing along a path: glowing dashes travel along a polyline in a loop (x-ray shots:
    air going through a valve, blood through a vessel, current along a wire). Drawn additively with a soft glow."""
    def __init__(s, path, count=26, speed=420, color=(255, 235, 200), width=4, length=34, spread=10, t0=0.0,
                 seed=0, fade_in=0.3, glow=1.0):
        P = np.array(path, np.float32); seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
        s.P, s.cum = P, np.concatenate([[0], np.cumsum(seg)]); s.L = float(s.cum[-1])
        r = np.random.default_rng(seed); s.ph = r.random(count); s.off = r.normal(0, spread, count)
        s.sp = speed * (0.8 + 0.4 * r.random(count)); s.col = np.array(color, np.float32)
        s.w, s.len, s.t0, s.fade, s.glow = width, length, t0, fade_in, glow
    def at(s, d):
        d = min(max(d, 0), s.L); i = min(int(np.searchsorted(s.cum, d, side='right')) - 1, len(s.P) - 2)
        a, b = s.P[i], s.P[i + 1]; seg = max(s.cum[i + 1] - s.cum[i], 1e-3); q = (d - s.cum[i]) / seg
        tang = (b - a) / seg; return a + (b - a) * q, np.array([-tang[1], tang[0]], np.float32)
    def apply(s, F, t):
        if t < s.t0: return
        lt = t - s.t0; k = min(1.0, lt / max(s.fade, 1e-3)); canvas = np.zeros((H // 2, W // 2), np.float32)
        for ph, off, sp in zip(s.ph, s.off, s.sp):
            d = (ph * s.L + sp * lt) % s.L; e = 1.0 - abs(2 * d / s.L - 1) ** 6        # fade at both path ends
            p1, n1 = s.at(d); p0, _ = s.at(d - s.len)
            q1, q0 = (p1 + n1 * off) / 2, (p0 + n1 * off) / 2
            cv2.line(canvas, (int(q0[0] * 4), int(q0[1] * 4)), (int(q1[0] * 4), int(q1[1] * 4)), float(e),
                     max(1, int(s.w / 2)), cv2.LINE_AA, shift=2)
        g = cv2.GaussianBlur(canvas, (0, 0), 3.5) * 1.6 * s.glow + canvas
        g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)
        F += np.clip(g, 0, 1.5)[..., None] * s.col * (0.9 * k)


def rowfill(img, hole):
    """fill a hole row by row between its left and right edges, soften, and borrow fine texture from the plainest
    neighbouring patch so the fill is not flat"""
    out = img.astype(np.float32).copy()
    for y in np.where(hole.any(1))[0]:
        xs = np.where(hole[y])[0]
        for r in np.split(xs, np.where(np.diff(xs) > 1)[0] + 1):
            a, b = r[0], r[-1]
            L = out[y, max(a - 3, 0):a].mean(0) if a > 0 else None
            Rr = out[y, b + 1:min(b + 4, W)].mean(0) if b + 1 < W else None
            L = Rr if L is None else L; Rr = L if Rr is None else Rr
            w = np.linspace(0, 1, b - a + 1)[:, None]; out[y, a:b + 1] = L * (1 - w) + Rr * w
    sm = cv2.GaussianBlur(out, (0, 0), sigmaX=3, sigmaY=6)
    bf = img.astype(np.float32); hp = bf - cv2.GaussianBlur(bf, (0, 0), 5)
    xs = np.where(hole.any(0))[0]; ys = np.where(hole.any(1))[0]; wid, hei = xs[-1] - xs[0] + 60, ys[-1] - ys[0] + 60
    hm = hole > 0; best = None
    for axis, sh in ((1, wid), (1, -wid), (0, hei), (0, -hei)):
        lo = (xs[0] if axis == 1 else ys[0]) - sh; hi = (xs[-1] if axis == 1 else ys[-1]) - sh
        if lo < 0 or hi >= (W if axis == 1 else H): continue
        cand = np.roll(hp, sh, axis=axis); v = float(np.abs(cand[hm]).mean())
        if best is None or v < best[0]: best = (v, cand)
    tex = best[1] if best is not None else np.zeros_like(hp)
    return np.where(hole[..., None] > 0, sm + tex * 0.9, out)


def patch_fill(img, hole):
    """fill a hole with real texture: search shifted copies of the image for the patch whose surroundings match and
    which holds no edges (no other object), copy it in and blend with seamless cloning; rowfill if nothing fits"""
    hole = (hole > 0).astype(np.uint8); ys, xs = np.where(hole > 0)
    if len(ys) == 0: return img.astype(np.float32)
    ring = (cv2.dilate(hole, np.ones((25, 25), np.uint8)) > 0) & (hole == 0); ry, rx = np.where(ring)
    imf = img.astype(np.float32); gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    lap = cv2.GaussianBlur(np.abs(cv2.Laplacian(gray, cv2.CV_32F)), (0, 0), 3)
    e_ring = float(lap[ry, rx].mean()); e_hi_ring = float(np.percentile(lap[ry, rx], 60)); best = None
    sub = slice(None, None, max(1, len(ys) // 4000)); hy, hx = ys[sub], xs[sub]; sr = slice(None, None, max(1, len(ry) // 3000))
    for dy in range(-720, 721, 60):
        for dx in range(-720, 721, 60):
            if dx == 0 and dy == 0: continue
            if xs.min() + dx < 0 or xs.max() + dx >= W or ys.min() + dy < 0 or ys.max() + dy >= H: continue
            if ry.min() + dy < 0 or ry.max() + dy >= H or rx.min() + dx < 0 or rx.max() + dx >= W: continue
            if hole[hy + dy, hx + dx].any(): continue                       # source must not overlap the hole
            ls = lap[hy + dy, hx + dx]; e_src = float(ls.mean()); e_hi = float(np.percentile(ls, 97))
            ring_d = float(np.abs(imf[ry[sr] + dy, rx[sr] + dx] - imf[ry[sr], rx[sr]]).mean())
            v = (ring_d + 3.0 * max(0.0, e_src - 1.1 * e_ring) + 2.0 * max(0.0, e_hi - 2.5 * e_hi_ring)
                 + 0.25 * e_src + 0.004 * (abs(dx) + abs(dy)))
            if best is None or v < best[0]: best = (v, dx, dy)
    if best is None: return rowfill(img, hole)
    _, dx, dy = best; src = img.copy(); big = cv2.dilate(hole, np.ones((9, 9), np.uint8)); by, bx = np.where(big > 0)
    ok = (by + dy >= 0) & (by + dy < H) & (bx + dx >= 0) & (bx + dx < W); src[by[ok], bx[ok]] = img[by[ok] + dy, bx[ok] + dx]
    try:
        c = (int((xs.min() + xs.max()) / 2), int((ys.min() + ys.max()) / 2))
        return cv2.seamlessClone(src, img, hole * 255, c, cv2.NORMAL_CLONE).astype(np.float32)
    except cv2.error:
        return rowfill(img, hole)


def grabcut_sprite(base, rect, plate=None, bgpt=None, iters=5, mask_only=False, min_part=1.0):
    """cut an object (animal, prop, hand) out of a natural background. rect = box around it; bgpt = a point on plain
    background if the box edges are busy. Returns (full-frame RGBA sprite, plate with the hole filled).
    Pass the current plate to cut several objects from one image."""
    x0, y0, x1, y1 = rect; plate = base if plate is None else plate
    lab = cv2.cvtColor(base, cv2.COLOR_BGR2LAB).astype(np.float32); pad = 30
    ring = np.ones(base.shape[:2], bool); ring[max(0, y0 - pad):y1 + pad, max(0, x0 - pad):x1 + pad] = False
    near = np.zeros(base.shape[:2], bool); near[max(0, y0 - 90):y1 + 90, max(0, x0 - 90):x1 + 90] = True
    bgc = (np.median(lab[ring & near], 0) if bgpt is None else
           np.median(lab[bgpt[1] - 25:bgpt[1] + 25, bgpt[0] - 25:bgpt[0] + 25].reshape(-1, 3), 0))
    d = np.sqrt(((lab[..., 1] - bgc[1]) * 2.2) ** 2 + ((lab[..., 2] - bgc[2]) * 0.7) ** 2 + ((lab[..., 0] - bgc[0]) * 0.12) ** 2)
    inside = np.zeros(base.shape[:2], bool); inside[y0:y1, x0:x1] = True
    d8 = np.clip(d * 4, 0, 255).astype(np.uint8)
    otsu, _ = cv2.threshold(d8[y0:y1, x0:x1], 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU); otsu /= 4
    m = np.full(base.shape[:2], cv2.GC_BGD, np.uint8); m[inside] = cv2.GC_PR_BGD
    m[inside & (d > otsu * 0.85)] = cv2.GC_PR_FGD
    m[cv2.erode(((d > otsu * 1.5) & inside).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0] = cv2.GC_FGD
    cv2.grabCut(base, m, None, np.zeros((1, 65)), np.zeros((1, 65)), iters, cv2.GC_INIT_WITH_MASK)
    fg = np.isin(m, (cv2.GC_FGD, cv2.GC_PR_FGD)).astype(np.uint8)
    fg = cv2.morphologyEx(cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    k, cc, st, _ = cv2.connectedComponentsWithStats(fg)
    if k > 1:
        ar = st[1:, cv2.CC_STAT_AREA]; fg = np.isin(cc, [i + 1 for i in range(k - 1) if ar[i] >= min_part * ar.max()]).astype(np.uint8)
    ff = np.pad(fg.copy(), 1); cv2.floodFill(ff, None, (0, 0), 2); fg[ff[1:-1, 1:-1] == 0] = 1
    a = np.clip(cv2.distanceTransform(fg, cv2.DIST_L2, 5) / 3.0, 0, 1)
    if mask_only: return a
    hole = cv2.dilate(fg, np.ones((25, 25), np.uint8)); inp = patch_fill(plate, hole)
    soft = cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 6)[..., None]
    newplate = (inp * soft + plate.astype(np.float32) * (1 - soft)).astype(np.uint8)
    return np.dstack([base, (a * 255).astype(np.uint8)]), newplate


def motion(spec):
    """JSON motion -> function t -> (dx, dy, deg, sx, sy, blur)
    climb {dx, dy, dur, wig, wf} | bounce {hop, freq, rot} | sway {deg, freq} | float {amp, freq} |
    slide_in {from:[dx,dy], dur, wobble} | drop {dur, from_y} | path {keys:[[t, dx, dy, deg, scale], ...]} |
    run {to:[dx,dy], dur, t0, bob, bob_freq, lean, blur, ease} (exposes .ground/.moving for shadow, dust and pose cycling)"""
    k = spec.get('type', 'sway')
    if k == 'run':
        tx, ty = spec.get('to', (900, 0)); d = spec.get('dur', 2.0); bob = spec.get('bob', 16); bf = spec.get('bob_freq', 3.0)
        lean = spec.get('lean', 2.5); blur = spec.get('blur', 3); ez = spec.get('ease', 'linear'); t0 = spec.get('t0', 0.0)
        E = {'linear': lambda x: x, 'in': lambda x: x * x, 'out': ease_p2out, 'inout': lambda x: x * x * (3 - 2 * x)}[ez]
        def g(t): q = E(clamp01((t - t0) / d)); return tx * q, ty * q
        def mv(t): return t0 <= t < t0 + d
        def m(t):
            gx, gy = g(t)
            if not mv(t): return gx, gy, 0, 1, 1, 0
            ph = math.pi * bf * (t - t0)
            return gx, gy - bob * abs(math.sin(ph)), lean * math.sin(2 * ph), 1, 1, blur
        m.ground, m.moving, m.dir = g, mv, (1 if tx >= 0 else -1)
        return m
    if k == 'climb':
        dx, dy, d, wig, wf = spec.get('dx', 0), spec.get('dy', -60), spec.get('dur', 3.0), spec.get('wig', 3.0), spec.get('wf', 3.0)
        return lambda t: (dx * ease_sine_out(t / d), dy * ease_sine_out(t / d), wig * math.sin(2 * math.pi * wf * t), 1, 1, 0)
    if k == 'bounce':
        hop, f, rot = spec.get('hop', 90), spec.get('freq', 1.4), spec.get('rot', 12)
        return lambda t: (8 * math.sin(math.pi * f * t), -abs(math.sin(math.pi * f * t)) * hop, rot * math.sin(2 * math.pi * f * t), 1, 1, 0)
    if k == 'sway':
        deg, f = spec.get('deg', 6), spec.get('freq', 0.8)
        return lambda t: (0, 0, deg * math.sin(2 * math.pi * f * t), 1, 1, 0)
    if k == 'float':
        amp, f = spec.get('amp', 20), spec.get('freq', 0.5)
        return lambda t: (0.3 * amp * math.sin(2 * math.pi * f * 0.5 * t), amp * math.sin(2 * math.pi * f * t), 2 * math.sin(2 * math.pi * f * t), 1, 1, 0)
    if k == 'slide_in':
        fx, fy = spec.get('from', (-900, 0)); d = spec.get('dur', 0.42); wob = spec.get('wobble', 2.5)
        def m(t):
            p = ease_p3out(t / d)
            return fx * (1 - p), fy * (1 - p), (0 if t < d else wob * math.sin(2 * math.pi * 2.6 * (t - d))), 1, 1, (14 * (1 - p) if t < d else 0)
        return m
    if k == 'drop':
        d = spec.get('dur', 0.36); fy = spec.get('from_y', -1500); t0 = spec.get('t0', 0.08)
        def m(t):
            tt = t - t0
            if tt < 0: return 0, fy, 0, 1, 1, 0
            if tt < d: return 0, fy * (1 - ease_p3in(tt / d)), 0, 1, 1, 10 * (tt / d)
            q = back_out((tt - d) / 0.32, 3); return 0, 0, 0, 1.05 - 0.05 * q, 0.9 + 0.1 * q, 0
        return m
    if k == 'path':
        keys = sorted(spec['keys'])
        def m(t):
            if t <= keys[0][0]: k0 = keys[0]; return k0[1], k0[2], k0[3] if len(k0) > 3 else 0, *(2 * [k0[4] if len(k0) > 4 else 1]), 0
            for a, b in zip(keys, keys[1:]):
                if t <= b[0]:
                    p = ease_sine_out((t - a[0]) / (b[0] - a[0])) if b[0] > a[0] else 1
                    v = [a[i] + (b[i] - a[i]) * p if i < len(a) and i < len(b) else (1 if i == 4 else 0) for i in range(1, 5)]
                    return v[0], v[1], v[2], v[3] or 1, v[3] or 1, 0
            kl = keys[-1]; return kl[1], kl[2], kl[3] if len(kl) > 3 else 0, *(2 * [kl[4] if len(kl) > 4 else 1]), 0
        return m
    raise ValueError(f'unknown motion {k}')


def drop_motion(fy=-1750, d=0.34, t0=0.04):
    def m(t):
        tt = t - t0
        if tt < 0: return 0, fy, 0, 1, 1, 0
        if tt < d: return 0, fy * (1 - ease_p3in(tt / d)), 0, 1, 1, 10 * (tt / d)
        return 0, 0, 0, 1, 1, 0
    return m


# ---------------------------------------------------------------- layers (2.5D motion graphics: every object its own image)
EASE = {'linear': lambda x: x, 'in': lambda x: x * x, 'out': ease_p2out, 'inout': lambda x: x * x * (3 - 2 * x),
        'back': lambda x: back_out(x), 'in3': ease_p3in, 'out3': ease_p3out}


def load_layer_image(path, height=None, width=None, flip=False):
    """RGBA PNG, or an object on a plain background (cut out automatically) -> (bgr float32, alpha 0..1) crop"""
    im = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    if im is None: raise SystemExit(f'missing layer image {path}')
    if im.ndim == 2: im = cv2.cvtColor(im, cv2.COLOR_GRAY2BGR)
    if im.shape[2] == 4:
        a = im[..., 3]; ys, xs = np.where(a > 8)
        im = _defringe(im[ys.min():ys.max() + 1, xs.min():xs.max() + 1])
    else:
        im, _ = cut_plain_any(im)
    if height or width:
        k = (height / im.shape[0]) if height else (width / im.shape[1])
        im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
    if flip: im = im[:, ::-1].copy()
    return im[..., :3].astype(np.float32), im[..., 3].astype(np.float32) / 255


def load_pose_set(paths, height=None, width=None, flip=False):
    """all poses of one object, cut from their plain backgrounds but kept on their full canvas, so the same anchor
    fraction is the same point in every pose; all are scaled by one factor (the first pose's object -> height)"""
    out, k = [], None
    for pth in paths:
        im = cv2.imread(str(pth), cv2.IMREAD_UNCHANGED)
        if im is None: raise SystemExit(f'missing pose image {pth}')
        if im.ndim == 2: im = cv2.cvtColor(im, cv2.COLOR_GRAY2BGR)
        im = _defringe(im) if im.shape[2] == 4 else cut_plain_any(im, crop=False)[0]
        if k is None:
            ys, xs = np.where(im[..., 3] > 127)
            k = (height / (ys.max() - ys.min() + 1)) if height else (width / (xs.max() - xs.min() + 1)) if width else 1.0
        im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
        if flip: im = im[:, ::-1].copy()
        out.append((im[..., :3].astype(np.float32), im[..., 3].astype(np.float32) / 255))
    return out


def _blit_affine(F, bgr, al, M, opacity=1.0, blur_vec=None):
    """warp a layer (bgr, alpha) with the 2x3 matrix M into F (float BGR), only inside its bounding box"""
    h, w = al.shape; c = np.array([[0, 0, 1], [w, 0, 1], [0, h, 1], [w, h, 1]], np.float32) @ M.T
    pad = 4 + (int(np.hypot(*blur_vec)) if blur_vec is not None else 0)
    X0, Y0 = np.floor(c.min(0)).astype(int) - pad; X1, Y1 = np.ceil(c.max(0)).astype(int) + pad
    X0, Y0, X1, Y1 = max(0, X0), max(0, Y0), min(W, X1), min(H, Y1)
    if X1 <= X0 or Y1 <= Y0 or opacity <= 0.003: return
    M2 = M.copy(); M2[:, 2] -= (X0, Y0); sz = (X1 - X0, Y1 - Y0)
    pm = np.dstack([bgr * al[..., None], al])                       # premultiplied, so blur makes no halo
    out = cv2.warpAffine(pm, M2, sz, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    if blur_vec is not None:
        L = float(np.hypot(*blur_vec))
        if L > 2:
            n = int(L) | 1; k = np.zeros((n, n), np.float32); a = math.atan2(blur_vec[1], blur_vec[0])
            cv2.line(k, (int(n / 2 - math.cos(a) * n / 2), int(n / 2 - math.sin(a) * n / 2)),
                     (int(n / 2 + math.cos(a) * n / 2), int(n / 2 + math.sin(a) * n / 2)), 1.0, 1)
            k /= max(k.sum(), 1e-6); out = cv2.filter2D(out, -1, k)
    A = out[..., 3:4] * opacity; F[Y0:Y1, X0:X1] = F[Y0:Y1, X0:X1] * (1 - A) + out[..., :3] * opacity


class Layer:
    """one object of a 2.5D scene, from its own image, moved by keyframes:
    keys [[t, x, y, rot, scale, opacity, ease], ...] place the layer's anchor point on the frame; enter/exit presets
    (pop, fade, slide, drop, stamp, grow), an idle motion on top, a drop shadow, automatic motion blur, a wipe
    reveal, and parallax against the shot's camera move (parallax > 1 = nearer the camera)."""
    def __init__(s, bgr, al, spec, cam=None, dur=1.0, poses=None):
        s.bgr, s.al = bgr, al; h, w = al.shape
        an = spec.get('anchor', [0.5, 0.5]); s.ax, s.ay = (an[0] * w, an[1] * h) if max(an) <= 1.0 else tuple(an)
        s.id = spec.get('id'); s.attach = spec.get('attach'); s.target = None; s.fall = spec.get('drop_after')
        # poses: name -> (bgr, alpha, ax, ay, shadow alpha); pose_keys [[t, name], ...] switch the image
        s.poses = {}
        for name, (pb, pa, pan) in (poses or {}).items():
            ph, pw = pa.shape; pan = pan or an
            s.poses[name] = (pb, pa) + ((pan[0] * pw, pan[1] * ph) if max(pan) <= 1.0 else tuple(pan))
        s.pkeys = sorted(spec.get('pose_keys', []), key=lambda k: k[0]); s.pose0 = spec.get('pose')
        s.swap = spec.get('swap', 'cut'); s.swap_d = spec.get('swap_dur', 0.08)
        pos = spec.get('pos', [540, 960]); keys = spec.get('keys') or [[0, pos[0], pos[1], spec.get('rot', 0), spec.get('scale', 1), 1]]
        s.keys = [list(k) + [None] * (7 - len(k)) for k in sorted(keys, key=lambda k: k[0])]
        for k in s.keys:
            for i, dv in ((3, 0.0), (4, 1.0), (5, 1.0)):
                if k[i] is None: k[i] = dv
        s.enter, s.exit, s.wipe = spec.get('enter'), spec.get('exit'), spec.get('wipe')
        s.idle = motion(spec['idle']) if spec.get('idle') else None
        s.par = spec.get('parallax', 1.0); s.cam, s.dur = cam, max(dur, 1e-3)
        s.mblur = spec.get('motion_blur', True)
        sh = spec.get('shadow'); s.shspec = sh
        if sh:
            sa = cv2.GaussianBlur(al, (0, 0), sh.get('blur', 12)); s.sh = (sh.get('dx', 10), sh.get('dy', 18), sa, sh.get('opacity', 0.35))
        else: s.sh = None
        s.shcache = {}

    def _keys(s, t):
        K = s.keys
        if t <= K[0][0]: return K[0][1:6]
        for a, b in zip(K, K[1:]):
            if t <= b[0]:
                e = EASE.get(b[6] or 'inout', EASE['inout']); q = e((t - a[0]) / max(b[0] - a[0], 1e-6))
                return [a[i] + (b[i] - a[i]) * q for i in range(1, 6)]
        return K[-1][1:6]

    def _preset(s, spec, t, out):
        """offsets (dx, dy, drot, scale_mul, op_mul) of an enter (out=False) or exit (out=True) preset"""
        if not spec: return 0, 0, 0, 1, 1
        t0, d = spec.get('t0', 0.0), spec.get('dur', 0.35); kind = spec.get('type', 'pop')
        if out:
            if t < t0: return 0, 0, 0, 1, 1
            p = 1 - clamp01((t - t0) / d)
        else:
            if t < t0: return 0, 0, 0, 1, 0
            p = clamp01((t - t0) / d)
        if p >= 1: return 0, 0, 0, 1, 1
        if kind == 'fade': return 0, 0, 0, 1, p
        if kind == 'pop': return 0, 0, 0, max(back_out(p, 2.6), 0.001), min(1, p * 4)
        if kind == 'grow': return 0, 0, 0, max(ease_p3out(p), 0.001), min(1, p * 3)
        if kind == 'stamp': return 0, 0, 0, 1 + 0.9 * (1 - ease_p3in(p)), min(1, p * 3)
        if kind == 'drop': return 0, -spec.get('dist', 1400) * (1 - ease_p3in(p)), 0, 1, 1
        if kind == 'slide':
            dirs = {'left': (-1, 0), 'right': (1, 0), 'top': (0, -1), 'bottom': (0, 1)}
            fx, fy = spec['from'] if isinstance(spec.get('from'), list) else dirs[spec.get('from', 'right')]
            dist = spec.get('dist', 1100); q = 1 - ease_p3out(p)
            return fx * dist * q, fy * dist * q, spec.get('rot', 0) * q, 1, 1
        raise ValueError(f'unknown enter/exit {kind}')

    def _attached(s, t):
        a = s.attach
        return a is not None and s.target is not None and a.get('t0', -1e9) <= t < a.get('t1', 1e9)

    def _follow(s, t):
        """position while held by another layer: the target's anchor plus an offset that turns with it"""
        tx, ty, tr, tsx, tsy, _ = s.target.state(t); ox, oy = s.attach.get('offset', [0, 0]); a = math.radians(tr)
        return (tx + (ox * math.cos(a) - oy * math.sin(a)) * tsx, ty + (ox * math.sin(a) + oy * math.cos(a)) * tsy,
                tr + s.attach.get('rot', 0))

    def state(s, t):
        x, y, rot, sc, op = s._keys(t)
        if s.attach is not None and s.target is not None:
            t0a, t1a = s.attach.get('t0', -1e9), s.attach.get('t1', 1e9)
            if t0a <= t < t1a:
                x, y, rot = s._follow(t)
            elif t >= t1a and s.fall:                                    # released: falls from where it was let go
                x1, y1, r1 = s._follow(t1a - 1e-4); tt = t - t1a; d = s.fall.get('dur', 0.45)
                q = ease_p3in(clamp01(tt / d)); y = y1 + (s.fall.get('to_y', y1 + 500) - y1) * q
                x = x1 + s.fall.get('dx', 0) * q; rot = r1 + s.fall.get('rot', 90) * q
                if tt > d and s.fall.get('hide', False): op = 0
        for spec, out in ((s.enter, False), (s.exit, True)):
            dx, dy, dr, sm, om = s._preset(spec, t, out); x += dx; y += dy; rot += dr; sc *= sm; op *= om
        sx = sy = 1.0
        if s.idle:
            dx, dy, dr, sx, sy, _ = s.idle(t); x += dx; y += dy; rot += dr
        if s.cam is not None and s.par != 1.0:                         # parallax: extra zoom about the camera focus
            c = s.cam; pp = ease_sine_out(clamp01(t / s.dur)); S = c[0] + (c[3] - c[0]) * pp
            fx_, fy_ = c[1] + (c[4] - c[1]) * pp, c[2] + (c[5] - c[2]) * pp; k = S ** (s.par - 1)
            x, y, sc = fx_ + (x - fx_) * k, fy_ + (y - fy_) * k, sc * k
        return x, y, rot, sc * sx, sc * sy, op

    def matrix(s, x, y, rot, sx, sy):
        a = math.radians(rot); ca, sa = math.cos(a), math.sin(a)
        M = np.array([[ca * sx, -sa * sy, 0], [sa * sx, ca * sy, 0]], np.float32)
        M[:, 2] = np.array([x, y], np.float32) - M[:, :2] @ np.array([s.ax, s.ay], np.float32); return M

    def _pose_at(s, t):
        cur, prev, tk = s.pose0, None, None
        for k in s.pkeys:
            if k[0] <= t: prev, cur, tk = cur, k[1], k[0]
        return cur, prev, tk

    def _use(s, name):
        """switch the drawn image to pose `name` (keeps the anchor point where it is)"""
        if name is None or name not in s.poses: return
        s.bgr, s.al, s.ax, s.ay = s.poses[name]
        if s.shspec:
            if name not in s.shcache: s.shcache[name] = cv2.GaussianBlur(s.al, (0, 0), s.shspec.get('blur', 12))
            s.sh = (s.sh[0], s.sh[1], s.shcache[name], s.sh[3])

    def draw(s, F, t):
        if s.poses:
            cur, prev, tk = s._pose_at(t)
            if s.swap == 'fade' and prev is not None and tk is not None and t - tk < s.swap_d:
                q = (t - tk) / s.swap_d; s._use(prev); s._draw(F, t, 1 - q); s._use(cur); s._draw(F, t, q); return
            s._use(cur)
        s._draw(F, t, 1.0)

    def _draw(s, F, t, opk):
        x, y, rot, sx, sy, op = s.state(t); op *= opk
        if op <= 0.003 or sx <= 0.002: return
        if s.wipe:                                                      # reveal or hide the layer with a moving edge
            wsp = s.wipe; p = clamp01((t - wsp.get('t0', 0)) / wsp.get('dur', 0.5)); h, w = s.al.shape
            ramp = np.clip(((np.arange(h if wsp.get('dir', 'up') in ('up', 'down') else w, dtype=np.float32)) /
                            (h if wsp.get('dir', 'up') in ('up', 'down') else w)), 0, 1)
            if wsp.get('dir', 'up') in ('up', 'left'): ramp = 1 - ramp
            edge = p if wsp.get('mode', 'hide') == 'hide' else 1 - p
            m = np.clip((ramp - edge) / 0.02 + 0.5, 0, 1)
            if wsp.get('mode', 'hide') == 'show': m = 1 - m
            al = s.al * (m[:, None] if wsp.get('dir', 'up') in ('up', 'down') else m[None, :])
        else: al = s.al
        M = s.matrix(x, y, rot, sx, sy); bv = None
        if s.mblur:
            px, py, *_ = s.state(t - 1 / 30); bv = ((x - px) * 0.7, (y - py) * 0.7)
            if np.hypot(*bv) < 3: bv = None
        if s.sh is not None:
            dx, dy, sa, so = s.sh; Ms = M.copy(); Ms[:, 2] += (dx, dy)
            _blit_affine(F, np.zeros_like(s.bgr), sa * (al > 0.02) if s.wipe else sa, Ms, so * op, bv)
        _blit_affine(F, s.bgr, al, M, op, bv)


class Burst:
    """many small copies of one image fly out from a point and settle (germs spreading, coins, seeds, sparks)"""
    def __init__(s, bgr, al, spec):
        r = np.random.default_rng(spec.get('seed', 0)); n = spec.get('n', 30); s.bgr, s.al = bgr, al
        s.t0, s.d = spec.get('t0', 0.0), spec.get('dur', 0.9); s.o = np.array(spec.get('origin', [540, 960]), np.float32)
        a0, a1 = [math.radians(v) for v in spec.get('angles', [0, 360])]; ang = r.uniform(a0, a1, n)
        dmin, dmax = spec.get('dist', [150, 520]); dist = r.uniform(dmin, dmax, n)
        s.end = np.stack([np.cos(ang), np.sin(ang)], 1) * dist[:, None]
        smin, smax = spec.get('size', [0.4, 1.0]); s.sc = r.uniform(smin, smax, n); s.spin = r.uniform(-1, 1, n) * spec.get('spin', 220)
        s.lag = r.uniform(0, spec.get('stagger', 0.25), n); h, w = al.shape; s.ax, s.ay = w / 2, h / 2
    def draw(s, F, t):
        lt = t - s.t0
        if lt <= 0: return
        for e, sc, sp, lg in zip(s.end, s.sc, s.spin, s.lag):
            q = clamp01((lt - lg) / s.d)
            if q <= 0: continue
            p = ease_p3out(q); x, y = s.o + e * p; a = math.radians(sp * p); k = sc * min(1, q * 5)
            ca, sa = math.cos(a), math.sin(a); M = np.array([[ca * k, -sa * k, 0], [sa * k, ca * k, 0]], np.float32)
            M[:, 2] = np.array([x, y], np.float32) - M[:, :2] @ np.array([s.ax, s.ay], np.float32)
            _blit_affine(F, s.bgr, s.al, M, 1.0)


# ---------------------------------------------------------------- fx factory (JSON -> objects)
def _color(c, default):
    if c is None: return default
    if c == 'warm': return WARM
    if c == 'cool': return COOL
    return tuple(c)


def build_fx(base, specs, img_dir=None, cam=None, dur=1.0):
    """returns (plate, warps, posts, sprites, posts2, landing_time) for one shot from its "fx" list"""
    plate, warps, posts, sprites, posts2, land = base, [], [], [], [], None; registry = {}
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
        elif k == 'cutout':
            x0, y0, x1, y1 = f['rect']
            rgba, plate = grabcut_sprite(base, f['rect'], plate, f.get('bgpt'))
            sprites.append(Sprite(rgba, motion(f.get('motion', {'type': 'sway'})), f.get('pivot', ((x0 + x1) / 2, (y0 + y1) / 2))))
        elif k == 'sprite':
            im = cv2.imread(str(Path(img_dir) / f['png']), cv2.IMREAD_UNCHANGED)
            if im is None or im.shape[2] != 4: raise SystemExit(f"sprite needs an RGBA PNG: {f['png']}")
            ox, oy = f.get('origin', (0, 0)); h, w = im.shape[:2]
            if 'plate' in f: plate = cv2.imread(str(Path(img_dir) / f['plate']))
            sprites.append(Sprite(im, motion(f.get('motion', {'type': 'sway'})), f.get('pivot', (ox + w / 2, oy + h / 2)), (ox, oy)))
        elif k == 'flipbook':
            imgs = []
            for nm in f['frames']:
                im = cv2.imread(str(Path(img_dir) / nm), cv2.IMREAD_UNCHANGED)
                if im is None: raise SystemExit(f'missing flipbook frame {nm}')
                imgs.append(im if im.ndim == 3 else cv2.cvtColor(im, cv2.COLOR_GRAY2BGR))
            ms = dict(f.get('motion', {'type': 'run'}))
            if ms.get('type') == 'run' and 'bob_freq' not in ms: ms['bob_freq'] = f.get('fps', 10) / max(len(imgs), 1)
            sprites.append(Flipbook(imgs, f.get('fps', 10), f.get('pos', (200, 1500)), f.get('height', 520), motion(ms),
                                    f.get('flip', False), f.get('pingpong', False), f.get('match_color', True),
                                    f.get('shadow', 0.35), f.get('dust', True), tuple(f.get('dust_color', (150, 170, 190))),
                                    f.get('t0', 0.0), f.get('cycle_when_still', False)))
        elif k == 'highlight':
            a = grabcut_sprite(base, f['rect'], None, f.get('bgpt'), mask_only=True, min_part=f.get('min_part', 0.15))
            posts2.append(Highlight(a, tuple(f.get('color', (110, 255, 120))), f.get('width', 9), f.get('glow', 22),
                                    f.get('t0', 0.0), f.get('ramp', 0.18), f.get('pulse', 0.25), f.get('fill', 0.0)))
        elif k == 'stream':
            posts2.append(Stream(f['path'], f.get('count', 26), f.get('speed', 420), tuple(f.get('color', (255, 235, 200))),
                                 f.get('width', 4), f.get('length', 34), f.get('spread', 10), f.get('t0', 0.0),
                                 f.get('seed', 0), f.get('fade_in', 0.3), f.get('glow', 1.0)))
        elif k == 'layer':
            poses = {}
            if f.get('poses'):
                items = [(n, {'src': ps} if isinstance(ps, str) else ps) for n, ps in f['poses'].items()]
                imgs = load_pose_set([Path(img_dir) / ps['src'] for _, ps in items], f.get('height'), f.get('width'), f.get('flip', False))
                for (name, ps), (pb, pa) in zip(items, imgs): poses[name] = (pb, pa, ps.get('anchor'))
                first = f.get('pose') or next(iter(poses)); f = dict(f, pose=first)
                bgr, al = poses[first][0], poses[first][1]
                if poses[first][2]: f['anchor'] = poses[first][2]
            else:
                bgr, al = load_layer_image(Path(img_dir) / f['src'], f.get('height'), f.get('width'), f.get('flip', False))
            L = Layer(bgr, al, f, cam, dur, poses); sprites.append(L)
            if L.id: registry[L.id] = L
        elif k == 'burst':
            bgr, al = load_layer_image(Path(img_dir) / f['src'], f.get('height', 60), None, False)
            sprites.append(Burst(bgr, al, f))
        elif k == 'drop_in':
            rgba, plate = cutout_on_plain(base, f['rect']); d = f.get('dur', 0.34)
            sprites.append(Sprite(rgba, drop_motion(d=d), f.get('pivot', (540, 1100)))); land = 0.04 + d
            posts2.append(Restore(base, land))
            if f.get('fire_after'): posts2.append(Gate(Glow(base, f.get('thresh', 175), f.get('amp', 0.6), flicker=True, color=WARM), land + 0.1))
        else:
            raise ValueError(f'unknown fx type {k}')
    for sp in sprites:                                                   # layers held by another layer
        if isinstance(sp, Layer) and sp.attach:
            if sp.attach.get('to') not in registry: raise SystemExit(f"attach: no layer with id {sp.attach.get('to')}")
            sp.target = registry[sp.attach['to']]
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
