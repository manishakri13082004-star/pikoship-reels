---
name: viral-story-explainer
description: Make vertical 9:16 story-explainer Shorts in the viral "camera dives inside" style (hook question, myth, on-screen experiment, inside-the-body or micro-world science, serious twist, safe method, callback ending with a comment prompt) from a voice-over and about 25 AI images, with code animation, built-in transitions and two-line colour-coded captions. Use for any request to script, plan image prompts for, edit or check such a Short.
---

# Viral story-explainer Shorts

This skill turns a topic into a finished vertical Short in one specific editing style, measured frame by frame from a
viral 81-second explainer (every 0.1 s, 809 frames). The style in one line: **one small story world, hard cuts every
~3 s, a camera that never stops moving and dives *inside* things to show the science, numbers shown as objects, and
two-line colour-coded captions.**

Read these before working:
- `references/style-guide.md` — the editing grammar with the measured numbers (structure, pacing, transitions, camera,
  captions, colour code, sound). This is the heart of the skill.
- `references/script-formula.md` — the beat sheet the script must follow.
- `references/image-prompts.md` — how to prompt the ~25 images (style lock, hands-only casting, zoom pairs, sets).
- `references/plan-format.md` — the JSON plan the renderer reads (shots, effects, transitions, overlays, captions).
- `references/qc-and-policy.md` — checks before delivery and the YouTube rules that must not break.

## What you need

Python 3.9+ with `pip install -r requirements.txt` (numpy, opencv-python-headless, pillow) and `ffmpeg` on the path.
A chat-only AI without a shell can still use this skill to write the script, the image prompts and the plan, but only
an agent that can run code (Claude Code, Claude with code execution, a terminal) can render the video.

## Workflow

1. **Topic and facts.** Pick a myth or everyday-science question with a visual story. Check every fact with a web
   search against primary sources (health bodies, journals, government data) and keep the links for the description.
   Never invent numbers; if a number cannot be verified, write the claim without it.
2. **Script.** Follow `references/script-formula.md`: 45–85 s, a first line that hooks *and* names the topic, a
   "but why?" turn, a proof the viewer can see, the science shown from inside, one serious twist, the safe method,
   a fair closing line and a callback with a one-word comment question. Write it in the language the voice will be
   recorded in (for Hindi text-to-speech, Devanagari; numbers written as words).
3. **Voice.** The user records or generates the voice-over and sends the file. Then:
   ```
   python scripts/prep_voice.py --in voice.mp3 --dir project --tempo 1.15
   # put the exact spoken text in project/align/script.txt (one paragraph per line, numbers as words)
   python scripts/align_words.py --dir project/align
   python scripts/map_words.py --dir project
   python scripts/words_table.py --dir project      # word start times, one phrase per line
   ```
   `prep_voice.py` cuts long silent pauses (keeps 0.12 s inside sentences, 0.20 s between them) and speeds the voice
   up; check the alignment table it prints (real vs predicted segment length should be close).
4. **Shot plan.** Using `words_table.py`, place 22–28 cuts on word starts so each shot carries one idea (style guide,
   "Pacing"). Mark which boundaries get a built-in transition (zoom-through, whip, flash, wipe, dissolve) and which
   shots need a *pair* of images (a wide shot and the macro it dives into).
5. **Image prompts.** Write all prompts in **one** copyable block, numbered in shot order, each starting with the style
   lock from `references/image-prompts.md`. The user generates them (Gemini, etc.) and sends them back; save as
   `project/img/t01.jpg …` in shot order. Check each image against its prompt before using it.
6. **Plan JSON.** Write `project/plan.json` (`references/plan-format.md`): shot times, image, camera move, effects
   that make that still move (for the main character of a shot, prefer a `cutout` with a motion preset so the
   character itself moves, not only the camera), transition in, overlays (counter, badges, tag), captions (1–4 words per line, line 2
   coloured by meaning) and `sfx` beats.
7. **Check stills, then render.**
   ```
   python scripts/render_reel.py project/plan.json --stills 1.0,2.9,3.05,8.4   # look at transitions and captions
   python scripts/render_reel.py project/plan.json                             # -> project/out/silent.mp4
   python scripts/mix_audio.py --dir project --music auto --mood curious --speed 1.0 --out final.mp4
   python scripts/qc_motion.py project/final.mp4
   ```
   Look at stills on both sides of every transition and on every caption change before the full render. Use
   `--music path/to/track.mp3` for a licensed track; `auto` makes a soft royalty-free pad in code. If the user wants a
   faster video, use `--speed 1.08–1.12` here instead of re-recording.
8. **Deliver.** The MP4, a title, description (with sources), tags, a pinned comment that repeats the one-word
   question, and the policy check from `references/qc-and-policy.md` with any problem named and fixed.

## Rules that make the style

- **The camera always moves.** Every shot has a push-in, pull-back, pan or tilt; key words get a crash zoom.
  A still that does not move for 2 s is a bug (`qc_motion.py` flags it).
- **Hard cuts carry the rhythm** (about every 3 s); the smooth "one take" feeling comes from transitions *inside* the
  long science stretch and from cuts that continue a motion (soil keeps falling across the cut).
- **Show, do not tell.** Every claim gets a visible proof: an experiment set, a counter, numbered badges, a before and
  after. Numbers become objects (a weighed pinch, a rolling counter, 8 suns for 8 days).
- **Hands, not faces.** People appear as hands, arms with a recognisable thread or bangle, or a figure from behind.
  It keeps AI images consistent and the viewer's eye on the action.
- **One small world and a callback.** One setting and one prop open the video and come back at the end, where the
  prop turns into the comment prompt.
- **Captions:** top left, line 1 small white, line 2 big and coloured. Gold = normal, red = danger or blood, cyan =
  science and the safe method, green = good outcome. Never more than 4 words a line.
- **One serious moment, no gore.** Injuries are small and clean; a real tragedy is shown with symbols, never bodies.

## Limits of code animation

The renderer animates *stills*: camera moves, smoke and steam, flicker, breathing, sway, flowing cells, pouring,
**cut-out animation** (an animal or prop is cut out of the image and climbs, bounces, sways, slides in or drops,
with the hole behind it filled from the same image — fx `cutout` / `sprite`), counters and transitions.
`examples/cutout-demo.plan.json` shows every cut-out move in one 26-second demo.

A cut-out has one pose, so on its own it glides. When a character must **really run, walk or flap** (a cat chasing
a mouse), use one of these, and plan it at the image-prompt step:
1. **Flipbook** — ask for 2–6 pose images of the same character on a plain background (templates I and J in
   `references/image-prompts.md`) and use fx `flipbook` with motion `run`: the poses switch while it runs, with a
   shadow and dust. `examples/run-and-clip.plan.json` shows a chase.
2. **Video clip** — if the user has an image-to-video AI (Hailo/Hailuo, Kling, Veo…), give a clip prompt (template K)
   and use a `"clip"` shot; camera moves, transitions and captions still apply. This looks the most real.

Even a clip cannot be made from a single still for things like a bottle melting into soil unless the user has an
image-to-video model. Otherwise rewrite the shot so the motion is something the effects can do (a dissolve for a
transformation, a zoom-through for "going inside"). Tell the user which shots were simplified.
