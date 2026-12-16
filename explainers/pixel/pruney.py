# "אצבעות מקומטות במים": why fingers wrinkle in water. Usage: python3 pruney.py OUTDIR [--frames ...] [--scale 8] [--safe]
import sys, math, random
import numpy as np
from px3 import Px
from px4 import Overlay, zoom, ease
import kit
from kit import W, H, hexa

OUT, ONLY, S = kit.args()
T_IN, T_GRIP, T_OUT, T_END, DUR = 4.0, 16.0, 24.0, 29.6, 33.0
SKIN = ['#5a2014', '#b4502c', '#ec9666', '#f8b080', '#fdd2aa']
WATER = ['#1c5a7a', '#2a7a9c', '#3c9cba', '#62bcd2', '#96dae6']
p0 = Px(W, H); X, Y = p0.xx.astype(np.float32), p0.yy.astype(np.float32)
T_EPI = kit.tex(kit.EPI, 8, 7, 2.6); T_FAT = kit.tex(kit.FAT, 14, 6, 5)

def pad(t, g=0.0, wet=1.0):
    """the pad of a finger, close up, lying in the bath. g: how wrinkled 0..1"""
    img = np.zeros((H, W, 3), np.float32)
    v = .5 + .22 * np.sin(X / 23 + Y / 31 + t * 1.2) + .16 * np.sin(X / 11 - Y / 17 - t * 1.6) + .1 * np.sin((X + Y) / 7 + t * 2)
    pal = hexa(WATER).astype(np.float32); img[:] = pal[np.clip((v * 5).astype(int), 0, 4)]
    if wet < 1: img = img * wet + np.array([196, 180, 160]) * (1 - wet)
    p = Px(W, H)
    fin = p.capsule(135, 560, 135, 190, 78, 70)
    sh = np.roll(fin, (10, -8), (0, 1)) & ~fin; img[sh] *= .62
    vis = fin.copy()
    lines = np.zeros((H, W), bool); hi = np.zeros((H, W), bool)
    r = np.hypot(X - 135, (Y - 250) * 1.15)                                # the fingerprint: faint arcs
    hi |= fin & (np.abs((r % 14) - 7) < 1.0) & (r > 10) & (Y < 420)
    if g > 0:                                                              # the wrinkles: long wavy grooves down the pad
        for k, x0 in enumerate([-46, -30, -14, 2, 18, 34, 50]):
            xs = 135 + x0 + 5 * np.sin(Y / 21 + k * 1.7) + 2.5 * np.sin(Y / 9 + k)
            L = 210 * min(1, g * 1.5 - (k % 3) * .12)
            m = fin & (np.abs(X - xs) < 1.6 + 1.6 * g) & (Y > 168 + (k % 2) * 16) & (Y < 168 + (k % 2) * 16 + L) & (np.abs(x0) < 58)
            lines |= m; hi |= fin & (np.abs(X - xs - 5) < 1.4) & (Y > 172) & (Y < 160 + L)
    crease = fin & (np.abs(Y - 452 - 5 * np.cos((X - 135) / 40)) < 2); lines |= crease      # the joint's crease
    kit.cel(img, vis, fin, SKIN, hi=hi, lines=lines)
    if wet > .3:                                                           # the water line across the finger, and ripples
        w = (np.abs(Y - 470 - 4 * np.sin(X / 13 + t * 3)) < 2); img[w] = (232, 250, 255)
        deep = Y > 470 + 4 * np.sin(X / 13 + t * 3); img[deep] = img[deep] * .62 + np.array([44, 124, 160]) * .38
    return np.clip(kit.big(img), 0, 255).astype(np.uint8)

def skin(t, g=0.0, fire=0.0, water=1.0):
    """a slice through the fingertip skin. g: vessels narrowed and the surface pulled into grooves 0..1"""
    p = Px(W, H); p.img[:] = hexa(WATER)[1] if water > .5 else (14, 22, 40)
    if water > .5:
        for k in range(26):
            x = (k * 37 + t * 14) % W; y = 70 + (k * 53) % 70; p.img[int(y):int(y) + 2, int(x):int(x) + 6] = hexa(WATER)[3]
    ys = 150 + 13 * g * (.5 - .5 * np.cos((X - 20) / 46 * 2 * math.pi)) + 1.5 * np.sin(X / 5)
    body = Y >= ys
    m = body & (Y < ys + 7); p.paint(m, kit.CORN, np.clip(.5 + .4 * np.sin(X / 3), 0, 1), outline=None)
    m = body & (Y >= ys + 7) & (Y < ys + 40 + 6 * np.sin(X / 9)); p.img[m] = T_EPI[m]
    m = body & (Y >= ys + 40 + 6 * np.sin(X / 9)) & (Y < 372); p.paint(m, kit.DERM, np.clip(.45 + .25 * np.sin(X / 17 + Y / 9) + .12 * np.sin(X / 5 - Y / 13), 0, 1), outline=None)
    m = Y >= 372 + 5 * np.sin(X / 19); p.img[m] = T_FAT[m]
    for j, vy in enumerate((250, 300, 338)):                               # three vessels that narrow on command
        yy = vy + 5 * np.sin(X / (27 + j * 6) + j * 2) + 6 * g; r = (8.5 - j) * (1 - .62 * g)
        m = np.abs(Y - yy) < r + 2.5; p.paint(m, ['#5e0a18', '#93182a', '#c72a3b'], .5, outline=None)
        m = np.abs(Y - yy) < r; p.paint(m, kit.VES, np.clip(1 - np.abs(Y - yy) / (r + .1), 0, 1), outline=None)
        for k in range(0, W + 20, 19):
            x = (k + t * (34 - 20 * g) + j * 7) % (W + 20) - 10
            mm = p.ell(x, vy + 5 * math.sin(x / (27 + j * 6) + j * 2) + 6 * g, 4.2, max(1.2, r * .55)); p.paint(mm, ['#b51e30', '#f06a6a', '#ff9a90'], .6, outline=None)
    nv = [(20, 470), (46, 400), (60, 330), (96, 276), (150, 268), (214, 284)]  # a nerve that wraps the vessels
    for a, b in zip(nv[:-1], nv[1:]):
        m = p.capsule(*a, *b, 3.0); p.paint(m, kit.NERVE, .6, outline='self')
    if fire > 0:
        for k in range(4):
            u = (t * (1.0 + fire) + k / 4) % 1; i = min(4, int(u * 5)); f = u * 5 - i
            p.img[p.ell(nv[i][0] + (nv[i + 1][0] - nv[i][0]) * f, nv[i][1] + (nv[i + 1][1] - nv[i][1]) * f, 4.5, 4.5)] = (255, 255, 235)
    return kit.big(p.img)

def grip(t, g=1.0):
    """the pad pressed on wet glass: the grooves are channels the water escapes through"""
    p = Px(W, H); p.img[:] = (14, 22, 40)
    edge = 236 - 22 * g * (.5 - .5 * np.cos((X - 12) / 41 * 2 * math.pi)) * (g > 0) - 0
    glass = Y >= 240
    p.paint(glass, ['#2a4a66', '#3c6a8c', '#5a8eae', '#8cb6cf'], np.clip(.9 - (Y - 240) / 160 + .15 * np.sin((X + Y) / 20), 0, 1), outline=None)
    p.img[(Y >= 240) & (Y < 243)] = (214, 240, 250)
    gap = (Y >= edge) & (Y < 240)
    p.paint(gap, WATER, np.clip(.5 + .3 * np.sin(X / 6 + t * 4), 0, 1), outline=None)
    fin = Y < edge
    m = fin & (Y > edge - 8); p.paint(m, kit.CORN, .6, outline=None)
    m = fin & (Y <= edge - 8) & (Y > edge - 40); p.img[m] = T_EPI[m]
    m = fin & (Y <= edge - 40); p.paint(m, kit.DERM, np.clip(.45 + .25 * np.sin(X / 17 + Y / 9), 0, 1), outline=None)
    for k in range(40):                                                    # droplets running out along the channels (toward us and sideways)
        cx = 12 + 41 * (k % 7) + 20.5; yy = 222 + (k * 7) % 14; sz = 1 + ((t * 3 + k * .37) % 1) * 3.5
        if g > .5: p.img[p.ell(cx + 3 * math.sin(k), yy, sz, sz * .7)] = (232, 250, 255)
    return kit.big(p.img)

def frame_(t):
    if t < T_IN:
        img = pad(t, ease((t - .6) / 2.2))
        o = Overlay(kit.mosaic(zoom(img, 1 + .9 * ease((t - 3.1) / .8), 135, 230), t, CUTS), S)
        if t < 3.3: o.title(84, 'אצבעות מקומטות?', 'העור לא ספג מים', size=72)
        return o
    if t < T_GRIP:
        s = t - T_IN; fire = ease((s - 3.4) / .6) * (s < 10); g = ease((s - 5.0) / 2.4)
        o = Overlay(kit.mosaic(skin(t, g, fire), t, CUTS), S); o.hud('בתוך קצה האצבע' if s < 3.2 else 'הילוך איטי', 'play')
        o.label(180, 190, 214, 114, 'העור', None, ease((s - .3) / .5) * (s < 3.0))
        o.label(70, 250, 214, 200, 'כלי דם', None, ease((s - 1.0) / .5) * (s < 3.0))
        o.label(56, 350, 214, 300, 'עצב', None, ease((s - 1.7) / .5) * (s < 3.0))
        o.label(56, 350, 214, 114, 'אחרי כמה דקות במים', 'העצב שולח פקודה', ease((s - 3.5) / .5) * (s < 5.2))
        o.label(110, 256, 214, 114, 'כלי הדם מתכווצים', 'ונפח קצה האצבע קטן', ease((s - 5.4) / .5) * (s < 8.6))
        o.label(112, 166, 214, 114, 'העור נמשך פנימה', 'ונוצרים קמטים', ease((s - 8.8) / .5))
        return o
    if t < T_OUT:
        s = t - T_GRIP
        o = Overlay(kit.mosaic(grip(t, ease(s / .8)), t, CUTS), S); o.hud('למה זה טוב', 'play')
        o.label(96, 230, 214, 114, 'הקמטים הם תעלות', 'המים בורחים דרכן', ease((s - 1.0) / .5) * (s < 5.8))
        o.label(60, 300, 20, 300, 'משטח רטוב', None, ease((s - 1.8) / .5) * (s < 5.8), side='l')
        if s > 6.0: o.title(96, 'כמו חריצים בצמיג', 'כנראה לאחיזה טובה ברטוב', size=62)
        return o
    if t < T_END:
        s = t - T_OUT
        o = Overlay(kit.mosaic(pad(t, 1 - ease((s - 1.2) / 3.2), wet=1 - ease(s / 1.0)), t, CUTS), S)
        o.title(84, 'מתייבשים?', 'כלי הדם נפתחים והעור מתיישר', size=46)
        return o
    return kit.endcard(END0, t - T_END, 'שלחו למי שנשאר', 'שעה באמבטיה', S)
CUTS = (T_IN, T_GRIP, T_OUT, T_END); END0 = pad(0, 1)
sy = kit.music(DUR, T_END, 1, lambda t0: t0 < T_IN or T_GRIP < t0 < T_END)
sy.sweep(T_IN - .3, .5, 1200, 150, .06)
for k in range(12): sy.note(1500, T_IN + 3.4 + k * .12, .04, .03, dec=30)
sy.sweep(T_IN + 5.0, 2.4, 520, 180, .04, .3); sy.sweep(T_GRIP, .5, 1800, 300, .06)
for k, f in enumerate([1046, 1318, 1568]): sy.note(f, T_GRIP + 6.0 + k * .08, .3, .05)
kit.run('pruney', frame_, DUR, sy, 'p')
