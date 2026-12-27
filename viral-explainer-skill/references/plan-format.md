# plan.json format (read by scripts/render_reel.py)

Coordinates are pixels on the 1080 × 1920 frame of the **source image** (images of any size are cover-fitted to
1080 × 1920 first). Times are seconds on the final voice timeline (`words.json`). See `examples/plan.example.json`.

```json
{
  "duration": 52.4,
  "images_dir": "img",
  "out": "out/silent.mp4",
  "grade": "warm",
  "grade_opts": {"vignette": 0.62, "top_dark": 0.74},
  "dust": true,
  "label_text": "SAANKETIK CHITRA",
  "shots": [ { ...shot... } ],
  "captions": [ {"t": 0.0, "l1": "KHANA KHAATE", "l2": "PAANI GALAT?", "color": "gold"} ],
  "sfx": [ {"t": 18.2, "name": "boom_low", "gain": 0.3} ]
}
```

- `duration`: voice length plus about 0.3 s.
- `grade`: `warm` (golden, the default) or `neutral`. `top_dark` darkens the top third for the captions.
- `label_text`: shown on shots with `"label": true` (for example "SAANKETIK CHITRA" on symbolic images of real events).

## Shot

```json
{"t0": 12.10, "img": "t05.jpg",
 "cam": [1.0, 540, 1000, 1.12, 640, 900],
 "in": {"type": "zoom", "focus": [640, 1057], "amount": 2.6},
 "fx": [{"type": "fire", "thresh": 165, "amp": 0.5}],
 "overlays": [{"type": "tag", "text": "1g", "pos": [880, 1520], "t0": 1.0}],
 "label": false,
 "shake": [12, 0.28, 0.38]}
```

- `t0`: start time; the shot lasts until the next shot's `t0`.
- `cam`: `[scale0, focus_x0, focus_y0, scale1, focus_x1, focus_y1]`, eased over the shot. Scale 1.0 = full image;
  the focus point is kept near the frame centre. Always give some change (at least 1.0 → 1.06).
- `shake`: `[amplitude_px, duration_s, start_s]`, for an impact.

### `in` (transition from the previous shot)

| type | keys | effect |
| --- | --- | --- |
| `cut` | `punch` (default true) | hard cut, small 1.045× punch-in; `"punch": false` for a match on action |
| `zoom` | `focus` [x, y] on the previous shot, `amount` (2.4), `dur` (0.28), `amount_in` (1.6), `focus_in` | crash zoom with radial blur into `focus`; the new shot starts zoomed and settles |
| `whip` | `dir` left/right/up/down, `dur` (0.16) | the picture whips away with motion blur; the new one whips in |
| `flash` | `dur_out` (0.1), `dur_in` (0.25) | white out, white in |
| `wipe` | `dir`, `dur` (0.36) | soft-edged wipe with a passing shadow band (like a hand across the lens) |
| `dissolve` | `dur` (0.6) | grain-by-grain crumble from one image to the next (transformations) |

### `fx` (make the still move)

Regions: `{"ell": [cx, cy, rx, ry]}`, `{"rect": [x0, y0, x1, y1]}`, `{"poly": [[x, y], ...]}`, `{"above": y}`,
`{"below": y}`, `{"left": x}`, `{"right": x}` or a list of them (union). Omitted = whole frame.

| type | keys | use for |
| --- | --- | --- |
| `fire` | `thresh` (165), `amp` (0.5), `color` | coals, flames, a glowing window or lamp (flicker) |
| `glow` | `thresh`, `amp`, `freq`, `band` {"origin", "dir", "wl"}, `color` warm/cool | a pulse, or a light band gliding along metal or glass |
| `rise` | `region`, `amp` (10), `cell` (100), `speed` (90; negative = downward) | smoke, steam, heat shimmer |
| `flow` | `amp` (6), `cell` (260), `freq` (0.2), `region` | fog, water, fabric, a microscopic world |
| `breath` | `c`, `r`, `amp` (0.02), `freq`, `prog`, `t0`, `dur` | breathing, heartbeat, a pulsing button, one squeeze |
| `sway` | `c`, `r`, `deg` (3), `freq` (0.8) | a trembling hand, a nod, a swaying room |
| `push` | `c`, `r_in`, `r_out`, `amp`, `dur` | things drifting away from (or toward) a centre |
| `pour` | `region`, `speed`, `period`, `dir` down/up | a water stream; particles rising on a dark background |
| `zoomloop` | `c`, `period` (3), `smax` (1.3) | endless fly-forward: blood cells, a tunnel |
| `fade_bright` | `thresh`, `k`, `dur`, `t0` | glowing organs or a lamp dimming |
| `ghost` | `shift`, `alpha`, `blur` | dizziness, double vision |
| `gain` | `g` | brighten a dark image |
| `drop_in` | `rect` around the object, `pivot`, `dur`, `fire_after` | an object on a plain background falls into frame and lands (add a `shake` at about 0.38 s) |

| `cutout` | `rect` [x0, y0, x1, y1] around the object, `bgpt` [x, y] (optional point on plain background), `motion`, `pivot` | cut an animal, prop or hand out of the image and move it; the hole behind it is filled with real texture from the same image |
| `sprite` | `png` (RGBA file in `img/`), `origin` [x, y], `motion`, `pivot` | lay a ready cut-out PNG (made with rembg, Photoshop, etc.) on the shot and move it |

#### Cut-out animation (`cutout`, `sprite`)

Put several `cutout` entries in one shot to move several objects (a gecko climbing while its tail bounces); each one
is cut from the original image and its hole is filled on a shared plate. Keep `rect` tight around the object; if the
box edges touch other things (a clock, a wall edge), give `bgpt` on plain background so the cutter knows what
"background" looks like. Small moves (20–80 px) look real, because the filled hole stays mostly hidden behind the
object; big moves (`slide_in`, `drop`) work best on a plain background or with a separate empty plate image
(`"plate": "plate06.jpg"` in a `sprite` entry). `pivot` is the point the object rotates around (a cat's feet for a
sway, a lizard's hips for a tail flick); omitted = the box centre.

`motion` presets (times local to the shot, all keys optional):

| type | keys | movement |
| --- | --- | --- |
| `climb` | `dx` (0), `dy` (-60), `dur` (3), `wig` (3 deg), `wf` (3 Hz) | crawls in one direction and slows down, wiggling — a lizard, an ant, a hand sliding |
| `bounce` | `hop` (90 px), `freq` (1.4), `rot` (12 deg) | hops up and lands again and again — a cut tail, a ball, a jumping bean |
| `sway` | `deg` (6), `freq` (0.8) | rocks around `pivot` — an animal breathing, a plant, a hanging lamp |
| `float` | `amp` (20 px), `freq` (0.5) | drifts up and down — a feather, a bubble, a ghostly object |
| `slide_in` | `from` [dx, dy], `dur` (0.6), `wobble` | enters from off-screen with a small overshoot and settles |
| `drop` | `from_y` (-700), `dur` (0.45), `t0` | falls in and lands with a squash (add a `shake` on landing) |
| `path` | `keys` [[t, dx, dy, deg, scale], ...] | any hand-made path, eased between keyframes |

Example — gecko climbs and its tail bounces in one shot:

```json
"fx": [
  {"type": "cutout", "rect": [370, 490, 790, 990], "motion": {"type": "climb", "dy": -70, "dur": 3.2}},
  {"type": "cutout", "rect": [260, 1220, 780, 1580], "motion": {"type": "bounce", "hop": 40, "freq": 1.6}}
]
```

### `overlays` (numbers as objects, times local to the shot)

| type | keys |
| --- | --- |
| `counter` | `from`, `to`, `t0`, `t1`, `pos` [x, y], `size` (84), `group` indian/intl/none, `enter` (0.35) — slides up from the bottom, runs up exponentially, last digit red |
| `badges` | `n`, `t0`, `step` (0.3), `c` [x, y], `r`, `a0`, `a1` (degrees, 0 = right, 270 = up), `size`, `color` [b, g, r] — numbered glowing sun discs popping in along an arc |
| `tag` | `text`, `pos`, `t0`, `size` — a round gold tag that pops in ("1g", "8x") |

## Captions

`{"t": start, "l1": "small white line", "l2": "BIG COLOURED LINE", "color": "gold|red|cyan|green|ice|white"}`.
A caption stays on screen until the next caption starts. Leave `l1` empty for a one-line beat, and put `t` on the
start of the spoken word.

## sfx

`{"t": seconds, "name": "boom_low|boom_impact|whoosh_soft|swoosh_light|ding_bell|riser_clean" or a file path,
"gain": 0.2–0.35, "max_len": 1.5, "fade_out": 0.4}` — read by `mix_audio.py`.

`mix_audio.py --voice none` makes a music-only mix (for demos and silent reels): louder music, no ducking, softer
sound effects. The final mix is normalised to −14 LUFS with a peak limiter.
