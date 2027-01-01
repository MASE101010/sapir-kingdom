"""The snake that stretched: music and effects, with the instruments of fable_sound.py: python3 explainers/fable_sound_9012.py
A warm music box for the friendship, a low unease when he comes closer, a clock that measures, one held breath at the swallow, a too cheerful tune for the smiling friends, and the hiss under it."""
import sys, math
src = open('explainers/fable_sound.py').read().split('\n'); a = next(i for i, l in enumerate(src) if l.startswith('Am, F, C')); e0 = next(i for i, l in enumerate(src) if l.startswith('# ---- effects')); m0 = next(i for i, l in enumerate(src) if l.startswith('# ---- a small room'))
sys.argv = ['x', '9012']; exec('\n'.join(src[:a + 1]))
exec('\n'.join(l for l in src[e0:m0] if l.startswith(('def ', 'nz', '    '))))
k0 = open('explainers/fable_sound_9007.py').read().split('\n'); exec('\n'.join(l for l in k0 if l.startswith(('def bass', 'def boing')))); i0 = next(i for i, l in enumerate(k0) if l.startswith('def march')); exec('\n'.join(k0[i0:i0 + 7]))
word = lambda i, k, n=0: [x['s'] for x in LN[i]['words'] if k in x['d']][n]
Bdim, Dm7 = (59, 62, 65), (50, 57, 60)
box = lambda notes, t0, dt, g=.16: [put(mus, bell(m, 1.7), t0 + i * dt, g, (i % 2 - .5) * .5) for i, m in enumerate(notes) if m]
def rustle(d=.6, lo=900, hi=5000): t = T(d); return flt(nz(d), 'band', [lo, hi]) * np.sin(np.pi * t / d) ** 2 * (.7 + .3 * np.sin(2 * np.pi * 9 * t)) * .35          # cloth, a sheet
def slither(d=1.2): t = T(d); return (flt(nz(d), 'band', [1400, 5200]) * (.35 + .65 * np.maximum(0, np.sin(2 * np.pi * 3.1 * t)) ** 2) + flt(nz(d), 'low', 260) * .5) * np.sin(np.pi * t / d) ** .7 * .28   # scales on a soft floor
def tick(k=0): t = T(.07); return (np.sin(2 * np.pi * (2100 if k else 1650) * t) * np.exp(-t * 110) + flt(nz(.07), 'band', [1500, 7000]) * np.exp(-t * 130) * .7) * .7
def heart(t, g=.6): put(fx, thud(54), t, g); put(fx, thud(48), t + .21, g * .7)
def click(): t = T(.05); return flt(nz(.05), 'high', 2200) * np.exp(-t * 130) * .6 + np.sin(2 * np.pi * 900 * t) * np.exp(-t * 120) * .3
def clap(t0, t1, n, g): [put(fx, flt(nz(.05), 'band', [800, 4200]) * np.exp(-T(.05) * 75), x, g * rng.uniform(.4, 1), rng.uniform(-.7, .7)) for x in rng.uniform(t0, t1, n)]
def dark(t0, t1, ms, g=1.1, cut=420): addpad(ms, t0, t1 - t0 + .3, g, cut)
def rule(t0, t1): return [put(fx, tick(i % 2), x, .30, .15 * (-1) ** i) for i, x in enumerate(np.arange(t0, t1, .5))]
half, hmm = word(2, 'הפסיק') + .45, word(4, 'ונמתח') - .1; ruler, off, meas, swal = word(4, 'מהראש') - .1, word(7, 'והוריד'), word(10, 'הוא', 1) - .1, word(12, 'יבלע')
# ---- music
chords(0, L[1] - .1, [C, F], g=.85); box((76, 79, 84, 83), .2, .42, .12); chords(L[1] - .1, L[2] - .1, [C, G], 'high', .8); box((72, 76, 79, 76), L[1] + .1, .5, .10)
chords(L[2] - .1, L[3] - .1, [Am, Em], g=.75); addpad((45, 52, 57), half, L[3] - half, .7, 600); dark(L[3] - .1, L[4] - .1, (45, 52, 56), 1.0, 520); [put(mus, harp(m, 1.6), L[3] + i * .62, .22) for i, m in enumerate((57, 56, 57, 60))]
dark(L[4] - .1, ruler, (45, 46, 52), 1.0, 560); [put(mus, harp(m, 1.2), L[4] + i * .42, .20) for i, m in enumerate((45, 52, 53, 52, 45, 52))]; dark(ruler, L[5] - .1, (44, 50, 56), 1.3, 700); put(mus, bell(80, 2.4), ruler, .16)
chords(L[5] - .1, L[7] - .1, [F, C, G], 'high', .75); addpad((45, 52, 57), L[7] - .1, off - L[7], .8, 600); addpad((45, 52), off - .1, L[8] - off, .8, 420)
dark(L[8] - .1, L[9] - .1, (44, 50, 53), 1.2, 600); put(mus, harp(32, 2.4, .3), L[8] - .05, .5); chords(L[9] - .1, L[10] - .1, [F, C], g=.8); box((77, 81, 84, 88), L[9] + .5, .25, .10)
addpad((53, 57, 60), L[10] - .1, meas - L[10], .8, 800); dark(meas, L[11], (40, 46, 52), 1.5, 620); put(mus, harp(28, 2.6, .3), meas, .6)
dark(L[11], L[12] - .1, (40, 47, 52), 1.2, 480); [put(mus, bass(m, .5), L[11] + i * .5, .5) for i, m in enumerate((40, 41, 40, 43, 40, 41, 40)) if L[11] + i * .5 < L[12] - .2]
dark(L[12] - .1, swal - .1, (41, 47, 53), 1.4, 700); [put(mus, bass(41 + i // 2, .4), L[12] + i * .25, .35 + .03 * i) for i in range(12) if L[12] + i * .25 < swal - .25]; put(mus, harp(28, 3, .3), swal, .8); dark(swal, L[13] - .5, (28, 35, 41), 1.6, 360)
march(L[13] - .1, L[15] - .15, [C, F, G, C], .95, .40, True); box((84, 88, 91, 88), L[14] + .2, .40, .09); q = word(14, 'ומחייכים'); addpad((46, 52), q, L[15] - q, .6, 900)
dark(L[15] - .15, L[17] - .1, (45, 52, 57), 1.0, 620); [put(mus, bass(m, .45), L[15] + i * .5, .42) for i, m in enumerate((45, 45, 48, 45, 50, 45, 52, 45, 53, 45, 52, 45, 50, 45)) if L[15] + i * .5 < L[17] - .2]
e1 = word(17, 'ינסו'); march(L[17] - .1, e1 - .2, [Am, F, E7], .95, .34, True); put(mus, harp(28, 3, .3), e1, .8); dark(e1, L[18] - .15, (28, 35, 41, 46), 1.6, 500)
chords(L[18] - .1, L[19] - .15, [Am, F, E7], g=.8); addpad((45, 52, 57, 60), L[19] - .15, DUR - L[19] + .1, 1.0, 800); [put(mus, harp(m, 1.5), L[19] + .1 + i * .11, .22) for i, m in enumerate((45, 52, 57, 60, 64))]
# ---- effects
put(fx, slither(1.3), .15, .5, .2); put(fx, rustle(.5), word(0, 'החבר'), .35); put(fx, rustle(.4, 1200, 6000), L[1] + .2, .25); put(fx, boing(420, .22), word(1, 'שרוך') - .05, .15)
put(fx, click(), L[2] + .15, .25, -.2); [put(fx, tick(i % 2), x, .5) for i, x in enumerate(np.arange(half, L[3] - .12, .13))]; put(fx, slither(1.7), L[3], .8, -.3); put(fx, hiss(.5), E[3] - .1, .30, .2)
put(fx, rustle(.9), L[4] + .3, .6); put(fx, slither(1.1), L[4] + .5, .7, .3); put(fx, slither(1.5), hmm, .9); put(fx, rustle(.7), hmm + .3, .4, -.3); rule(ruler, L[5] - .1)
put(fx, rustle(.5), L[5] + .3, .22); put(fx, click(), L[6] - .05, .3, .5); steps(L[6], L[6] + 1.0, 4, .4, .4, -.1); [heart(x, .35) for x in np.arange(L[7] + .05, off - .4, .8)]
put(fx, rustle(.3, 1500, 6500), off - .35, .2, .1); put(fx, click(), off + .05, .28, .1); put(fx, click(), off + .95, .40, .1); put(fx, thud(62), L[8] - .1, .6); put(fx, rustle(.5), word(10, 'מחבק'), .35)
rule(meas, L[12] - .1); put(fx, slither(1.1), meas, .7); put(fx, hiss(.6), E[10] - .05, .4, .2); put(fx, slither(1.6), word(11, 'אתה') - .2, .8, .3); put(fx, slither(1.4), L[12], .8, .3); [heart(x, .6) for x in np.arange(L[12] + .1, swal - .2, .62)]
put(fx, whoosh(.55, 200, 2400), swal - .35, .9); put(fx, thud(46), swal + .08, 1.2); put(fx, hiss(.9), swal + .25, .45); [heart(x, .5) for x in (swal + 1.0, swal + 1.65) if x < L[13] - .4]
put(fx, rustle(.5), L[13] + .15, .25, -.4); [put(fx, slap(), x, .3, p) for x, p in ()] if False else None; put(fx, rustle(.5), L[14] + .9, .3, .4); [put(fx, bell(m, .9), q + .25 + i * .06, .13) for i, m in enumerate((96, 100, 103))]; put(fx, hiss(.7), E[14] - .15, .42, -.3)
rule(L[15], L[16] - .1); put(fx, slither(1.6), L[15] + .6, .7, -.4); put(fx, slither(1.4), L[16], .8, .4); env_ = word(16, 'שאתם', 1); put(fx, hiss(.6), env_ + .1, .35, .5); put(fx, hiss(.6), env_ + .6, .35, -.5)
clap(L[17] + .1, e1 - .2, 90, .28); clap(e1 - .2, e1 + .5, 10, .14); [put(fx, bell(m, 1.1), L[17] + .5 + i * .08, .14) for i, m in enumerate((84, 88, 91, 96))]; put(fx, whoosh(.6, 200, 2400), e1 - .4, .9); put(fx, thud(46), e1 + .1, 1.1); put(fx, hiss(1.0), e1 + .2, .55, .4); put(fx, hiss(.9), e1 + .45, .5, -.4)
t0 = L[18] + (L[19] - L[18]) * .38; put(fx, rustle(.5), t0, .3); [heart(x, .5) for x in np.arange(t0 + .3, L[19] - .2, .72)]; put(fx, slither(1.0), t0 + .4, .5, .3); put(fx, hiss(1.0), DUR - 1.15, .55); put(fx, thud(50), DUR - .55, .5)
# ---- the bed: every place has its own air under everything, and it changes on the cut (Michael, 1.1: ambience bed)
def air(d, lo, hi, g): x = fade(flt(nz(d), 'band', [lo, hi]), .06, .06); return x * g
def crowdnoise(d):                                                                                                 # a hall full of people, no words
    t = T(d); x = np.zeros(len(t))
    for k in range(14): f = rng.uniform(260, 900); x += flt(nz(d), 'band', [f, f * 1.35]) * np.maximum(0, np.sin(2 * np.pi * rng.uniform(1.6, 3.6) * t + rng.random() * 6)) ** 2
    return fade(x, .15, .25) * .10
def hum(d, f=100): t = T(d); return fade(sum(np.sin(2 * np.pi * f * k * t + k) / k ** 1.5 for k in (1, 2, 3, 5)), .05, .05) * .05
bed0, clin, life, stage = L[4] - .12, L[6] - .12, L[13] - .15, L[17] - .12
for a_, b_ in ((0, bed0), (L[5] - .12, clin)): put(fx, air(b_ - a_, 120, 700, .05), a_, 1); [put(fx, flt(tick(i % 2), 'low', 2500), x, .07, -.6) for i, x in enumerate(np.arange(a_ + .2, b_ - .1, .5))]      # the living room and its clock
for a_, b_ in ((bed0, L[5] - .12), (meas, L[11] - .12)): put(fx, air(b_ - a_, 90, 420, .05), a_, 1); put(fx, fade(cricket(b_ - a_), .05, .05), a_, .55, .6)                                                           # night behind the window
for a_, b_ in ((clin, meas), (L[11] - .12, life)): put(fx, air(b_ - a_, 200, 1100, .035), a_, 1); put(fx, hum(b_ - a_), a_, .35, .3)                                                                                # the clinic: air and a lamp
put(fx, air(stage - life, 150, 900, .045), life, 1); put(fx, crowdnoise(L[18] - stage), stage, 1.0); put(fx, air(DUR - L[18], 110, 500, .05), L[18], 1)
steps(L[13] + .05, L[13] + 1.0, 3, .5, .8, .4); put(fx, rustle(.35, 700, 3500), L[13] + 1.05, .3, .4)                                                                                                              # he walks up, the shirt moves
exec('\n'.join(src[m0:]))
