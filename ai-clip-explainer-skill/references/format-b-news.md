# Format B — news myth-buster (measured)

Measured from a 130.8-second, 720×1280, 60 fps viral explainer about a virus outbreak (analysed at 30 fps: cut
detection with the caption band masked out, optical flow, changes in the caption band, audio envelope). Use the
reference for structure and grammar only; the topic, facts, scenes and lines of a new video are your own.

## The numbers

| Measure | Value |
| --- | --- |
| Length | 130.8 s (fits 1:45–2:15) |
| Hard cuts | 31 → 32 shots; average 4.1 s, median 3.6 s, 3 shots under 1 s, 12 over 4 s |
| Camera-move transitions | ~15 more scene changes hidden in a camera move: crash zoom into an object, whip pan, a pan along a wall into a window, a zoom into a blood vessel that becomes the brain surface, side pans along a kitchen counter |
| New picture | about every 2.8 s counting both |
| Captions | two lines top left (line 1 small white, line 2 big gold, cyan or red); 77 caption changes besides the cuts, a new caption beat about every 0.9 s |
| Camera | mostly locked off: the median camera motion is almost zero and 48 % of frames are nearly still; objects animate inside the frame (a door opens, pages flip, a bat lands, a drop falls, a hand stops a glass) |
| How it is built | **layers, not AI video**: each object is its own picture moved by keyframes. Tracking ~190 points on the moving hand and the hand-with-fruit gives one rigid move (shift + 3–5° turn, scale 1.00) with only 0.1–0.9 px error — the hand never bends. In the door shot the foreground door grows faster than the room behind it (×1.10 vs ×1.08 in 0.05 s): separate depth layers (2.5D parallax). Shutters roll up as a wipe; germs burst out as many copies; a rubber stamp slams down |
| People | hands, backs and lying figures; no faces talking to camera |
| Voice | one narrator, 55 % speech frames, natural pauses (55 pauses over 0.25 s, the longest 0.68 s) |
| Music | a steady bed from about 25 s to the end, under the voice |
| Loudness | −14.9 LUFS |
| Look | stylised photoreal 3-D, saturated sets (deep pink and turquoise walls, cobalt tiles, mustard data backgrounds), warm light |

## Structure of the reference (seconds, approximate)

| Beat | Time | What it shows | Caption pattern |
| --- | --- | --- | --- |
| Rumour hook | 0–11 | Door opens, a newspaper with the name flies in, TV news, a mask; a kitchen stocked with ration sacks; a rumour on a phone in two hands | name → "ALL OVER THE NEWS" → "DEADLIER / THAN COVID?" → "LOCKDOWN / AGAIN?" → "TRUE? / OR SOMETHING ELSE?" |
| Turn | 11–17 | A stack of old newspapers, pages flip back through the years | "LET'S / UNDERSTAND", "NOT NEW" |
| History | 17–25 | Where and when it was first found, the village sign it is named after | "1998, MALAYSIA / PIG FARMERS", "NAMED AFTER / A VILLAGE" |
| Now | 25–30 | Globe zooms to the country map, the affected states light up one by one | "THIS YEAR / 3 TIMES IN INDIA" |
| How it spreads | 30–46 | Fruit bats at sunset, a bat at a palm-sap pot, crash zoom into the pot, a drop falls; a pig; a sick person cared for at home | "FRUIT BATS", "RAW SAP OR FRUIT / LICKED OR BITTEN BY BATS", "TO PEOPLE / SAP, FRUIT, ANIMALS", "CLOSE CARE / OF THE SICK" |
| Inside the body | 46–65 | A blood vessel cut open, inflammation turns it red; zoom into the brain's vessels; the barrier breaks | "BLOOD VESSELS / INNER LINING", "INFLAMMATION / + DAMAGE", "BLOOD-BRAIN BARRIER / CAN BE DAMAGED", "SEVERE PATIENTS / OFTEN FATAL" |
| How deadly | 65–77 | A health-body report, a pencil highlights the estimate; 100 small vials, a red box marks how many die; the other virus shown for comparison; an empty vaccine rack | "WHO / ESTIMATE", "OUT OF 100 PATIENTS / 40 TO 75 DIE", "CORONA / ABOUT 1", "NO VACCINE / NO SURE TREATMENT" |
| Myth answer | 77–92 | The opening headline gets a red "YES" for one patient; top-down crowd (spreads through air) vs a family member at a bedside (close contact) | "FOR ONE PATIENT / FAR DEADLIER", "CORONA / THROUGH THE AIR", "NIPAH / VERY CLOSE CONTACT" |
| What is being done | 92–109 | District map with a news strip, a health worker with a clipboard at a door, a quarantine door, a shop opening its shutter | "UNDER WATCH", "FIRST CASES CONFIRMED", "CONTACTS TRACED / QUARANTINE", "NO LOCKDOWN / IN THE STEPS SO FAR" |
| Advice | 109–118 | The kitchen from the start, now calm; side pans: a hand refuses a glass of sap, bitten fruit into a bin, fruit washed under a tap | "THE ADVICE / IS CLEAR", "NO RAW TODDY / OR DATE-PALM SAP", "NO BAT-BITTEN / FRUIT", "WASH FRUIT / FIRST" |
| Callback | 118–131 | The rumour phone again; two virus icons with stamps; the opening door and newspaper | "NEXT TIME SOMEONE SAYS / 'LOCKDOWN IS COMING'", "REMEMBER / MORE DEADLY / DOESN'T SPREAD EASILY", "DID YOU KNOW THIS? / TELL US IN THE COMMENTS" |

## Rules of format B

- **Open with the rumour, not the fact.** The first 10 seconds show what people are saying and fearing; the answer
  comes only at the myth-answer beat, and the last 15 seconds call back to the same rumour, phone and door.
- **Every number becomes an object.** A percentage is 100 small objects with a box around the share; a comparison
  is two icons side by side; a source is a document with a pencil highlighting the line. With the engine: `badges`,
  `counter`, `tag`, `highlight`, or a STILL image of 100 objects plus a drawn box.
- **One set returns.** The home (door, kitchen) of the opening comes back for the advice and the callback.
- **Captions carry the beats.** 1–4 words a line, a new caption every 0.8–1.5 s, line 2 coloured by meaning
  (gold normal, cyan science or the safe method, red danger or death). In this format captions are not optional.
  Use `viral-explainer-skill`'s caption system.
- **Transitions are camera moves.** Use hard cuts for most scene changes and a camera-move transition (`zoom` into
  the object that the next shot is inside, `whip` along a wall into the next room) every 10–15 s.
- **Maps must be right.** Use a real map image, not an AI-drawn one, and for India show the official boundaries
  (Survey of India). Light up regions with `highlight` or a drawn overlay.
- **Calm, useful ending.** Facts first, then what is being done, then what the viewer should do; no fear-mongering.

## How to build format B: every object its own image

1. For each shot, ask the image AI for an **empty background plate** (template M in
   `../viral-explainer-skill/references/image-prompts.md`) and for **each moving object separately** on a plain
   backdrop (template L): the hand, the glass, the phone, the fruit, the stamp, one germ. **For every pose an object
   takes, one more image** (hand open / hand gripping, lid closed / open, fruit whole / bitten): make a pose table
   per shot first (object | poses | second of each change) and write one prompt per pose.
2. In the plan, put the plate as the shot's `img` and every object as a `layer` (engine docs: "Layered scenes" in
   `../viral-explainer-skill/references/plan-format.md`): keyframes for slides and turns (a hand turns 3–5° about
   the wrist anchor), `enter` presets (pop, stamp, drop, slide), `shadow`, `parallax` 1.1–1.3 for near objects,
   `wipe` for shutters and curtains, `burst` for many copies, `poses` + `pose_keys` to switch an object's image when
   it changes shape, `attach` / `drop_after` when one object holds and lets go of another.
3. Keep every layer alive with a small `idle` motion and give each plate a slow camera push, so `qc_motion.py` passes.
4. Use AI video clips only where something must bend or deform (an animal walking, liquid pouring); everything rigid
   is a layer — cheaper, sharper and fully controllable.

## Shot mix for a 2-minute video

About 30–35 hard-cut shots plus 10–15 camera-move transitions; most shots are layered scenes (a plate plus 1–4
object layers), maps, data and x-ray stills; AI clips only for the few shots that need real bending motion.
