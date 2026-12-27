# Viral story-explainer skill

A skill any AI agent can read to make vertical YouTube Shorts in a viral "camera dives inside" explainer style: a
hook question, a visible experiment, the science shown from inside the body or the material, one serious twist, the
safe method, and a callback ending that turns into a comment prompt. Built from a frame-by-frame study (every 0.1 s)
of a viral 81-second Short.

**Start with [SKILL.md](SKILL.md).** It holds the workflow and the rules; the details are in `references/`.

## Hinglish mein

Ye skill kisi bhi AI ko sikhati hai ki viral explainer Short kaise banta hai: script ka dhaancha, 25 images ke
prompt, aur editing. Editing mein hard cuts, cheez ke andar zoom karke jaana, haath se wipe, flash, dissolve, counter
aur numbered icons, aur upar-baayein do line ke captions hote hain. **Cutout animation** bhi hai: image mein se chhipkali, poonchh,
billi ya koi cheez kaat kar alag se chalti, uchhalti, jhoolti ya upar se girti hai, aur peeche ki khali jagah
usi image ki deewar ki bunawat se bhar jaati hai. **Daudna (flipbook):** ek hi billi ki 4 pose wali images do, to
billi sach mein daudti dikhti hai, saath mein uchhal, parchhai aur dhool. **Video clip:** Hailo jaise AI ki clip
seedha reel mein lagti hai, upar se zoom, transitions aur captions ke saath. **Layers:** har cheez alag image se
banti hai aur code keyframes se khisakti, ghoomti, pop ya stamp hoti hai, parchhai aur gehraai ke saath. Captions ka rang matlab batata hai: peela aam
baat, laal khatra, cyan science. `scripts/` ke code se still images mein movement aata hai aur poora video render
hota hai.

## What is inside

| Path | What it is |
| --- | --- |
| `SKILL.md` | Workflow and golden rules (read first) |
| `references/style-guide.md` | The measured editing grammar: structure, pacing, transitions, camera, captions, sound |
| `references/script-formula.md` | Beat sheet for the script |
| `references/image-prompts.md` | Style lock, casting and shot templates for the ~25 images |
| `references/plan-format.md` | The JSON plan the renderer reads |
| `references/qc-and-policy.md` | Checks and YouTube policy before delivery |
| `scripts/prep_voice.py` | Cut long pauses, speed up and normalise the voice-over |
| `scripts/align_words.py`, `map_words.py`, `words_table.py` | Word timings for a Hindi (Devanagari) voice without a speech model |
| `scripts/render_reel.py` | Renders the reel from `plan.json` (motion effects, transitions, overlays, captions) |
| `scripts/reel_fx.py` | The animation library used by the renderer |
| `scripts/mix_audio.py` | Voice + ducked music (a licensed track or a code-made pad) + sound effects, -14 LUFS, optional speed-up |
| `scripts/qc_motion.py` | Checks that the picture never stands still |
| `examples/plan.example.json` | A 14-second plan that uses every transition and overlay |
| `examples/pose-swap-demo.plan.json`, `examples/make_pose_test_assets.py` | A 10-second test of one image per pose: a hand opens and grips, an apple turns bitten and is dropped into a bin whose lid opens and closes, a door goes closed → ajar → open. The script draws simple test images (needs `pip install cairocffi`): `python examples/make_pose_test_assets.py project/img` |
| `examples/layers-demo.plan.json` | A 12-second test of layered scenes: objects stamp, slide and turn in by keyframes, with shadows, parallax, a germ burst and a rubber stamp; its images are not included |
| `examples/run-and-clip.plan.json` | An 11-second test: a mouse and a cat running (flipbook + run), then a landscape AI clip with blurfill and a slow-motion clip shot; its images are not included |
| `examples/cutout-demo.plan.json` | A 26-second music-only demo of cut-out animation (climb, bounce, sway, slide-in, drop); its images are not included, use your own |
| `assets/` | Bundled font (Oswald, OFL) and code-made sound effects |

## Quick start

```bash
pip install -r requirements.txt          # plus ffmpeg on your PATH
python scripts/prep_voice.py --in voice.mp3 --dir project --tempo 1.15
# write the exact spoken text to project/align/script.txt
python scripts/align_words.py --dir project/align && python scripts/map_words.py --dir project
python scripts/words_table.py --dir project
# save images as project/img/t01.jpg ... and write project/plan.json (see references/plan-format.md)
python scripts/render_reel.py project/plan.json --stills 1.0,3.0
python scripts/render_reel.py project/plan.json
python scripts/mix_audio.py --dir project --music auto --mood curious --out final.mp4
python scripts/qc_motion.py project/final.mp4
```

Music-only demo (no voice): `python scripts/mix_audio.py --dir project --voice none --music auto --out final.mp4`.

The example plan reads `t01.jpg`, `t03.jpg`, `t09.jpg`, `t11.jpg`, `t15.jpg`, `t20.jpg` and `t24.jpg` from an `img/` folder next to it; images are not included, so use your own.

Licences: code MIT, font OFL 1.1, sound effects made in code (see CREDITS.md).
