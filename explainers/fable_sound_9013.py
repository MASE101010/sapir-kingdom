"""The pupil who ate first: music and effects: python3 explainers/fable_sound_9013.py
Every place has its own air: a fire and a simmering pot, wind in the desert, birds in the yard, a quiet party, a ward at night with its monitor. The music doubts him, then hears him out."""
import sys, math
src = open('explainers/fable_sound.py').read().split('\n'); a = next(i for i, l in enumerate(src) if l.startswith('Am, F, C')); e0 = next(i for i, l in enumerate(src) if l.startswith('# ---- effects')); m0 = next(i for i, l in enumerate(src) if l.startswith('# ---- a small room'))
sys.argv = ['x', '9013']; exec('\n'.join(src[:a + 1]))
exec('\n'.join(l for l in src[e0:m0] if l.startswith(('def ', 'nz', '    '))))
word = lambda i, k, n=0: [x['s'] for x in LN[i]['words'] if k in x['d']][n]
box = lambda notes, t0, dt, g=.16: [put(mus, bell(m, 1.7), t0 + i * dt, g, (i % 2 - .5) * .5) for i, m in enumerate(notes) if m]
def rustle(d=.6, lo=900, hi=5000): t = T(d); return flt(nz(d), 'band', [lo, hi]) * np.sin(np.pi * t / d) ** 2 * (.7 + .3 * np.sin(2 * np.pi * 9 * t)) * .35          # cloth
def grains(d=.45, n=70):                                                                        # a hand in cooked rice: many tiny soft touches
    x = np.zeros(int(d * SR))
    for q in rng.beta(2, 2.5, n) * (d - .03): c = flt(nz(.02), 'band', [1400, 6500]) * np.exp(-T(.02) * 260); i = int(q * SR); x[i:i + len(c)] += c * rng.uniform(.2, 1)
    return x * .7
def scrape(d=.9): t = T(d); return flt(nz(d), 'band', [350, 1900]) * np.sin(np.pi * t / d) ** 1.5 * (.75 + .25 * np.sin(2 * np.pi * 7 * t)) * .25         # the spoon goes round
def bubbles(d, rate=7):
    x = np.zeros(int(d * SR))
    for q in rng.uniform(0, max(.01, d - .09), int(d * rate)): t = T(.07); f = rng.uniform(180, 420); c = np.sin(2 * np.pi * (f * t + 1800 * t * t)) * np.exp(-t * 55) * rng.uniform(.3, 1); i = int(q * SR); x[i:i + len(c)] += c
    return x * .25
def bird(k=0):
    t = T(.16); f = 3100 + 500 * k + 900 * np.sin(2 * np.pi * (6 + k) * t); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / .16) ** 2 * .12
def birds(t0, t1, g=.5):
    t = t0 + .2
    while t < t1 - .7: k = int(rng.integers(0, 3)); p = rng.uniform(-.7, .7); [put(fx, bird(k), t + j * .19, g * (1 - .2 * j), p) for j in range(int(rng.integers(2, 4)))]; t += rng.uniform(.9, 1.7)
def beep(): t = T(.11); return (np.sin(2 * np.pi * 880 * t) + .25 * np.sin(2 * np.pi * 1760 * t)) * np.minimum(1, t / .006) * np.minimum(1, (.11 - t) / .03) * .25
def chew(): t = T(.10); return flt(nz(.10), 'band', [250, 1600]) * np.sin(np.pi * t / .10) ** 2 * .35
def heart(t, g=.5): put(fx, thud(54), t, g); put(fx, thud(48), t + .21, g * .7)
def air(d, lo, hi, g): return fade(flt(nz(d), 'band', [lo, hi]), .06, .06) * g
def wind(d): t = T(d); return fade(flt(nz(d), 'band', [180, 900]) * (.55 + .45 * np.sin(2 * np.pi * .33 * t + 1)) + .25 * flt(nz(d), 'band', [900, 2600]) * (.5 + .5 * np.sin(2 * np.pi * .21 * t)), .12, .12)
def dark(t0, t1, ms, g=1.1, cut=420): addpad(ms, t0, t1 - t0 + .3, g, cut)
def warm(t0, t1, ms, g=1., cut=900): addpad(ms, t0 - .1, t1 - t0 + .4, g, cut)
def line(ms, t0, dt, g=.22): [put(mus, harp(m, 2.2), t0 + i * dt, g, (i % 3 - 1) * .25) for i, m in enumerate(ms) if m]
# the cuts, as in shots9013.py
c_see, c_close, c_call, c_sneak = word(0, 'גונב') - .35, word(1, 'מורה') - .1, word(2, 'וקרא') - .15, word(4, 'וראה') - .15; c_layer, c_hold, c_clean, c_sh = word(6, 'להוריד') - .1, word(7, 'אבל') - .1, word(8, 'כדי') - .1, word(9, 'ראיתי') - .1; c_sure, c_near, c_ash = word(11, 'בטוח') - .1, word(12, 'עם') - .1, word(13, 'את', 1) - .1; K = [l - .1 for l in L]
# ---- music
dark(0, c_see, (45, 52, 53), 1.0, 620); line((57, 60, 59, 52), .25, .55, .20); put(mus, harp(33, 2.6, .3), c_see, .6); dark(c_see, K[1], (41, 47, 53), 1.3, 560)
chords(K[1], c_close, [Am, Em], g=.8); chords(c_close, K[2], [F, E7], g=.8)
chords(K[2], c_call, [C, F], g=.95); chords(c_call, K[3], [G, C], 'high', .8)
warm(K[3], K[4], (57, 60, 64), .9); line((64, None, 60), K[3] + .15, .35, .18)
dark(K[4], c_sneak, (45, 51, 57), 1.0, 620); line((45, 46, 45, 46), K[4] + .1, .28, .24); dark(c_sneak, K[5], (44, 50, 53), 1.25, 520); put(mus, harp(32, 2.6, .3), c_sneak, .55); line((56, None, 57, None, 53), c_sneak + 1.5, .32, .16)
warm(K[5], K[6], (53, 57, 60), .9, 760); line((69, 65, 64, 60, 65, 64, 60, 57), K[5] + .4, .58, .17)
chords(K[6], c_layer, [Dm, Am], g=.75); warm(c_layer, K[7], (52, 56, 59), .9, 700); box((76, 74, 71), c_layer + .3, .5, .10)
q = K[7]; dark(q, c_hold, (45, 52, 57), .9, 700); box((88, 86, 83, 81, 79, 76, 74), q + .15, .17, .10); chords(c_hold, K[8], [F, Dm, Am], g=.8)
chords(K[8], c_clean, [F, G], g=.9); chords(c_clean, K[9], [C, G, C], 'high', 1.0); box((84, 88, 91, 96), c_clean + .15, .16, .12)
put(mus, harp(45, 3.0, .3), K[9] + .05, .5); warm(c_sh, K[10], (48, 55, 60), .9, 760); line((64, 67, 72, 71, 67, 64, 65, 64), c_sh + .25, .55, .20)
dark(K[10], K[11], (45, 52, 57), 1.0, 640); line((57, 60, 64, 60, 56, 59, 64), K[10] + .1, .6, .18)
box((79, 79, 81, 79, 84, 83), K[11] + .1, .36, .13); warm(K[11], c_sure, (48, 55, 64), .6, 900); dark(c_sure, K[12], (44, 50, 56), 1.1, 620); put(mus, harp(32, 1.8, .4), c_sure + .05, .45)
warm(K[12], K[13], (45, 52, 60), 1.0, 620); line((69, None, 64, None, 60, None, 59), K[12] + .2, .44, .22)
dark(K[13], c_ash, (44, 50, 53), 1.1, 560); put(mus, harp(32, 2.4, .3), K[13], .45); put(mus, harp(41, 3, .3), c_ash, .5); warm(c_ash, K[14], (53, 57, 60), 1.0, 620); box((88, 84, 81), c_ash + .4, .5, .10)
chords(K[14], K[15], [F, G], g=.95); chords(K[15], DUR - 1.1, [C], 'high', 1.0); addpad((48, 55, 60, 64), DUR - 1.6, 1.6, 1.1); [put(mus, harp(m, 1.5), DUR - 1.2 + i * .07, .26) for i, m in enumerate((48, 55, 60, 64, 67, 72))]; box((84, 88, 91), DUR - 1.05, .1, .13)
# ---- effects: what the hands do
def eat(t0, g=1., end=99):                                                                       # the hand leaves the rice at t0 (eater() in shots9013.py)
    put(fx, grains(.5), t0 - .25, .8 * g); put(fx, rustle(.5), t0 + .1, .22 * g)
    for j in range(3):
        if t0 + 1.35 + j * .42 < end - .1: put(fx, chew(), t0 + 1.35 + j * .42, .35 * g)
eat(.55, 1., c_see); put(fx, rustle(.35), 1.0, .2, .4); heart(c_see + .1, .5); heart(c_see + .85, .45)
steps(K[1] + .1, K[2] - .1, 12, .34, -.4, .4); [put(fx, rustle(.3, 600, 3000), x, .16, p) for x, p in zip(np.arange(K[1] + .3, K[2] - .3, .75), (-.4, .2, -.1, .4, .1, -.3, .2))]
for i, x in enumerate(np.arange(K[2] + .05, c_call - .6, 1.19)): put(fx, scrape(1.1), x, .55, (-1) ** i * .2)
put(fx, rustle(.5), c_call + .1, .35, -.2); steps(c_call + .4, K[3] - .35, 6, .45, .5, .2)
steps(K[4] + .0, K[4] + .7, 3, .4, .6, .3); put(fx, rustle(.4), K[4] + .2, .22, .3); eat(c_sneak + 1.25, .9, K[5]); [heart(x, .32) for x in (c_sneak + .1, c_sneak + .9)]
put(fx, rustle(.5), word(5, 'את') - .1, .25, .2); put(fx, rustle(.4), word(6, 'אני', 1) - .1, .22); put(fx, grains(.5, 50), c_layer + .55, .6)
for x in rng.uniform(K[7] - .1, K[7] + 1.3, 60): put(fx, flt(nz(.03), 'band', [2500, 8000]) * np.exp(-T(.03) * 160), x, rng.uniform(.05, .16), rng.uniform(-.5, .5))
put(fx, whoosh(1.3, 200, 900), K[7] - .1, .18); put(fx, rustle(.6), c_hold - .05, .28); put(fx, grains(.3, 25), c_hold + .1, .35); eat(K[8] + .25, 1., c_clean)
[put(fx, rustle(.3), c_clean + .9 + .2 * i, .14, p) for i, p in enumerate((-.4, 0, .4))]
put(fx, rustle(.7), c_sh + .1, .32, .2); put(fx, thud(120), c_sh + 1.5, .22, .1); eat(K[10] + 1.3, .6, K[11])
put(fx, rustle(.35), c_sure + .1, .25); put(fx, rustle(.35), c_sure + 1.3, .18); put(fx, rustle(.5, 500, 2600), K[12] + .4, .2, .2)
put(fx, grains(.6, 40), K[13] + .2, .4); heart(c_ash + .15, .3); put(fx, rustle(.7), K[14] + .1, .30, .2); put(fx, thud(120), K[14] + 1.35, .22, .2)
# ---- the air of every place, changing on the cut
def kitchen(a_, b_, g=1., pot=True): d = b_ - a_; put(fx, air(d, 110, 600, .045), a_, g); put(fx, fade(fire(d), .05, .05), a_, .50 * g, -.15); pot and put(fx, fade(bubbles(d), .05, .05), a_, .30 * g, .1)
def fire(d): x = flt(nz(d), 'low', 220) * .08; [x.__setitem__(slice(int(q * SR), int(q * SR) + 200), x[int(q * SR):int(q * SR) + 200] + rng.standard_normal(200) * np.exp(-np.arange(200) / 40) * .3) for q in rng.uniform(.1, max(.2, d - .1), int(d * 5))]; return x
def yard(a_, b_): put(fx, air(b_ - a_, 200, 1400, .035), a_, 1); birds(a_, b_)
for p in ((0, K[1]), (K[2], K[3]), (K[4], K[7]), (K[7], c_clean), (K[9], K[11]), (K[13], K[14])): kitchen(*p)
put(fx, wind(K[2] - K[1]), K[1], .22); yard(K[3], K[4]); yard(c_clean, K[9]); yard(K[15], DUR - .5)
put(fx, air(K[12] - K[11], 150, 900, .04), K[11], 1)
for a_, b_ in ((K[12], K[13]), (K[14], K[15])):
    put(fx, air(b_ - a_, 90, 700, .045), a_, 1); t = T(b_ - a_); put(fx, fade(sum(np.sin(2 * np.pi * 100 * k * t) / k ** 1.6 for k in (1, 2, 3)), .05, .05) * .03, a_, .5)
    u = np.arange(a_, b_ - .12, .005); p_ = (u * .55) % 1; r_ = (2.6 * (p_ - .5)) % 1; hit_ = [u[i] for i in range(1, len(u)) if r_[i - 1] < .40 <= r_[i] and r_[i] - r_[i - 1] < .2]; [put(fx, beep(), x, .22, .35) for x in hit_]
s_ = np.percentile(np.abs(fx), 99.7); fx = np.tanh(fx / s_) * s_                                       # no single crackle or touch jumps out
exec('\n'.join(src[m0:]))
