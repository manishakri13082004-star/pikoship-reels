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

### Video clip shots (from an image-to-video AI such as Hailo/Hailuo, Kling, Veo)

Use `"clip"` instead of `"img"` when a character must really move (a cat running after a mouse, a bird flapping):

```json
{"t0": 4.0, "clip": "cat_chase.mp4", "fit": "cover", "focus": [0.5, 0.5], "clip_start": 0.0, "speed": 1.0,
 "end": "hold", "crop": [0, 0, 1180, 670], "in": {"type": "whip", "dir": "right"}, "cam": [1.0, 540, 960, 1.06, 540, 960]}
```

- The clip lives in `images_dir`. It is decoded once into `.clipcache/` at the reel's fps; its own sound is dropped
  (the voice, music and sfx come from `mix_audio.py`).
- `fit`: `cover` (default) fills 9:16 and crops around `focus` (0–1 of the clip's width and height) — best for 9:16
  clips. `blurfill` puts a landscape clip across the full width over a blurred, darkened copy of itself.
- `crop`: `[x0, y0, x1, y1]` in clip pixels, applied first — use it to cut off a watermark or black bars.
- `clip_start`: seconds into the clip; `speed`: 0.5 = slow motion (in-between frames are blended), 1.5 = faster.
- `end`: what happens when the clip runs out before the shot ends — `hold` (freeze the last frame), `loop`, `pingpong`.
- Camera moves, shake, transitions, captions, overlays and `fx` of the kinds `flipbook`, `sprite`, `flow`, `rise`,
  `breath`, `sway`, `push`, `zoomloop`, `ghost`, `gain` and `stream` all work on a clip. Effects that need a fixed image
  (`fire`, `glow`, `pour`, `fade_bright`, `cutout`, `drop_in`, `highlight`) are refused on a clip.
- Keep clip shots short (2–5 s, cut on the action) so the reel keeps its rhythm; a 6-second AI clip is often two
  shots (`clip_start` 0 and 3).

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

| `layer` | `src` (an RGBA PNG or an object on a plain background, cut out automatically), `height`/`width`, `anchor`, `pos` or `keys`, `enter`, `exit`, `idle`, `shadow`, `parallax`, `wipe`, `motion_blur`, `flip` | one object of a 2.5D scene moved by keyframes — see "Layered scenes" below |
| `burst` | `src`, `height` (60), `n` (30), `t0`, `dur` (0.9), `origin`, `dist` [min, max], `angles` [a0, a1], `size` [min, max], `spin`, `stagger`, `seed` | many small copies fly out from a point and settle (germs spreading, coins, seeds) |
| `stream` | `path` [[x, y], ...], `count` (26), `speed` (420 px/s), `color` [b, g, r], `width`, `length`, `spread`, `t0`, `seed` | air, water, blood or current flowing along a path as glowing dashes (x-ray shots); works on clips too |
| `highlight` | `rect` around the object, `bgpt`, `color` [b, g, r] (green), `width`, `glow`, `t0`, `pulse`, `fill`, `min_part` | the "look here" moment: a glowing outline around one object of a still |
| `flipbook` | `frames` (2–6 pose images in `img/`), `fps` (10), `pos` [x, y] of the feet, `height` (px), `motion` (usually `run`), `flip`, `pingpong`, `shadow` (0.35), `dust` (true), `t0` | a character that really runs, walks, flaps or hops: its poses are switched while it moves |

#### Layered scenes (`layer`, `burst`) — every object its own image

Many viral explainers are not AI video at all: each object (a hand, a glass, a phone, a newspaper, a stamp, a germ)
is a separate picture on a plain background, laid over an empty background plate and moved by keyframes — it slides,
rotates and scales as one rigid piece, with a shadow and motion blur, and nearer layers move more when the camera
pushes in (2.5D parallax). Build such shots with `layer`:

```json
"fx": [
  {"type": "layer", "src": "glass.png", "height": 520, "pos": [430, 1380], "anchor": [0.5, 1.0],
   "enter": {"type": "pop", "t0": 0.1, "dur": 0.35}, "shadow": {"dx": 12, "dy": 20, "blur": 14, "opacity": 0.35}},
  {"type": "layer", "src": "hand_stop.png", "height": 700, "anchor": [0.85, 0.9], "parallax": 1.15,
   "keys": [[0.6, 1400, 1300, 25, 1, 1], [1.0, 820, 1260, -4, 1, 1, "out3"], [1.6, 800, 1270, 0, 1, 1, "inout"]],
   "idle": {"type": "sway", "deg": 1.5, "freq": 0.8}, "shadow": {"dx": 16, "dy": 22}}
]
```

- `src`: an RGBA PNG, or a JPG of the object alone on a plain background (cut out, de-haloed, cropped). Ask the image
  AI for each object separately (see the "single object" prompt in `image-prompts.md`) and for the background
  without the objects.
- `anchor`: the point of the image that `pos`/`keys` place on the frame and that rotation turns around — as
  fractions of the image (`[0.5, 1.0]` = bottom centre, the wrist of a hand) or pixels. Default the centre.
- `keys`: `[t, x, y, rot, scale, opacity, ease]` in shot time; `ease` (for the move into that key): `linear`,
  `in`, `out`, `inout` (default), `back`, `in3`, `out3`. Before the first key it holds the first, after the last the
  last. Without `keys`, use `pos`, `rot`, `scale`.
- `enter` / `exit`: `{"type": "pop|grow|fade|stamp|drop|slide", "t0", "dur", "from": "left|right|top|bottom" or
  [dx, dy], "dist", "rot"}` — `stamp` comes down from 1.9× size fast (add a shot `shake` at the landing), `drop`
  falls from above, `slide` enters from a side with a turn of `rot` degrees. The layer is invisible before an enter.
- `idle`: any motion preset (`sway`, `float`, `bounce`…) added on top, so nothing ever freezes.
- `shadow`: `{dx, dy, blur, opacity}` — a soft drop shadow that follows the layer.
- `parallax`: 1.0 moves with the background; 1.1–1.3 for things nearer the camera (they grow faster in a push-in).
- `wipe`: `{"dir": "up|down|left|right", "t0", "dur", "mode": "hide|show"}` — a moving edge hides or reveals the
  layer (a shutter rolling up, a curtain, a page turning).
- `motion_blur` (true): fast moves blur along their direction automatically.
- List order is depth order: later layers are drawn in front. `burst` works the same way for many small copies.

**One image per pose.** Code moves, turns and scales an image, but it cannot change its shape. Every time an object
must change shape — a hand opens or grips, a lid opens, a fruit gets bitten, a door goes from closed to ajar to open,
a phone screen lights up — give that layer one image **per pose** and switch between them:

```json
{"type": "layer", "id": "hand", "height": 1500, "anchor": [0.5, 0.618],
 "poses": {"open": "hand_01_open.jpg", "grip": "hand_02_grip.jpg"},
 "pose_keys": [[1.3, "grip"], [3.45, "open"]], "swap": "cut",
 "keys": [[0.3, 1250, -200, 28, 1, 1], [1.2, 330, 910, 0, 1, 1, "out3"], [3.2, 770, 639, 6, 1, 1, "inout"]]},
{"type": "layer", "id": "apple", "height": 260, "pos": [330, 1360], "anchor": [0.5, 0.568],
 "poses": {"whole": "apple_01_whole.jpg", "bitten": "apple_02_bitten.jpg"}, "pose_keys": [[2.05, "bitten"]],
 "attach": {"to": "hand", "t0": 1.3, "t1": 3.45, "offset": [0, 450]},
 "drop_after": {"to_y": 1240, "dur": 0.22, "rot": 40, "hide": true}}
```

- `poses`: name → image (or `{"src", "anchor"}`). All poses of one layer stay on their **full canvas** and get the
  same scale (from the first pose and `height`), so the same `anchor` fraction is the same point in every pose —
  generate the poses with the object at the same place and size in the frame. Give a pose its own `anchor` if the
  AI drew it shifted.
- `pose` (first pose by default) and `pose_keys` `[[t, name], ...]`: which image is shown from time t.
- `swap`: `cut` (default; switch during a fast part of the move, where motion blur hides it) or `fade` with
  `swap_dur` 0.06–0.12 s for a slow change.
- `id` + `attach` `{to, t0, t1, offset, rot}`: the layer is held by another layer (an apple in a hand) — it follows
  that layer's anchor and turns with it. `drop_after` `{to_y, dur, dx, rot, hide}`: when let go at `t1`, it falls
  from there (into a bin, onto a table).
- A run, walk or flap that repeats is a `flipbook` instead (poses switched in a loop).

#### Running and walking (`flipbook` + `run`)

A single image has one pose, so a cut-out can only glide. For real legs, give 2–6 images of the **same character in
different poses of one cycle**, each on a plain background (no shadow, no floor): a cat's gallop in 4 poses, a
mouse's scurry in 2, a bird's wings up and down in 2. The renderer cuts each pose from its background, scales all
poses to `height`, matches their colours to the first pose (so AI images of slightly different shades do not
flicker), anchors them at the feet, removes the old background's halo and switches them `fps` times a second while
the character moves. It adds a soft shadow on the ground (fainter while the body is in the air) and dust puffs
behind the feet. The poses stop switching when the motion stops.

```json
"fx": [
  {"type": "flipbook", "frames": ["mouse_run1.jpg", "mouse_run2.jpg"], "fps": 14, "pos": [-120, 1470], "height": 120,
   "motion": {"type": "run", "to": [1400, 0], "dur": 3.0, "bob": 8, "blur": 2}},
  {"type": "flipbook", "frames": ["cat_run1.jpg", "cat_run2.jpg", "cat_run3.jpg", "cat_run4.jpg"], "fps": 10,
   "pos": [-560, 1500], "height": 330, "motion": {"type": "run", "to": [1600, -10], "dur": 3.3, "t0": 0.4, "bob": 22}}
]
```

- `pos` is where the feet touch the ground at the start (it may be off-screen, e.g. x = -560 to run in from the
  left); `to` is how far it runs. Put the feet on the floor line of the background image.
- `fps`: 8–12 for a cat or dog, 12–16 for a mouse or bird. `bob` (px) is the up-down of the body per stride; it
  follows the stride rate unless you give `bob_freq`.
- `flip: true` mirrors the poses (images face right, character runs left, or the other way).
- Things drawn later in the `fx` list are in front: list the chased animal first and the chaser second.
- A flipbook with one image is a quick way to make any plain-background object run, hop or glide in.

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
| `run` | `to` [dx, dy], `dur` (2), `t0`, `bob` (16 px), `bob_freq`, `lean` (2.5 deg), `blur` (3), `ease` linear/in/out/inout | runs across the frame with a stride bob; with `flipbook` it also drives the shadow, dust and pose switching |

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
