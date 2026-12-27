"""Map word timings from the untrimmed alignment copy (align/words.json) onto the final trimmed voice.
    python map_words.py --dir project   -> project/words.json [[word, start, end, line], ...]"""
import argparse, json
from pathlib import Path
ap = argparse.ArgumentParser(); ap.add_argument('--dir', required=True); D = Path(ap.parse_args().dir)
m = json.load(open(D / 'timemap.json')); T, lead, cuts = m['tempo'], m['lead'], m['cuts']
def to_final(t):
    r = t * T; c = sum(min(b, r) - a for a, b in cuts if r > a); return round(max(0.0, (r - c - lead) / T), 3)
w = json.load(open(D / 'align' / 'words.json', encoding='utf-8'))
out = [[a, to_final(s), to_final(e), ln] for a, s, e, ln in w]
json.dump(out, open(D / 'words.json', 'w', encoding='utf-8'), ensure_ascii=False)
print(len(out), 'words ->', D / 'words.json', '| last word ends at', out[-1][2], 's')
