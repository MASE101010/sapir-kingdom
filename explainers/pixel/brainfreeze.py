# "כאב ראש מגלידה": brain freeze. Usage: python3 brainfreeze.py OUTDIR [--frames ...] [--scale 8] [--safe]
import sys, math, random
import numpy as np
from px4 import Overlay, zoom, ease
import kit, headsec as hs
from kit import W, H, hexa

OUT, ONLY, S = kit.args()
R = random.Random(4)
T_IN, T_FIX, T_END, DUR = 4.0, 22.0, 29.6, 33.0
VES = [(184, 480), (178, 380), (160, 312), (124, 284), (92, 262), (84, 200), (100, 140)]     # the artery that feeds the palate and the front of the head
NRV = [(112, 288), (150, 268), (180, 244), (186, 214)]                                          # the nerve from the palate to the brain
FNR = [(96, 150), (130, 190), (166, 214), (186, 214)]                                           # the same nerve's branch from the forehead
def cone(p, x, y, bitten=0.0):
    c = p.poly([(x - 2, y + 4), (x - 44, y - 10), (x - 44, y + 18)], 0); p.paint(c, ['#8a5a22', '#b98236', '#deaa58'], np.clip(.5 + .3 * np.sin((hs.X + hs.Y) / 3), 0, 1), outline='self')
    for (dx, dy, r, ramp) in ((6, 4, 15, ['#c85a8a', '#f08ab2', '#ffc0d6']), (20, -4, 13, ['#d8c8a0', '#f4e8c4', '#fffbe8'])):
        m = p.ell(x + dx - 6, y + dy, r, r)
        if bitten: m &= ~p.ell(x + 22, y - 2, 13, 13)
        p.paint(m, ramp, p.volume(m, R=8), outline='self')
def scene(t, ice=0.0, cold=0.0, vr=1.0, fire=0.0, pain=0.0, tongue=0.0, show=True):
    """ice: the ice cream's way into the mouth 0..1; cold: how chilled the palate is; vr: the artery's width (1 normal)"""
    p = hs.head(jaw=.45 * min(1, ice * 3) * (1 - tongue), tongue_up=tongue)
    if show:
        w = 4.2 * vr
        hs.path(p, VES, w, kit.VES, .6)
        for k in range(6):
            u = (t * .5 + k / 6) % 1; i = min(5, int(u * 6)); f = u * 6 - i
            p.img[p.ell(VES[i][0] + (VES[i + 1][0] - VES[i][0]) * f, VES[i][1] + (VES[i + 1][1] - VES[i][1]) * f, max(1.6, w * .6), max(1.6, w * .6))] = (255, 150, 140)
        hs.path(p, NRV, 2.6, kit.NERVE); hs.path(p, FNR, 2.6, kit.NERVE)
        if fire > 0: hs.pulses(p, NRV, t, 3, 1.4 + fire)
    if cold > 0:                                                           # the chill spreading through the palate
        m = (np.hypot(hs.X - 108, (hs.Y - 292) * 1.6) < 12 + 30 * cold) & p.masks['hd'] & ~p.masks['air']
        p.img[m] = (p.img[m] * (1 - .55 * cold) + np.array([120, 200, 255]) * .55 * cold).astype(np.uint8)
    if 0 < ice < 1: cone(p, -20 + 74 * min(1, ice * 1.6), 318)
    elif ice >= 1 and tongue == 0:
        m = p.ell(104, 308, 15, 9) & p.masks['mouth']; p.paint(m, ['#c85a8a', '#f08ab2', '#ffc0d6'], .7, outline='self')
    if pain > 0:                                                           # where it hurts: the forehead
        rs = random.Random(int(t * 12))
        for k in range(8):
            an = math.pi * (.55 + k * .12); r0 = 16 + 10 * (1 - pain); c = (84, 146)
            for q in range(0, 12, 2):
                x, y = int(c[0] + (r0 + q) * math.cos(an)) // 2 * 2, int(c[1] - (r0 + q) * math.sin(an)) // 2 * 2
                if 0 < x < W - 2 and 0 < y < H - 2: p.img[y:y + 2, x:x + 2] = (255, 90, 80) if (k + int(t * 8)) % 2 else (255, 220, 90)
        m = (np.hypot(hs.X - 96, hs.Y - 150) < 26) & p.masks['br']; p.img[m] = (p.img[m] * .5 + np.array([255, 70, 60]) * .5).astype(np.uint8)
    return kit.big(p.img)
def frame_(t):
    if t < T_IN:
        ice = ease(t / 1.4); pain = ease((t - 2.0) / .4)
        img = scene(t, ice, ease((t - 1.4) / .6), 1, 0, pain, show=False)
        if 2.0 < t < 2.5: img = np.roll(img, R.choice([-2, 2]), 1)
        o = Overlay(img, S)
        if t < 3.6: o.title(300, 'כאב ראש מגלידה?', 'זה מה שקורה', size=72)
        return o
    if t < T_FIX:
        s = t - T_IN
        cold = ease((s - 3.0) / 1.2) * (1 - ease((s - 9.5) / 2)); vr = 1 - .6 * ease((s - 4.2) / 1.2) + 1.25 * ease((s - 7.4) / .8)
        fire = ease((s - 8.0) / .5); pain = ease((s - 11.5) / .6)
        img = scene(t, 1, cold, vr, fire, pain)
        o = Overlay(img, S); o.hud('בתוך הראש' if s < 3 else 'הילוך איטי', 'play')
        o.label(112, 294, 20, 392 - 60, 'החך', None, ease((s - .3) / .5) * (s < 2.8), side='l')
        o.label(170, 340, 214, 392 - 60, 'עורק', None, ease((s - 1.0) / .5) * (s < 2.8))
        o.label(160, 262, 214, 114, 'עצב', None, ease((s - 1.7) / .5) * (s < 2.8))
        o.label(106, 300, 20, 392 - 60, 'הקור פוגע בחך', 'והעורק מתכווץ', ease((s - 3.2) / .5) * (s < 7.2), side='l')
        o.label(170, 340, 214, 392 - 60, 'ואז מתרחב בבת אחת', 'כדי לחמם מהר', ease((s - 7.5) / .4) * (s < 11.2))
        o.label(160, 262, 214, 114, 'העצב צועק "כאב!"', None, ease((s - 8.4) / .4) * (s < 11.2))
        o.label(92, 150, 20, 392 - 60, 'המוח מתבלבל', 'ומרגיש את הכאב במצח', ease((s - 11.8) / .5), side='l')
        return o
    if t < T_END:
        s = t - T_FIX; tg = ease((s - .8) / .8)
        img = scene(t, 1, 0, 2.25 - 1.25 * ease((s - 1.6) / 2.4), 1 - ease((s - 1.6) / 2), 1 - ease((s - 2.0) / 2), tongue=tg)
        o = Overlay(img, S); o.hud('הטריק', 'play', bar=ease((s - .8) / 4))
        o.label(110, 304, 20, 392 - 60, 'לוחצים את הלשון לחך', 'זה מחמם אותו והכאב חולף', ease((s - 1.0) / .5), side='l')
        return o
    return kit.endcard(END0, t - T_END, 'שלחו למי שאוכל', 'גלידה מהר מדי', S)
END0 = scene(0, 1, 0, 1, 0, 0)
sy = kit.music(DUR, T_END, 3, lambda t0: t0 < 2 or T_FIX < t0 < T_END)
sy.sweep(1.4, .6, 1800, 2600, .04, .2); sy.thump(2.0, .4, 150)
for k in range(10): sy.note(1700, 2.0 + k * .1, .04, .04, dec=30)
sy.sweep(T_IN + 4.2, 1.2, 500, 200, .04, .3); sy.sweep(T_IN + 7.4, .8, 200, 900, .06, .3)
for k in range(30): sy.note(1600, T_IN + 8.0 + k * .12, .04, .03, dec=30)
sy.thump(T_IN + 11.5, .4, 150)
for k, f in enumerate([1046, 1318, 1568]): sy.note(f, T_FIX + 4.6 + k * .08, .3, .05)
kit.run('brainfreeze', frame_, DUR, sy, 'b')
