# Prompts for the images and the video clips

Write all prompts in **one** copyable box, in shot order: first the character lock, then image prompts, then video
prompts for the CLIP shots. Name every file in the box (`s01.jpg`, `s03_clip.mp4`, …) so the user saves them with
the right names.

## 1. Character and set lock (pasted into every character prompt, word for word)

```
CAST: <HERO> = a lanky Indian man in his late 20s with a thin moustache and messy hair, sky-blue checked shirt,
white gamchha over one shoulder, khaki trousers, rubber slippers; <DADI> = a small grandmother in a cream cotton
sari with round glasses; <CHHOTU> = a naughty 8-year-old boy in a red T-shirt and shorts.
SET: a small-town courtyard with a mint-green lime-washed wall, a potted tulsi, a blue plastic drum, an old scooter.
LOOK: photoreal 3-D render, warm golden-hour light, saturated yellows and teals, shallow depth of field, cinematic,
expressive comic faces. Vertical 9:16. No text, no letters, no watermark.
```

This is an example cast: make a new cast and set for each series (never the reference video's characters), keep the
same structure, and repeat the same words in every prompt.

## 2. Image prompt templates

```
A) Character scene: <LOOK> <SET>. <HERO> <action with the machine>, <DADI/CHHOTU> <action with the analogy object>, full scene, eye-level camera.
B) Comedy close-up: <LOOK> Close-up of <HERO>'s face, <exaggerated expression: eyes wide, cheeks puffed, hands on cheeks>, <SET> blurred behind.
C) Macro object: <LOOK> Extreme close-up of <the machine part / the analogy object> on <a wooden table / the bicycle rim>, <SET> blurred behind, the object sharp at the centre.
D) X-ray cutaway: Photoreal 3-D cutaway cross-section of <the machine part> cut in half to show the inside, <materials: brass, rubber, black inner tube>, dark background with warm rim light, the inside clearly visible, centred, vertical 9:16, no text, no labels, no arrows.
E) X-ray with the analogy object: Same cutaway as D, with <the analogy object> fitted on <where it goes>, <state: slit closed / slit slightly open>, centred.
F) History: <LOOK> <SET>. A framed old black-and-white portrait on the wall above <HERO> (only for a real inventor confirmed by sources; otherwise show an old object instead: a wooden wheel, an old pump).
G) Payoff: <LOOK> <SET>, wide shot. <HERO> riding <the machine> happily with both arms raised.
```

H) Data as objects (format B): <LOOK> Seen from the front on a plain mustard-yellow background with a soft vignette: 100 identical small <glass vials / cups / figures> in 10 neat rows, evenly lit, nothing else, top quarter empty for captions.
I) Document (format B): <LOOK> A printed report page lying slightly tilted on a mustard-yellow desk, blurred grey text lines, a pink highlighter pen resting on it, top quarter empty. (Put the real source's words in the caption, not in the image.)
J) Rumour phone (format B): <LOOK> Two hands holding a smartphone showing a chat app with several forwarded messages as blurred grey lines (no readable text), <SET> blurred behind.
K) Home set to return to (format B): <LOOK> <an open blue wooden door / a kitchen counter with steel jars> in the same <SET>, morning light, empty, ready for an object to fly in.
L) Single object layer (format B, one image per object and one per pose): <LOOK without the set> A single <object>, <pose>, isolated on a plain smooth <light-grey, or bright green for steel/white/grey objects> studio background, no shadow, no floor, nothing else in the frame, whole object inside the frame at the same size and place as the other poses, light from the upper left.
N) Pose list (write it before the prompts, per shot): | object | pose 1 | pose 2 | … | second of each change | what the code does in between (slide, turn, drop) |. One prompt for every pose; only the <pose> words change between them.
M) Empty plate (format B): <LOOK> <SET>, empty, clear space where the objects will be placed, no hands and no loose props, same light from the upper left.
Maps: use a real map image (public-domain base map) and add highlights in the edit; do not ask an AI tool for a map.

For a STILL that the engine animates, leave room for the motion: an empty path for air streaks in an x-ray, a plain
area where a cut-out part will fly in from, the key part fully visible (no overlap) for a `highlight`.

## 3. Video prompt templates (image-to-video: Hailo/Hailuo, Kling, Veo)

Use the shot's image as the start frame, 9:16, 5–6 seconds, one action per clip. Describe the motion only; the image
already shows the look.

```
V-A) Character action: The <HERO> <one clear action: pumps the tyre twice / turns his head in shock / drinks from the bottle>, natural body motion, slow push-in camera, no other changes.
V-B) Comedy hit: <a small harmless mishap: DADI taps HERO on the head with a rolled newspaper / water from the drum splashes his face>, he reacts with a comic expression, quick motion, static camera.
V-C) Object flies in: The <analogy object> tumbles through the air, turning in 3-D, and lands exactly on <the part>, smooth slow motion, static camera.
V-D) Hand action macro: An adult's hand lifts <the object> off <where it sits> / makes <the one change the mechanism needs>, close-up, shallow depth of field, slow motion.
V-E) X-ray mechanism: Inside the cutaway, <the rubber sleeve slides up over the side hole>, then glowing pale-blue air streaks push through and the sleeve bulges, then it presses shut again, static camera, smooth.
V-F) Payoff: <HERO> uses <the machine> happily, then a small harmless slapstick accident (slips, sits down hard, gets splashed), comic, the camera follows.
```

## 4. Tips for the user's AI tool

- Generate all character images in one session from the same lock text; if the tool takes a reference image, give
  it the first character image every time.
- Ask for 9:16 clips; a landscape clip has to be shown with `"fit": "blurfill"` and looks weaker.
- One clip of 5–6 s usually gives two shots: use `clip_start` 0.0 and 2.5 in two shots.
- Check each clip for melted hands, changing faces and text; regenerate those before editing.
- If a clip carries the tool's watermark, use a clean export if the plan allows it.
