# Style guide (measured)

Measured from a 27.8-second, 480×854, 30 fps viral Short: every frame compared for cuts (colour histogram + pixel
difference), optical flow per frame for camera and in-shot motion, and the audio envelope and spectrum for the voice.
The spoken words were not transcribed, so the script rules come from the pictures and the timing.

## The numbers

| Measure | Value |
| --- | --- |
| Length | 27.8 s |
| Shots | 19 (18 hard cuts) |
| Shot length | average 1.46 s, median 0.87 s, shortest 0.40 s, longest 4.47 s; 10 of 19 shots are under 1 s |
| Transitions | none — hard cuts only; one "glow outline" highlight inside a shot |
| Time in x-ray cutaways | ~52 % (7 shots) |
| Time with characters | ~25 % (7 shots); the rest are macro close-ups of objects |
| Captions | none; one label baked into an image (a name plate under a portrait) |
| Voice | one male narrator, continuous; 60 % of all 10 ms frames are speech; no pause longer than 0.46 s, most 0.08–0.2 s |
| Cuts vs voice | 12 of 18 cuts fall in a small gap between phrases, the picture changing about 0.1 s before the next phrase; the rest land mid-sentence on a new noun |
| Music and sound | low music under the voice; a low impact sound near 3 s (the analogy object flies into the valve) |
| Loudness | about −18 LUFS integrated (raise to −14 for upload) |
| Look | warm golden-hour light, saturated yellows and teals, shallow depth of field, photoreal 3-D; one cast and one village street |

## Shot list of the reference (for timing only — do not copy its story)

| # | Time (s) | Len | Type | What is on screen | Motion |
| --- | --- | --- | --- | --- | --- |
| 1 | 0.00 | 0.80 | CLIP | Wide: comic hero pumping a cycle tyre in a village lane, a baby in a high chair drinking from a bottle | hero pumps, slow push-in |
| 2 | 0.80 | 0.57 | STILL | Macro: tyre valve with the pump hose | almost still, slow push |
| 3 | 1.37 | 1.17 | CLIP | Baby drinking, then reaching out in surprise | baby moves |
| 4 | 2.53 | 0.53 | CLIP | Hero sucking the baby's bottle, the wife flicks his forehead | the comedy hit |
| 5 | 3.07 | 0.40 | CLIP | X-ray: the teat tumbles through the air toward the valve | 3-D tumble |
| 6 | 3.47 | 0.50 | CLIP | X-ray: the teat lands on the valve tip | settle |
| 7 | 3.97 | 0.87 | CLIP | Hero pumping, an inventor's portrait appears on the wall | portrait pops in |
| 8 | 4.83 | 0.83 | CLIP | Hero holding an old wooden wheel with a rubber tyre | camera pans |
| 9 | 5.67 | 0.67 | STILL/CLIP | Big reaction face, hands on cheeks | camera drifts |
| 10 | 6.33 | 2.83 | STILL | X-ray: old valve in the rim, air streaks flow in | air flows, camera still |
| 11 | 9.17 | 1.87 | CLIP | Macro: milk bottle, a hand lifts the teat off | hand moves |
| 12 | 11.03 | 0.70 | CLIP | Macro: a blade makes a small slit in the teat | blade moves |
| 13 | 11.73 | 3.83 | STILL/CLIP | X-ray: teat on the valve, air pushes through the slit, the slit closes | air flows, teat flexes |
| 14 | 15.57 | 0.70 | STILL | Same view, green glow outline on the teat | the "look here" moment |
| 15 | 16.27 | 1.67 | STILL | Modern valve on a shiny rim | slow push-in |
| 16 | 17.93 | 4.47 | CLIP | X-ray of the modern valve: rubber sleeve slides over the side hole, air bulges it and escapes | sleeve moves, air flows |
| 17 | 22.40 | 1.53 | STILL | Valve on the rim, air streaks entering the tube | air flows |
| 18 | 23.93 | 2.10 | STILL | X-ray again: the sleeve seals the hole, green edge glow | glow |
| 19 | 26.03 | 1.80 | CLIP | Payoff: hero rides happily, wheelies and falls off | big motion |

## What each part does

- **0–3 s, comedy open (shots 1–4).** An everyday scene where the analogy object is *in use* (the baby's bottle)
  next to the machine (the cycle). The comedy hit lands by 3 s.
- **3–4 s, the link (shots 5–6).** The analogy object flies straight into the machine part. This single image *is*
  the hook: the viewer instantly asks "what does a teat have to do with a tyre?" Add an impact sound.
- **4–6.3 s, stakes and history (shots 7–9).** Who made it, what was used before, a big reaction face.
- **6.3–16.3 s, how it works with the household object (shots 10–14).** X-ray of the problem, the object prepared
  (teat cut), the object doing the job in the x-ray, glow on the key part.
- **16.3–26 s, the real part (shots 15–18).** The modern part, its x-ray doing the same job, repeated once with the
  seal highlighted.
- **26–28 s, payoff (shot 19).** The machine works, the hero celebrates, and a small slapstick accident ends it.

## Camera and motion

- Character shots are AI clips with their own gentle camera (push-in or pan, 1–2 px a frame at 480 px width).
- X-ray shots keep the camera almost still; the motion is inside: air streaks, a sleeve sliding, a part flexing.
  With the engine, give stills a slow push-in (`cam` 1.0 → 1.06–1.10) plus `stream` and `highlight`.
- Nothing is ever frozen: every shot has some motion (the engine's `qc_motion.py` must pass).

## Sound

- One narrator, energetic, tightly edited; tempo 1.08–1.15 after trimming pauses.
- Music low (about −20 dB under the voice), curious or playful mood.
- Hits: a soft impact on the link shot, a comic sound on the comedy hit, a crash or boing on the final gag.

## Casting and set

- Two or three comic characters with a fixed look, described identically in every prompt (your own cast, not the
  reference's). Faces are visible in this style, unlike the hands-only style of `viral-explainer-skill`.
- One set (for example a courtyard or a lane with a pastel wall) for all character shots; x-rays on dark backgrounds
  with warm rim light; macros on a wooden table with a blurred version of the set behind.
