# Style guide: the viral story-explainer edit

Measured from a viral 81-second vertical explainer Short analysed every 0.1 s (809 frames), with cuts found on all
2,426 native frames and camera motion estimated between frames. Use the numbers as targets, not as a template to
copy: the topic, script and scenes of every new video must be original.

## 1. Structure (share of runtime)

| Beat | Share | What happens on screen |
| --- | --- | --- |
| Hook | 0–4 % | A small everyday scene, then the problem in close-up and the folk answer, in 3 quick shots (0.8–1.7 s each). |
| Curiosity turn | 4–16 % | "But why?" — the camera dives into the thing itself (a falling grain, a drop) and comes out somewhere wider. |
| Setting the stakes | 16–21 % | The old way vs the modern way, shown as objects that transform (modern items turn into the old material). |
| Visible proof | 21–37 % | A simple experiment the viewer can judge with their eyes (two test tubes, before and after, side by side). |
| Inside science | 37–54 % | One long continuous journey (10–14 s, no hard cut) inside the body or the material, with in-shot transitions. |
| Serious twist | 54–76 % | "Should we do it too? — No." The hidden danger, with a number made visible (counter, badges) and a time scale. |
| The safe method | 76–88 % | 3–4 very short steps, one shot each (1–2.5 s), cyan captions. |
| Fair close | 88–94 % | One line that respects tradition and states the balance ("partly right, but..."). |
| Callback + comment prompt | 94–100 % | The opening prop returns and turns into a comment bubble or question icon. |

## 2. Pacing

- 25 shots in 81 s: **3.2 s per shot on average**; shortest 0.8 s, longest 14 s (the inside-science journey).
- Hook and step shots are short (0.8–2.5 s); explanation shots 3–5 s; one long journey shot.
- A caption beat lands every 1–2.5 s, so even long shots feel fast.
- Cut on the first syllable of the word that introduces the new picture (use `words_table.py`).

## 3. Transitions

All shot changes in the reference are hard cuts; the flow comes from these devices. Names in brackets are the
renderer's `in` types (see plan-format.md).

| Device | When to use | How it is built |
| --- | --- | --- |
| Hard cut with a small punch-in | Default between shots | `cut` (1.045× to 1× over 0.3 s on the new shot) |
| Match on action | A motion continues across shots (soil falling into a plate, a crystal falling then rolling) | `cut` with `"punch": false`; keep the moving thing at the same screen position |
| Zoom-through | Going *inside* something: a grain, a drop, a cell | `zoom`: crash zoom with radial blur into a focus point, the next image starts zoomed and settles. Needs an image pair (wide + macro) |
| Whip | A quick jump in place or time, energy | `whip` with a direction; directional motion blur both sides |
| Hand or object wipe | A hand or object passes the lens and reveals a new place | `wipe`: soft edge with a moving shadow band |
| Flash portal | Entering or leaving a world (into the bloodstream, out of a wound) | `flash`: white out 0.1 s, white in 0.25 s |
| Transformation | One object becomes another (bandage into soil, quartz into marble) | `dissolve`: grain-by-grain reveal, 0.5–0.7 s |
| Tilt or pull-back reveal | From a detail to the big picture (sky down to a field, props to a huge landscape) | camera `cam` with a big scale change inside one shot |

## 4. Camera

- Never static for more than ~2 s. Typical moves per shot: slow push-in (1.0 to 1.08–1.15× over the shot), push plus
  pan toward the next subject, pull-back reveal (1.2 to 1.0×), top-down slow drift.
- Key words get a crash zoom (scale change 1.2–3× within 0.2–0.4 s).
- Moves are smooth and eased; no hand-held shake. A short shake only on an impact (an object landing, glass breaking).
- Top-down "tabletop" shots for reveals and numbers (a golden surface with a soft spotlight and vignette).

## 5. Captions

- Top left, left-aligned, about 8 % from the left edge. Line 1 at about 16 % of the height, line 2 at about 22 %.
- ALL CAPS, bold condensed sans (Oswald Bold is bundled). Line 1 small (white or cream, soft shadow). Line 2 about
  1.4–1.8× bigger, gradient-coloured with a soft glow.
- 1–4 words per line. Line 2 arrives 0.4–1.0 s after line 1, on the stressed word. Quick fade-in (0.1–0.2 s) with a
  small pop; after a cut inside one caption, the caption pops again.
- Colour code for line 2: **gold** = normal emphasis; **red** = danger, blood, "no"; **cyan** = science words and the
  safe method; **green** = good outcome or relief. One-line beats use only line 2 ("BACTERIA").
- Keep the top third of every image dark and simple so captions read (say so in the prompts).

## 6. Showing numbers

- A quantity is an object: a weighed pinch on a brass plate with a "1g" tag; a rolling-digit counter that runs up
  (exponentially) to the big number; numbered sun badges appearing one by one in an arc for "8 days".
- Use the real number only if verified; otherwise drop the number, not the visual idea.

## 7. Casting and world

- No faces. Hands with one stable marker (a red wrist thread, blue bangles), a farmer from behind, a child's arm.
- One small world (a village courtyard: blue wall, bougainvillea, clay pots, red earth) plus three "sets": an
  experiment set (lab or kitchen with window-light shadows), a golden top-down set, and a micro world (inside the
  body, inside soil). Saturated primaries, glossy surfaces, shallow depth of field.
- One opening prop (a rolling tyre, a ball, a kite) returns at the end and becomes the comment icon.

## 8. Sound

- Continuous music for the whole video (no silent gaps), about 16–18 dB under the voice and ducked while the voice
  speaks; final loudness -14 LUFS.
- Sound effects only on key beats: a low boom on the twist words and on an impact, a soft whoosh on a zoom-through, a
  bell on the safe-method steps or the comment prompt. Not on every cut.

## 9. What the code can and cannot reproduce

Reproduced by the renderer: camera moves, all transitions above, smoke/steam/heat shimmer, fire and lamp flicker,
breathing and sway, flowing cells (fly-forward loop), pouring liquid, cut-out object drops, glows fading, double
vision, counters, badges, tags, labels, captions, grade, dust. Not reproduced: real character action (a bird flying
across, a bandage melting into soil, a protein unfolding). Use an image-to-video model for those, or redesign the
shot as a dissolve or a zoom-through.
