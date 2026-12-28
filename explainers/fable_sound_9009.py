"""The eagle among the hens: music and effects, with the instruments of fable_sound.py: python3 explainers/fable_sound_9009.py
A farmyard tune, a high cry over the clouds, years that pass like a music box, a storm; and when the wings open the music opens with them."""
import sys
src = open('explainers/fable_sound.py').read().split('\n'); a = next(i for i, l in enumerate(src) if l.startswith('Am, F, C')); e0 = next(i for i, l in enumerate(src) if l.startswith('# ---- effects')); m0 = next(i for i, l in enumerate(src) if l.startswith('# ---- a small room'))
sys.argv = ['x', '9009']; exec('\n'.join(src[:a + 1])); V = json.load(open('explainers/blender/9009.film.json')); LN = V['lines']; L = [l['start'] for l in LN]; E = [l['end'] for l in LN]
exec('\n'.join(l for l in src[e0:m0] if l.startswith(('def ', 'nz', '    '))))
k0 = open('explainers/fable_sound_9007.py').read().split('\n'); exec('\n'.join(l for l in k0 if l.startswith(('def bass', 'def rattle', 'def boing', 'def hoof'))))
i0 = next(i for i, l in enumerate(k0) if l.startswith('def march')); exec('\n'.join(k0[i0:i0 + 7])); i0 = next(i for i, l in enumerate(k0) if l.startswith('def birds')); exec('\n'.join(k0[i0:i0 + 5]))
# music
march(0, L[1] - .15, [C, F, G], 1.0, .40, True); march(L[1] - .1, L[2] - .15, [F, C, G], .8, .46); hat = W(2, 'בקע') - .02; chords(L[2] - .1, hat, [G], g=.7); [put(mus, harp(m, 1.7), hat + i * .05, .24) for i, m in enumerate((60, 64, 67, 72, 76))]; march(hat + .3, L[3] - .1, [C, Am, F], .7, .46)
march(L[3] - .1, L[4] - .15, [C, F, G], 1.1, .36, True); addpad((45, 52, 57), L[4] - .1, L[5] - L[4], 1.2, 600); addpad((48, 55, 60), L[5] - .1, W(5, 'וראה') - L[5] + .1, .9); sky = W(5, 'וראה') - .05
[put(mus, harp(m, 1.9), sky + i * .06, .26) for i, m in enumerate((53, 60, 65, 69, 72, 77))]; [put(mus, bell(m, 2.0), sky + .1 + i * .08, .12) for i, m in enumerate((81, 84, 89))]; addpad((53, 57, 60, 65), sky, L[6] - sky + .1, 1.3)
chords(L[6] - .1, L[7] - .1, [F, C], 'high', .85, 5); chords(L[7] - .1, L[8] - .1, [G, C], g=.8); chords(L[8] - .1, L[9] - .1, [Am, F, E7, Am], g=.8)
addpad((45, 52, 57, 60), L[9] - .1, L[10] - L[9], .9); [put(mus, bell(m, 1.6), L[9] + i * .34, .13, (i % 2 - .5) * .5) for i, m in enumerate((76, 72, 69, 72, 77, 74, 72, 69, 67, 69, 72, 64))]
storm, lift, op, big = L[10] - .15, L[11] - .15, W(11, 'בפעם') - .15, W(11, 'והן') - .1; march(storm, lift, [Am, Dm, E7], 1.1, .30); addpad((33, 45, 52), storm, op - storm + .1, 1.7, 420); march(lift, op, [Am, F], 1.0, .30); addpad((41, 48, 53, 57), op, big - op + .1, 1.4)
[put(mus, harp(m, 1.5), op + .2 + i * .19, .16 + .015 * i) for i, m in enumerate((53, 57, 60, 65, 69, 72, 77, 81))]; [put(mus, harp(m, 2.0), big + i * .05, .30) for i, m in enumerate((48, 55, 60, 64, 67, 72, 76, 79))]; [put(mus, bell(m, 2.2), big + .1 + i * .08, .14) for i, m in enumerate((84, 88, 91, 96))]; march(big, L[12] - .1, [C, G], 1.3, .30, True); addpad((48, 55, 60, 64, 67), big, L[12] - big, 1.4)
march(L[12] - .1, L[13] - .1, [F, C, Am, G], 1.0, .40, True); addpad((53, 57, 60, 65), L[12] - .1, L[13] - L[12], 1.1); chords(L[13] - .1, L[14] - .1, [Am, F], 'high', .8, 5); chords(L[14] - .1, L[15] - .1, [F, C, G], g=.85)
march(L[15] - .1, L[16] - .1, [C, F, G], 1.25, .32, True); addpad((48, 55, 60, 64), L[15] - .1, DUR - L[15] + .1, 1.2); march(L[16] - .1, DUR - .75, [F, G], 1.0, .40, True); [put(mus, harp(m, 1.0), DUR - .75 + i * .05, .26) for i, m in enumerate((48, 60, 64, 67, 72))]
# effects
def wind(d, lo=250, hi=1400): t = T(d); x = flt(nz(d), 'band', [lo, hi]); return fade(x * (.55 + .45 * np.sin(2 * np.pi * .6 * t)), .3, .3) * .5
def cluck(p=420, d=.11): t = T(d); ph = 2 * np.pi * np.cumsum(p * (1 + .7 * np.exp(-t * 30) - .5 * t / d)) / SR; return flt(np.tanh(2.5 * np.sin(ph)), 'band', [350, 2800]) * np.sin(np.pi * t / d) ** .6 * .35
def peep(p=2900): t = T(.09); return np.sin(2 * np.pi * np.cumsum(p + 900 * np.sin(np.pi * t / .09)) / SR) * np.sin(np.pi * t / .09) * .16
def cry(d=.9): t = T(d); f = 2500 * np.exp(-.55 * t / d) * (1 + .012 * np.sin(2 * np.pi * 28 * t)); ph = 2 * np.pi * np.cumsum(f) / SR; return fade((np.sin(ph) + .35 * np.sin(2 * ph) + .25 * flt(nz(d), 'band', [1800, 4200])) * np.exp(-t * 1.4), .03, .3) * .16
def crack(): t = T(.16); return flt(nz(.16), 'high', 1500) * (np.exp(-t * 120) + .6 * np.exp(-np.abs(t - .05) * 160) + .4 * np.exp(-np.abs(t - .1) * 160)) * .5
def flapw(g=1): t = T(.34); return flt(nz(.34), 'band', [120, 900]) * np.sin(np.pi * t / .34) ** 2 * g
def thunder(d=2.6): t = T(d); return fade(flt(nz(d), 'low', 180) * np.exp(-t * 1.5) * (1 + .5 * np.sin(2 * np.pi * 3.1 * t + 1)) * 2.2 + flt(nz(d), 'band', [300, 2500]) * np.exp(-t * 14) * .5, .005, .6)
def clucks(t0, t1, n, g=.3): [put(fx, cluck(rng.uniform(330, 520)), x, g * rng.uniform(.6, 1), rng.uniform(-.6, .6)) for x in np.sort(rng.uniform(t0, t1, n))]
def peeps(t0, t1, n, g=.3): [put(fx, peep(rng.uniform(2500, 3300)), x, g * rng.uniform(.6, 1), rng.uniform(-.6, .6)) for x in np.sort(rng.uniform(t0, t1, n))]
fall = W(0, 'ונחתה'); birds(.2, fall, .08); u = np.linspace(0, 1, 400); ph = u * 9.5 / np.pi; [put(fx, thud(120), float(np.interp(k, ph, u)) * fall, .35 + .1 * k, -.3 + .2 * k) for k in range(4)]; put(fx, rattle(fall), 0, .22)
T_ = W(0, 'בתוך') + .02; put(fx, whoosh(.7, 400, 2200), T_ - .65, .5); put(fx, boing(300, .3), T_, .6); put(fx, thud(105), T_ + .55, .7); clucks(T_, L[1] - .1, 7, .4)
clucks(L[1], W(1, 'היא'), 4, .25); put(fx, boing(260, .3), W(1, 'פשוט') + .1, .5); put(fx, thud(95), W(1, 'פשוט') + .65, .5); put(fx, flt(nz(.4), 'band', [900, 4000]) * np.sin(np.pi * T(.4) / .4), W(1, 'פשוט') + .6, .14)
[put(fx, crack(), x, g) for x, g in ((L[2] - .1, .35), (L[2] + .22, .45), (hat, 1.0))]; put(fx, boing(420, .25), hat + .02, .55); [put(fx, bell(m, 1.3), hat + .05 + i * .07, .13) for i, m in enumerate((84, 88, 91))]; peeps(hat + .2, W(2, 'אבל'), 8, .5); put(fx, cluck(260, .22), W(2, 'אבל') + .1, .4, .3)
[put(fx, thud(260), x, .28, (i % 2 - .5) * .5) for i, x in enumerate(np.arange(W(3, 'לנקר'), W(3, 'לחפור') - .1, .19))]; [put(fx, flt(nz(.14), 'band', [700, 3200]) * np.sin(np.pi * T(.14) / .14), x, .4, (i % 2 - .5)) for i, x in enumerate(np.arange(W(3, 'לחפור'), W(3, 'ולקפוץ') - .15, .2))]; put(fx, boing(380, .22), W(3, 'ולקפוץ') + .15, .6); put(fx, boing(340, .22), W(3, 'נמוך') - .05, .5); peeps(L[3], L[4] - .3, 9, .35)
put(fx, wind(2.8, 150, 800), W(4, 'עבר') - .5, .9); put(fx, flt(thud(55), 'low', 160), W(4, 'צל'), 1.0); clucks(W(4, 'עבר') + .2, E[4] + .2, 8, .4)
put(fx, wind(L[6] - sky + .1), sky, .6); put(fx, cry(1.1), sky + .25, .8, .2); [put(fx, flapw(), sky + .2 + i * .75, .8) for i in range(3)]; put(fx, peep(2300), W(6, 'מי'), .35)
birds(L[6], L[8], .05); clucks(L[7], E[7], 3, .18); put(fx, flt(nz(.3), 'band', [900, 4000]) * np.sin(np.pi * T(.3) / .3), W(8, 'תרנגולות'), .15)
put(fx, fade(cricket(L[10] - L[9] - .2)), L[9], .35, .4); [put(fx, bell(m, 1.2), W(9, 'הוא') + i * .06, .10) for i, m in enumerate((79, 84, 88, 91))]
rainx = fade(flt(nz(L[12] - storm + .1), 'band', [1200, 7000]), .25, .25) * .5; put(fx, rainx, storm, .28); put(fx, wind(L[12] - storm, 200, 1100), storm, 1.0); roof = W(10, 'העיפה'); [put(fx, thunder(), x, g, p) for x, g, p in ((storm + .1, .9, -.3), (roof - .05, 1.0, .3), (op - .02, .9, .2), (W(11, 'הסוף') + .1, .8, -.2), (W(11, 'ענקיות') + .05, .7, .2))]
put(fx, rattle(.9), roof - .55, .7); put(fx, thud(70), roof, 1.0); put(fx, whoosh(1.2, 250, 1800), roof, .8); clucks(storm, lift, 9, .4); put(fx, whoosh(1.4, 300, 2200), L[11] + .2, .7)
put(fx, whoosh(1.5, 200, 2600), op + .1, .7); [put(fx, flapw(1.4), big + .1 + i * .98, 1.0) for i in range(3)]; put(fx, cry(1.2), W(11, 'ענקיות') + .1, .7)
put(fx, wind(L[13] - L[12], 200, 900), L[12] - .1, .6); [put(fx, flapw(), L[12] + .2 + i * 1.15, .8, -.2) for i in range(3)]; put(fx, cry(1.0), E[12] + .05, .45, .4)
clucks(L[13], L[14], 4, .2); peeps(L[14], L[15] - .2, 5, .22); birds(L[14], L[15], .05); put(fx, wind(DUR - L[15], 200, 1000), L[15] - .1, .6); [put(fx, flapw(), L[15] + .15 + i * .9, .9) for i in range(3)]; put(fx, cry(1.0), W(15, 'גבוה') + .1, .5, -.3); put(fx, thud(110), L[16] - .1, .4); [put(fx, bell(m, 1.0), L[16] + .1 + i * .07, .12) for i, m in enumerate((84, 88, 91))]
exec('\n'.join(src[m0:]))
