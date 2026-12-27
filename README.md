# pikoship-reels

A skill for making YouTube Shorts for the Hindi channel **Pikoship** (@pikoship-s5j) in its "props on a table" reel style:
Devanagari script → Google AI Studio voice → the owner's Gemini photos → HyperFrames + GSAP reel with SFX and music →
final MP4 → copy-paste title, description and tags.

Start with [`SKILL.md`](SKILL.md). Channel knowledge is in [`references/channel.md`](references/channel.md).
A complete worked example (the "Egg veg hai ya non-veg?" Short) is in [`examples/egg/`](examples/egg/).

## Install as a Claude skill
- **Claude (web/app):** download this repo as a ZIP, make sure the ZIP's root is the `pikoship-reels` folder, then
  Customize → Skills → "+" → Create skill → Upload a skill. Code execution must be on.
- **Claude Code:** clone into `~/.claude/skills/pikoship-reels/` so the file is at `~/.claude/skills/pikoship-reels/SKILL.md`.

## Needs
Python 3 (`pip install numpy pillow pedalboard`), ffmpeg, Node 18+ with npx (HyperFrames 0.9.99).

## Credits
Props style based on the mm-reels skill by Grow With AST; asset licences in [`assets/CREDITS.md`](assets/CREDITS.md).

## Also in this repo: viral-explainer-skill

[`viral-explainer-skill/`](viral-explainer-skill/) is a separate skill for the newer viral "camera dives inside"
explainer style: script formula, image prompts, and a renderer with zoom-through, whip, wipe, flash and dissolve
transitions, animated counters and badges, and two-line colour-coded captions. Start with its
[SKILL.md](viral-explainer-skill/SKILL.md).


## AI-clip explainer skill

[`ai-clip-explainer-skill/`](ai-clip-explainer-skill) teaches an AI to make explainers from AI video clips
(Hailo/Hailuo, Kling, Veo) plus code-animated stills, in two measured formats: a 28-second analogy Short and a
2-minute news myth-buster. It uses the engine in `viral-explainer-skill/`.
