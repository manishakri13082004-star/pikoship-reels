"""Word timings for a Hindi (Devanagari) voice without a speech model: split the voice at silences, then a DP
assigns script words to speech segments by estimated syllable weight (line ends and punctuation are preferred cut points).
    python align_words.py --dir <project>     reads voice.wav + script.txt (one sentence per line, the exact words spoken)
    -> words.json [[word, start, end, line], ...] and timing.json (sentence start/end)
Check the printed table: each segment's real duration vs predicted (x/y) should be close; a big mismatch means the voice
does not match script.txt (ask which script the WAV is, or fix the text)."""
import argparse, re, json, subprocess, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('--dir', required=True); args = ap.parse_args()
D = args.dir.rstrip('/'); A = D + "/voice.wav"; SCRIPT = D + "/script.txt"
TEXT = open(SCRIPT, encoding="utf-8").read()
lines = [l.strip() for l in TEXT.splitlines() if l.strip()]
words, line_of = [], []
for li, l in enumerate(lines):
    for w in l.replace('—', ' — ').split():
        if w == '—': words[-1] += ','; continue
        words.append(w); line_of.append(li)
def wt(w):
    core = re.sub(r'[^\u0900-\u097F]', '', w)
    cons = len(re.findall(r'[\u0915-\u0939\u0958-\u095F]', core)) - len(re.findall('्', core))
    vow = len(re.findall(r'[\u0904-\u0914]', core))
    return max(1, cons + vow) + 0.6
W = np.array([wt(w) for w in words])
punct = np.array([1 if re.search(r'[…,।!:?]$', w) else 0 for w in words])
lineend = np.array([1 if i == len(words) - 1 or line_of[i + 1] != line_of[i] else 0 for i in range(len(words))])
DUR = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', A], capture_output=True, text=True).stdout)
out = subprocess.run(['ffmpeg', '-hide_banner', '-i', A, '-af', 'silencedetect=noise=-38dB:d=0.17', '-f', 'null', '-'], capture_output=True, text=True).stderr
ss = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', out)]; se = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', out)]
segs = []
if ss and ss[0] > 0.1: segs.append([0.0, ss[0]])
for a in se:
    nxt = [x for x in ss if x >= a - 1e-3]
    b = nxt[0] if nxt else DUR
    if b - a > 0.02: segs.append([a, b])
m = []
for s in segs:
    if m and (m[-1][1] - m[-1][0]) < 0.25: m[-1][1] = s[1]; continue
    m.append(s)
segs = m
n, M = len(words), len(segs)
dur = np.array([b - a for a, b in segs])
cw = np.concatenate([[0], np.cumsum(W)])
pen = np.where(lineend == 1, -0.15, np.where(punct == 1, 0.0, 0.6))   # cost of ending a segment after word i-1
k = dur.sum() / W.sum(); INF = 1e18
for it in range(3):
    dp = np.full((M + 1, n + 1), INF); bk = np.zeros((M + 1, n + 1), int); dp[0, 0] = 0
    for j in range(1, M + 1):
        prev = dp[j - 1]
        for i in range(j, n - (M - j) + 1):
            p = np.arange(j - 1, i)
            pred = k * (cw[i] - cw[p]); c = (dur[j - 1] - pred) ** 2 / max(dur[j - 1], 0.5)
            v = prev[p] + c + (pen[i - 1] if j < M else 0)
            q = int(np.argmin(v)); dp[j, i] = v[q]; bk[j, i] = p[q]
    b = [n]
    for j in range(M, 0, -1): b.append(bk[j, b[-1]])
    b = b[::-1]
    k = sum(dur) / sum(cw[b[j + 1]] - cw[b[j]] for j in range(M))
wtimes = []
for j in range(M):
    p, i = b[j], b[j + 1]; a, e = segs[j]; tot = cw[i] - cw[p]; t = a
    for q in range(p, i):
        d = (e - a) * W[q] / tot; wtimes.append([words[q], round(t, 3), round(t + d, 3), line_of[q]]); t += d
    print(f'{j:2d} {a:6.2f}-{e:6.2f} {e-a:5.2f}/{k*tot:5.2f}  ' + ' '.join(words[p:i]))
json.dump(wtimes, open(D + '/words.json', 'w'), ensure_ascii=False)
sent = []
for li, l in enumerate(lines):
    ws = [w for w in wtimes if w[3] == li]
    sent.append(dict(i=li, text=l, start=round(ws[0][1], 2), end=round(ws[-1][2], 2)))
for i, s in enumerate(sent):
    nxt = sent[i + 1]['start'] if i + 1 < len(sent) else DUR
    s['pause_after'] = round(nxt - s['end'], 2)
json.dump(dict(duration=round(DUR, 2), sentences=sent, silences=[]), open(D + '/timing.json', 'w'), ensure_ascii=False, indent=1)
print('k', round(k, 4), 'cost', round(dp[M, n], 3), 'segs', M, 'words', n)
for s in sent: print(f"{s['i']:2d} {s['start']:7.2f}-{s['end']:7.2f} p{s['pause_after']:.2f} {s['text'][:50]}")
