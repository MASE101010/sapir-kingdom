# "שיהוק: מה קופץ שם בפנים": hiccups. One view of the chest, seen through the body, drawn in flat layers on the big-pixel grid.
# Usage: python3 hiccup.py OUTDIR [--frames t1,t2,...] [--scale 8] [--safe]
import sys, math, random
import numpy as np
from px3 import Px
from px4 import Overlay, zoom, ease, SAFE
import kit
from kit import W, H, hexa

OUT, ONLY, S = kit.args()
R = random.Random(5)
T_IN, T_SLOW, T_WHY, T_TIP, T_END, DUR = 4.0, 9.0, 17.0, 24.0, 29.6, 33.0
BODY = ['#141c2c', '#1e2a40', '#2a3a56', '#3a4e70']
LUNG = ['#8a3a52', '#b8566c', '#d87a8a', '#eea0a8', '#f8c4c6']
TUBE = ['#5a7a9a', '#86a8c4', '#b4d0e2', '#dcecf4']
p0 = Px(W, H); X, Y = p0.xx.astype(np.float32), p0.yy.astype(np.float32)
def tex(ramp, step, seed, soft=3.5):
    p = Px(W, H); kit.cells(p, np.ones((H, W), bool), step, ramp, random.Random(seed), soft=soft); return p.img.copy()
T_LUNG = tex(LUNG, 9, 4, 3.0)
HICS = [.8, 2.0, 3.2]
def pulse(t, t0, up=.07, hold=.16, down=.45):
    s = t - t0
    return 0.0 if s < 0 else min(1, s / up) if s < up + hold else max(0, 1 - (s - up - hold) / down)
def chest(t, c=0.0, shut=0.0, fire=0.0, gas=0.0, air=0.0, hold=0.0):
    """c: how far the diaphragm has snapped down 0..1; shut: the vocal cords 0 open .. 1 closed; gas: a swollen stomach"""
    p = Px(W, H); p.img[:] = kit.BG
    jy = -3 * c * (1 - hold)                                              # the whole body jolts
    def P(x, y): return (x, y + jy)
    body = p.poly([P(108, 60), P(162, 60), P(164, 128), P(196, 146), P(246, 168), P(262, 210), P(262, 500), P(8, 500), P(8, 210), P(24, 168), P(74, 146), P(106, 128)], 3)
    p.paint(body, BODY, np.clip(.35 + .3 * (1 - np.abs(X - 135) / 135) + .1 * np.sin(Y / 40), 0, 1), outline='self')
    for k in range(6):                                                    # a hint of ribs
        yy = 196 + k * 26 + jy
        for sgn in (-1, 1):
            m = body & (np.abs(Y - yy - 16 * ((X - 135) / 110) ** 2) < 1.6) & ((X - 135) * sgn > 22) & ((X - 135) * sgn < 112 - k * 2); p.img[m] = hexa(BODY)[3]
    dy = 26 * c + 14 * hold                                               # the dome drops, the lungs follow
    dome = lambda x: 348 + jy + dy - (40 - 30 * c - 14 * hold) * np.cos(np.clip((x - 135) / 118, -1, 1) * math.pi / 2) ** 1.2
    for sgn, cx in ((-1, 84), (1, 186)):
        lung = p.poly([P(cx - 4 * sgn, 178), P(cx + 30 * sgn, 196), P(cx + 46 * sgn, 250), P(cx + 48 * sgn, 318 + dy), P(cx + 10 * sgn, 338 + dy), P(cx - 34 * sgn, 322 + dy), P(cx - 38 * sgn, 240), P(cx - 26 * sgn, 196)], 3)
        lung &= Y < dome(X) - 3
        p.img[lung] = T_LUNG[lung]; sh = lung & ~np.roll(lung, (-4, 6), (0, 1)); p.img[sh] = (p.img[sh] * .72).astype(np.uint8)
        edge = lung & ~(np.roll(lung, 2, 0) & np.roll(lung, -2, 0) & np.roll(lung, 2, 1) & np.roll(lung, -2, 1)); p.img[edge] = hexa(LUNG)[0]
    m = p.capsule(135, 100 + jy, 135, 196 + jy, 9); p.paint(m, TUBE, np.clip(.5 + .4 * np.sin(Y / 4), 0, 1), outline='self')   # windpipe with its rings
    for sgn in (-1, 1):
        m = p.capsule(135, 194 + jy, 135 + 34 * sgn, 226 + jy, 7, 5); p.paint(m, TUBE, .6, outline='self')
    box = p.poly([P(118, 82), P(152, 82), P(156, 112), P(114, 112)], 2); p.paint(box, TUBE, .75, outline='self')            # the voice box, cut open
    gap = 8 * (1 - shut)
    for sgn in (-1, 1):
        m = p.poly([P(135 + sgn * 17, 88), P(135 + sgn * (gap / 2), 96), P(135 + sgn * (gap / 2), 100), P(135 + sgn * 17, 108)], 0); p.paint(m, ['#b8405a', '#e8708a', '#ffa8b8'], .6, outline='self')
    band = body & (np.abs(Y - dome(X)) < 6) & (np.abs(X - 135) < 122)
    p.paint(band, kit.MUS, np.clip(.55 + .3 * np.sin(X / 5) + .3 * c, 0, 1), outline='self')                                 # the diaphragm
    st = p.ell(176, 392 + jy + dy * .6, 40 + 9 * gas, 26 + 8 * gas, -.3); st &= Y > dome(X) + 7
    p.paint(st, ['#7a5a2a', '#a8823c', '#d0aa58', '#ecd088'], p.volume(st, R=14), outline='self')                            # stomach
    if gas > 0:
        rs = random.Random(2)
        for k in range(int(22 * gas)):
            bx, by = 176 + rs.uniform(-34, 34), 392 + jy + rs.uniform(-18, 18) - ((t * 20 + k * 7) % 14)
            if 0 < int(by) < H and st[int(by), int(bx)]: p.img[int(by):int(by) + 3, int(bx):int(bx) + 3] = (255, 250, 220)
    nv = [P(148, 116), P(160, 170), P(150, 250), P(156, 322 + dy)]                                                           # the phrenic nerve
    for a, b in zip(nv[:-1], nv[1:]):
        m = p.capsule(*a, *b, 2.6); p.paint(m, kit.NERVE, .6, outline='self')
    if fire > 0:
        for k in range(3):
            u = (t * (1.5 + fire) + k / 3) % 1; i = min(2, int(u * 3)); f = u * 3 - i
            cx, cy = nv[i][0] + (nv[i + 1][0] - nv[i][0]) * f, nv[i][1] + (nv[i + 1][1] - nv[i][1]) * f
            p.img[p.ell(cx, cy, 4.5, 4.5)] = (255, 255, 235)
    if air > 0:                                                           # air rushing down
        for k in range(5):
            yy = 104 + jy + ((t * 160 + k * 18) % 86); p.img[p.ell(135, yy, 2.6, 4)] = (236, 250, 255)
    return np.repeat(np.repeat(p.img[1::2, 1::2], 2, 0), 2, 1), dome(135.0), dy + jy

def hic(o, k, x=186, y=92):
    if k > 0: o.text(x, y - 6 * k, 'היק!', 64 + 20 * k, (255, 208, 70), 'ma', '800', 9)
CUTS = (T_END,)
def frame(t):
    o = frame_(t)
    if '--safe' in sys.argv: o.guides()
    return o
def frame_(t):
    if t < T_SLOW:                                                        # 1. hiccups, then who is who
        c = max(pulse(t, h) for h in HICS + [5.6, 7.6]); shut = max(pulse(t, h + .06, .03, .22, .2) for h in HICS + [5.6, 7.6])
        img, dm, dy = chest(t, c, shut, fire=0, air=0)
        if c > .6: img = np.roll(img, R.choice([-2, 2]), 1)
        o = Overlay(img, S); s = t - T_IN
        if t < T_IN:
            o.title(416 - 100, 'שיהוק?', 'זה מה שקופץ בפנים', size=76)
        else:
            o.hud('בתוך החזה', 'play')
            o.label(196, 262, 214, 428 - 110, 'ריאות', None, ease((s - .2) / .5))
            o.label(60, dm + 20, 20, 300, 'סרעפת', 'השריר של הנשימה', ease((s - 1.0) / .5), side='l')
            o.label(150, 98 + dy, 214, 130, 'מיתרי הקול', None, ease((s - 1.8) / .5))
        hic(o, shut * (t < T_IN))
        return o
    if t < T_WHY:                                                         # 2. one hiccup, slowly
        s = t - T_SLOW
        fire = ease((s - .5) / .5) * (s < 4.4); c = ease((s - 1.2) / 1.0) * (1 - ease((s - 5.6) / 1.4)); shut = ease((s - 3.4) / .12) * (1 - ease((s - 5.6) / .8))
        img, dm, dy = chest(t, c, shut, fire, air=(1.2 < s < 3.4))
        if 3.4 < s < 3.8: img = np.roll(img, R.choice([-3, 3]), 1)
        o = Overlay(img, S); o.hud('הילוך איטי', 'play')
        o.label(60, dm + 20, 20, 300, 'הסרעפת נמשכת למטה', 'ואוויר נשאב פנימה', ease((s - 1.2) / .5) * (s < 3.3), side='l')
        o.label(150, 98 + dy, 214, 150, 'מיתרי הקול נטרקים', 'האוויר נעצר בבת אחת', ease((s - 3.6) / .4))
        hic(o, max(0, 1 - abs(s - 3.7) / .7) if s > 3.3 else 0, 70, 104)
        return o
    if t < T_TIP:                                                         # 3. what sets it off
        s = t - T_WHY; hs = [1.6, 3.4, 5.2]
        c = max(pulse(s, h) for h in hs); shut = max(pulse(s, h + .06, .03, .22, .2) for h in hs)
        img, dm, dy = chest(t, c, shut, fire=1, gas=ease(s / 1.2))
        if c > .6: img = np.roll(img, R.choice([-2, 2]), 1)
        o = Overlay(img, S); o.hud('למה זה מתחיל', 'play')
        o.label(196, 392 + dy, 214, 300, 'אכלתם מהר? מוגז?', 'קיבה נפוחה מגרה את העצב', ease((s - .6) / .5))
        hic(o, shut, 70, 104)
        return o
    if t < T_END:                                                         # 4. what sometimes helps
        s = t - T_TIP; hold = ease((s - .8) / 1.0)
        c = pulse(s, .3) * (1 - hold)
        img, dm, dy = chest(t, c, pulse(s, .36, .03, .22, .2), fire=1 - hold, gas=1 - .6 * ease((s - 2) / 3), hold=hold)
        o = Overlay(img, S); o.hud('עוצרים נשימה', 'play', bar=ease((s - .8) / 4.2))
        o.label(60, dm + 20, 20, 300, 'נשימה עמוקה ומחזיקים', 'לפעמים זה מרגיע את העצב', ease((s - 1.2) / .5), side='l')
        return o
    s = t - T_END
    img = (END0 * (1 - .74 * ease(s / .5))).astype(np.uint8)
    o = Overlay(kit.mosaic(img, t, CUTS), S)
    o.title(176, 'שלחו למי שמשהק', 'בלי הפסקה', size=76)
    o.text(W / 2, 246, '@sapirkingdom', 44, (214, 224, 236), 'ma', '500', 5)
    return o
END0 = chest(0)[0]

if ONLY:
    for t in ONLY: frame(t).frame().save(f'{OUT}/h{t}.png')
    sys.exit()
sy = kit.Synth(DUR)
sy.song(T_END, 120, [(55, 'M'), (52, 'm'), (57, 'm'), (50, 'M')], [79, None, 76, 79, 83, None, 81, None, 79, 76, 74, None, 76, 78, 79, None], lambda t0: t0 < T_IN or T_WHY < t0 < T_END)
for t0 in HICS + [5.6, 7.6, T_SLOW + 3.4, T_WHY + 1.6, T_WHY + 3.4, T_WHY + 5.2, T_TIP + .3]:
    sy.sweep(t0, .09, 500, 1500, .12, .3); sy.thump(t0, .25, 140)
sy.sweep(T_SLOW + 1.2, 2.0, 300, 700, .03, .3)
for k, f in enumerate([1046, 1318, 1568]): sy.note(f, T_TIP + 4.6 + k * .08, .3, .05)
for k, f in enumerate([523, 659, 784, 1046]): sy.note(f, T_END + .1 + k * .12, .5, .05, .25)
kit.render(OUT, 'hiccup', frame, DUR, S, sy)
