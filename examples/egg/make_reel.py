"""Worked example: "Egg veg hai ya non-veg?" (Pikoship #20, 1 Dec 2026, 60.8 s, 15 scenes).
Run from this folder (see SKILL.md, "Build steps"):
    python ../../scripts/make_plates.py --dir . plate yolk.png yolk.jpg   (and bowl, farm, nest)
    python ../../scripts/make_plates.py --dir . polaroid bowl.png print_bowl.jpg 286 510 262
    python make_reel.py
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / 'scripts'))
from reel_kit import *

DUR = 60.8
TITLES = [  # id, line1, line2, colour, t_in, t_l2, t_out, instant
    ('T1', 'EGG VEG HAI', 'YA NON-VEG?', 'gold', 0.0, 0.0, 1.75, True),
    ('T2', 'CHALO,', 'SIMPLE BHASHA MEIN', 'cyan', 1.83, 2.25, 3.5, False),
    ('T3', 'DEKHO, ANDE KE', '3 HISSE', 'gold', 3.64, 4.69, 5.95, False),
    ('T4', 'BAHAR CHHILKA,', 'ANDAR WHITE + YOLK', 'lime', 6.03, 8.05, 10.55, False),
    ('T5', 'SABSE PEHLE', 'EGG WHITE', 'cyan', 10.77, 11.98, 12.55, False),
    ('T6', '90% PAANI', '10% PROTEIN', 'gold', 12.63, 14.27, 15.55, False),
    ('T7', 'ISME KOI', 'CELL NAHI!', 'pink', 15.76, 16.26, 16.85, False),
    ('T8', 'ISILIYE KUCH LOG', 'WHITE KO VEG MAANTE', 'lime', 16.89, 17.85, 19.4, False),
    ('T9', 'AB AATE HAIN', 'YOLK PAR', 'gold', 19.56, 21.02, 21.75, False),
    ('T10', 'YOLK MEIN', 'FAT + CHOLESTEROL', 'peach', 21.82, 22.24, 23.8, False),
    ('T11', 'MAZEDAAR BAAT:', 'POORA YOLK = 1 CELL!', 'pink', 23.95, 25.9, 27.3, False),
    ('T12', 'CHOOZA TABHI BANEGA', 'JAB FERTILIZE HO', 'lime', 27.47, 28.9, 30.25, False),
    ('T13', 'BINA MURGE KE BHI', 'LAGBHAG ROZ 1 ANDA!', 'gold', 30.45, 35.06, 36.45, False),
    ('T14', 'MARKET KE ANDE', 'ZYADATAR UNFERTILIZED', 'cyan', 36.61, 38.85, 40.2, False),
    ('T15', 'INSE KABHI', 'CHOOZA NAHI BANTA', 'pink', 40.27, 41.0, 42.2, False),
    ('T16', 'ISLIYE KAI LOG', 'ISE VEG MAANTE', 'lime', 42.37, 43.6, 44.72, False),
    ('T17', 'LEKIN! ANDA BANTA', 'MURGI KE SHAREER SE', 'pink', 44.86, 45.5, 46.95, False),
    ('T18', 'FSSAI KE NIYAM MEIN', 'ANDA = NON-VEG', 'peach', 47.12, 48.95, 50.05, False),
    ('T19', 'ANDE WALE PACKED FOOD', 'PAR BROWN NISHAAN', 'gold', 50.09, 51.07, 52.25, False),
    ('T20', 'AAP KYA SOCHTE HO?', 'VEG YA NON-VEG?', 'gold', 52.41, 53.84, 55.12, False),
    ('T21', 'COMMENT MEIN', 'ZAROOR BATAO!', 'cyan', 55.21, 55.45, 56.15, False),
    ('T22', 'AISE HI ROCHAK FACTS', 'SUBSCRIBE!', 'pink', 56.32, 57.44, None, False),
]

EGG_PATH = 'M 300 24 C 452 24 572 290 572 470 C 572 640 452 740 300 740 C 148 740 28 640 28 470 C 28 290 148 24 300 24 Z'
DIAGRAM = ('<svg viewBox="0 0 600 760" width="480" height="608">'
           '<defs><radialGradient id="ywg" cx="42%" cy="36%" r="70%"><stop offset="0" stop-color="#fffdf6"/><stop offset="1" stop-color="#efe6cf"/></radialGradient>'
           '<radialGradient id="yyg" cx="38%" cy="34%" r="70%"><stop offset="0" stop-color="#ffe27a"/><stop offset=".55" stop-color="#ffb21e"/><stop offset="1" stop-color="#e2830c"/></radialGradient></defs>'
           f'<path id="dgWhite" d="{EGG_PATH}" fill="url(#ywg)"/>'
           f'<path id="dgShell" d="{EGG_PATH}" fill="none" stroke="#b97a48" stroke-width="30"/>'
           f'<path d="{EGG_PATH}" fill="none" stroke="#8c5a32" stroke-width="4" transform="translate(300 400) scale(.955) translate(-300 -400)"/>'
           '<g id="dgYolk"><circle cx="300" cy="470" r="150" fill="url(#yyg)"/><ellipse cx="250" cy="420" rx="46" ry="26" fill="#fff" opacity=".55" transform="rotate(-30 250 420)"/></g>'
           '</svg>')

CHICK = ('<svg viewBox="0 0 300 320" width="100%">'
         '<defs><radialGradient id="ckb" cx="40%" cy="35%" r="70%"><stop offset="0" stop-color="#fff3a0"/><stop offset="1" stop-color="#f6c21c"/></radialGradient></defs>'
         '<path d="M 120 290 L 110 316 M 120 290 L 132 314 M 180 290 L 172 316 M 180 290 L 194 314" stroke="#f08a1c" stroke-width="9" stroke-linecap="round"/>'
         '<ellipse cx="150" cy="205" rx="112" ry="92" fill="url(#ckb)" stroke="#d99a0c" stroke-width="5"/>'
         '<ellipse cx="112" cy="212" rx="52" ry="34" fill="#f2b81a" transform="rotate(-24 112 212)"/>'
         '<circle cx="168" cy="98" r="70" fill="url(#ckb)" stroke="#d99a0c" stroke-width="5"/>'
         '<path d="M 160 30 q 10 -22 22 -4 q 14 -16 18 8" fill="none" stroke="#f2b81a" stroke-width="10" stroke-linecap="round"/>'
         '<circle cx="190" cy="88" r="11" fill="#2a1d12"/><circle cx="194" cy="84" r="4" fill="#fff"/>'
         '<polygon points="228,100 270,112 228,124" fill="#f08a1c"/>'
         '<ellipse cx="196" cy="122" rx="14" ry="8" fill="#ff9a8a" opacity=".7"/></svg>')

PACKET = ('<svg viewBox="0 0 600 780" width="100%">'
          '<defs><linearGradient id="pkg" x1="0" x2="1"><stop offset="0" stop-color="#d9481e"/><stop offset=".5" stop-color="#f2702c"/><stop offset="1" stop-color="#c23a16"/></linearGradient></defs>'
          '<path d="M 30 40 L 60 10 L 90 40 L 120 10 L 150 40 L 180 10 L 210 40 L 240 10 L 270 40 L 300 10 L 330 40 L 360 10 L 390 40 L 420 10 L 450 40 L 480 10 L 510 40 L 540 10 L 570 40 '
          'L 570 740 L 540 770 L 510 740 L 480 770 L 450 740 L 420 770 L 390 740 L 360 770 L 330 740 L 300 770 L 270 740 L 240 770 L 210 740 L 180 770 L 150 740 L 120 770 L 90 740 L 60 770 L 30 740 Z" fill="url(#pkg)"/>'
          '<path d="M 60 60 L 80 720" stroke="#fff" stroke-opacity=".25" stroke-width="18" stroke-linecap="round"/>'
          '<rect x="90" y="300" width="420" height="250" rx="24" fill="#fbe9d0"/>'
          '<rect x="120" y="390" width="360" height="130" rx="14" fill="#8a4a22"/><rect x="120" y="370" width="360" height="36" rx="10" fill="#fff4df"/>'
          '<rect x="120" y="440" width="360" height="22" fill="#fff4df" opacity=".8"/>'
          '<text x="300" y="215" font-family="Oswald" font-weight="700" font-size="120" fill="#fff8ec" text-anchor="middle" letter-spacing="6">EGG CAKE</text>'
          '<text x="300" y="640" font-family="Oswald" font-weight="600" font-size="44" fill="#ffe7c8" text-anchor="middle" letter-spacing="3">CONTAINS EGG</text>'
          '<g transform="translate(420 70)"><rect x="6" y="6" width="108" height="108" rx="10" fill="#fffaf0" stroke="#8b2d12" stroke-width="10"/>'
          '<polygon points="60,28 92,90 28,90" fill="#8b2d12"/></g></svg>')


BODY, OVER = {}, {}
# s1 hook: macro yolk, VEG / NON-VEG? marks
BODY['s1'] = ''
OVER['s1'] = '\n'.join([stamp('vegA', 'veg', 110, 1110, 'VEG'), stamp('nvA', 'nonveg', 670, 1110, 'NON-VEG?')])
# s2 3 parts: diagram on mustard
BODY['s2'] = '\n'.join([
    f'  <div class="pw" id="dgB" style="left:300px; top:690px; width:480px;">{DIAGRAM}</div>',
    pill('pB1', 'p-cream', 50, 640, 330, '1 CHHILKA'), pill('pB2', 'p-cream', 20, 1190, 300, '2 WHITE'), pill('pB3', 'p-cream', 395, 1350, 290, '3 YOLK'),
    svglayer(arrow('aB1', 'M 300 720 C 340 718 395 732 428 756', 428, 756, 38, '#2a1c10')
             + arrow('aB2', 'M 320 1225 C 345 1215 362 1195 376 1172', 376, 1172, -55, '#2a1c10')
             + arrow('aB3', 'M 540 1345 C 540 1300 540 1270 540 1240', 540, 1240, -90, '#2a1c10'))])
# s3 egg white: bowl print + 90/10 waffle (teal)
BODY['s3'] = '\n'.join([prop('prC', 'print_bowl.jpg', 50, 650, 450, ' transform: rotate(-4deg);'),
                        waffle('wf', 560, 690),
                        pill('pC1', 'p-blue', 560, 1150, 414, '90% PAANI'), pill('pC2', 'p-amber', 560, 1250, 414, '10% PROTEIN')])
# s4 no cells: bowl plate, lens on the white, VEG? stamp
BODY['s4'] = '\n'.join([lens('lnD', 110, 820, 420), cross('xD', 290, 990, 230)])
OVER['s4'] = stamp('vegD', 'veg', 640, 1180, 'VEG?')
# s5 yolk: bowl plate zoomed, ring, FAT / CHOLESTEROL chips
BODY['s5'] = svglayer(ring('rE', 548, 960, 150))
OVER['s5'] = '\n'.join([pill('pE1', 'p-amber', 120, 1320, 300, 'FAT'), pill('pE2', 'p-amber', 460, 1320, 500, 'CHOLESTEROL')])
# s6 1 cell: yolk macro, ring on disc, NUCLEUS pill, 1 CELL badge
BODY['s6'] = '\n'.join([svglayer(ring('rF', 538, 956, 74, '#ffffff', 10)), pill('pF', 'p-cream', 640, 860, 330, 'NUCLEUS', 50)])
OVER['s6'] = badge('bdF', 390, 1210, '1', 'CELL!')
# s7 chick only if fertilized (mustard)
BODY['s7'] = '\n'.join([prop('egG', 'egg_brown.png', 110, 820, 300), f'  <div class="pw" id="ckG" style="left:640px; top:820px; width:330px;">{CHICK}</div>',
                        svglayer(arrow('aG', 'M 430 1010 C 490 960 560 960 620 1000', 620, 1000, 30, '#E3243B')),
                        pill('pG', 'p-green', 300, 1260, 480, 'FERTILIZED?', 60), tick('tkG', 850, 1300)])
# s8 hens without a rooster (farm), week card
BODY['s8'] = ''
OVER['s8'] = '\n'.join([pill('pH', 'p-cream', 380, 660, 320, 'MURGA', 64), cross('xH', 540, 705, 120), week('wkH', 120, 1180, 'EK MURGI · 1 HAFTA', '1 ANDA ≈ HAR 24-26 GHANTE')])
# s9 market eggs in a tray, UNFERTILIZED, no chick (kitchen)
SLOTS = [(212, 937), (378, 937), (540, 937), (702, 937), (868, 937), (212, 1099), (378, 1099), (540, 1099), (702, 1099), (868, 1099)]
BODY['s9'] = '\n'.join([prop('trI', 'wood_tray_10_slots.png', 90, 820, 900)]
                       + [prop(f'eI{i}', 'egg_brown.png' if i % 2 else 'egg_brown2.png', x - 52, y - 66, 104, f' transform: rotate({(i * 37) % 21 - 10}deg);')
                          for i, (x, y) in enumerate(SLOTS)]
                       + [big_stamp('unI', 160, 640, 'UNFERTILIZED'),
                          f'  <div class="pw" id="ckI" style="left:420px; top:1270px; width:240px;">{CHICK}</div>', cross('xI', 540, 1400, 200)])
# s10 some call it veg (mustard)
BODY['s10'] = '\n'.join([prop('egJ', 'egg_brown.png', 330, 630, 420), stamp('vegJ', 'veg', 390, 1230, 'VEG?')])
# s11 but: hen nest, ring on eggs, arrow hen -> eggs
BODY['s11'] = svglayer(ring('rK', 790, 1290, 150, '#FFD23F', 12) + arrow('aK', 'M 520 1050 C 600 1060 660 1130 690 1200', 690, 1200, 60))
# s12 FSSAI card + NON-VEG stamp (teal)
BODY['s12'] = '\n'.join([
    '  <div class="card" id="cardL" style="left:200px; top:640px;"><div class="pin"></div><div class="src">FSSAI · LABELLING &amp; DISPLAY REGULATIONS, 2020</div>'
    '<div class="hl">“Non-vegetarian food”</div><div class="by">… any animal including birds … <b style="color:#8a2b1e">or eggs</b> …</div></div>',
    stamp('nvL', 'nonveg', 390, 1200, 'NON-VEG')])
# s13 packed food with the brown mark (kitchen)
BODY['s13'] = '\n'.join([f'  <div class="pw" id="pkM" style="left:250px; top:640px; width:580px;">{PACKET}</div>', svglayer(ring('rM', 718, 768, 82, '#FFD23F', 10))])
# s14 debate: VEG vs NON-VEG + comment (mustard)
BODY['s14'] = '\n'.join([stamp('vegN', 'veg', 90, 820, 'VEG'), stamp('nvN', 'nonveg', 690, 820, 'NON-VEG'),
                         qmark('qN', 470, 830),
                         '  <div class="cmt" id="cmN" style="left:190px; top:1300px;"><svg width="86" height="76" viewBox="0 0 86 76"><path d="M 8 8 H 78 V 52 H 34 L 16 70 V 52 H 8 Z" fill="#1d86c8"/></svg>COMMENT KARO</div>'])
# s15 end card
BODY['s15'] = end_card()

PLATES = {'s1': 'yolk.jpg', 's2': 'mustard_paper.jpg', 's3': 'teal_cloth_top.jpg', 's4': 'bowl.jpg', 's5': 'bowl.jpg', 's6': 'yolk.jpg',
          's7': 'mustard_paper.jpg', 's8': 'farm.jpg', 's9': 'kitchen_blur.jpg', 's10': 'mustard_paper.jpg', 's11': 'nest.jpg',
          's12': 'teal_cloth_top.jpg', 's13': 'kitchen_blur.jpg', 's14': 'mustard_paper.jpg', 's15': 'walnut_desk_top.jpg'}

setup(HERE)
build(HERE, TITLES, PLATES, BODY, OVER, DUR, comment="Owner's script + voice; owner's Gemini photos; code-rendered egg.")
