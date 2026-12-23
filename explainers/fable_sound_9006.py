"""The crabs in the bucket: music and effects, with the instruments of fable_sound.py: python3 explainers/fable_sound_9006.py
A ukulele-like harp for the beach, a slower one at night, waves, claws that knock on the bucket, a thud for every fall."""
import sys
src = open('explainers/fable_sound.py').read().split('\n'); a = next(i for i, l in enumerate(src) if l.startswith('Am, F, C')); e0 = next(i for i, l in enumerate(src) if l.startswith('# ---- effects')); m0 = next(i for i, l in enumerate(src) if l.startswith('# ---- a small room'))
sys.argv = ['x', '9006']; exec('\n'.join(src[:a + 1])); exec('\n'.join(l for l in src[e0:m0] if l.startswith(('def ', 'nz', '    ')) or l.startswith('def')))
WL = V['lines']; w = lambda i, k: WL[i]['words'][k]['s']
def pluck(t, ch, g=1):                                          # a small strum, down then up
    for j, m in enumerate(ch): put(mus, harp(m + 12, 1.3, .75), t + j * .018, .2 * g, (j - 1) * .3)
def uke(t0, t1, seq, g=1, beat=.5):
    n = max(1, round((t1 - t0) / beat)); b = (t1 - t0) / n; bars = max(1, n // 4)
    for i in range(n):
        ch = seq[(i // 4) % len(seq)]; t = t0 + i * b
        if i % 4 == 0: put(mus, harp(ch[0] - 12, 2.2, .3), t, .34 * g); addpad([ch[0] - 12] + list(ch), t - .2, b * 4 + .8, .7 * g)
        if i % 2 == 0: pluck(t, ch, g)
        else: pluck(t, ch[::-1], .6 * g); pluck(t + b / 2, ch, .45 * g)
night, wake, sea, tiny, moral, go, end = L[10] - .2, L[13] - .2, w(13, 2) - .3, L[14] - .2, L[15] - .2, W(16, 'פשוט'), L[17] - .2
grab, pull, land = W(5, 'תפס', .12), W(7, 'משך'), W(7, 'למטה', .25)
uke(0, L[2] - .1, [C, Am], .95); uke(L[2] - .1, L[4] - .15, [F, C, G], .9); uke(L[4] - .15, grab, [C, F, G], 1.0, .42)
addpad((45, 52, 57), grab, pull - grab + .3, 1.3); [put(mus, harp(m, 2, .4), grab + .3 + i * .62, .22) for i, m in enumerate((69, 65, 64, 60, 57, 60, 57))]; addpad((41, 45, 48), pull, L[8] - pull, 1.0)
uke(L[8] - .1, E[8], [Am, F], .85, .42); uke(L[9] - .1, E[9] + .1, [Am, E7], .9, .38)
chords(night, L[11] - .1, [Am, F], g=.75, step=5); chords(L[11] - .1, L[12] - .1, [Dm, Am, F], g=.8); chords(L[12] - .1, wake, [F, G], 'high', .95)
uke(wake, sea, [C], .8); uke(sea, tiny, [F], 1.15, .42); [put(mus, bell(m, 1.6), sea + .25 + i * .09, .16) for i, m in enumerate((84, 88, 91, 96))]
addpad((48, 55, 60), tiny, 3.2, 1.1); chords(tiny + .4, moral, [C, G], g=.75); chords(moral, go - .1, [Am, F, C, E7], g=.85); chords(go - .1, end, [F, G], 'high', 1.0); uke(end, DUR - .9, [C, F], 1.0, .46); [put(mus, harp(m, 1.2), DUR - .95 + i * .06, .24) for i, m in enumerate((48, 60, 64, 67, 72))]
def wave(d=4.2): t = T(d); return flt(nz(d), 'band', [250, 2600]) * np.sin(np.pi * t / d) ** 3 * .5
t = 0
while t < DUR - 1: put(fx, wave(), t, .10 if not night < t < wake else .07, rng.uniform(-.5, .5)); t += 3.1
def tick(f=900): t = T(.07); return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 2.3 * t)) * np.exp(-t * 70) * .5 + flt(nz(.07), 'high', 2000) * np.exp(-t * 120) * .2
def climb(t0, t1, n, g=.5): [put(fx, tick(760 + 70 * (i % 3)), t0 + (t1 - t0) * (i + .7) / n, g, -.4) for i in range(n)]
def slide(d): t = T(d); return np.sin(2 * np.pi * np.cumsum(620 - 380 * t / d) / SR) * np.sin(np.pi * np.minimum(1, t / d)) ** .5 * .16 + flt(nz(d), 'band', [900, 4000]) * .12
def knock(): t = T(.5); return (np.sin(2 * np.pi * 96 * t) * np.exp(-t * 13) + .4 * np.sin(2 * np.pi * 231 * t) * np.exp(-t * 18)) * .9
def giggle(t0, t1, p): [put(fx, np.sin(2 * np.pi * np.cumsum((p + 160 * np.sin(np.pi * T(.09) / .09))) / SR) * np.sin(np.pi * T(.09) / .09) * .12, x, .8, q) for x, q in zip(np.arange(t0, t1, .16), np.tile((-.3, .3, .1), 40))]
def snore(): t = T(1.1); return flt(nz(1.1), 'band', [120, 700]) * np.sin(np.pi * t / 1.1) ** 2 * (.6 + .4 * np.sin(2 * np.pi * 26 * t)) * .5
put(fx, whoosh(2.2, 250, 1200), .4, .25); [put(fx, tick(700 + 90 * (i % 4)), W(0, 'מלא') + i * .11, .28, rng.uniform(-.5, .5)) for i in range(16)]
put(fx, bell(88, 1.4), W(2, 'הרים'), .16); [put(fx, bell(m, 1.6), W(2, 'וראה') + i * .1, .12, .2) for i, m in enumerate((79, 84, 88))]; giggle(W(3, 'וכולם'), E[3] + .2, 520); giggle(W(3, 'וכולם') + .07, E[3] + .15, 760)
climb(L[4] + .1, W(5, 'למעלה', -.05), 14); climb(L[5] - .3, grab, 6, .3); put(fx, whoosh(.25, 900, 5000), grab - .18, .7, -.2); put(fx, pluck_out(), grab, .6, -.2); put(fx, slide(land - pull), pull, .9, -.2); put(fx, knock(), land, 1.0, -.2)
two, l1, al, l2 = W(8, 'משכו'), E[8] + .02, W(9, 'משכו'), E[9] + .1
climb(L[8] - .1, two - .1, 10); [put(fx, pluck_out(), two + i * .16, .5) for i in range(2)]; put(fx, slide(l1 - two - .3), two + .3, .8); put(fx, knock(), l1, .9)
climb(L[9], al - .05, 10); [put(fx, pluck_out(), al - .2 + i * .15, .45, (i - 2) * .2) for i in range(4)]; put(fx, slide(l2 - al - .5), al + .5, .9); [put(fx, knock(), l2 + i * .07, .85 - .2 * i, (i - 1) * .4) for i in range(3)]
put(fx, fade(cricket(wake - night)), night, .55, .4); [put(fx, snore(), night + .9 + i * 2.4, .28, (.4, -.1, .3)[i % 3]) for i in range(int((wake - night - 1.5) / 2.4) + 1)]
can2 = [x for x in WL[11]['words'] if 'יכול' in x['d']][-1]['s']; [put(fx, bell(m, 1.8), can2 - .1 + i * .08, .16) for i, m in enumerate((76, 81, 84, 88))]; climb(w(12, 6) - .1, E[12] + .5, 12, .24)
put(fx, whoosh(.3, 700, 3000), W(13, 'התעוררו', .3), .35); put(fx, splash(1.3), sea + .55, 1.0, .1); put(fx, splash(.7), sea + 1.0, .4, -.3)
put(fx, bell(91, 1.2), W(14, 'הסתכל'), .14); put(fx, pluck_out(), W(14, 'רגע', -.08), .35); put(fx, whoosh(.3, 900, 4000), W(14, 'לצאת', .2), .3)
climb(L[15] + .2, W(15, 'שימשכו'), 7, .35); put(fx, pluck_out(), W(15, 'שימשכו'), .45, -.2); climb(go, E[16] + .2, 8, .4); [put(fx, bell(m, 1.8), E[16] - .1 + i * .09, .15) for i, m in enumerate((72, 76, 79, 84, 88))]; put(fx, splash(.8), end + .1, .5)
exec('\n'.join(src[m0:]))
