"""test assets for examples/pose-swap-demo.plan.json (simple drawings for testing the pipeline, not for a real video): every pose of every object is its own image on a plain grey background
(as an image AI would give them), plus two empty background plates"""
import cairocffi as cairo, numpy as np, cv2, math, sys
out = sys.argv[1]; BG = (0.85, 0.85, 0.83)
def surf(w, h, bg=BG):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, w, h); c = cairo.Context(s); c.set_source_rgb(*bg); c.paint(); return s, c
def save(s, name, noise=2.5):
    a = np.frombuffer(s.get_data(), np.uint8).reshape(s.get_height(), s.get_width(), 4)[..., :3].copy()
    a = np.clip(a.astype(np.int16) + np.random.default_rng(len(name)).normal(0, noise, a.shape), 0, 255).astype(np.uint8)
    cv2.imwrite(f'{out}/{name}', a, [cv2.IMWRITE_JPEG_QUALITY, 93])
def lin(c, x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for o, col in stops: g.add_color_stop_rgb(o, *col)
    return g
SKIN, SKIN_D, SKIN_L = (0.80, 0.57, 0.43), (0.58, 0.37, 0.27), (0.90, 0.70, 0.56)
def capsule(c, x0, y0, x1, y1, w, col=None):
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(w + 4); c.set_source_rgb(*SKIN_D); c.move_to(x0, y0); c.line_to(x1, y1); c.stroke()
    c.set_line_width(w); c.set_source(lin(c, x0 - w, y0, x0 + w, y0, [(0, SKIN_D), (0.45, SKIN_L), (1, SKIN)])); c.move_to(x0, y0); c.line_to(x1, y1); c.stroke()
def arm(c):
    c.set_source(lin(c, 190, 0, 430, 0, [(0, (0.30, 0.62, 0.58)), (0.5, (0.45, 0.80, 0.74)), (1, (0.28, 0.58, 0.54))]))
    c.rectangle(185, -800, 250, 1050); c.fill(); c.set_source_rgb(0.22, 0.48, 0.45); c.rectangle(180, 225, 260, 36); c.fill()
    c.set_source(lin(c, 210, 0, 410, 0, [(0, SKIN_D), (0.5, SKIN_L), (1, SKIN)])); c.rectangle(215, 258, 190, 190); c.fill()
def palm(c):
    c.set_source(lin(c, 190, 0, 420, 0, [(0, SKIN_D), (0.5, SKIN_L), (1, SKIN)]))
    x, y, w, h, r = 180, 420, 260, 230, 70
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path(); c.fill()
def hand(pose, name):
    s, c = surf(620, 1780); c.translate(0, 800); arm(c)
    if pose == 'open':
        palm(c)
        for i, (dx, ang, L) in enumerate([(-80, -16, 190), (-28, -5, 225), (26, 5, 215), (78, 15, 180)]):
            a = math.radians(ang); x0, y0 = 310 + dx, 630; capsule(c, x0, y0, x0 + L * math.sin(a), y0 + L * math.cos(a), 50)
        capsule(c, 200, 480, 95, 640, 56)
    else:   # grip: fingers curled into a fist, thumb across
        palm(c)
        for i, dx in enumerate([-84, -30, 24, 78]):
            x0 = 310 + dx; capsule(c, x0, 630, x0 + 6, 710, 54); capsule(c, x0 + 6, 712, x0 - 4, 660, 46)
        capsule(c, 205, 500, 330, 640, 58)
        c.set_source_rgba(*SKIN_D, 0.5); c.set_line_width(4)
        for dx in (-57, -3, 51): c.move_to(310 + dx, 640); c.line_to(310 + dx, 720); c.stroke()
    save(s, name)
def apple(pose, name):
    s, c = surf(420, 440); cx, cy, r = 210, 250, 140
    g = cairo.RadialGradient(cx - 50, cy - 60, 10, cx, cy, r * 1.1); g.add_color_stop_rgb(0, 1.0, 0.45, 0.40); g.add_color_stop_rgb(0.5, 0.82, 0.08, 0.10); g.add_color_stop_rgb(1, 0.45, 0.02, 0.05)
    c.set_source(g); c.arc(cx, cy, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(0.35, 0.22, 0.10); c.set_line_width(12); c.move_to(cx, cy - r + 15); c.curve_to(cx + 5, cy - r - 25, cx + 20, cy - r - 45, cx + 25, cy - r - 60); c.stroke()
    c.set_source_rgb(0.25, 0.60, 0.20); c.move_to(cx + 22, cy - r - 40); c.curve_to(cx + 90, cy - r - 90, cx + 120, cy - r - 30, cx + 30, cy - r - 25); c.fill()
    if pose == 'bitten':
        bx, by = cx + r * 0.95, cy - 10
        c.save(); c.arc(cx, cy, r, 0, 2 * math.pi); c.clip(); c.set_source_rgb(0.97, 0.92, 0.74); c.arc(bx, by, 78, 0, 2 * math.pi); c.fill(); c.restore()
        c.set_source_rgb(*BG); c.arc(bx + 18, by, 66, 0, 2 * math.pi); c.fill()
        for k in range(5):
            a = math.radians(140 + k * 20); c.arc(bx + 18 + 66 * math.cos(a), by + 66 * math.sin(a), 11, 0, 2 * math.pi); c.fill()
    save(s, name)
def binpose(pose, name):
    s, c = surf(560, 760, (0.18, 0.72, 0.30)); x0, x1, top, bot = 110, 450, 250, 700
    c.set_source(lin(c, x0, 0, x1, 0, [(0, (0.45, 0.46, 0.48)), (0.3, (0.92, 0.93, 0.95)), (0.55, (0.70, 0.71, 0.73)), (1, (0.38, 0.39, 0.41))]))
    c.move_to(x0, top); c.line_to(x1, top); c.line_to(x1 - 12, bot); c.line_to(x0 + 12, bot); c.close_path(); c.fill()
    c.set_source_rgb(0.25, 0.25, 0.27); c.rectangle(230, bot - 10, 100, 24); c.fill()
    if pose == 'closed':
        c.set_source(lin(c, x0, 0, x1, 0, [(0, (0.50, 0.51, 0.53)), (0.35, (0.98, 0.98, 0.99)), (1, (0.42, 0.43, 0.45))]))
        c.save(); c.translate(280, top); c.scale(185, 50); c.arc(0, 0, 1, math.pi, 2 * math.pi); c.restore(); c.fill()
        c.set_source_rgb(0.30, 0.30, 0.32); c.rectangle(x0 - 6, top - 4, x1 - x0 + 12, 12); c.fill()
    else:
        c.set_source_rgb(0.12, 0.12, 0.13); c.save(); c.translate(280, top); c.scale(170, 26); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        c.set_source(lin(c, 0, 0, 0, top, [(0, (0.95, 0.95, 0.97)), (1, (0.55, 0.56, 0.58))]))
        c.save(); c.translate(280, top - 8); c.rotate(math.radians(-3)); c.scale(178, 150); c.arc(0, 0, 1, math.pi, 2 * math.pi); c.restore(); c.fill()
        c.set_source_rgb(0.30, 0.30, 0.32); c.rectangle(x0 - 6, top - 4, x1 - x0 + 12, 10); c.fill()
    save(s, name)
def door(pose, name):
    s, c = surf(640, 1000, (0.18, 0.72, 0.30)); fx0, fy0, fx1, fy1 = 70, 60, 570, 960
    c.set_source_rgb(0.82, 0.74, 0.60); c.rectangle(fx0 - 40, fy0 - 40, fx1 - fx0 + 80, fy1 - fy0 + 40); c.fill()
    c.set_source(lin(c, fx0, 0, fx1, 0, [(0, (0.05, 0.05, 0.07)), (1, (0.16, 0.14, 0.12))])); c.rectangle(fx0, fy0, fx1 - fx0, fy1 - fy0); c.fill()
    w = {'closed': 1.0, 'ajar': 0.62, 'open': 0.22}[pose]; dw = (fx1 - fx0) * w; sk = 40 * (1 - w)
    if pose != 'closed':
        c.set_source_rgba(1.0, 0.85, 0.55, 0.55); c.move_to(fx0 + dw, fy1); c.line_to(fx1, fy1); c.line_to(fx1 + 60, fy1 + 40); c.line_to(fx0 + dw + 40, fy1 + 40); c.fill()
    c.set_source(lin(c, fx0, 0, fx0 + dw, 0, [(0, (0.10, 0.50, 0.52)), (0.6, (0.20, 0.72, 0.72)), (1, (0.12, 0.55, 0.57))]))
    c.move_to(fx0, fy0); c.line_to(fx0 + dw, fy0 + sk); c.line_to(fx0 + dw, fy1 - sk); c.line_to(fx0, fy1); c.close_path(); c.fill()
    c.set_source_rgba(0, 0, 0, 0.18); c.set_line_width(6)
    for yy in (fy0 + 60, fy0 + 470):
        c.rectangle(fx0 + dw * 0.14, yy + sk * 0.5, dw * 0.72, 360 - sk); c.stroke()
    c.set_source_rgb(0.85, 0.70, 0.25); c.arc(fx0 + dw * 0.86, (fy0 + fy1) / 2, 14, 0, 2 * math.pi); c.fill()
    save(s, name)
def plates():
    s, c = surf(1080, 1920, (0.6, 0.85, 0.8))
    for y in range(0, 1500, 120):
        for x in range(0, 1080, 120):
            c.set_source(lin(c, x, y, x + 120, y + 120, [(0, (0.62, 0.86, 0.80)), (1, (0.52, 0.78, 0.72))])); c.rectangle(x + 3, y + 3, 114, 114); c.fill()
    c.set_source(lin(c, 0, 1450, 0, 1920, [(0, (0.55, 0.36, 0.20)), (1, (0.32, 0.20, 0.11))])); c.rectangle(0, 1450, 1080, 470); c.fill()
    c.set_source_rgb(0.65, 0.45, 0.27); c.rectangle(0, 1440, 1080, 22); c.fill()
    g = cairo.RadialGradient(540, 700, 100, 540, 900, 1300); g.add_color_stop_rgba(0, 1, 0.95, 0.8, 0.18); g.add_color_stop_rgba(1, 0, 0, 0, 0.45); c.set_source(g); c.paint()
    save(s, 'plate_kitchen.jpg', 2)
    s, c = surf(1080, 1920, (0.80, 0.20, 0.45))
    c.set_source(lin(c, 0, 1500, 0, 1920, [(0, (0.72, 0.42, 0.25)), (1, (0.45, 0.25, 0.14))])); c.rectangle(0, 1500, 1080, 420); c.fill()
    g = cairo.RadialGradient(540, 900, 100, 540, 900, 1300); g.add_color_stop_rgba(0, 1, 0.9, 0.8, 0.15); g.add_color_stop_rgba(1, 0, 0, 0, 0.5); c.set_source(g); c.paint()
    save(s, 'plate_wall.jpg', 3)
hand('open', 'hand_open.jpg'); hand('grip', 'hand_grip.jpg'); apple('whole', 'apple_whole.jpg'); apple('bitten', 'apple_bitten.jpg')
binpose('closed', 'bin_closed.jpg'); binpose('open', 'bin_open.jpg')
for p in ('closed', 'ajar', 'open'): door(p, f'door_{p}.jpg')
plates()
for n in ('plate_kitchen.jpg', 'plate_wall.jpg'):                     # plaster texture so camera moves read
    im = cv2.imread(f'{out}/{n}').astype(np.float32); r = np.random.default_rng(7)
    t = cv2.GaussianBlur(r.normal(0, 1, im.shape[:2]).astype(np.float32), (0, 0), 1.6)
    t2 = cv2.GaussianBlur(r.normal(0, 1, im.shape[:2]).astype(np.float32), (0, 0), 6)
    cv2.imwrite(f'{out}/{n}', np.clip(im + (t * 14 + t2 * 22)[..., None], 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])
