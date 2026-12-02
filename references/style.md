# Pikoship reel style

Based on the "props on a table" reels of the mm-reels skill (github.com/growithAST/mm-reels, by Grow With AST), with the
Pikoship twist so it never looks like a copy: **Oswald** 600/700 titles, our own colours, no notebook crease, no punched holes.

## Frame and layers
- 1080x1920, 30 fps. Each scene = `.scene > .cam > .shake` with a full-frame plate image (`<img class="bg">`).
  BODY elements live inside the camera (they zoom and shake with the plate); OVER elements (stamps, chips, badges) sit
  above it. Titles, vignette and film grain are global layers.
- **Zones:** titles own the top ~30% (y 0-580). Props and chips in x 60-960, y 600-1550. Keep everything important above
  y ~1650 (Shorts caption/buttons) and left of x ~960 (like/comment buttons).
- When the camera zooms (`look(cam, t, x, y, scale)`), check that labels do not leave the frame or slide under the title;
  zoom back to 1.0 before a scene's last labels appear.

## Titles
- Two lines, top-left: line 1 (Oswald 600, ~84 px, warm white) + line 2 (Oswald 700, up to 140 px, gradient with glow).
  Line-2 colours: `gold` (fact/number), `cyan` (calm explanation), `lime` (yes/positive/people's belief), `pink`
  (shock, "NAHI!", twist, subscribe - also gets a low boom), `peach` (rules/sources). `fit()` shrinks long lines.
- Title tuple: `(id, line1, line2, colour, t_in, t_line2, t_out, instant)`. T1 is `instant=True` at 0.0 (visible in frame 1).
- Line 2 appears on the key word (up to 0.5 s early) and stays >= ~1.1 s (3 words) / 1.4-1.7 s (4+ words).

## Plates (backgrounds)
- The owner's photos as full-frame plates: bright macro shots for the hook and reveals.
- Library plates: `mustard_paper.jpg` (bright, default for diagrams/stamps), `walnut_desk_top.jpg` (prints, end card),
  `teal_cloth_top.jpg` (data, source cards), `kitchen_blur.jpg` (food/packaging/tray), `emerald_tiles.jpg`,
  `office_desk_blur.jpg`, `chai_tapri_dusk_blur.jpg`. Alternate plates scene to scene so every cut feels new.

## Props and graphics (reel_kit.py)
- `prop()` cut-out PNG with drop shadow; `make_plates.py polaroid` turns a photo into a print; `egg` renders a 3D egg.
- Library props: thali, steel coin, wooden tray with 10 slots, padlock open/closed, chai glass, clocks, bowls, tablet,
  molecule, blood cell (`assets/img`).
- `stamp('veg'|'nonveg')` FSSAI-style marks (green dot / brown triangle) with a label tab.
- `pill()` chips (p-blue, p-amber, p-red, p-green, p-cream), `badge()` big round number, `big_stamp()` tilted red word,
  `card()` pinned source card, `waffle()` 10x10 percent chart, `week()` day-slot card, `lens()` magnifier,
  `qmark()`, `comment_pill()`, `end_card()`, `tick()`, `cross()`, `ring()`, `arrow()` (in `svglayer()`).
- Code-drawn SVG for diagrams (egg cross-section, packet with the brown mark, chick): flat but shaded with gradients,
  thick outlines, no real brand names.

## Moves (templates/timeline_base.js)
| move | use |
|---|---|
| `cut(a, b, t, "whip"/"tilt")` | scene change (whip = sideways blur, tilt = vertical; tilt for big turns like "LEKIN") |
| `drop(sel, t[, rot])` | prop falls from above, lands at t+0.45 with a squash; call at word - 0.45 |
| `pop(sel, t)` / `pulse(sel, t)` | chips/labels appear / emphasis on a repeated word |
| `draw(sel, t, dur)` / `arr(id, t)` | rings, ticks, crosses / arrows with heads |
| `shake(cam, t, px, dur)` | impact on the strongest word (px 5-12) |
| `look(cam, t, x, y, s, dur, ease)` / `drift(cam, t0, t1, x, y, s0, s1)` | camera: zoom to a detail / slow push (always something moving) |
| `slideUp(sel, t)` / `slideIn(sel, t)` | cards and prints entering |
| `title(...)` | generated from TITLES |

Rhythm: a visible action at least every 2 s, scene change every 3-6 s, the strongest moment (number, NAHI, 1 CELL,
NON-VEG) gets drop + shake + pink title.

## Sound
- Voice on top; music 13-15 dB under the voice and ducked further while she speaks; SFX ~3-6 dB under the voice.
- Every drop = low boom (coins = metal click), shake = impact, pop = small click, draw = swoosh, tick = ding, cut = whoosh.
- Music sections in `sound.json`: **curious** (piano + pizzicato) for explaining, **dark** (strings + contrabass + taiko
  heartbeat) for the problem or the twist, **calm** (piano lo-fi) from the fix/verdict/debate to the end. Switch exactly
  on the turning line ("LEKIN!", "Isliye...") with a riser before it.
- Accents for moments the parser cannot see (loops in JS): glockenspiel ladder for icons popping one by one, clicks for
  eggs landing, riser into the big reveal, click + ding on SUBSCRIBED.

## Mistakes already made (do not repeat)
- Dark empty table on frame 1; scrambling counters in second 1; small titles (#13: 38% stayed).
- Labels pushed off-screen or under the title by a camera zoom; a card sitting under a title.
- A tick drawn on top of a chip; label text wrapping to two lines (set width/font-size so it fits).
- Strokes visible before they draw (all `.draw` paths start hidden - keep the class on rings/arrows/ticks).
- Titles that vanish before they can be read (hold rule above).
- Mid-video "follow/subscribe"; a long teaser/CTA tail; a "why" lecture after the payoff.
- Rendering while another heavy job runs; piping `hyperframes check` into `head`.
