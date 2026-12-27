"""Square root as chocolate: a bouncy pizzicato groove; thuds, snaps, a knife and a tape measure made in code, hung on the dub's words"""
import sys
src = open('explainers/fable_sound_9101.py').read().split('\n'); b0 = next(i for i, l in enumerate(src) if l.startswith('CUT1')); s0 = [l for l in src[2:b0]]
for l in s0:
    if l.startswith("src = open"): exec(l)
sys.argv = ['x', '9102']; body = '\n'.join(s0[1:]).replace("'9101'", "'9102'"); exec(body)
E9 = open('explainers/fable_sound_9101.py').read().split('\n'); exec('\n'.join(l for l in E9 if l.startswith(('def ', '    ')) or l.startswith('def ')))
k0 = src
def snap(g=1): t = T(.09); return (flt(nz(.09), 'band', [900, 6500]) * np.exp(-t * 85) * .8 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 45) * .5) * g
def clack(p=420): t = T(.07); return (np.sin(2 * np.pi * p * t) * np.exp(-t * 60) * .45 + flt(nz(.07), 'band', [1500, 6000]) * np.exp(-t * 120) * .4)
def zipp(d): t = T(d); return fade(flt(nz(d), 'band', [1800, 6500]) * (np.sin(2 * np.pi * np.cumsum(38 + 60 * t / d) / SR) > .2), .02, .04) * .4
def shing(): t = T(.9); return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * q) for f, q in ((2630, 6), (3970, 7), (5480, 9), (7210, 11))) * .07
def plop(p=300): t = T(.16); return np.sin(2 * np.pi * np.cumsum(p + 900 * (t / .16) ** 2) / SR) * np.exp(-t * 16) * .4
hit = W(0, 'קובייה') + .06; ARR = W(1, 'ותסדרו') - .02; three, four = W(2, 'שלוש'), W(3, 'ארבע'); how = W(4, 'כמה'); left = W(6, 'נשארו'); CHOP = W(7, 'אותן') + .02; STK = W(7, 'ומדביקים') + .02; h1 = W(9, 'מחשבון') + .34; h2 = W(9, 'לשנן') + .26; C10 = L[10] - .15
# music
hold((45, 51, 57, 60), 0, hit, 1.3, 700); [put(mus, bell(m, 1.2), i * .42, .13, .3 * (-1) ** i) for i, m in enumerate((81, 80, 81, 80))]
groove(hit + .25, L[2] - .08, [C, F, G], 1.0); groove(L[2] - .08, L[3] - .1, [C, Am, F, G], .95); groove(L[3] - .1, L[4] - .15, [C, F, C, G], 1.0); groove(L[4] - .15, L[5] - .15, [Am, F, G], .85); hold((43, 50, 55, 59), L[5] - .15, L[6] - .15, 1.3, 900); groove(L[6] - .15, L[7] - .12, [C, F, C, G], .95); hold((43, 50, 53, 59), L[7] - .12, CHOP, 1.3, 900); groove(CHOP + .35, L[8] - .12, [F, G], 1.0); groove(L[8] - .12, L[9] - .15, [Am, F, G, C], .95); groove(L[9] - .15, L[10] - .15, [F, G], .95); groove(L[10] - .15, DUR - .9, [C, F, G], 1.05); [put(mus, harp(m, 1.6), DUR - .9 + i * .06, .28) for i, m in enumerate((48, 55, 60, 64, 67, 72))]
# effects
put(fx, whoosh(.45, 300, 2400), hit - .42, .8); put(fx, thud(48), hit, 1.7); put(fx, rattle(.5), hit + .02, .8); put(fx, flt(nz(.25), 'low', 900) * np.exp(-T(.25) * 16), hit, .8); [put(fx, tick(), hit + .15 + x, .6, rng.uniform(-.7, .7)) for x in np.sort(rng.uniform(0, .6, 14))]
[put(fx, clack(rng.uniform(300, 420)), L[1] + .12 + i * .115, .7, rng.uniform(-.5, .5)) for i in range(9)]; [put(fx, snap(.8), ARR + i * .075 + .38, .75, (i % 3 - 1) * .4) for i in range(9)]
[put(fx, plop(280 + 60 * i), three - .30 + i * .16, .7, (i - 1) * .4) for i in range(3)]; put(fx, whoosh(.4, 900, 4000), three - .1, .35); put(fx, pop(), three + .14, .8)
def ding(t0, n=(79, 84, 88), g=.17): [put(fx, bell(m, 1.4), t0 + i * .06, g, .2) for i, m in enumerate(n)]
ding(W(2, 'זה') + .05); put(fx, whoosh(.35), L[3] - .1, .35); [put(fx, clack(rng.uniform(300, 420)), L[3] + .30 + j * .13, .7, rng.uniform(-.5, .5)) for j in range(7)]; [put(fx, plop(280 + 50 * i), four - .34 + i * .13, .6, (i - 1.5) * .3) for i in range(4)]; put(fx, pop(), four + .12, .8); ding(W(3, 'זה') + .05, (81, 86, 90))
put(fx, zipp(W(4, 'של') + .1 - how), how, 1.2); put(fx, boing(300, .3), W(4, 'הצד'), .6); [put(fx, clack(rng.uniform(280, 430)), L[5] + ((i * 7) % 20) * .028, .55, rng.uniform(-.6, .6)) for i in range(20)]; put(fx, boing(240, .3), W(5, 'עשרים') - .02, .6)
put(fx, whoosh(.5, 400, 2200), L[6] + .25, .5); [put(fx, snap(.7), L[6] + .65 + i * .05, .7) for i in range(4)]; [put(fx, whoosh(.3, 700, 3200), left - .1 + i * .08, .3) for i in range(4)]; [put(fx, clack(500), left + .35 + i * .08, .6, (i - 1.5) * .3) for i in range(4)]; [put(fx, plop(330 + 50 * i), left + .72 + i * .11, .5, (i - 1.5) * .3) for i in range(4)]
put(fx, shing(), L[7] - .1, .8); put(fx, whoosh(.25, 900, 5000), CHOP - .22, .8); put(fx, thud(80), CHOP, 1.3); put(fx, snap(1.3), CHOP, 1.2); [put(fx, snap(.5), CHOP + .02 + i * .02, .5) for i in range(4)]; put(fx, whoosh(.5, 700, 3500), CHOP + .2, .4)
for j in range(8): t0 = STK + (0 if j >= 4 else .42) + (j % 4) * .07; put(fx, whoosh(.3, 700, 3000), t0, .22); put(fx, snap(.8), t0 + .46, .7, .4 if j < 4 else -.2)
put(fx, zipp(W(8, 'בחצי') + .3 - W(8, 'גדל')), W(8, 'גדל') - .05, .6); put(fx, pop(), W(8, 'בחצי') + .12, .8); [put(fx, bell(91, .5), W(8, 'בערך') + i * .52, .10) for i in range(3)]; ding(W(8, 'ארבע') + .02, (79, 84, 88, 91))
put(fx, whoosh(.35), L[9] - .15, .4, .5); put(fx, thud(90), h1, 1.1); put(fx, rattle(.35), h1, .9); put(fx, whoosh(.7, 500, 3800), h1 + .03, .7, .6); put(fx, whoosh(.35), h1 + .2, .4, -.5); put(fx, thud(110), h2, .9); [put(fx, flt(whoosh(.18, 1500, 6000), 'high', 1200), h2 + i * .06, .5, -.5) for i in range(7)]
[put(fx, clack(rng.uniform(280, 430)), C10 + .08 + ((i * 7) % 25) * .022, .5, rng.uniform(-.6, .6)) for i in range(25)]; [put(fx, plop(330 + 40 * i), C10 + .75 + i * .07, .5, (i - 2) * .25) for i in range(5)]; ding(W(10, 'תנסו') - .05)
exec('\n'.join(src[m0:]) if False else '\n'.join(open('explainers/fable_sound.py').read().split('\n')[m0:]))
