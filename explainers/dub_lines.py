"""One take -> the video's dub: cuts the take at its own quiet points between lines, adds a breath where the picture needs it, writes <id>.mp3 and <id>.voice.json.
   python3 explainers/dub_lines.py <id> <take mp3> <stt words json> '{"2": .35, ...}'   (extra seconds before a line)"""
import sys, json, subprocess, numpy as np
id_, take, stt, gaps = sys.argv[1:5]; gaps = {int(k): v for k, v in json.loads(gaps).items()}; SR = 44100
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', take, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True).stdout, np.int16).astype(np.float32) / 32768
W = [w for s in json.load(open(stt)) for w in s['w']]; lines = [l.split() for l in open(f'explainers/scripts/{id_}.txt').read().strip().split('\n') if l and l[0] != '#']; n = sum(map(len, lines)); assert len(W) >= n, (len(W), n)
clean = lambda s: ''.join(c for c in s if c.isalnum())
k = 0; out = []; T = 0; res = []; env = np.convolve(x ** 2, np.ones(int(.05 * SR)) / (.05 * SR), 'same')
def quiet(a, b): i0, i1 = int(max(a, 0) * SR), int(b * SR); return (i0 + int(np.argmin(env[i0:i1]))) / SR
cut = [0]; idx = []
for l in lines:
    idx.append(k)
    for i, w in enumerate(l):
        if clean(W[k + i][0]) != clean(w): print('differs:', w, W[k + i][0])
    k += len(l)
idx.append(k)
for i in idx[1:]: cut.append(quiet(W[i - 1][2] - .12, W[i][1] + .25) if i < len(W) else len(x) / SR)
for li, l in enumerate(lines):
    g = gaps.get(li, 0); T += g; out.append(np.zeros(int(g * SR), np.float32)); a, b = cut[li], cut[li + 1]; y = x[int(a * SR):int(b * SR)].copy(); f = int(.01 * SR); y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f); out.append(y)
    ws = [{'w': w, 'd': w, 's': round(max(T, T + W[idx[li] + i][1] - a), 2), 'e': round(T + min(W[idx[li] + i][2], b) - a, 2)} for i, w in enumerate(l)]
    res.append({'text': ' '.join(l), 'start': ws[0]['s'], 'end': ws[-1]['e'], 'words': ws}); T += b - a
y = np.concatenate(out); subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '192k', f'explainers/dubs/{id_}.mp3'], input=(np.clip(y, -.99, .99) * 32767).astype(np.int16).tobytes())
json.dump({'duration': round(len(y) / SR, 2), 'lines': res}, open(f'explainers/dubs/{id_}.voice.json', 'w'), ensure_ascii=False, indent=1); print('duration', len(y) / SR); [print(i, l['start'], l['end'], l['text']) for i, l in enumerate(res)]
