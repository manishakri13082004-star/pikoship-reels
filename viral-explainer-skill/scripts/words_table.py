"""Print the words with their start times, one phrase per line, to plan shot cuts and caption beats.
    python words_table.py --dir project"""
import argparse, json
from pathlib import Path
ap = argparse.ArgumentParser(); ap.add_argument('--dir', required=True); D = Path(ap.parse_args().dir)
line = ''
for w, s, e, ln in json.load(open(D / 'words.json', encoding='utf-8')):
    line += f'{s:6.2f} {w} | '
    if w[-1] in '।,?!.': print(line); line = ''
if line: print(line)
