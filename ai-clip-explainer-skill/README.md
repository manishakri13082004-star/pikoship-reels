# AI-clip explainer skill (formats A and B)

A skill any AI agent can read to make vertical explainers from AI video clips plus code-animated stills, in two
measured formats. **Format B** is a 2-minute news myth-buster (rumour hook, history, map, inside-the-body science,
numbers as objects, advice, callback, two-line captions). **Format A** is a fast Short in a viral "everyday object
explains a machine part" style: a funny everyday scene, one household object that works exactly like a hidden part (a baby-bottle teat and a
cycle-tube valve), x-ray cutaways that show it working, and a funny payoff — about 19 shots in 28 seconds, hard cuts
only, a non-stop voice-over. Characters move through AI video clips (Hailo/Hailuo, Kling, Veo); x-ray stills are
animated by code (air streams, glow outlines, parts flying in).

**Start with [SKILL.md](SKILL.md).** The editing engine is shared with
[`../viral-explainer-skill`](../viral-explainer-skill) in this repository.

## Hinglish mein

Ye skill AI ko sikhati hai ki "ghar ki cheez se machine ka raaz" wala viral Short kaise banta hai. Shuru mein ek
funny scene hota hai jisme wo cheez dikhti hai. Phir wo cheez udkar machine ke part mein fit hoti hai (yahi hook
hai). Phir x-ray mein dikhaya jaata hai ki wo kaise kaam karti hai, phir asli part bhi wahi kaam karta hai, aur end
mein ek funny gag aata hai. Har 1–2 second par cut hota hai, voice bina ruke chalti hai, aur captions zaroori nahi. Doosra format (B) 2 minute
ka news myth-buster hai: shuru mein afwaah ("phir lockdown?"), phir itihaas, map, sharir ke andar kya hota hai,
numbers cheezon ke roop mein, salah, aur end mein wahi afwaah yaad dila kar comment ka sawaal. Isme captions zaroori
hain, aur har cheez (haath, glass, phone, stamp) alag image hoti hai jise code keyframes se chalata aur ghumata
hai. **Sabse zaroori niyam:** har layer ki alag image, aur har pose ki bhi alag image — haath khula aur haath pakda,
dhakkan band aur khula, seb poora aur kata — kyunki code image ko khisaka aur ghuma sakta hai, mod nahi sakta.
Format A mein jahan character hilta hai wahan Hailo jaise AI ki video clip lagti hai. Baaki x-ray shots mein code se hawa ka
bahaav, chamak aur udta part dikhaya jaata hai.

## What is inside

| Path | What it is |
| --- | --- |
| `SKILL.md` | Workflow, rules of the style, analogy ideas (read first) |
| `references/style-guide.md` | Format A: measured numbers and the shot list of the reference video |
| `references/format-b-news.md` | Format B: measured numbers, structure with timings, rules |
| `references/script-formula.md` | Beat sheets for both formats with timings and a fill-in skeleton |
| `references/prompts.md` | Character lock, image prompts and image-to-video prompts |
| `references/qc-and-policy.md` | Checks, originality, facts, AI disclosure |
| `examples/plan.template.json` | A 19-shot plan (clips + animated stills) to copy |

## Quick start

```bash
cd ai-clip-explainer-skill
pip install -r ../viral-explainer-skill/requirements.txt        # plus ffmpeg
# 1–5: topic, facts, script, shot list, prompts (see SKILL.md); save images and clips in project/img/
python ../viral-explainer-skill/scripts/prep_voice.py --in voice.mp3 --dir project --tempo 1.12
cp examples/plan.template.json project/plan.json                 # then edit times, files and effects
python ../viral-explainer-skill/scripts/render_reel.py project/plan.json
python ../viral-explainer-skill/scripts/mix_audio.py --dir project --music auto --mood curious --out final.mp4
python ../viral-explainer-skill/scripts/qc_motion.py project/final.mp4
```

MIT licence (see `../viral-explainer-skill/LICENSE`).
