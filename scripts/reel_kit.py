"""Pikoship reel kit: HTML builders for a 1080x1920 HyperFrames + GSAP "props on a table" reel.

Use from a reel's make_reel.py:
    import sys; sys.path.insert(0, '<kit>/scripts'); from reel_kit import *
    TITLES = [...]; PLATES = {...}; BODY = {...}; OVER = {...}
    build(PROJECT, TITLES, PLATES, BODY, OVER, DUR, beats_js='timeline_beats.js')

Coordinates are in the 1080x1920 frame. BODY elements sit inside the scene camera (they zoom/shake with the plate);
OVER elements sit above the camera (stamps, chips, badges that must stay put).
"""
import json, os, shutil
from pathlib import Path
from PIL import ImageFont

KIT = Path(__file__).resolve().parent.parent
F7 = str(KIT / 'assets/fonts/oswald700.ttf'); F6 = str(KIT / 'assets/fonts/oswald600.ttf')
MAXW = 900                       # title lines are shrunk to fit this width
COLOURS = ('gold', 'cyan', 'lime', 'pink', 'peach')   # line-2 gradient colours (see reel_style.css .g-*)


def fit(text, path, size):
    f = ImageFont.truetype(path, size); w = f.getlength(text) + .02 * size * len(text)
    return size if w <= MAXW else int(size * MAXW / w)


def setup(project):
    """Create <project>/reel/assets with fonts, gsap and the library images (run once per reel)."""
    a = Path(project) / 'reel/assets'
    for sub in ('fonts', 'js', 'img'):
        (a / sub).mkdir(parents=True, exist_ok=True)
    for f in (KIT / 'assets/fonts').glob('*.woff2'): shutil.copy(f, a / 'fonts')
    shutil.copy(KIT / 'assets/js/gsap.min.js', a / 'js')
    for f in (KIT / 'assets/img').iterdir():
        if not (a / 'img' / f.name).exists(): shutil.copy(f, a / 'img')


# ---------------------------------------------------------------- building blocks
def scene(sid, plate, body, over=''):
    return (f'<div id="{sid}" class="scene"><div class="cam" id="cam{sid}"><div class="shake" style="position:absolute; inset:0;">\n'
            f'  <img class="bg" src="assets/img/{plate}" alt="">\n{body}\n</div></div>'
            + (f'<div class="over">\n{over}\n</div>' if over else '') + '</div>\n')


def prop(pid, src, left, top, width, extra=''):
    """A cut-out PNG/JPG prop with a soft drop shadow (CSS .pw)."""
    return f'  <div class="pw" id="{pid}" style="left:{left}px; top:{top}px; width:{width}px;{extra}"><img src="assets/img/{src}" alt=""></div>'


def svgprop(pid, svg, left, top, width):
    return f'  <div class="pw" id="{pid}" style="left:{left}px; top:{top}px; width:{width}px;">{svg}</div>'


def stamp(sid, kind, left, top, label):
    """FSSAI-style mark: kind 'veg' (green dot) or 'nonveg' (brown triangle), with a label tab."""
    sym = ('<circle cx="110" cy="110" r="52" fill="#1f9d3a"/>' if kind == 'veg'
           else '<polygon points="110,52 166,160 54,160" fill="#8b2d12"/>')
    col = '#1f9d3a' if kind == 'veg' else '#8b2d12'
    return (f'  <div class="stamp" id="{sid}" style="left:{left}px; top:{top}px;">'
            f'<svg viewBox="0 0 220 220" width="220" height="220"><rect x="10" y="10" width="200" height="200" rx="14" fill="#fffaf0" stroke="{col}" stroke-width="16"/>{sym}</svg>'
            f'<div class="slabel" style="background:{col}">{label}</div></div>')


def tick(tid, cx, cy, col='#1f9d3a'):
    return (f'  <svg class="mark" style="left:{cx - 60}px; top:{cy - 50}px;" width="120" height="100" viewBox="0 0 120 100">'
            f'<path class="draw" id="{tid}" d="M 14 52 L 46 82 L 106 16" fill="none" stroke="{col}" stroke-width="18" stroke-linecap="round" stroke-linejoin="round"/></svg>')


def cross(cid, cx, cy, s=110):
    """Red X drawn in two strokes: ids <cid>a and <cid>b."""
    return (f'  <svg class="mark" style="left:{cx - s / 2}px; top:{cy - s / 2}px;" width="{s}" height="{s}" viewBox="0 0 110 110">'
            f'<path class="draw" id="{cid}a" d="M 15 15 L 95 95" fill="none" stroke="#E3243B" stroke-width="16" stroke-linecap="round"/>'
            f'<path class="draw" id="{cid}b" d="M 95 15 L 15 95" fill="none" stroke="#E3243B" stroke-width="16" stroke-linecap="round"/></svg>')


def svglayer(inner):
    """Full-frame SVG for rings and arrows in plate coordinates."""
    return f'  <svg style="position:absolute; inset:0; overflow:visible;" width="1080" height="1920" viewBox="0 0 1080 1920">{inner}</svg>'


def ring(rid, x, y, r, col='#FFD23F', w=12):
    return f'<circle class="draw" id="{rid}" cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" transform="rotate(-90 {x} {y})"/>'


def arrow(aid, d, hx, hy, rot, col='#E3243B'):
    """Curved arrow path d + head at (hx, hy) rotated rot degrees. Animate with arr('#aid', t)."""
    return (f'<path class="draw" id="{aid}" d="{d}" fill="none" stroke="{col}" stroke-width="14" stroke-linecap="round"/>'
            f'<polygon id="{aid}h" points="0,-20 34,0 0,20" fill="{col}" opacity="0" transform="translate({hx} {hy}) rotate({rot})"/>')


def pill(pid, cls, left, top, width, text, fs=None):
    """Label chip. cls: p-blue p-amber p-red p-green p-cream."""
    st = f' font-size:{fs}px;' if fs else ''
    return f'  <div class="pill {cls}" id="{pid}" style="left:{left}px; top:{top}px; width:{width}px;{st}">{text}</div>'


def badge(bid, left, top, big, small):
    """Round red badge (e.g. '1' / 'CELL!')."""
    return f'  <div class="badge" id="{bid}" style="left:{left}px; top:{top}px;"><div class="n">{big}</div><div class="t">{small}</div></div>'


def big_stamp(sid, left, top, text):
    """Rubber-stamp word (red frame, tilted), e.g. UNFERTILIZED / NAHI!"""
    return f'  <div class="unf" id="{sid}" style="left:{left}px; top:{top}px;">{text}</div>'


def card(cid, left, top, src, headline, by):
    """Pinned source card: source line, headline, small quote."""
    return (f'  <div class="card" id="{cid}" style="left:{left}px; top:{top}px;"><div class="pin"></div><div class="src">{src}</div>'
            f'<div class="hl">{headline}</div><div class="by">{by}</div></div>')


def waffle(wid, left, top, first=90, cls_a='ww', cls_b='wp'):
    """10x10 waffle chart: first N cells class cls_a (blue), rest cls_b (amber). Cell ids <wid>0..99, hidden until animated."""
    cells = []
    for k in range(100):
        r, c = divmod(k, 10)
        cells.append(f'<i class="{cls_a if k < first else cls_b}" id="{wid}{k}" style="left:{c * 42}px; top:{r * 42}px;"></i>')
    return f'  <div class="waf" id="{wid}" style="left:{left}px; top:{top}px; width:414px; height:414px;">{"".join(cells)}</div>'


def week(wid, left, top, header, footer, icon='egg_brown.png', n=7):
    """Card with n day slots; icons <wid>e0.. pop in one by one."""
    cells = ''.join(f'<div class="cell" style="left:{28 + i * 116}px;"><div class="dn">DIN {i + 1}</div>'
                    f'<img class="wegg" id="{wid}e{i}" src="assets/img/{icon}" alt=""></div>' for i in range(n))
    return f'  <div class="week" id="{wid}" style="left:{left}px; top:{top}px;"><div class="hd">{header}</div>{cells}<div class="ft">{footer}</div></div>'


def lens(lid, left, top, size, text='CELL?'):
    """Magnifying glass with a word inside (cover it with cross() for 'nothing here')."""
    return (f'  <div class="lens" id="{lid}" style="left:{left}px; top:{top}px; width:{size}px;">'
            f'<svg viewBox="0 0 520 660" width="{size}" height="{size * 660 / 520:.0f}">'
            f'<defs><radialGradient id="lg{lid}" cx="40%" cy="35%" r="70%"><stop offset="0" stop-color="#eaf6ff" stop-opacity=".35"/><stop offset="1" stop-color="#9cc6e6" stop-opacity=".18"/></radialGradient></defs>'
            f'<rect x="232" y="400" width="56" height="240" rx="24" fill="#5a3a22" transform="rotate(-30 260 420)"/>'
            f'<circle cx="210" cy="210" r="200" fill="#fdf8ea" fill-opacity=".55"/><circle cx="210" cy="210" r="200" fill="url(#lg{lid})"/>'
            f'<text x="210" y="236" font-family="Oswald" font-weight="700" font-size="92" fill="#2a1d12" text-anchor="middle" letter-spacing="4">{text}</text>'
            f'<circle cx="210" cy="210" r="200" fill="none" stroke="#c9ccd2" stroke-width="22"/><circle cx="210" cy="210" r="188" fill="none" stroke="#7d8189" stroke-width="5"/>'
            f'<path d="M 90 120 A 150 150 0 0 1 170 70" fill="none" stroke="#fff" stroke-opacity=".7" stroke-width="12" stroke-linecap="round"/></svg></div>')


def qmark(qid, left, top):
    return f'  <div class="qmark" id="{qid}" style="left:{left}px; top:{top}px;">?</div>'


def comment_pill(cid, left, top, text='COMMENT KARO'):
    return (f'  <div class="cmt" id="{cid}" style="left:{left}px; top:{top}px;"><svg width="86" height="76" viewBox="0 0 86 76">'
            f'<path d="M 8 8 H 78 V 52 H 34 L 16 70 V 52 H 8 Z" fill="#1d86c8"/></svg>{text}</div>')


def end_card():
    """Channel logo + SUBSCRIBE button that turns into SUBSCRIBED (ids logoQ, subQ)."""
    return ('  <div class="logo" id="logoQ" style="left:320px; top:640px;"><img src="assets/img/logo.png" alt=""></div>\n'
            '  <div class="subbtn" id="subQ" style="left:290px; top:1180px;"><span class="on">SUBSCRIBE</span><span class="off">SUBSCRIBED</span></div>')


# ---------------------------------------------------------------- page
def build(project, TITLES, PLATES, BODY, OVER, DUR, beats_js='timeline_beats.js', comment=''):
    """Write <project>/reel/index.html and <project>/reel/titles.json.
    TITLES: list of (id, line1, line2, colour, t_in, t_line2, t_out_or_None, instant_bool)."""
    project = Path(project)
    title_html = []
    for tid, a, b, colr, *_ in TITLES:
        assert colr in COLOURS, colr
        s1, s2 = fit(a, F6, 84), fit(b, F7, 140)
        title_html.append(f'  <div class="title" id="{tid}"><div class="l1" style="font-size:{s1}px">{a}</div>'
                          f'<div class="l2-glow g-{colr}"><div class="l2-mask"><div class="l2" style="font-size:{s2}px">{b}</div></div></div></div>')
    scenes_html = ''.join(scene(k, PLATES[k], BODY.get(k, ''), OVER.get(k, '')) for k in PLATES)
    css = (KIT / 'templates/reel_style.css').read_text()
    js = (KIT / 'templates/timeline_base.js').read_text() + '\n' + (project / beats_js).read_text()
    calls = '\n'.join(f'title("#{tid}", {tin}, {tl2}, {"null" if tout is None else tout}, {"true" if inst else "false"});'
                      for tid, a, b, c_, tin, tl2, tout, inst in TITLES)
    js = js.replace('/*TITLES*/', calls).replace('/*END*/', str(DUR))
    html = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080, height=1920">
<!-- Pikoship reel. Props style based on the mm-reels skill (Grow With AST) with the Pikoship twist: Oswald titles, own colours. {comment} -->
<script src="assets/js/gsap.min.js"></script>
<style>
{css}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920">
{scenes_html}
<div id="vig" data-layout-allow-occlusion></div>
<div id="titles">
{chr(10).join(title_html)}
</div>
<div id="overlay" data-layout-allow-occlusion><div class="grain"></div></div>
</div>
<script>
{js}
</script>
</body>
</html>
'''
    (project / 'reel').mkdir(parents=True, exist_ok=True)
    (project / 'reel/index.html').write_text(html)
    json.dump([list(t) for t in TITLES], open(project / 'reel/titles.json', 'w'), ensure_ascii=False)
    print('written', project / 'reel/index.html', len(html), 'bytes')
