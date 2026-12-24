"""The donkey in the well: music and effects, with the instruments of fable_sound.py: python3 explainers/fable_sound_9007.py
A slow harp in the well that gains a walking bass with every step up, earth that thuds, a shovel that scrapes, a donkey that brays."""
import sys
src = open('explainers/fable_sound.py').read().split('\n'); a = next(i for i, l in enumerate(src) if l.startswith('Am, F, C')); e0 = next(i for i, l in enumerate(src) if l.startswith('# ---- effects')); m0 = next(i for i, l in enumerate(src) if l.startswith('# ---- a small room'))
sys.argv = ['x', '9007']; exec('\n'.join(src[:a + 1])); V = json.load(open('explainers/blender/9007.film.json')); LN = V['lines']; L = [l['start'] for l in LN]; E = [l['end'] for l in LN]   # the effects hang on the picture's own timings
exec('\n'.join(l for l in src[e0:m0] if l.startswith(('def ', 'nz', '    '))))
def bass(m, d=.4): return flt(harp(m, d, .8), 'low', 900)
def march(t0, t1, seq, g=1, beat=.46, high=False):              # bass on the beat, harp off it: the climb
    n = max(2, round((t1 - t0) / beat)); b = (t1 - t0) / n
    for i in range(n):
        ch = seq[int(i * len(seq) / n)]; t = t0 + i * b; put(mus, bass(ch[0] - 12 if i % 2 == 0 else ch[0] - 5), t, .55 * g)
        if i % 4 == 0: addpad(list(ch), t - .15, b * 4 + .7, .7 * g)
        for j, m in enumerate(ch): put(mus, harp(m + (12 if high else 0), .9, .6), t + b / 2 + j * .012, .15 * g, (j - 1) * .3)
        if high: put(mus, harp(ch[(i * 2) % 3] + 24, 1.0, .5), t, .13 * g, .25)
word = lambda i, k, n=0: [x['s'] for x in LN[i]['words'] if k in x['d']][n]
# the moments of the picture (story9007.py)
fall = max(.95, W(0, 'באר') - .35); cry1 = W(1, 'צעק'); look1 = W(1, 'והציץ'); throw = W(3, 'לזרוק') + .1; hit = W(4, 'נפלה') + .1; und, weep = W(4, 'הבין'), W(4, 'בכה') - .15
m1, m2, quiet = word(5, 'אדמה', 0) - .1, word(5, 'אדמה', 1) - .05, W(5, 'שקט') - .1; jaw = W(6, 'ולא') - .1; r1, r2, r3 = W(7, 'שנפלה') + .15, W(7, 'ניער'), W(7, 'ועלה') + .1; b1, b2, b3 = W(8, 'אדמה') - .05, W(8, 'ניעור') - .05, W(8, 'צעד') - .05
pr = (E[9] + .25 - L[9]) / 4; ears, jump, dustoff, eye = W(10, 'הציצו'), W(11, 'יצא') - .15, W(11, 'ניער'), W(11, 'והסתכל'); shovel = W(12, 'הייתי'); leave, moral, end = L[13] - .15, L[14] - .15, L[17] - .15
i1, i2, i3 = W(14, 'מילים') + .1, W(14, 'כישלונות') + .15, W(14, 'אנשים') + .3; bury = W(15, 'להיקבר'); up = W(15, 'ואפשר') + .1; go, s1, s2 = W(16, 'תתנערו') + .05, W(16, 'ותעלו') + .1, W(16, 'צעד')
# music
addpad((45, 52, 57), fall, L[1] - fall + .4, 1.2); [put(mus, harp(m, 2.2, .4), fall + .35 + i * .3, .2) for i, m in enumerate((69, 64, 60))]
chords(L[1] - .1, L[2] - .15, [Am, F, C, E7], g=.8); [put(mus, bass(m), L[2] - .05 + i * .52, .5) for i, m in enumerate((45, 48, 47, 45, 43, 45, 40, 41, 40))]; addpad((45, 52, 57), L[2] - .2, L[3] - L[2] + .2, .8)
march(L[3] - .1, L[4] - .15, [Dm, E7], .7, .52); addpad((45, 52, 57, 60), hit, und - hit + .4, 1.1); chords(und - .1, L[5] - .1, [F, Dm, Am], g=.8, step=4)
addpad((40, 47, 52), L[5] - .2, quiet - L[5] + .2, 1.5, 700); [put(mus, bass(40 + (i % 2), .3), L[5] + i * .29, .3 + .03 * i) for i in range(int((quiet - L[5] - .1) / .29))]
addpad((52, 59), L[6] - .1, jaw - L[6] + .2, .8); [put(mus, harp(m, 1.6), jaw + i * .07, .22) for i, m in enumerate((64, 68, 71, 76, 80))]
chords(L[7] - .1, r2 - .05, [C, F], g=.85); march(r2, L[8] - .1, [G, C], .75); march(L[8] - .1, L[9] - .1, [F, G, C], .95, .44); march(L[9] - .1, L[10] - .1, [C, F, G], 1.1, pr / 2, True)
addpad((55, 59, 62, 65), L[10] - .15, jump - L[10] + .3, 1.1); [put(mus, harp(m, 1.4), L[10] + .1 + i * (ears - L[10]) / 9, .12 + .016 * i, (i % 3 - 1) * .3) for i, m in enumerate((55, 59, 62, 65, 67, 71, 74, 77, 79))]
march(jump + .1, eye - .1, [C, F, G], 1.1, .4, True); chords(eye - .1, L[12] - .1, [Am], g=.7, step=4); chords(L[12] - .1, leave - .1, [F, C, Dm, G], g=.85)
chords(leave - .1, moral, [Am, F], 'high', .9, 5); chords(moral, bury - .3, [Am, Dm, E7], g=.75); addpad((40, 47, 52), bury - .3, up - bury + .5, 1.2, 700); march(up, L[16] - .05, [F, G], .9, .46); march(L[16] - .05, end - .05, [C, F, G], 1.1, .43, True)
march(end, DUR - .95, [F, G], 1.0, .46, True); addpad((48, 55, 60, 64), DUR - 1.1, 1.1, 1.1); [put(mus, harp(m, 1.2), DUR - .95 + i * .06, .26) for i, m in enumerate((48, 60, 64, 67, 72))]
# effects
def bray(hee=.26, haw=.42):
    out = []
    for d, f0, f1, br in ((hee, 560, 690, .5), (haw, 300, 210, .25)):
        t = T(d); f = f0 + (f1 - f0) * t / d + 14 * np.sin(2 * np.pi * 21 * t); ph = 2 * np.pi * np.cumsum(f) / SR; x = np.tanh(2.2 * (np.sin(ph) + .6 * np.sin(2 * ph) + .35 * np.sin(3 * ph))) * (.75 + .25 * np.sin(2 * np.pi * 30 * t)); out += [flt(x, 'band', [300, 2600]) * np.sin(np.pi * t / d) ** .6 * .3 + flt(nz(d), 'band', [700, 3500]) * np.sin(np.pi * t / d) * .1 * br, np.zeros(int(.03 * SR))]
    return np.concatenate(out)
def soil(d=.5): t = T(d); return flt(nz(d), 'low', 420) * np.exp(-t * 16) * 1.1 + np.sin(2 * np.pi * 74 * t) * np.exp(-t * 17) * .7 + flt(nz(d), 'band', [1200, 5000]) * np.exp(-t * 11) * .10
def scrape(): t = T(.32); return flt(nz(.32), 'band', [1500, 6500]) * np.sin(np.pi * t / .32) ** 1.5 * .28 + np.sin(2 * np.pi * 1850 * t) * np.exp(-t * 22) * .04
def rattle(d=.5): t = T(d); return flt(nz(d), 'band', [600, 4200]) * (.5 + .5 * np.sin(2 * np.pi * 11 * t)) ** 2 * np.sin(np.pi * t / d) * .5
def hoof(): t = T(.11); return (np.sin(2 * np.pi * 410 * t) * np.exp(-t * 60) + .6 * np.sin(2 * np.pi * 690 * t) * np.exp(-t * 80)) * .45 + flt(nz(.11), 'low', 700) * np.exp(-t * 50) * .3
def boing(p=300, d=.28): t = T(d); return np.sin(2 * np.pi * np.cumsum(p + 520 * t / d) / SR) * np.exp(-t * 7) * np.minimum(1, t / .01) * .22
def echo(x, g=.4, n=3, gap=.17):                                # the well answers
    y = np.zeros(len(x) + int(n * gap * SR)); [y.__setitem__(slice(int(k * gap * SR), int(k * gap * SR) + len(x)), y[int(k * gap * SR):int(k * gap * SR) + len(x)] + x * g ** k) for k in range(n + 1) if int(k * gap * SR) + len(x) <= len(y)]; return y
def birds(t0, t1, g=.1):
    t = t0 + .2
    while t < t1 - .4:
        for k in range(int(rng.integers(2, 5))): c = T(.07); put(fx, np.sin(2 * np.pi * np.cumsum(3100 + 900 * np.sin(np.pi * c / .07) + 120 * k) / SR) * np.sin(np.pi * c / .07) * .2, t + k * .11, g / .2, .5)
        t += rng.uniform(1.1, 2.0)
def drops(t0, t1):
    t = t0 + .3
    while t < t1: c = T(.12); put(fx, echo(np.sin(2 * np.pi * (900 + 1500 * c / .12) * c) * np.exp(-c * 35) * .2, .45, 3, .13), t, .5, rng.uniform(-.4, .4)); t += rng.uniform(1.2, 1.9)
put(fx, whoosh(1.1, 300, 1800), .1, .7); put(fx, bray(.3, .35), .12, .5); put(fx, thud(66), fall, 1.0); put(fx, soil(), fall + .02, .7); drops(fall + .5, L[2] - .4)
put(fx, echo(bray()), cry1 - .08, .42); put(fx, echo(bray(.24, .36)), cry1 + .74, .3); [put(fx, hoof(), look1 - .75 + i * .2, .2, -.4) for i in range(4)]
birds(L[2] - .1, throw - .3); put(fx, scrape(), throw - .45, .6, -.2); put(fx, whoosh(.4, 500, 2500), throw - .02, .5); put(fx, echo(soil()), throw + .62, .7); put(fx, scrape(), throw + 1.0, .55, -.2); put(fx, whoosh(.4, 500, 2500), throw + 1.43, .45); put(fx, echo(soil()), throw + 2.07, .7)
put(fx, whoosh(.45, 400, 2000), hit - .42, .4); put(fx, soil(), hit, 1.0); put(fx, bray(.12, .22), hit + .08, .3); [put(fx, sob(), weep + .35 + i * .45, .7, .1) for i in range(2)]
[(put(fx, soil(), x, .95, q), put(fx, whoosh(.3, 400, 2000), x - .3, .3, q)) for x, q in ((m1, -.2), (m1 + .32, .2), (m2, -.1), (m2 + .3, .15))]; put(fx, fade(flt(nz(1.6), 'low', 260), .3, .7), quiet - .1, .06)
put(fx, whoosh(.3, 600, 2500), W(6, 'הציץ') - .2, .3); put(fx, boing(), jaw, .8)
put(fx, whoosh(.4, 400, 2000), r1 - .4, .35); put(fx, soil(), r1, .9); put(fx, rattle(), r2 - .02, .8); put(fx, hoof(), r3 + .1, .6, -.2); put(fx, hoof(), r3 + .32, .6, .2); put(fx, bell(79, 1.3), r3 + .35, .16)
put(fx, soil(), b1, .9); put(fx, rattle(.42), b2, .85); put(fx, hoof(), b3 + .1, .6, -.2); put(fx, hoof(), b3 + .28, .6, .2); put(fx, bell(83, 1.3), b3 + .3, .16)
for i in range(4): x = L[9] + .1 + pr * i; put(fx, soil(.35), x, .7); put(fx, scrape(), x - .42, .3, -.4); put(fx, rattle(.3), x + pr * .3, .6); put(fx, hoof(), x + pr * .62, .6, -.2); put(fx, hoof(), x + pr * .82, .5, .2); put(fx, bell(84 + (0, 2, 4, 7)[i], 1.1), x + pr * .8, .12)
put(fx, boing(420, .2), W(10, 'שתי'), .5, -.2); put(fx, boing(480, .2), W(10, 'שתי') + .16, .5, .2); put(fx, bell(88, 1.2), ears, .16); put(fx, whoosh(.55, 500, 3500), jump, .7); put(fx, thud(80), jump + .62, .8, .3); put(fx, hoof(), jump + .62, .6, .3); put(fx, hoof(), jump + .7, .5, .4)
[put(fx, rattle(.4), dustoff + .2 * i, .7, .2) for i in range(2)]; birds(eye, leave, .07); t = T(.5); put(fx, sum(np.sin(2 * np.pi * f * t) for f in (520, 1240, 2110)) * np.exp(-t * 16) * .12, shovel + .42, .9, -.5); put(fx, thud(120), shovel + .42, .4, -.5)
[put(fx, hoof(), x, .4 - .012 * i, .1 + .02 * i) for i, x in enumerate(np.arange(leave + .1, moral - .1, .24))]; put(fx, fade(cricket(moral - leave + .2)), leave, .4, -.5)
[(put(fx, whoosh(.5, 400, 2400), x - .5, .4, q), put(fx, thud(95 - 12 * i), x, .8, q), put(fx, soil(.35), x + .02, .4, q)) for i, (x, q) in enumerate(((i1, -.3), (i2, -.1), (i3, .3)))]; [put(fx, soil(.4), bury + .35 * i, .55) for i in range(3)]
put(fx, rattle(.4), up + .02, .6); put(fx, hoof(), up + .3, .6); put(fx, rattle(.55), go - .03, .9); [(put(fx, hoof(), x + .12, .6, -.2), put(fx, hoof(), x + .3, .6, .2)) for x in (s1, s2)]; [put(fx, bell(m, 1.6), s2 + .3 + i * .08, .15) for i, m in enumerate((76, 79, 84, 88))]; put(fx, bray(.18, .26), E[17] + .02, .35)
exec('\n'.join(src[m0:]))
