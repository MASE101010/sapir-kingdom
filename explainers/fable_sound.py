"""The music and effects of a fable, made in code and laid under the voice: python3 explainers/fable_sound.py 9005
Harp, bell and soft pads whose chords follow the scenes; every effect hangs on a word of the dub, as the picture does."""
import sys, json, subprocess, numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt
ID = sys.argv[1]; SR = 44100; V = json.load(open(f'explainers/dubs/{ID}.voice.json')); LN = V['lines']; L = [l['start'] for l in LN]; E = [l['end'] for l in LN]
def W(i, w, dt=0):
    for x in LN[i]['words']:
        if w in x.get('d', x['w']): return x['s'] + dt
    raise SystemExit(f'no word {w} in line {i}')
voice = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'explainers/dubs/{ID}.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32); DUR = V['duration'] + .8; N = int(DUR * SR); voice = np.pad(voice, (0, max(0, N - len(voice))))[:N]
rng = np.random.default_rng(5); mus = np.zeros((N, 2)); fx = np.zeros((N, 2))
def flt(x, kind, f, o=2): return sosfilt(butter(o, f, kind, fs=SR, output='sos'), x)
def put(bus, x, t, g=1, pan=0):
    a = int(max(0, t) * SR); x = x[:max(0, N - a)]
    if len(x): bus[a:a + len(x), 0] += x * g * (1 - pan) ** .5; bus[a:a + len(x), 1] += x * g * (1 + pan) ** .5
T = lambda d: np.arange(int(d * SR)) / SR
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def harp(m, d=2.6, bright=.5):
    t = T(d); f = hz(m); x = sum(np.sin(2 * np.pi * f * k * t * (1 + .0004 * k * k)) * np.exp(-t * (1.3 + .9 * k)) / k ** (2.1 - bright) for k in range(1, 9)); return x * np.minimum(1, t / .004) * np.minimum(1, (d - t) / .1) * .5
def bell(m, d=3): t = T(d); f = hz(m); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 1.8) + .35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 4) + .15 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 8)) * np.minimum(1, t / .003) * .4
def pad(ms, d, cut=900):
    t = T(d); x = np.zeros((len(t), 2))
    for m in ms:
        for det, ch in ((-.06, 0), (.05, 1), (.0, 0), (.02, 1)): f = hz(m + det); x[:, ch] += sum(np.sin(2 * np.pi * f * k * t + rng.random() * 6) / k ** 1.6 for k in range(1, 7))
    e = np.minimum(1, t / min(1.2, d * .3)) * np.minimum(1, (d - t) / min(1.4, d * .35)); return np.stack([flt(x[:, c], 'low', cut) for c in (0, 1)], 1) * e[:, None] * .045
def addpad(ms, t, d, g=1, cut=900): p = pad(ms, d, cut); a = int(max(0, t) * SR); n = min(len(p), N - a); mus[a:a + n] += p[:n] * g
def chords(t0, t1, seq, style='arp', g=1, step=None):
    n = len(seq); d = (t1 - t0) / n
    for i, ch in enumerate(seq):
        s = t0 + i * d; addpad([m - 12 for m in ch[:1]] + list(ch), s - .25, d + 1.0, g); k = max(3, round(d / .42)) if step is None else step; st = d / k; pat = [0, 1, 2, 3, 2, 1, 2, 3]; nt = list(ch) + [ch[0] + 12]
        put(mus, harp(ch[0] - 12, 3.2, .3), s, .34 * g)
        if style != 'pad':
            for j in range(k): put(mus, harp(nt[pat[j % 8]] + 12 * (style == 'high')), s + j * st + rng.uniform(-.008, .008), (.2 if j else .27) * g, rng.uniform(-.4, .4))
Am, F, C, G, Dm, Em, E7, Fm = (57, 60, 64), (53, 57, 60), (60, 64, 67), (55, 59, 62), (50, 57, 65), (52, 55, 59), (52, 56, 62), (53, 56, 60)
c_cro, hit = W(8, 'תנין', -.3), W(9, 'זרקה', .5); turn, bite = W(12, 'הסתובבה', -.25), W(12, 'הכיש'); s_home, s_mor, s_mnt, s_care, s_riv, s_heal, s_moral, s_end = L[4] - .2, L[5] - .2, L[7] - .2, W(7, 'וטיפלה', -.1), L[8] - .2, L[11] - .2, L[15] - .2, L[17] - .2
chords(0, s_home, [Am, F, Dm, E7], g=.9); [put(mus, bell(m), t, .16, p) for m, t, p in ((76, .3, -.3), (81, 1.1, .3), (79, 3.6, .2), (76, 7.4, -.2))]
chords(s_home, s_mor, [C, Am, F, G]); chords(s_mor, L[6] - .1, [F, G], g=.85); chords(L[6] - .1, s_mnt, [Am, E7], g=.8)
chords(s_mnt, s_care, [F, G], 'high', 1.05); chords(s_care, s_riv, [C], g=.95)
addpad((45, 52, 57), s_riv - .2, c_cro - s_riv + .5, 1.1); t = c_cro + .05
while t < hit - .05: k = int(round((t - c_cro) / .21)); put(mus, flt(harp(33 + (k % 8 in (3, 6)) * 1, .5, .9), 'low', 1200), t, .62 if k % 4 == 0 else .4); t += .21
addpad((45, 46, 52), c_cro, hit - c_cro + .2, 1.4, 600)
chords(hit + .5, L[10] - .1, [C], g=.9); chords(L[10] - .1, s_heal, [Am], 'pad', .9)
chords(s_heal, turn - .1, [F, G, C], g=1.0); addpad((33, 40), turn - .1, bite - turn + .1, 1.8, 400); addpad((45, 46), turn + .3, bite - turn - .3, 1.2, 1400)
chords(L[13] - .3, L[14] - .2, [Am], g=.7, step=4); chords(L[14] - .2, s_moral, [Dm, E7], 'pad', 1.0)
chords(s_moral, s_end, [Am, F, C, E7], g=.85); chords(s_end, DUR - 1.7, [F, G, C], g=1.05); addpad((48, 55, 60, 64), DUR - 2.0, 2.0, 1.1); [put(mus, harp(m, 1.7), DUR - 1.7 + i * .09, .28) for i, m in enumerate((48, 55, 60, 64, 67, 72))]; [put(mus, bell(m, 1.6), DUR - 1.6 + i * .12, .16, .2) for i, m in enumerate((84, 88, 91))]
# ---- effects
nz = lambda d: rng.standard_normal(int(d * SR)); env = lambda d, a, r: np.minimum(1, T(d) / a) * np.exp(-np.maximum(0, T(d) - a) * r)
def whoosh(d=.45, f0=500, f1=2600): n = nz(d); t = T(d); lo, hi = flt(n, 'low', f0), flt(flt(n, 'high', f0), 'low', f1); return (lo * (1 - t / d) + hi) * np.sin(np.pi * t / d) ** 2 * .5
def pluck_out(): t = T(.16); return np.sin(2 * np.pi * (380 + 1500 * t / .16) * t) * np.exp(-t * 26) * .5 + flt(nz(.16), 'high', 3000) * np.exp(-t * 60) * .15
def step(): t = T(.09); return flt(nz(.09), 'low', 900) * np.exp(-t * 55) * .5
def hiss(d): t = T(d); return flt(nz(d), 'band', [3500, 9500]) * np.minimum(1, t / .08) * np.minimum(1, (d - t) / .2) * (.8 + .2 * np.sin(2 * np.pi * 23 * t)) * .22
def thud(f=70): t = T(.4); return np.sin(2 * np.pi * (f * t + 25 * (1 - np.exp(-t * 18)) / 18)) * np.exp(-t * 11) * .9 + flt(nz(.4), 'low', 500) * np.exp(-t * 30) * .4
def splash(d=1.1): t = T(d); return flt(nz(d), 'band', [500, 6000]) * (np.minimum(1, t / .03) * np.exp(-t * 4)) * .5
def growl(d=.95): t = T(d); f = 62 + 26 * np.sin(np.pi * t / d); ph = 2 * np.pi * np.cumsum(f) / SR; x = np.tanh(3 * (np.sin(ph) + .6 * np.sin(2 * ph + 1)) * (1 + .7 * np.sin(2 * np.pi * 27 * t))) + .5 * flt(nz(d), 'low', 700); return flt(x, 'low', 1300) * np.sin(np.pi * np.minimum(1, t / d)) ** .6 * .5
def cricket(d):
    out = np.zeros(int(d * SR)); t = .3
    while t < d - .4:
        for k in range(3): c = T(.045); a = int((t + k * .062) * SR); out[a:a + len(c)] += np.sin(2 * np.pi * 4300 * c) * np.sin(np.pi * c / .045) * .16
        t += rng.uniform(.75, 1.5)
    return out
def sob(): t = T(.28); return np.sin(2 * np.pi * np.cumsum(520 - 260 * t / .28) / SR) * np.sin(np.pi * t / .28) ** 2 * .12
def fade(x, a=.8, b=.8): t = np.arange(len(x)) / SR; return x * np.minimum(1, t / a) * np.minimum(1, (len(x) / SR - t) / b)
put(fx, fade(cricket(s_home + .2)), 0, .8, .5); put(fx, fade(flt(nz(s_home + .2), 'band', [150, 500])), 0, .035); put(fx, sob(), W(1, 'בכה', .55), .8, .1); put(fx, sob(), W(1, 'לבד', -.05), .6, .1)
def steps(t0, t1, n, g=.45, p0=.6, p1=.2): [put(fx, step(), lerp, g, p0 + (p1 - p0) * i / n) for i, lerp in enumerate(np.linspace(t0, t1, n))]
steps(L[2] - 1.0, W(2, 'למה') - .25, 9)
def fire(d): x = flt(nz(d), 'low', 220) * .1; [x.__setitem__(slice(int(q * SR), int(q * SR) + 200), x[int(q * SR):int(q * SR) + 200] + rng.standard_normal(200) * np.exp(-np.arange(200) / 40) * .35) for q in rng.uniform(.2, d - .2, int(d * 5))]; return x
put(fx, fade(fire(s_mor - s_home), .3, .5), s_home, .5, -.5)
t1, t2, t3 = W(4, 'הוציאה'), W(4, 'חבשה'), W(4, 'והאכילה'); [put(fx, pluck_out(), t1 + j * (t2 - t1) / 4 + .15, .55, .1) for j in range(4)]; [put(fx, whoosh(.2, 900, 5000), t2 + j * .2, .45, .2) for j in range(3)]; put(fx, thud(170), t3 + .4, .22, -.1)
put(fx, whoosh(1.8, 300, 1400), L[5] + .5, .16, -.2); put(fx, thud(75), W(5, 'חלש', .3), .5, -.3); steps(W(5, 'חלש') - 1.2, L[6] - .3, 10, .5, .7, 0)
steps(s_mnt + .3, W(7, 'קטפה') - .2, 9, .4, -.3, .2); put(fx, fade(flt(nz(s_care - s_mnt), 'band', [250, 900])), s_mnt, .07); g0 = W(7, 'קטפה', .1); put(fx, pluck_out(), g0, .4); [put(fx, bell(m, 1.2), g0 + .15 + j * .07, .14, .3) for j, m in enumerate((84, 88, 91, 96))]; [put(fx, bell(m, 1.4), s_care + .5 + j * .28, .1, .3) for j, m in enumerate((79, 84, 88, 91))]
wat = flt(nz(s_heal - s_riv), 'band', [300, 1500]) * (.7 + .3 * np.sin(2 * np.pi * .4 * T(s_heal - s_riv))[:int((s_heal - s_riv) * SR)]); put(fx, fade(wat, .4, .6), s_riv, .05)
put(fx, splash(), c_cro, .85, .5); put(fx, growl(), c_cro + .12, .75, .45); put(fx, hiss(.7), c_cro + .35, .5, 0)
for j in range(1, 4): put(fx, thud(130), c_cro + j * 1.047 + .5, .22, .5)
steps(L[9] - .1, W(9, 'תפסה') - .05, 10, .55, -.7, -.3); put(fx, step(), W(9, 'תפסה', .1), .6, -.3); put(fx, whoosh(.42, 700, 3500), W(9, 'זרקה', .12), .75, 0); put(fx, thud(110), hit, .95, .4); put(fx, growl(.5), hit + .08, .4, .5); put(fx, splash(1.3), hit + .9, .6, .7); put(fx, thud(140), hit + .6, .25, .2)
put(fx, hiss(.8), s_heal + 1.0, .3, .3); steps(turn + .7, bite - .15, 3, .45, -.3, -.4); put(fx, hiss(.55), bite - .6, .75, .4); put(fx, whoosh(.24, 900, 6000), bite - .2, 1.0, .1); put(fx, thud(62), bite, 1.15); t = T(1.6); put(fx, sum(np.sin(2 * np.pi * f * t) for f in (110, 116.5, 155.6)) * np.exp(-t * 2.4) * .16, bite, .9); put(fx, thud(85), bite + .75, .45, -.3)
[put(fx, sob(), x, .7, -.2) for x in (E[13] + .02, L[16] + 1.6)]; put(fx, hiss(.5), E[14] - .05, .3, .1)
for w in ('זמן', 'כוח', 'ולב'): a = W(15, w, -.05); put(fx, whoosh(.5, 600, 2500), a, .3, -.2); put(fx, bell({'זמן': 76, 'כוח': 79, 'ולב': 84}[w], 1.6), a + .05, .28, -.1)
put(fx, whoosh(2.0, 250, 1300), L[16] + .6, .2, .5); put(fx, fade(cricket(s_end - s_moral)), s_moral, .5, .5); [put(fx, bell(m, 1.5), s_end + 1.2 + j * .1, .14) for j, m in enumerate((72, 76, 79, 84))]
for j in range(4): put(fx, thud(58), s_end + 1.9 + j * .95, .22); put(fx, thud(52), s_end + 2.1 + j * .95, .16)
# ---- a small room on the music, the voice in front: the music dips when he speaks
ir = np.stack([rng.standard_normal(int(1.6 * SR)) * np.exp(-T(1.6) * 3.6) for _ in (0, 1)], 1); ir[:, 0], ir[:, 1] = flt(ir[:, 0], 'low', 4500), flt(ir[:, 1], 'low', 4500)
from scipy.signal import fftconvolve
wet = np.stack([fftconvolve(mus[:, c], ir[:, c])[:N] for c in (0, 1)], 1); mus = mus + wet * (.35 * np.std(mus) / (np.std(wet) + 1e-9))
e = np.sqrt(sosfiltfilt(butter(1, 3, 'low', fs=SR, output='sos'), voice ** 2).clip(0)); talk = np.clip(e / (np.percentile(e, 80) + 1e-9) * 1.6, 0, 1)
rms = lambda x: np.sqrt((x ** 2).mean()); vr = rms(voice[np.abs(voice) > .01]); mus *= vr * 10 ** (-9.5 / 20) / rms(mus); fx *= vr * 10 ** (-7.5 / 20) / np.sqrt(np.sort((fx ** 2).mean(1))[-int(N * .25):].mean())
mix = voice[:, None] + mus * (1 - .5 * talk)[:, None] + fx * (1 - .3 * talk)[:, None]; mix *= .9 / max(.9, np.abs(mix).max()); fo = int(.35 * SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
out = f'explainers/dubs/{ID}.mix.mp3'
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'loudnorm=I=-15:TP=-1.5:LRA=11', '-ar', str(SR), '-b:a', '192k', out], input=mix.astype(np.float32).tobytes(), check=True)
np.save('out/%s.beds.npy' % ID, np.stack([(voice), (mus * (1 - .5 * talk)[:, None]).mean(1), (fx * (1 - .3 * talk)[:, None]).mean(1)]).astype(np.float32)); print(out, round(DUR, 2), 's')
