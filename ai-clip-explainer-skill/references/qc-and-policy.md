# Checks before delivery

## Picture

- `qc_motion.py` passes: no frozen 2-second window.
- Every shot 0.4–4.5 s; 18–22 shots in 26–30 s.
- Characters look the same in every shot (face, clothes, set). Regenerate a clip whose face or hands change.
- No melted hands, extra fingers, or text and logos from the AI tool.
- The analogy object and the real part are both clearly visible in their x-rays; the glow is on the right part.
- Layer shots: every object that changes shape has an image for each pose; pose switches are not visible as a jump;
  no layer ends with a cut edge inside the frame (arms come from the frame edge); no backdrop colour left on edges.

## Sound

- Voice clear and continuous; no pause over 0.3 s unless it is a planned beat.
- Music clearly below the voice; 2–3 sound hits; final mix −14 LUFS, peak below −1 dB (`mix_audio.py` does this).

## YouTube policy and honesty (check every video, name any problem with its fix)

- **Original content.** Use the reference only for timing and grammar. New topic, new analogy, new cast, new script.
  Do not reuse the reference's characters, scenes or lines.
- **Accurate facts.** The mechanism and any history must match the sources. Say the object works "the same way";
  do not claim it inspired the invention unless a source says so. Title and thumbnail promise only what the video
  shows.
- **News and health (format B).** Every figure, place and date from a named, dated source; say "so far" for
  anything that can change; advice in the authority's words; no fear-mongering title; no medical claims beyond the
  sources; include "when to see a doctor" where relevant.
- **Maps.** A real map, not AI-drawn; India shown with its official boundaries.
- **Real people.** Show a real inventor only if the sources name them; an AI portrait of a real person counts as
  realistic synthetic content.
- **AI disclosure.** Realistic AI clips of people, places or events need "Altered or synthetic content: Yes" in
  YouTube Studio. Tell the user every time.
- **Comedy.** Slapstick that harms no one badly; no jokes about a person's body, caste, religion, region or
  disability; no dangerous act a child could copy (no babies near tools or blades).
- **Music and sounds.** Code-made pad, bundled effects or tracks the user is licensed to use.
- **Monetisation.** Never promise it.

## Deliver

MP4, title (curiosity + honest), description (summary, sources, AI-content note, 3–5 hashtags), tags, the pinned
comment with the one-word question, and the AI-disclosure reminder.
