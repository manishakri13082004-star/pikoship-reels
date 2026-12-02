# Example: "Egg veg hai ya non-veg?" (Pikoship #20, 60.8 s)
Files: script.txt (spoken text, one sentence per line), raw_voice.mp3 (owner's AI Studio voice), img/ (owner's 4 Gemini
photos), make_reel.py (titles, scenes, props), timeline_beats.js (all moves on word times), sound.json (music + accents),
words.json / timing.json (already aligned).
Rebuild it (from this folder, KIT = ../..):
```bash
ffmpeg -i raw_voice.mp3 raw.wav
python ../../scripts/prep_voice.py --dir . --tempo 1.04 && python ../../scripts/align_words.py --dir .
for n in yolk bowl farm nest; do python ../../scripts/make_plates.py --dir . plate $n.png $n.jpg; done
python ../../scripts/make_plates.py --dir . polaroid bowl.png print_bowl.jpg 286 510 262
python make_reel.py && python ../../scripts/compose.py --dir .
cd reel && npx --yes hyperframes@0.9.99 render . -o ../out/silent.mp4 --quality looks --workers auto --quiet && cd ..
python ../../scripts/mux.py --dir . --out Egg_Veg_Ya_NonVeg_Short.mp4
```
Scene plan (15 scenes): hook yolk macro + stamps -> egg diagram (3 parts) -> bowl print + 90/10 waffle -> lens "no cell"
+ VEG? -> yolk zoom FAT/CHOLESTEROL -> macro "1 CELL" badge -> egg -> chick if FERTILIZED -> farm: no rooster + week card
-> tray UNFERTILIZED, no chick -> egg + VEG? -> "LEKIN" hen nest -> FSSAI card + NON-VEG -> packet with brown mark ->
VEG ? NON-VEG + COMMENT KARO -> logo SUBSCRIBED.
