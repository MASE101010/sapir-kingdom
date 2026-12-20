"""A stand-in for the dub's timings while the dub is not here yet: reads the script from explainers/tts.json and
estimates when each word is said (about 13 letters a second, a breath between lines). The real dub replaces it.
   python3 explainers/draft-voice.py 8001"""
import json, re, sys
i = sys.argv[1]; text = json.load(open('explainers/tts.json'))[i]
strip = lambda s: re.sub('[\u0591-\u05C7]', '', s)
# the words as they are shown (no nikud, full spelling): explainers/scripts/<id>.txt, same words in the same order
show = [w for w in re.sub(r'\[[a-z]+\]', ' ', open(f'explainers/scripts/{i}.txt').read()).split()]
said = [w for ln in re.split(r'\[excited\]', text) for w in ln.split() if not w.startswith('[')]
assert len(show) == len(said), (len(show), len(said), [(a, b) for a, b in zip(show, said) if strip(b)[:1] != a[:1]][:5])
show = iter(show)
t, lines = .15, []
for ln in [x.strip() for x in re.split(r'\[excited\]', text) if x.strip()]:
    ws, s0 = [], t
    for w in ln.split():
        if w.startswith('['): t += .35; continue
        d = max(.16, len(strip(w)) / 13.5); ws.append({'w': w, 'd': next(show), 's': round(t, 2), 'e': round(t + d, 2)}); t += d + .04
        if re.search('[,:]$', w): t += .16
        if re.search('[.?!…]$', w): t += .26
    lines.append({'text': ln, 'start': round(s0, 2), 'end': round(ws[-1]['e'], 2), 'words': ws}); t += .22
json.dump({'draft': True, 'duration': round(t + .3, 2), 'lines': lines}, open(f'explainers/dubs/{i}.voice.json', 'w'), ensure_ascii=False, indent=1)
print(len(lines), 'lines', round(t, 1), 's')
