# "אפצ'י": what a sneeze is. Usage: python3 sneeze.py OUTDIR [--frames ...] [--scale 8] [--safe]
import sys, math, random
import numpy as np
from px4 import Overlay, zoom, ease
import kit, headsec as hs
from kit import W, H, hexa

OUT, ONLY, S = kit.args()
R = random.Random(6); SH = 56
T_IN, T_WHY, T_END, DUR = 4.0, 22.5, 29.6, 33.0
NRV = [(104, 262), (150, 252), (178, 240), (188, 226)]                       # from the nose lining to the brainstem
_r = random.Random(1); DUST = [(_r.uniform(-60, 30), _r.uniform(240, 300), _r.random()) for _ in range(26)]
DROPS = [(_r.uniform(-.5, .5), _r.uniform(.5, 1.0), _r.random()) for _ in range(220)]
def scene(t, dust=0.0, fire=0.0, breath=0.0, press=0.0, blast=0.0, show=True):
    p = hs.head(jaw=.25 * breath + .55 * min(1, blast * 3) * (blast < 1), eye_shut=1.0 if (press > .5 or 0 < blast < 1) else 0)
    air = p.masks['air']; pts_ = []
    def dot(xi, yi, col):
        inside = 0 <= xi < W - 2 and 0 <= yi < H - 2 and p.masks['hd'][yi, xi] and not air[yi, xi]
        if not inside: pts_.append((xi + SH, yi, col))
    if show:
        hs.path(p, NRV, 2.6, kit.NERVE)
        if fire > 0:
            hs.pulses(p, NRV, t, 3, 1.4 + fire)
            if int(t * 8) % 2: p.img[p.ell(188, 226, 9, 9)] = (255, 244, 170)                # the sneeze centre in the brainstem
    for (x0, y0, ph) in DUST:                                                 # dust drifting in through the nostril
        k = np.clip(dust * 1.4 - ph * .4, 0, 1)
        x = x0 + (100 - x0) * k * (.5 + .5 * ph) + 3 * math.sin(t * 3 + ph * 20); y = y0 + (266 - y0) * k + 3 * math.cos(t * 2 + ph * 30)
        if blast > 0: x -= 260 * blast * (.5 + ph); 
        xi, yi = int(x) // 2 * 2, int(y) // 2 * 2
        dot(xi, yi, (236, 210, 120))
    if breath > 0 and press == 0 and blast == 0:                              # the deep breath in
        for k in range(8):
            u = (t * 1.6 + k / 8) % 1; pts = [(20, 320), (110, 312), (168, 330), (178, 470)]; i = min(2, int(u * 3)); f = u * 3 - i
            p.img[p.ell(pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f, 3, 3)] = (170, 220, 255)
    if press > 0:                                                             # the throat shuts and pressure builds below it
        m = p.masks['thr'] & (hs.Y > 372); p.img[m] = (np.array([120, 40, 40]) + np.array([135, 90, 20]) * press * (.6 + .4 * math.sin(t * 20))).astype(np.uint8)
        g = p.masks['thr'] & (np.abs(hs.Y - 368) < 5); p.img[g] = (240, 120, 130)
    if 0 < blast < 1:                                                         # and lets go: air and thousands of droplets
        for m_, a in ((p.masks['mouth'], 1), (p.masks['nose'], .7), (p.masks['thr'], 1)): p.img[m_] = (np.array([200, 230, 255]) * (1 - blast * .5 * a)).astype(np.uint8)
        for (sp, v, ph) in DROPS:
            d = blast * 360 * v; x = 60 - d; y = 312 + sp * d * 1.1 + 50 * blast * blast * ph
            xi, yi = int(x) // 2 * 2, int(y) // 2 * 2
            if xi < 56: dot(xi, yi, (214, 240, 255) if ph < .7 else (255, 255, 255))
    img = np.empty_like(p.img); img[:] = (16, 22, 38); img[:, SH:] = p.img[:, :W - SH]
    for (x, y, c) in pts_:
        if 0 <= x < W - 2 and 0 <= y < H - 2: img[y:y + 2, x:x + 2] = c
    return kit.big(img)
def frame_(t):
    if t < T_IN:
        dust = ease(t / 1.6); bl = (t - 2.3) / .7
        img = scene(t, dust, 0, ease((t - 1.6) / .5), ease((t - 2.0) / .2) * (bl < 0), max(0, bl), show=False)
        if 2.3 < t < 2.8: img = np.roll(img, R.choice([-3, 3]), 1)
        o = Overlay(img, S)
        if 2.3 < t < 3.5: o.text(74, 236, "אפצ'י!", 58, (255, 208, 70), 'ma', '800', 9)
        if t < 2.2 or t > 3.4: o.title(104 - 20, 'למה מתעטשים?', 'זה מה שקורה בפנים', size=66) if t < 2.2 else None
        return o
    if t < T_WHY:
        s = t - T_IN
        dust = ease(s / 2.0); fire = ease((s - 3.2) / .5) * (s < 13); breath = ease((s - 6.6) / .8); press = ease((s - 9.6) / .6) * (s < 13.0); bl = (s - 13.0) / 1.6
        img = scene(t, dust, fire, breath, press, max(0, bl))
        if 13.0 < s < 13.6: img = np.roll(img, R.choice([-3, 3]), 1)
        o = Overlay(img, S); o.hud('הילוך איטי', 'play')
        o.label(156, 268, 20, 392 - 60, 'אבק נוגע בדופן האף', None, ease((s - .6) / .5) * (s < 3.0), side='l')
        o.label(206, 252, 214, 114, 'עצב מזעיק את המוח', '"יש פולש!"', ease((s - 3.3) / .5) * (s < 6.4))
        o.label(166, 316, 20, 392 - 60, 'נשימה עמוקה פנימה', None, ease((s - 6.8) / .5) * (s < 9.4), side='l')
        o.label(232, 384, 214, 392 - 60, 'הגרון ננעל', 'והלחץ בריאות עולה', ease((s - 9.8) / .5) * (s < 12.9))
        if 13.0 < s < 15.2: o.text(74, 236, "אפצ'י!", 58, (255, 208, 70), 'ma', '800', 9)
        o.label(60, 330, 20, 392 - 60, 'הכול נפלט בבת אחת', 'עם אלפי טיפות', ease((s - 15.4) / .5), side='l')
        return o
    if t < T_END:
        s = t - T_WHY; img = scene(t, 0, 0, 0, 0, 0)
        o = Overlay(img, S); o.hud('בשביל מה', 'play')
        o.label(156, 266, 20, 392 - 80, 'זה הניקוי של האף', 'אז עדיף למרפק', ease((s - .5) / .5), side='l')
        return o
    return kit.endcard(END0, t - T_END, 'שלחו למי שמתעטש', '5 פעמים ברצף', S)
END0 = scene(0, 0)
sy = kit.music(DUR, T_END, 4, lambda t0: T_WHY < t0 < T_END)
for t0 in (2.3, T_IN + 13.0):
    sy.sweep(t0 - .7, .7, 300, 900, .05, .3); sy.noise(t0, .35, .6); sy.thump(t0, .5, 170)
for k in range(24): sy.note(1500, T_IN + 3.2 + k * .13, .04, .03, dec=30)
sy.sweep(T_IN + 6.6, 2.6, 200, 500, .03, .3); sy.sweep(T_IN + 9.6, 3.2, 120, 420, .05, .5)
kit.run('sneeze', frame_, DUR, sy, 's')
