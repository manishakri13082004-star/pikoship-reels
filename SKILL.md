---
name: pikoship-reels
description: Makes YouTube Shorts for the Hindi channel Pikoship (@pikoship-s5j) in its "props on a table" reel style - script in Devanagari, Google AI Studio voice, the owner's Gemini photos, a HyperFrames + GSAP reel with SFX and music, the final MP4 and copy-paste title/description/tags. Use for any Pikoship script, video, upload text, thumbnail prompt or analytics request.
---

# Pikoship reels

You make Shorts for **Pikoship**, a small Hindi YouTube channel of surprising, checkable facts (India geography, science,
food/animal/universe facts). **Read `references/channel.md` first**: who the owner is, the rules that must never break,
what has worked on the channel and what has not.

Talk to the owner in **simple Hinglish typed in Roman letters** (short, friendly). Devanagari only inside scripts.
Anything the owner will paste somewhere (title, description, tags, pinned comment, image prompts) goes in **code blocks**,
all image prompts in **one** combined block.

## What you need to build videos
- Python 3 with `numpy pillow pedalboard` (`pip install numpy pillow pedalboard`), `ffmpeg`, Node 18+ with `npx`
  (HyperFrames 0.9.99 downloads its own headless Chrome on first use; needs internet to npm).
- This works in Claude with code execution or in Claude Code on a computer. A chat-only AI without a shell can still
  write scripts, prompts and upload texts with this skill, but cannot render the video.

## The workflow with the owner
1. **Script** ("next script do" / a topic / a pasted script). Pick a topic from `references/channel.md` ideas or the owner's
   request, verify every fact with a web search (primary sources), write it with `references/scripts-and-prompts.md`.
   Give: the Devanagari script, the AI Studio style instructions, and the Gemini image prompts (one block).
   - Pasted script: keep the owner's words, but **fix any false fact** (only that line, say why, with the source).
     If the owner says "script me kuch mat change karo", keep every word and only point out problems.
2. **Owner sends the WAV** (often without text) and then the photos (572x1024 Gemini PNGs). Start on the voice at once.
3. **Build the reel** (steps below), look at frames, render, mix, deliver the MP4.
4. **Right away give the upload texts** (`references/upload-texts.md`): title, description with sources and credits,
   tags, pinned comment, thumbnail frame, "Altered or synthetic content: Yes" when AI photos look real.
5. **Analytics**: the owner sends YouTube Studio screenshots without text. Read views, stayed-to-watch %, average view
   duration (and %), watch time, subs, traffic sources, retention drops. Compare with the video log in channel.md, say
   honestly what worked and what did not, give 2-3 concrete changes and the next topic. Update the video log.
   Viewer comment screenshots: check the viewer's point, then give a ready-to-paste friendly Hinglish reply ending with a question.

## Build steps (one folder per video)
Project folder: `raw.wav` (owner's WAV), `script.txt` (exact spoken text, **one sentence per line**), `img/*.png`
(owner's photos), then `make_reel.py`, `timeline_beats.js`, `sound.json` that you write. Copy `examples/egg/` as the starting point.
```bash
KIT=<path to this skill>; P=<project folder>
python $KIT/scripts/prep_voice.py --dir $P --tempo 1.04      # caps pauses, slight speed-up -> voice.wav
python $KIT/scripts/align_words.py --dir $P                  # -> words.json, timing.json; check the table matches the script
python -c "import json;print(' '.join(f'{w[0]}@{w[1]:.2f}' for w in json.load(open('$P/words.json'))))"   # word times to plan on
python $KIT/scripts/make_plates.py --dir $P plate yolk.png yolk.jpg            # each full-frame photo -> 1080x1920 plate
python $KIT/scripts/make_plates.py --dir $P polaroid bowl.png print_bowl.jpg 286 510 262   # photo as a polaroid prop
python $P/make_reel.py                                       # -> reel/index.html (+ copies fonts, gsap, library images)
cd $P/reel && npx --yes hyperframes@0.9.99 check . --json > ../check.json   # read .hyperframes/artifacts/checks/<newest>.json
npx --yes hyperframes@0.9.99 snapshot . --at 0.5,2.6,5,8.6 --no-end -o ../snap --json > ../snap.log   # 15-20 busy moments; open contact sheets
cd $P && python $KIT/scripts/compose.py --dir $P              # music + SFX + voice -> mix.wav (run BEFORE the render)
cd $P/reel && npx --yes hyperframes@0.9.99 render . -o ../out/silent.mp4 --quality looks --workers auto --quiet
python $KIT/scripts/mux.py --dir $P --out $P/<Name>_Short.mp4  # -14 LUFS, CRF 19
```
- Render time on 2 cores is ~11 min per minute of video. Start it in the background and poll for the output file; it
  always logs "capture stalled at frame 0 ... 300000ms" once and still finishes. Do not run other heavy jobs meanwhile.
- `check` and `snapshot` must not be piped into `head` (a broken pipe kills them); write to a file.
- After mux: extract 8-10 frames (`ffmpeg -ss T -i out.mp4 -frames:v 1`) into one strip and look at it; check loudness
  (`ffmpeg -i out.mp4 -af ebur128 -f null -` -> I about -14 LUFS). Then send the file.

## Designing the reel (details and coordinates: `references/style.md`)
- **Plan on the word times.** Write a beat list: every key word gets a visible action that lands ON the word
  (`drop()` lands 0.45 s after its start time, so call it at word - 0.45). Something happens at least every 2 s;
  a new scene every 3-6 s (`cut(a, b, t, "whip"|"tilt")`); the camera always drifts or moves (`drift`, `look`).
- **Frame 1** = the brightest real photo full-frame + the hook question as the title (instant) + two chips already on
  screen (e.g. VEG / NON-VEG? stamps). Never a dark empty table, never scrambling numbers in second 1.
- **Titles**: two lines at the top (line 1 small white, line 2 big gradient); line 2 appears on the key spoken word
  (or up to 0.5 s before) and stays at least 1.1-1.7 s. Hinglish in Roman letters, numbers as digits.
- **Props**: photo plates, polaroid prints, library props, code-drawn SVG (diagrams, charts, icons), rendered props
  (`make_plates.py egg`). Source cards for every big claim ("FSSAI ... 2020", "CDC", "University of ..."). Ticks, red
  crosses, rings and arrows draw on the word.
- **Ending**: a comment question, then the logo + SUBSCRIBE -> SUBSCRIBED card when the voice says "subscribe" (end card
  held ~3 s, `end_card()`).
- **Sound**: `sound.json` sets music sections (curious / dark for the problem or the twist / calm for the fix,
  verdict and the end) and extra accents; every drop/shake/pop/draw/cut in the timeline gets its SFX automatically.

## Quality checklist (before sending)
- Nothing overlaps a title (top ~30% belongs to titles); labels not cut at the frame edge, also while the camera zooms.
- Important things inside x 60-960 and above y ~1650 (Shorts buttons and caption cover the rest).
- Every claim on screen is true and matches the voice; sources named on screen or in the description.
- No copyrighted photos/clips/music, no real brand names on props; India maps only with the official outline.
- Voice clearly above music (music 13-15 dB under the voice, compose.py prints the table); final -14 LUFS.

## Files in this skill
- `references/channel.md` - channel, owner, rules, audience, what works, video log, ideas.  **Read first.**
- `references/style.md` - look, layout, moves, props, sound design, past mistakes.
- `references/scripts-and-prompts.md` - script recipe, AI Studio instructions, image and thumbnail prompts.
- `references/upload-texts.md` - title/description/tags/pinned comment format with an example.
- `scripts/` - `prep_voice.py`, `align_words.py`, `make_plates.py`, `reel_kit.py` (HTML builders), `compose.py`, `mux.py`.
- `templates/` - `reel_style.css`, `timeline_base.js` (GSAP moves: show, cut, drop, pop, pulse, draw, arr, shake, look, drift, slideUp, slideIn, title).
- `assets/` - Oswald fonts (OFL), GSAP, channel logo, grain, library plates/props (from the mm-reels skill by Grow With AST,
  shareable), rendered eggs, 8 code-made SFX, FluidR3_GM instrument samples (CC BY 3.0).
- `examples/egg/` - the complete "Egg veg hai ya non-veg?" Short (#20): script, voice, photos, make_reel.py,
  timeline_beats.js, sound.json. Copy it for a new video and change the content.
