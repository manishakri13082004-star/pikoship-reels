---
name: ai-clip-explainer
description: Make vertical 9:16 explainers built from AI video clips (Hailo/Hailuo, Kling, Veo) plus code-animated stills, in two measured formats — A) a 28-second analogy Short where an everyday object explains a hidden machine part (comedy open, x-ray cutaways, hard cuts every ~1.5 s, no captions) and B) a 2-minute news myth-buster (rumour hook, history, map, inside-the-body science, data as objects, advice, callback; two-line captions, pan and zoom transitions). Use to pick the topic, write the script and the image/video prompts, and edit or check such a video.
---

# AI-clip explainers (formats A and B)

This skill makes vertical explainers whose characters and objects really move (AI video clips) and whose x-ray, map
and data shots are stills animated by code. It holds two formats, each measured frame by frame from a viral
reference (cut detection, optical flow, caption changes, audio envelope):

- **Format A — analogy Short (~28 s).** A funny everyday scene, one household object that works exactly like a
  hidden machine part, x-ray cutaways that show the part working, a funny payoff. 19 shots, hard cuts only, no
  captions, the voice never stops.
- **Format B — news myth-buster (~2 min).** A rumour in the news ("lockdown again?") opens; then history, a map of
  where it is now, how it spreads, what it does inside the body, how deadly it is as numbers-as-objects, what is
  actually being done, clear advice, and a callback to the rumour with a comment prompt. Two-line captions change
  about every 0.9 s; scenes are joined by hard cuts and by camera moves (crash zoom, whip pan, pan through a wall or
  window, zoom into a blood vessel).

Choose A for a "how does this little thing work" topic; choose B for a health or news topic that people are
worried or confused about.

The two references are built differently, and so are the two formats:
- **A uses AI video clips** for the people and the part flying in (they bend and turn in 3-D), plus animated x-ray
  stills.
- **B uses layers**: every object is its own image on a plain background, moved by code keyframes over an empty
  background plate (measured: the moving hand is one rigid piece within 0.1–0.9 px; near and far layers move at
  different speeds). Use the engine's `layer` and `burst` effects; see `references/format-b-news.md`, "How to build
  format B".

Read these before working:
- `references/style-guide.md` — format A measured: shot list of the reference, pacing, shot types, camera, sound,
  grade, comedy.
- `references/format-b-news.md` — format B measured: structure with timings, captions, transitions, data shots, maps.
- `references/script-formula.md` — the beat sheets and timing for both formats.
- `references/prompts.md` — the character lock, image prompts, and video-clip prompts for an image-to-video AI.
- `references/qc-and-policy.md` — fact, originality, AI-disclosure and safety checks.
- `examples/plan.template.json` — a 19-shot plan to copy.

## What you need

- The editing engine from **`../viral-explainer-skill/`** in the same repository (`scripts/render_reel.py`,
  `mix_audio.py`, `prep_voice.py`, `qc_motion.py`). Its `references/plan-format.md` describes every key used here
  (`clip` shots, `stream`, `highlight`, `cutout`, `flipbook`, transitions, captions).
- Python 3.9+ with `pip install -r ../viral-explainer-skill/requirements.txt`, and `ffmpeg`.
- The user supplies the AI images and clips (from Hailo/Hailuo or another tool) and the voice-over. A chat-only AI can
  still do steps 1–5; rendering needs an agent that can run code.

## Workflow

Steps below are written for format A; for format B follow the same steps with the beat sheet, shot rules and
captions in `references/format-b-news.md` (fresh news sources with dates, an accurate map, captions on).

1. **Topic and analogy.** Choose a hidden mechanism inside an everyday machine and a household object that works the
   same way (see "Analogy pairs" below). The analogy must be physically true, not just similar-looking.
2. **Facts.** Check the mechanism and every history claim (inventor, year, country) against two good sources and keep
   the links for the description. Never name a famous person as the inventor unless the sources say so.
3. **Script.** Follow `references/script-formula.md`: 60–75 spoken words for 26–30 s (Hindi or Hinglish), the
   analogy object named in the first 3 seconds, two x-ray explanations, one funny payoff and a one-word comment
   question.
4. **Shot list.** 18–22 shots, 0.4–4.5 s each (median ~0.9 s; half the shots under 1 s, x-rays 2–4.5 s). Mark each shot:
   - **CLIP** — a character or object must really move (a baby reaching, a man falling off a cycle, a part flying
     in with a 3-D turn). It needs an image-to-video clip.
   - **STILL** — x-ray cutaways, macro close-ups and reaction faces that the engine can animate: `stream` for air or
     water flowing, `highlight` for the "look here" glow, `cutout` + `path` for a part flying into place, `flow` /
     `breath` for life, and a camera push-in on every still.
   Aim for 6–9 CLIP shots and the rest STILL; it keeps the user's video credits low.
5. **Prompts.** Give one copyable box: the character lock, then every image prompt in shot order, then a video prompt
   for each CLIP shot (its image is the start frame). Templates in `references/prompts.md`. One clip of 5–6 s
   usually feeds 2–3 shots (use `clip_start`).
6. **Voice.** The user records or generates the voice-over. Tighten it hard — the reference has almost no pause
   longer than 0.2 s:
   ```
   python ../viral-explainer-skill/scripts/prep_voice.py --in voice.mp3 --dir project --tempo 1.12
   python ../viral-explainer-skill/scripts/align_words.py --dir project/align
   python ../viral-explainer-skill/scripts/map_words.py --dir project
   python ../viral-explainer-skill/scripts/words_table.py --dir project
   ```
7. **Plan.** Copy `examples/plan.template.json` to `project/plan.json`, put each cut about 0.1 s before the word that
   names the new thing (the picture leads the voice), and fill in clips, stills and effects. Cuts are plain hard cuts
   (`"in": {"type": "cut", "punch": false}`); use at most one or two `zoom` transitions where the camera goes
   *inside* the object. Captions are optional: the reference has none; if the channel uses captions, show only 1–3
   key words per beat.
8. **Render, mix, check.**
   ```
   python ../viral-explainer-skill/scripts/render_reel.py project/plan.json --stills 0.5,3.2,6.5,12,20,27
   python ../viral-explainer-skill/scripts/render_reel.py project/plan.json
   python ../viral-explainer-skill/scripts/mix_audio.py --dir project --music auto --mood curious --out final.mp4
   python ../viral-explainer-skill/scripts/qc_motion.py project/final.mp4
   ```
   Add `sfx` for the analogy reveal (a soft `boom_impact`), the comedy hit and the final gag. Music stays low under
   the voice.
9. **Deliver.** MP4, title, description with sources, tags, a pinned comment with the question, and the checks in
   `references/qc-and-policy.md`, naming any problem with its fix.

## Golden rule for layer-built shots: one image per layer, one image per pose

When a shot is built from layers (format B, and any STILL with moving objects):
1. **Every object that moves is its own layer image** — the hand, the glass, the phone, the fruit, the bin, the
   stamp — plus one empty background plate without any of them.
2. **Every change of shape is its own image.** Code can slide, turn, scale, drop and fade an image, but it cannot
   bend it. So every pose an object takes needs its own picture of the same object (same angle, light, size and place
   in the frame): a hand open and a hand gripping; a lid closed and open; a fruit whole and bitten; a door closed,
   ajar and open; a phone screen dark and lit. Moves that do not change the shape need no new image.
3. **Plan the poses before the prompts.** For every shot write a small table — object | poses | at which second the
   pose changes | what the code does between — and give one prompt per pose.
4. **Switch poses where the eye cannot catch it** — during the fast part of a move (motion blur hides it) or with a
   0.06–0.12 s fade for a slow change. Use the engine's `poses` + `pose_keys`; use `attach` when one object holds
   another (an apple in a hand) and `drop_after` when it lets go.
5. A loop of poses (running, walking, flapping wings) is a `flipbook`.

## Rules that make the style

- **Every 1–2 seconds a new picture.** 19 shots in 28 s; no shot over 4.5 s; the longest shots are x-rays.
- **Hard cuts only.** No whips or flashes; the energy comes from the cut rate and from motion inside every shot.
- **About half the time is x-ray.** Cutaway views of the part (rim, tube, valve cut open) with air or water shown as
  glowing streaks. First the household object doing the job, then the real part doing the same job.
- **Comedy at both ends.** A funny everyday mishap opens (the analogy object appears in it), a funny payoff closes
  (the thing finally works, and the hero still has a small accident). The joke is the situation, never a person's
  body, caste, religion or region.
- **One recurring cast and one set.** The same characters, clothes and village street in every shot; describe them
  identically in every prompt.
- **Voice wall to wall.** Pauses of 0.1–0.2 s only; low music; 2–3 sound hits.
- **One "look here" moment.** A coloured glow outline on the key part at the moment the voice says why it works.

## Analogy pairs (starting ideas, check each before use)

| Hidden part | Household object that works the same way | The shared idea |
| --- | --- | --- |
| Cycle-tube valve rubber (reference — do not copy) | Baby-bottle teat with a slit | Rubber lets air in, pressure closes it |
| Pressure-cooker weight valve | A lid rattling on a boiling pot | Steam lifts a weight, then it drops back |
| Toilet-tank float valve | A fishing float / a ball floating in a bucket | Rising water lifts a float that shuts the tap |
| Hand pump (chapakal) valve | A flap of a shirt pocket / a door that opens one way | A one-way flap holds the water column |
| Cycle pump | A syringe | A piston pushes air through a one-way seal |
| Shock absorber | A syringe of water pushed slowly | Liquid forced through a small hole slows the push |
| Zip | Two hands with interlocked fingers | Teeth hook into each other in a row |

## Limits

The engine animates stills (camera, streams, glow, cut-outs, flipbooks) and plays clips; it does not create clips.
Real motion of people and animals needs the user's image-to-video tool, or a `flipbook` of pose images. If a CLIP shot
is missing, turn it into a STILL with a cut-out or a reaction face and tell the user which shots were simplified.
