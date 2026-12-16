# "הבטן מקרקרת": why the stomach growls. Usage: python3 rumble.py OUTDIR [--frames ...] [--scale 8] [--safe]
import sys, math, random
import numpy as np
from px3 import Px
from px4 import Overlay, zoom, ease
import kit
from kit import W, H, hexa

OUT, ONLY, S = kit.args()
R = random.Random(7)
T_IN, T_EMPTY, T_END, DUR = 4.0, 17.0, 29.6, 33.0
BODY = ['#141c2c', '#1e2a40', '#2a3a56', '#3a4e70']
GUT = ['#8a3a4a', '#b8566a', '#dc7c88', '#f0a2a6', '#fac6c4']
STOM = ['#7a4a2a', '#a8703c', '#d09a58', '#ecc488']
p0 = Px(W, H); X, Y = p0.xx.astype(np.float32), p0.yy.astype(np.float32)
# the small intestine as one long looping path
PATH = [(170, 236), (120, 250), (70, 262), (52, 290), (80, 310), (140, 306), (196, 312), (214, 338), (186, 356), (120, 352), (66, 360), (52, 388), (86, 406), (150, 402), (204, 412), (200, 440)]
def along(u):
    L = len(PATH) - 1; i = min(L - 1, int(u * L)); f = u * L - i
    return PATH[i][0] + (PATH[i + 1][0] - PATH[i][0]) * f, PATH[i][1] + (PATH[i + 1][1] - PATH[i][1]) * f
def belly(t, wave=0.0, food=0.0, loud=0.0, show_air=True):
    """wave: position 0..1 of the squeeze travelling down the gut; food: how full it is 0..1"""
    p = Px(W, H); p.img[:] = kit.BG
    body = p.poly([(40, -10), (230, -10), (244, 120), (248, 300), (256, 500), (14, 500), (22, 300), (26, 120)], 3)
    p.paint(body, BODY, np.clip(.35 + .3 * (1 - np.abs(X - 135) / 135), 0, 1), outline='self')
    for k in range(5):
        yy = 70 + k * 24
        for sgn in (-1, 1):
            m = body & (np.abs(Y - yy - 14 * ((X - 135) / 110) ** 2) < 1.6) & ((X - 135) * sgn > 20) & ((X - 135) * sgn < 104); p.img[m] = hexa(BODY)[3]
    sq = 1 - .45 * math.exp(-((wave - .08) / .06) ** 2) if wave > 0 else 1
    st = p.ell(150, 186, 62 * sq, 40 * sq, -.35) | p.capsule(118, 150, 104, 90, 11, 9)          # stomach with the gullet coming in
    p.paint(st, STOM, p.volume(st, R=16), outline='self')
    for k in range(4): p.img[st & (np.abs(Y - 168 - k * 11 - 6 * np.sin(X / 14 + k)) < 1)] = hexa(STOM)[1]   # folds of its wall
    if food > 0:
        fm = st & (Y > 208 - 36 * food); p.paint(fm, ['#6a7a2a', '#93a43c', '#b8c458'], np.clip(.5 + .3 * np.sin(X / 5 + Y / 4), 0, 1), outline=None)
    # the intestine: a tube whose radius dips where the squeeze is
    for i in range(160):
        u = i / 159; x, y = along(u); r = 12 * (1 - .55 * math.exp(-((u - (wave - .15) / .85) / .05) ** 2)) if wave > .15 else 12
        m = p.ell(x, y, r, r); p.img[m] = hexa(GUT)[0]
    for i in range(160):
        u = i / 159; x, y = along(u); r = 12 * (1 - .55 * math.exp(-((u - (wave - .15) / .85) / .05) ** 2)) if wave > .15 else 12
        m = p.ell(x - 1, y - 1, r - 2.5, r - 2.5); p.img[m] = hexa(GUT)[2 + (i // 5) % 2]
    rs = random.Random(5)
    for k in range(34):                                                     # gas bubbles and liquid, pushed ahead of the squeeze
        u0 = rs.random(); u = u0
        if wave > .15:
            wu = (wave - .15) / .85
            if abs(u0 - wu) < .09: u = min(1, wu + .05 + (u0 - wu + .09) * .5)
        x, y = along(u); x += rs.uniform(-5, 5); y += rs.uniform(-5, 5); sz = rs.choice([2, 2, 3, 4])
        if food > .5 and k % 3: p.img[p.ell(x, y, sz, sz)] = (147, 164, 60)
        elif show_air: p.img[p.ell(x, y, sz, sz)] = (236, 250, 255) if k % 2 else (150, 200, 230)
    if wave > 0 and wave < .15:
        for k in range(8):
            x, y = 150 + rs.uniform(-30, 30), 186 + rs.uniform(-18, 18); p.img[p.ell(x, y, 3, 3) & st] = (236, 250, 255)
    if loud > 0:                                                            # the sound leaving the belly
        c = along(max(0, (wave - .15) / .85)) if wave > .15 else (150, 186)
        for k in range(3):
            rr = 20 + 14 * k + 10 * ((t * 3) % 1)
            ring = (np.abs(np.hypot(X - c[0], Y - c[1]) - rr) < 1.6) & (((np.arctan2(Y - c[1], X - c[0]) * 6) % 2) < 1.2)
            p.img[ring] = (255, 220, 90)
    return kit.big(p.img)
def grr(o, k, x=70, y=120):
    if k > 0: o.text(x, y, 'גרררר', 58 + 14 * k, (255, 208, 70), 'ma', '800', 9)
def frame_(t):
    if t < T_IN:
        w = ((t - .6) / 2.6) if .6 < t < 3.2 else 0
        img = belly(t, w, 0, loud=w > 0)
        if w > 0 and int(t * 16) % 2: img = np.roll(img, 2, 1)
        o = Overlay(img, S); grr(o, 1 if w > 0 else 0, 70, 150)
        if t < 3.6: o.title(76, 'הבטן מקרקרת?', 'זה לא רק רעב', size=74)
        return o
    if t < T_EMPTY:
        s = t - T_IN; w = np.clip((s - 4.4) / 6.0, 0, 1) if s > 4.4 else 0
        img = belly(t, w, 0, loud=0 < w < 1)
        o = Overlay(img, S); o.hud('בתוך הבטן' if s < 4 else 'הילוך איטי', 'play')
        o.label(170, 180, 214, 114, 'קיבה', None, ease((s - .3) / .5) * (s < 3.6))
        o.label(70, 300, 20, 114, 'מעי דק', 'מלא גז ונוזלים', ease((s - 1.0) / .5) * (s < 3.6), side='l')
        c = along(max(0, (w - .15) / .85))
        o.label(c[0], c[1], 214, 114, 'גל של כיווץ שרירים', 'דוחף הכול קדימה', ease((s - 4.8) / .5) * (s < 8.2))
        o.label(c[0], c[1], 20, 114, 'הגז נמעך בין הנוזלים', 'וזה הקרקור', ease((s - 8.4) / .5) * (s < 10.6), side='l')
        if s > 10.8: o.title(76, 'זה קורה כל הזמן', 'גם אחרי ארוחה', size=70)
        return o
    if t < T_END:
        s = t - T_EMPTY
        if s < 5.4:                                                         # full: the food muffles it
            w = np.clip((s - 1.0) / 4.0, 0, 1); o = Overlay(belly(t, w, 1, loud=0, show_air=False), S); o.hud('בטן מלאה', 'play')
            o.label(160, 200, 214, 114, 'האוכל בולם את הרעש', None, ease((s - 1.2) / .5))
            return o
        s2 = s - 5.4; w = np.clip((s2 - 1.0) / 4.4, 0, 1)
        img = belly(t, w, 0, loud=0 < w < 1)
        if 0 < w < 1 and int(t * 16) % 2: img = np.roll(img, 2, 1)
        o = Overlay(img, S); o.hud('בטן ריקה', 'play'); grr(o, 1 if 0 < w < 1 else 0, 70, 150)
        o.label(150, 186, 214, 114, 'כמה שעות בלי אוכל?', 'גל ניקוי שוטף את המעי', ease((s2 - .4) / .5) * (s2 < 4.6))
        if s2 > 4.8: o.title(76, 'חלל ריק מהדהד', 'לכן שומעים את זה חזק', size=56)
        return o
    return kit.endcard(END0, t - T_END, 'שלחו למי שהבטן שלו', 'מקרקרת בשקט הכי גדול', S, size=64)
END0 = belly(0)
sy = kit.music(DUR, T_END, 6, lambda t0: T_IN + 10.8 < t0 < T_EMPTY + 5.4)
def growl(t0, d, v=.08):
    for k in range(int(d / .07)):
        sy.note(60 + 30 * math.sin(k * .9) + 20 * ((k * 7) % 5) / 5, t0 + k * .07, .09, v * (.6 + .4 * math.sin(k * .5) ** 2), tri=True, dec=6)
        if k % 3 == 0: sy.sweep(t0 + k * .07, .06, 300 + 40 * (k % 5), 500, .02, .3)
growl(.6, 2.6); growl(T_IN + 5.4, 5.0, .06); growl(T_EMPTY + 6.4, 4.4, .09)
kit.run('rumble', frame_, DUR, sy, 'r')
