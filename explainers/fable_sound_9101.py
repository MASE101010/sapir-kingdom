"""Pencil and pen: a light, curious groove; every rub, scratch, drip and tear is made in code and hangs on the dub's words: python3 explainers/fable_sound_9101.py"""
import sys
src = open('explainers/fable_sound.py').read().split('\n'); a = next(i for i, l in enumerate(src) if l.startswith('Am, F, C')); e0 = next(i for i, l in enumerate(src) if l.startswith('# ---- effects')); m0 = next(i for i, l in enumerate(src) if l.startswith('# ---- a small room'))
sys.argv = ['x', '9101']; exec('\n'.join(src[:a + 1])); exec('\n'.join(l for l in src[e0:m0] if l.startswith(('def ', 'nz', '    '))))
k0 = open('explainers/fable_sound_9007.py').read().split('\n'); exec('\n'.join(l for l in k0 if l.startswith(('def bass', 'def rattle', 'def boing', 'def hoof'))))
CUT1, DIVE, FORKT, SP, CLOSE, STICK, SOAK, HOLE = L[1] - .12, W(1, 'לתוך') + .05, W(2, 'כמו') - .05, W(2, 'ספגטי'), W(3, 'הוא') - .05, W(4, 'הפירורים') - .05, W(5, 'הוא') - .1, W(7, 'עד') - .05
RUBT, MAC, CLR, BACK = W(9, 'החיכוך') - .1, W(9, 'את') - .05, W(9, 'והוא') - .02, W(10, 'והכתב') - .05
# music: plucked bass and a marimba that keeps asking a question
def mar(m, d=.5): t = T(d); f = hz(m); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 9) + .3 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 26)) * np.minimum(1, t / .002) * .5
def shaker(g=1): t = T(.06); return flt(nz(.06), 'high', 6000) * np.exp(-t * 70) * .16 * g
def groove(t0, t1, seq, g=1., beat=.5, up=12, busy=True):
    n = max(2, round((t1 - t0) / beat)); b = (t1 - t0) / n; pat = ((0, 0), (.5, 2), (.75, 1))
    for i in range(n):
        ch = seq[int(i * len(seq) / n)]; t = t0 + i * b; put(mus, bass(ch[0] - 12 if i % 2 == 0 else ch[0] - 5), t, .6 * g); put(mus, shaker(), t + b / 2, .8 * g, .3)
        if i % 4 == 0: addpad(list(ch), t - .1, b * 4 + .6, .55 * g)
        if busy:
            for q, j in pat: put(mus, mar(ch[(j + i) % 3] + up), t + q * b, .26 * g, (j - 1) * .35)
def hold(ms, t0, t1, g=1., cut=700): addpad(ms, t0 - .1, t1 - t0 + .3, g, cut)
groove(0, CUT1, [Am, F], .95); hold((45, 52, 57), CUT1, L[2] - .1, 1.2, 600); groove(L[2] - .1, L[3] - .15, [C, F, C], .95); groove(L[3] - .15, L[4] - .15, [Am, F, C, G], .9); groove(L[4] - .15, L[5] - .25, [F, G, C], 1.0)
groove(L[5] - .25, SOAK, [Am, E7], .85, busy=False); hold((45, 48, 52, 57), SOAK, L[6] - .2, 1.3, 520); [put(mus, bell(m, 2.2), SOAK + .3 + i * .7, .13, (i % 2 - .5)) for i, m in enumerate((76, 72, 69, 64))]
groove(L[6] - .2, L[7] - .2, [C, F, G], 1.0, up=12); hold((40, 46, 52), L[7] - .2, HOLE, 1.4, 700); hold((41, 48, 53), HOLE + .3, L[8] - .25, 1.1, 500); groove(L[8] - .25, RUBT, [F, G], .95); hold((45, 52, 57, 60), RUBT, CLR, 1.2, 900); hold((53, 57, 60, 64), CLR, L[10] - .3, 1.2, 1400)
[put(mus, bell(m, 1.8), CLR + .1 + i * .1, .15, (i % 2 - .5)) for i, m in enumerate((69, 72, 76, 81, 84))]; hold((50, 57, 62, 65), L[10] - .3, BACK, 1.2, 800); [put(mus, bell(m, 2.0), BACK + i * .11, .2, (i % 2 - .5) * .8) for i, m in enumerate((72, 76, 79, 84, 88))]; groove(L[11] - .25, DUR - 1.0, [F, G, C], 1.05); [put(mus, harp(m, 1.6), DUR - 1.0 + i * .06, .26) for i, m in enumerate((48, 55, 60, 64, 67, 72))]
# effects
def rubbing(d, f, lo=300, hi=2600): t = T(d); return fade(flt(nz(d), 'band', [lo, hi]) * np.abs(np.cos(2 * np.pi * f * t)) ** .7, .04, .08) * .55
def scratch(d, f=9, lo=1800, hi=7000): t = T(d); return fade(flt(nz(d), 'band', [lo, hi]) * (.35 + .65 * np.abs(np.sin(2 * np.pi * f * t + 2 * np.sin(5 * t)))), .02, .05) * .42
def pop(): t = T(.12); return np.sin(2 * np.pi * np.cumsum(900 - 5200 * t.clip(0, .11)) / SR) * np.exp(-t * 40) * .35
def tick(): t = T(.03); return flt(nz(.03), 'band', [2500, 9000]) * np.exp(-t * 130) * .6
def gulp(p=240): t = T(.2); return np.sin(2 * np.pi * np.cumsum(p + 420 * (t / .2) ** 2) / SR) * np.sin(np.pi * t / .2) * .3
def sizzle(d): return fade(flt(nz(d), 'high', 5000) * (.6 + .4 * rng.random(int(d * SR))), .3, .3) * .2
def wind(d): t = T(d); return fade(flt(nz(d), 'band', [250, 1300]) * (.55 + .45 * np.sin(2 * np.pi * .6 * t)), .4, .4) * .5
no = W(0, 'אבל'); put(fx, rubbing(no - .1, 3.2), 0, .9, -.2); put(fx, whoosh(.35), no, .5); put(fx, rubbing(CUT1 - no - .3, 2.9, 250, 1700), no + .3, 1.0); put(fx, boing(210, .3), no + .42, .5); put(fx, whoosh(DIVE - CUT1 + .5, 200, 2600), CUT1 - .02, 1.1); put(fx, thud(75), DIVE + .02, .9); put(fx, rattle(.5), DIVE + .1, .35)
put(fx, whoosh(.4, 900, 4500), FORKT, .5); t = T(.5); put(fx, sum(np.sin(2 * np.pi * f * t) * np.exp(-t * 9) for f in (2100, 3370, 5120)) * .06, FORKT + .22, 1.); put(fx, rubbing(SP - FORKT, 1.6, 500, 3000), FORKT + .15, .5); put(fx, boing(330, .3), SP, .7); put(fx, whoosh(.6, 400, 2200), SP - .05, .45)
put(fx, whoosh(.35), L[3] - .2, .4, .2); put(fx, thud(120), L[3] + .13, .5); put(fx, scratch(CLOSE - L[3] - .3, 5, 1200, 5200), L[3] + .15, .9); [put(fx, tick(), x, rng.uniform(.3, .8), rng.uniform(-.6, .6)) for x in np.r_[np.linspace(L[3] + .3, CLOSE, 26), W(3, 'יושבים') - .1 + np.sort(rng.uniform(0, .55, 24)) + .1]]
put(fx, thud(100), L[4] + .1, .8, -.3); put(fx, rubbing(STICK - L[4] - .1, 3.5), L[4] + .1, .9); put(fx, whoosh(.6, 400, 2400), STICK, .6); [put(fx, tick(), STICK + .05 + i * .05, .6, rng.uniform(-.5, .5)) for i in range(10)]; put(fx, pop(), STICK + .5, .8); [put(fx, bell(m, 1.3), W(4, 'נקי') + i * .07, .16, .2) for i, m in enumerate((79, 84, 88))]
put(fx, whoosh(.4, 300, 1800), L[5] - .3, .5, .3); put(fx, thud(95), L[5] + .1, .7); put(fx, rubbing(1.2, 2.2, 150, 900), L[5] + .15, .5); [put(fx, gulp(p), x, .8, .1) for x, p in ((W(5, 'נוזלי'), 260), (SOAK + .15, 230), (SOAK + .55, 190), (SOAK + .95, 160), (W(5, 'וצובע') + .15, 200))]; put(fx, flt(wind(L[6] - SOAK), 'low', 400), SOAK, .6)
put(fx, whoosh(.55, 300, 2000), L[6] - .25, .6); put(fx, boing(260, .3), L[6] + .3, .5); put(fx, whoosh(.4, 700, 3600), W(6, 'הכחול') - .25, .55); put(fx, pop(), W(6, 'הכחול') + .2, .7)
d = HOLE + .15 - L[7] + .1; put(fx, scratch(d, 5.4, 500, 5200), L[7] - .1, 1.5); put(fx, rattle(d), L[7] - .1, .7); [put(fx, flt(tick(), 'low', 3000), x, .9, rng.uniform(-.8, .8)) for x in np.sort(rng.uniform(L[7], HOLE, 40))]; put(fx, thud(58), HOLE + .05, 1.3); put(fx, whoosh(.7, 200, 1500), HOLE + .1, .7); put(fx, np.sin(2 * np.pi * np.cumsum(np.linspace(620, 190, int(.8 * SR))) / SR) * np.sin(np.pi * T(.8) / .8) * .12, W(7, 'חור') - .1, .9)
put(fx, scratch(1.3, 7, 2200, 6500), L[8] - .15, .55); put(fx, whoosh(.8, 700, 3000), L[9] - .15, .55); put(fx, pop(), L[9] + .72, .5); put(fx, rubbing(MAC - RUBT, 4.6, 350, 2400), RUBT, 1.0); put(fx, sizzle(CLR - MAC + .6), MAC, 1.2); put(fx, whoosh(1.1, 900, 7000), CLR + .05, .5)
put(fx, wind(L[11] - L[10] + .2), L[10] - .3, .7); put(fx, whoosh(.5, 500, 2500), W(10, 'שימו') - .1, .5, .3); put(fx, thud(110), W(10, 'במקפיא') + .1, .6); [put(fx, flt(tick(), 'high', 4000), x, .5, rng.uniform(-.8, .8)) for x in np.sort(rng.uniform(W(10, 'במקפיא'), BACK + .8, 14))]; put(fx, whoosh(.95, 1500, 8000), BACK, .55)
put(fx, scratch(1.05, 6, 1300, 5200), L[11] - .15, .7); put(fx, thud(160), L[11] + 1.28, .4)
exec('\n'.join(src[m0:]))
