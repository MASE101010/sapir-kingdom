"""Lines up the dub with the script: takes the speech-to-text words (stt.yml output, with times) and gives every word of
the script its time, so the captions and the scene follow the real voice. Writes explainers/dubs/<id>.voice.json.
   python3 explainers/align.py 8001 out/stt/8001.json"""
import json, re, sys, difflib, subprocess
i, sttf = sys.argv[1], sys.argv[2]
strip = lambda s: re.sub('[\u0591-\u05C7]', '', s)
norm = lambda s: re.sub(r'[^\w]', '', strip(s)).lower().replace('ו', '').replace('י', '')      # spelling-insensitive
text = json.load(open('explainers/tts.json'))[i] if not len(sys.argv) > 3 else open(sys.argv[3]).read()
show = [w for w in re.sub(r'\[[a-z]+\]', ' ', open(f'explainers/scripts/{i}.txt').read()).split()]
lines = [[w for w in ln.split() if not w.startswith('[')] for ln in re.split(r'\[excited\]', text) if ln.strip()]
said = [w for ln in lines for w in ln]; assert len(show) == len(said), (len(show), len(said))
stt = [w for s in json.load(open(sttf)) for w in s['w']]
a, b = [norm(w) for w in show], [norm(w[0]) for w in stt]
t = [None] * len(a)
for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
    for k in range(blk.size): t[blk.a + k] = (stt[blk.b + k][1], stt[blk.b + k][2])
# words speech-to-text heard differently: share the time between their matched neighbours, by length
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'explainers/dubs/{i}.mp3'], capture_output=True, text=True).stdout)
k = 0
while k < len(t):
    if t[k] is None:
        j = k
        while j < len(t) and t[j] is None: j += 1
        s0 = t[k - 1][1] if k else 0.0; e0 = t[j][0] if j < len(t) else dur
        tot = sum(len(a[x]) + 1 for x in range(k, j)); c = s0
        for x in range(k, j): d = (e0 - s0) * (len(a[x]) + 1) / tot; t[x] = (c + .02, c + d - .02); c += d
        k = j
    else: k += 1
out, n = [], 0
for ln in lines:
    ws = [{'w': said[n + x], 'd': show[n + x], 's': round(t[n + x][0], 2), 'e': round(max(t[n + x][1], t[n + x][0] + .08), 2)} for x in range(len(ln))]; n += len(ln)
    out.append({'text': ' '.join(ln), 'start': ws[0]['s'], 'end': ws[-1]['e'], 'words': ws})
json.dump({'duration': round(dur, 2), 'lines': out}, open(f'explainers/dubs/{i}.voice.json', 'w'), ensure_ascii=False, indent=1)
miss = sum(1 for x, y in zip(a, b) if x != y)
for l in out: print(l['start'], l['end'], ' '.join(w['d'] for w in l['words']))
