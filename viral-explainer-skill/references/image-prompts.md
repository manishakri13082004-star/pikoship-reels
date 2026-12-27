# Image prompts

Give the user **all prompts in one copyable block**, numbered in shot order (`1) "caption words" — prompt`). Every
prompt starts with the same style lock so the set looks like one film.

## Style lock (start of every prompt)

```
STYLE: stylised photoreal 3D render, cinematic, very saturated colours (royal blue, emerald green, mustard yellow, terracotta, deep red), glossy surfaces, soft global light plus a hard sun key, shallow depth of field, Indian village setting. NOT cartoon, NOT flat illustration, NOT anime. Vertical 9:16. Top third of the frame darker and simple (space for captions). No faces visible, no text, no letters, no numbers, no watermark.
```

Change only the setting words if the topic is not rural India. Keep the rest.

## Rules

- **Hands, not faces.** Describe hands and forearms with one stable marker repeated in every prompt where that person
  appears ("forearm with a thin red-orange thread on the wrist", "woman's hands with blue glass bangles"). People who
  must appear whole are seen from behind.
- **One world.** Name the same courtyard details each time: "lime-washed royal-blue wall with a white patterned border
  band, pink bougainvillea, terracotta water pots, packed orange earth".
- **Sets.** Experiment set: "teal-green painted wall with diagonal window-frame shadows, white square tiles, brass
  stand, shelf of amber and blue apothecary bottles". Top-down set: "seen straight from above on a mustard-yellow
  surface with faint leaf-shadow patterns, soft central spotlight, dark vignette". Micro world: "macro view inside
  <blood / soil>, glowing, backlit particles, depth of field".
- **Zoom pairs.** For every zoom-through make two images with matching composition: the wide shot with the subject
  at a known spot, and the macro of what is inside it, centred. Note the pair in the shot list.
- **Drop-in objects.** An object that will drop into frame goes on a plain smooth studio background with nothing else
  in the frame, so the renderer can cut it out.
- **Motion-friendly content.** Include things the effects can animate: smoke or steam rising, glowing coals, lamp
  light, flowing cells, water stream, fog, glints on metal, petals or dust in the air.
- **Real events.** Never show victims, bodies or injuries beyond a small clean cut; use symbols (an empty doorway,
  slippers outside a door, a blown-out lamp).

## Shot-type templates

```
A) Hands action: <STYLE> Close-up of an elderly dark wrinkled hand sprinkling a pinch of red-brown soil onto a small clean cut on a forearm with a thin red-orange thread on the wrist, forearm lying across shiny green cloth with a yellow stripe, grains caught mid-air.
B1) Zoom pair, wide: <STYLE> <subject> with <the thing to dive into> at the centre of the frame, ...
B2) Zoom pair, macro: <STYLE> Extreme macro inside <that thing>: <what is inside>, centred, glowing particles, depth of field.
C) Top-down reveal: <STYLE> Seen straight from above on a mustard-yellow surface with faint leaf-shadow patterns, soft central spotlight, dark vignette: <object(s)> at the centre.
D) Experiment: <STYLE> Teal-green lab wall with diagonal window-frame shadows, white tiles, a wooden test-tube rack on a brass stand holding two glass tubes of <liquid>, apothecary bottles on a shelf upper right.
E) Micro world: <STYLE> Inside a blood vessel, red blood cells streaming toward the camera, golden-orange plasma, glowing particles, depth of field.
F) Establishing: <STYLE> Village courtyard: lime-washed royal-blue wall with a white patterned border band, pink bougainvillea, terracotta water pots, packed orange earth, a <opening prop> in the foreground.
G) Drop-in object: <STYLE> A <object> isolated on a plain smooth dark-<colour> studio background, nothing else in the frame, soft studio light.
I) Run-cycle pose (one image per pose, same character every time): <STYLE> Full-body side view of <the same character, described the same way in every pose: e.g. an orange tabby cat with white paws and a long striped tail>, facing right, <pose>, isolated on a plain smooth light-grey studio background, no floor, no shadow, nothing else in the frame, the whole body inside the frame. Poses for a gallop: 1 "front legs stretched forward and back legs stretched back", 2 "all four legs gathered under the belly, back arched", 3 "back legs pushing off the ground, front paws lifting", 4 "all four paws off the ground, body stretched long".
J) Small runner (2 poses): <STYLE> Full-body side view of <a small grey house mouse with a long thin tail>, facing right, <pose: 1 "legs stretched apart mid-scurry", 2 "legs together under the body">, isolated on a plain smooth off-white studio background, no floor, no shadow.
K) Image-to-video clip (Hailo/Hailuo, Kling, Veo; vertical 9:16, 5–6 s; give the background image as the start frame if the tool allows): Side-tracking shot at floor level in <the set of the video>: <a small grey mouse> scurries from left to right across the floor and <an orange tabby cat> sprints after it with ears flat and tail straight, realistic running motion, the camera follows them, warm cinematic light, shallow depth of field, no text, no people.
L) Single object for a layer (one image per object, and one per pose): <STYLE without the setting words> A single <object, e.g. a hand with a red-thread wrist doing a "stop" gesture / a steel tumbler of milk / a smartphone>, <pose>, isolated on a plain smooth <backdrop colour> studio background, no shadow, no floor, nothing else in the frame, the whole object inside the frame, centred at the same size as before, lit from the upper left like the background plate.
   Backdrop colour: plain light grey for colourful objects; bright green for grey, white, silver or steel objects (a grey backdrop makes steel vanish when it is cut out); never a colour that is in the object.
   Poses: if the object changes shape in the shot (hand open → gripping, lid closed → open, fruit whole → bitten, door closed → ajar → open, phone screen off → on), write the same prompt once per pose and change only the <pose> words; name the files object_01_pose.jpg, object_02_pose.jpg. A hand or arm that enters from the frame edge needs a long sleeve or forearm in the image so it never ends inside the frame.
M) Empty background plate: <STYLE> <the set>, empty, with clear space where the objects will go, no hands, no props on the counter, same light from the upper left.
H) Callback / comment icon: <STYLE> Seen straight from above on packed orange earth with a few red petals: <opening prop> lying flat, a stick at its lower left like a speech-bubble tail, three small white pebbles inside in a row.
```

For a flipbook, generate all poses in one session with the same description, and if the tool can take a reference
image, give it the first pose so the character stays the same. A background for the run is a normal set image with an
empty floor ("…, empty floor in the foreground, no animals").

## Typical 25-image list

1–3 hook (establishing with the prop, the problem close-up, the folk answer) · 4–6 curiosity and zoom pair ·
7–8 stakes (modern items vs the old material) · 9–11 proof set (before, during, result) · 12–16 inside science
(entry, mechanism ×3, result) · 17–20 twist (number object, danger close-up, time scale, hidden danger) ·
21–23 safe method (one per step) · 24 fair close · 25 callback/comment icon.
