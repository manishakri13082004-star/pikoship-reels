# Scripts, voice instructions and image prompts

## Script recipe
- **Line 1 = the hook question or the payoff** ("एग वेज है या नॉनवेज?", "क्या फूलगोभी नॉन-वेज है?"). No generic intro.
- One fact per sentence, each sentence one line in `script.txt` (the aligner uses line ends).
- Debate/myth format: question -> what people believe -> the surprising true fact(s) -> the turn ("लेकिन...") ->
  verdict or open question -> "कमेंट्स में ज़रूर बताएं" -> "ऐसे ही रोचक फैक्ट्स के लिए सब्सक्राइब करें!" (last line only).
- Fact-list format (25-30 s, max ~60 Hindi words): numbered reveals every ~3 s, most relatable item last, comment question.
- Write numbers in words for the TTS ("नब्बे परसेंट"), acronyms letter by letter ("एफ़-एस-एस-ए-आई").
  English terms in Devanagari (एग व्हाइट, फर्टिलाइज़).
- Never "follow" and never a subscribe line in the middle.
- Every fact checked with a web search; keep the source names for the description and on-screen cards.

## Google AI Studio style instructions (template)
```
Speak in natural Hindi like a friendly science explainer on YouTube Shorts. Fast pace, very short pauses between
sentences. Open with a curious, punchy question. Sound genuinely surprised on "<the big reveal line>". Clear, neutral
tone on the source/rule line; pronounce <ACRONYM> letter by letter. Warm and inviting on the comment question, and end
"सब्सक्राइब करें" with energy.
```
Without "fast pace, very short pauses" AI Studio voices come out ~30% longer; then use `prep_voice.py --tempo 1.06`.

## Gemini image prompts (one combined block for the owner)
```
Generate <N> separate photorealistic images, each in vertical 9:16 format, with no text, no watermark and no hands.
Make one image for each numbered description below:

1. <hook photo: the subject in extreme close-up, bright warm colours, shallow depth of field>
2. <the subject in context, top-down, plain light background, soft even light>
3. <a detail you will ring/zoom on later>
4. <the "where it comes from" photo: animals/farm/field, natural light, no people>
5. <a homely Indian setting for the twist>
```
- Ask only for generic things (food, animals, insects, kitchen objects). Real places/landmarks must be real photos
  (Commons/NASA/Sentinel-2) - ask the owner to download and send them with the page link.
- If one photo is missing, draw the object in code (SVG or a rendered prop like `make_plates.py egg`).

## Thumbnail prompts (long-form or when asked)
2-3 English prompts, 16:9, no text in the image, one big clear subject, an empty darker side for 3-4 huge words.

## Example: "Egg veg hai ya non-veg?" (#20) - as recorded
See `examples/egg/script.txt`. It came from the owner's pasted script; two lines were false ("science ke hisaab se
egg white / market wale ande vegetarian hain") and were replaced with true facts: the whole yolk is one cell, a chick
only from a fertilized egg, FSSAI's definition of non-vegetarian food includes eggs (brown mark on packaged food with egg).
