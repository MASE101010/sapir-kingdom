# "הרגל נרדמה: מה קורה שם": pins and needles. The leg is legs.bed, the nerve and its artery are a layered section.
# Usage: python3 numb.py OUTDIR [--frames t1,t2,...] [--scale 8] [--safe]
import sys, math, random
import numpy as np
from px3 import Px
from px4 import Overlay, zoom, ease, SAFE
import kit, legs
from kit import W, H, hexa

OUT, ONLY, S = kit.args()
R = random.Random(12)
T_IN, T_FREE, T_OUT, T_END, DUR = 4.0, 16.0, 24.0, 29.6, 33.0
p0 = Px(W, H); X, Y = p0.xx.astype(np.float32), p0.yy.astype(np.float32)
def tex(ramp, step, seed, soft=3.5):
    p = Px(W, H); kit.cells(p, np.ones((H, W), bool), step, ramp, random.Random(seed), soft=soft); return p.img.copy()
T_EPI = tex(kit.EPI, 8, 7, 2.6); T_FAT = tex(kit.FAT, 14, 6, 5)
SKINC = ['#5a2014', '#b4502c', '#ec9666', '#f8b080', '#fdd2aa']
def leg(tingle=0.0, wiggle=0.0, tsec=0.0):
    img, c, tip = legs.bed(0, stretch=wiggle)
    if tingle > 0:                                                        # pins and needles: sparks dancing over the foot
        rs = random.Random(int(tsec * 14))
        for k in range(int(170 * tingle)):
            x, y = int(rs.uniform(120, 232)) // 2 * 2, int(rs.uniform(286, 430)) // 2 * 2
            if img[y, x, 0] > 200 and img[y, x, 2] > 90 and img[y, x, 2] < 190:
                img[y:y + 2, x:x + 2] = (255, 255, 255) if k % 3 else (255, 214, 80)
                if k % 4 == 0: img[y - 2:y + 4, x:x + 2] = (255, 244, 180); img[y:y + 2, x - 2:x + 4] = (255, 244, 180)
    return img, tip
def section(t, pr=0.0, burst=0.0):
    """pr: pressure on the spot 0..1; burst: the nerve waking up 0..1"""
    p = Px(W, H); p.img[:] = kit.BG
    sq = np.exp(-((X - 135) / 58) ** 2)                                   # where the weight sits
    top = 118 + 34 * pr * sq
    wt = p.poly([(40, -10), (230, -10), (236, 60 + 34 * pr), (200, 96 + 34 * pr), (135, 108 + 34 * pr), (70, 96 + 34 * pr), (34, 60 + 34 * pr)], 3)   # the other leg pressing down
    p.paint(wt, SKINC[1:], np.clip(.75 - (Y - 34 * pr) / 300 + .1 * np.sin(X / 30), 0, 1), outline='self')
    m = (Y >= top) & (Y < top + 5) & ~wt; p.paint(m, kit.CORN, .6, outline=None)
    m = (Y >= top + 5) & (Y < top + 22) & ~wt; p.img[m] = T_EPI[m]
    m = (Y >= top + 22) & (Y < 392) & ~wt; p.paint(m, kit.DERM, np.clip(.45 + .25 * np.sin(X / 17 + Y / 9) + .1 * np.sin(X / 5 - Y / 13), 0, 1), outline=None)
    m = Y >= 392 + 4 * np.sin(X / 19); p.img[m] = T_FAT[m]
    # the artery: squeezed almost shut under the weight
    ya = 236 + 14 * pr * sq; ra = 13 - 10.5 * pr * sq
    m = np.abs(Y - ya) < ra + 3; p.paint(m, ['#5e0a18', '#93182a', '#c72a3b'], .5, outline=None)
    m = np.abs(Y - ya) < ra; p.paint(m, kit.VES, np.clip(1 - np.abs(Y - ya) / (ra + .1), 0, 1), outline=None)
    flow = 1 - pr
    for k in range(0, W + 20, 16):
        x = (k + t * 46 * flow + (k * 7 % 5)) % (W + 20) - 10
        if pr > .6 and 96 < x < 176: continue
        rr = 13 - 10.5 * pr * math.exp(-((x - 135) / 58) ** 2)
        mm = p.ell(x, 236 + 14 * pr * math.exp(-((x - 135) / 58) ** 2), 5, min(3.6, rr * .7)); p.paint(mm, ['#b51e30', '#f06a6a', '#ff9a90'], .6, outline=None)
    # the nerve: a cable of fibres, pinched too
    yn = 318 + 8 * pr * sq; rn = 17 - 8 * pr * sq
    m = np.abs(Y - yn) < rn; p.paint(m, kit.NERVE, np.clip(.85 - np.abs(Y - yn) / (rn + .1) * .6, 0, 1), outline='self')
    for off in (-.55, 0, .55):
        yy = yn + off * rn; mm = np.abs(Y - yy) < 1.2; p.img[mm & m] = (110, 70, 20)
    grey = pr * sq > .45                                                  # the starved stretch of nerve goes pale and silent
    p.img[m & grey] = (p.img[m & grey] * .55 + np.array([70, 74, 90]) * .45).astype(np.uint8)
    n = 5 if burst == 0 else 5 + int(22 * burst)
    rs = random.Random(int(t * 12)) if burst > 0 else None
    for k in range(n):                                                    # signals travel from the foot (right) toward the brain (left)
        if burst > 0:
            x = rs.uniform(6, 264); off = rs.choice((-.55, 0, .55)); col = (255, 255, 255) if rs.random() < .6 else (255, 120, 90)
        else:
            x = W - ((t * 90 + k * 54) % (W + 20)); off = (-.55, 0, .55)[k % 3]; col = (255, 255, 235)
            if pr > .5 and x < 190: continue                              # nothing gets past the pinch
        yy = 318 + 8 * pr * math.exp(-((x - 135) / 58) ** 2) + off * (17 - 8 * pr * math.exp(-((x - 135) / 58) ** 2))
        p.img[p.ell(x, yy, 4.5 if burst == 0 else 3.5, 2.6)] = col
    return np.repeat(np.repeat(p.img[1::2, 1::2], 2, 0), 2, 1)

def press(o, k):
    if k <= 0: return
    S_, u = o.S, o.u
    for x in (88, 182):
        cx, cy = x * S_, (52 + 6 * math.sin(k * 6)) * S_; pts = [(-5, -16), (5, -16), (5, 2), (12, 2), (0, 18), (-12, 2), (-5, 2)]
        o.d.polygon([(cx + a * S_, cy + b * S_) for a, b in pts], fill=(255, 255, 255), outline=(8, 10, 16), width=max(1, int(4 * u)))
CUTS = (T_IN, T_OUT, T_END)
def frame(t):
    o = frame_(t)
    if '--safe' in sys.argv: o.guides()
    return o
def frame_(t):
    if t < T_IN:
        img, tip = leg(ease((t - .6) / 1.0), 0, t)
        z = 1 + 1.4 * ease((t - 3.0) / .9)
        o = Overlay(kit.mosaic(zoom(img, z, 170, 330), t, CUTS), S)
        if t < 3.3: o.text(64, 322, 'הרגל נרדמה?', 54, (255, 255, 255), 'ma', '800', 8); o.text(64, 340, 'זה מה שקורה שם', 46, (255, 208, 70), 'ma', '800', 8)
        return o
    if t < T_FREE:                                                        # the weight comes down
        s = t - T_IN; pr = ease((s - 3.4) / 2.2)
        img = section(t, pr)
        o = Overlay(kit.mosaic(img, t, CUTS), S); o.hud('בתוך הרגל' if s < 3.2 else 'יושבים על הרגל', 'play')
        press(o, (3.2 < s < 6.4) * s)
        o.label(196, 318, 214, 356 - 4, 'עצב', 'מעביר תחושה אל המוח', ease((s - .3) / .5) * (s < 3.0))
        o.label(70, 236, 214, 176, 'עורק', 'מזין את העצב בחמצן', ease((s - 1.1) / .5) * (s < 3.0))
        o.label(135, 252, 214, 176, 'הלחץ חוסם את הדם', 'וגם מועך את העצב', ease((s - 5.8) / .5) * (s < 8.8))
        o.label(120, 326, 214, 356 - 4, 'האותות נעצרים', 'הרגל כאילו נעלמה', ease((s - 9.0) / .5))
        return o
    if t < T_OUT:                                                         # and lifts
        s = t - T_FREE; pr = 1 - ease((s - .8) / 1.4); burst = ease((s - 2.0) / .8) * (1 - ease((s - 6.4) / 1.4))
        img = section(t, pr, burst)
        if 2.0 < s < 5.5 and int(t * 20) % 3 == 0: img = np.roll(img, R.choice([-2, 2]), 1)
        o = Overlay(kit.mosaic(img, t, CUTS), S); o.hud('קמים', 'play', bar=ease((s - .8) / 6))
        o.label(70, 236, 214, 176, 'הדם חוזר', None, ease((s - 1.0) / .5) * (s < 2.8))
        o.label(150, 318, 214, 356 - 4, 'העצב מתעורר בבלגן', 'יורה אותות לכל הכיוונים', ease((s - 2.4) / .5) * (s < 6.2))
        if s > 6.3: o.title(150, 'זה הנימול', 'והוא חולף תוך דקות', size=76)
        return o
    if t < T_END:
        s = t - T_OUT
        img, tip = leg(1 - ease((s - 1.0) / 3.5), .5 * (.5 + .5 * math.sin(s * 5)) * ease(s / .6), t)
        o = Overlay(kit.mosaic(img, t, CUTS), S)
        o.text(68, 322, 'מזיזים את הרגל', 46, (255, 255, 255), 'ma', '800', 7); o.text(68, 338, 'והתחושה חוזרת', 46, (255, 208, 70), 'ma', '800', 7)
        return o
    s = t - T_END
    img = (LEG0 * (1 - .72 * ease(s / .5))).astype(np.uint8)
    o = Overlay(kit.mosaic(img, t, CUTS), S)
    o.title(176, 'שלחו למי שהרגל', 'שלו תמיד נרדמת', size=74)
    o.text(W / 2, 246, '@sapirkingdom', 44, (214, 224, 236), 'ma', '500', 5)
    return o
LEG0 = leg(0)[0]

if ONLY:
    for t in ONLY: frame(t).frame().save(f'{OUT}/n{t}.png')
    sys.exit()
sy = kit.Synth(DUR)
sy.song(T_END, 114, [(53, 'M'), (50, 'm'), (55, 'M'), (48, 'M')], [77, None, 74, 77, 81, None, 79, None, 77, 74, 72, None, 74, 76, 77, None], lambda t0: t0 < T_IN or T_OUT < t0 < T_END)
for k in range(26): sy.note(1800 + 400 * ((k * 7) % 5), .6 + k * .12, .03, .02, dec=40)
sy.sweep(T_IN - .3, .5, 1200, 150, .06); sy.sweep(T_IN + 3.4, 2.2, 500, 120, .05, .3); sy.thump(T_IN + 5.6, .3)
sy.sweep(T_FREE + .8, 1.4, 150, 600, .04, .3)
for k in range(60): sy.note(1400 + 700 * ((k * 5) % 7) / 7, T_FREE + 2.0 + k * .075, .03, .028, dec=40)
for k, f in enumerate([1046, 1318, 1568]): sy.note(f, T_FREE + 6.3 + k * .08, .3, .05)
for k, f in enumerate([523, 659, 784, 1046]): sy.note(f, T_END + .1 + k * .12, .5, .05, .25)
kit.render(OUT, 'numb', frame, DUR, S, sy)
