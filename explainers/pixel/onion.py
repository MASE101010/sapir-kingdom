# "בצל ודמעות": why onions make us cry. Usage: python3 onion.py OUTDIR [--frames ...] [--scale 8] [--safe]
import sys, math, random
import numpy as np
from px3 import Px
from px4 import Overlay, zoom, ease
import kit
from kit import W, H, hexa

OUT, ONLY, S = kit.args()
R = random.Random(8)
T_IN, T_EYE, T_TIP, T_END, DUR = 4.0, 13.0, 23.0, 29.6, 33.0
ON = ['#8a3a7a', '#b060a0', '#d090c0', '#ecc4e0', '#fbeaf4']
BOARD = ['#6b3f20', '#8a5529', '#a46a35', '#bd8145', '#d39a5c']
SKIN = ['#5a2014', '#b4502c', '#ec9666', '#f8b080', '#fdd2aa']
p0 = Px(W, H); X, Y = p0.xx.astype(np.float32), p0.yy.astype(np.float32)
T_CELL = kit.tex(['#9a70b0', '#c4a0d4', '#e2c8ea', '#f6e8f8'], 30, 3, 9)
_r = random.Random(2); GAS = [(_r.uniform(-1, 1), _r.random(), _r.random()) for _ in range(70)]
def board(t, cut=0.0, gas=0.0):
    """half an onion on a board, the knife coming down through it"""
    p = Px(W, H)
    g = .5 + .25 * np.sin(Y * .4 + 3 * np.sin(X / 31)); p.paint(np.ones((H, W), bool), BOARD, np.clip(g, 0, 1), outline=None)
    c = (120, 330)
    sh = p.ell(c[0] - 8, c[1] + 10, 92, 70); p.img[sh] = (p.img[sh] * .6).astype(np.uint8)
    on = p.ell(*c, 88, 68)
    r = np.hypot((X - c[0]) / 88, (Y - c[1]) / 68)
    p.paint(on, ON, np.clip(.55 + .45 * np.sin(r * 22), 0, 1), outline='self')        # the rings
    p.img[on & (r > .93)] = (150, 70, 130); p.img[p.ell(c[0], c[1], 9, 7)] = hexa(ON)[4]
    ky = 150 + 190 * cut                                                              # the blade
    bl = p.poly([(150, ky - 190), (176, ky - 190), (178, ky), (150, ky - 26)], 0); p.paint(bl, ['#7a8a9a', '#a8b8c6', '#d4e0ea', '#f4f8fc'], np.clip(.4 + (X - 150) / 40, 0, 1), outline='self')
    hd = p.poly([(146, ky - 290), (182, ky - 290), (180, ky - 190), (148, ky - 190)], 2); p.paint(hd, ['#2a1a12', '#4a2e1e', '#6a442c'], .6, outline='self')
    if cut > .5: p.img[on & (np.abs(X - 150) < 2) & (Y < ky)] = (90, 40, 80)
    for (a, sp, ph) in GAS:                                                           # the gas rising from the cut
        k = gas * 1.3 - ph * .3
        if k <= 0: continue
        u = (t * .25 * (.5 + sp) + ph) % 1
        x = 150 + a * 50 * u + 8 * math.sin(u * 9 + ph * 20); y = 300 - 300 * u
        xi, yi = int(x) // 2 * 2, int(y) // 2 * 2
        if 0 <= xi < W - 4 and 0 <= yi < H - 4: p.img[yi:yi + 4, xi:xi + 4] = (190, 240, 150) if ph < .6 else (230, 255, 200)
    return kit.big(p.img)
def cells(t, cut=0.0, mix=0.0):
    """the onion's cells: the blade tears them open and two things that were kept apart meet"""
    p = Px(W, H); p.img[:] = T_CELL
    rs = random.Random(4); torn = np.abs(X - 135 - 6 * np.sin(Y / 17)) < 26 * cut
    for k in range(120):
        x, y = rs.uniform(0, W), rs.uniform(90, H); kind = k % 2; inz = abs(x - 135) < 26 * cut + 14
        if inz and cut > 0:
            x += (135 - x) * .5 * mix + 4 * math.sin(t * 4 + k); y += 4 * math.cos(t * 3 + k) - 30 * mix * ((k * 7) % 5) / 5
        col = (255, 200, 70) if kind else (90, 200, 220)
        if inz and mix > .6 and k % 3 == 0: col = (190, 240, 150)
        p.img[p.ell(x, y, 3.2, 3.2)] = col
    p.img[torn] = (p.img[torn] * .45 + np.array([40, 16, 46]) * .55).astype(np.uint8)
    if cut > 0:
        ky = 60 + 440 * min(1, cut * 1.2)
        bl = p.poly([(127, -10), (143, -10), (143, ky - 20), (135, ky), (127, ky - 20)], 0); p.paint(bl, ['#7a8a9a', '#a8b8c6', '#d4e0ea', '#f4f8fc'], np.clip(.3 + (X - 127) / 16, 0, 1), outline='self')
    for k in range(int(26 * mix)):
        u = (t * .4 + k / 26) % 1; x = 135 + 60 * math.sin(k * 2.4) * u + 30 * math.sin(k); y = 300 - 260 * u
        if 0 < x < W - 4 and 0 < y < H - 4: p.img[int(y):int(y) + 4, int(x):int(x) + 4] = (210, 250, 170)
    return kit.big(p.img)
def eye(t, gas=0.0, sting=0.0, tears=0.0, blink=0.0):
    """one eye, close up, from the front, with its tear gland above"""
    p = Px(W, H); p.paint(np.ones((H, W), bool), SKIN[1:], np.clip(.62 - .22 * np.hypot((X - 135) / 150, (Y - 250) / 200), 0, 1), outline=None)
    op = 36 * (1 - blink)
    up = 250 - op * np.cos(np.clip((X - 135) / 96, -1, 1) * math.pi / 2); lo = 250 + op * .7 * np.cos(np.clip((X - 135) / 96, -1, 1) * math.pi / 2)
    ball = (Y > up) & (Y < lo) & (np.abs(X - 135) < 96)
    p.img[ball] = (250, 246, 240)
    red = ball & (((np.arctan2(Y - 250, X - 135) * 9) % 1) < .12 * sting) & (np.hypot(X - 135, Y - 250) > 34); p.img[red] = (230, 110, 110)
    ir = (np.hypot(X - 135, Y - 248) < 31) & ball; p.paint(ir, ['#3a200e', '#6a3e18', '#96602a', '#c08a44'], np.clip(.3 + .5 * ((np.arctan2(Y - 248, X - 135) * 7) % 1), 0, 1), outline='self')
    p.img[(np.hypot(X - 135, Y - 248) < 13) & ball] = (12, 6, 6); p.img[p.ell(126, 238, 5, 5) & ball] = (255, 255, 255)
    lid = (np.abs(Y - up) < 3.2) & (np.abs(X - 135) < 98); p.img[lid] = (46, 22, 16)
    for k in range(9): p.img[p.capsule(60 + k * 19, 250 - op * math.cos(max(-1, min(1, (60 + k * 19 - 135) / 96)) * math.pi / 2) - 2, 56 + k * 20, 236 - op * math.cos(max(-1, min(1, (60 + k * 19 - 135) / 96)) * math.pi / 2) - 2, 1.4)] = (46, 22, 16)
    p.img[(np.abs(Y - lo) < 1.6) & (np.abs(X - 135) < 96)] = hexa(SKIN)[1]
    br = p.capsule(52, 168, 150, 150, 9, 7) | p.capsule(150, 150, 224, 166, 7, 4); p.img[br] = (48, 26, 16)
    gl = p.ell(204, 196, 26, 14, .3); p.paint(gl, ['#5a6aa0', '#8496c8', '#b4c2e6'], p.volume(gl, R=8) if True else .5, outline='self')     # the tear gland, seen through the lid
    if tears > 0 and int(t * 6) % 2: p.img[gl & (np.hypot(X - 204, Y - 196) < 10)] = (236, 244, 255)
    if gas > 0:
        for (a, sp, ph) in GAS[:40]:
            u = (t * .3 * (.5 + sp) + ph) % 1; x = 135 + a * 110 * (1 - u * .8); y = 470 - (470 - 256) * u * gas
            xi, yi = int(x) // 2 * 2, int(y) // 2 * 2
            if 0 <= xi < W - 4 and 0 <= yi < H - 4: p.img[yi:yi + 4, xi:xi + 4] = (190, 240, 150)
    if sting > 0:                                                                     # where gas meets the wet surface: a mild acid, and it stings
        rs = random.Random(int(t * 12))
        for k in range(int(14 * sting)):
            x, y = 135 + rs.uniform(-80, 80), 250 + rs.uniform(-20, 20)
            if ball[int(y), int(x)]: p.img[int(y) // 2 * 2:int(y) // 2 * 2 + 4, int(x) // 2 * 2:int(x) // 2 * 2 + 4] = (255, 230, 90)
    if tears > 0:
        film = ball & (Y > lo - 10 * tears); p.img[film] = (p.img[film] * .5 + np.array([170, 214, 255]) * .5).astype(np.uint8)
        for k, x0 in enumerate((84, 150, 190)):
            u = (t * .5 + k * .37) % 1; y = 276 + 150 * u * tears
            d = p.ell(x0, y, 6, 9) | p.poly([(x0 - 5, y - 4), (x0 + 5, y - 4), (x0, y - 18)], 0); p.paint(d, ['#6aa0d8', '#a0ccf0', '#e0f2ff'], .7, outline='self')
    return kit.big(p.img)
def frame_(t):
    if t < T_IN:
        cut = ease((t - .5) / .5)
        img = board(t, cut, ease((t - 1.0) / 1.2))
        if .9 < t < 1.2: img = np.roll(img, 2, 0)
        o = Overlay(kit.mosaic(zoom(img, 1 + 1.6 * ease((t - 3.1) / .8), 150, 320), t, CUTS), S)
        if t < 3.3: o.title(80, 'למה בצל', 'גורם לנו לבכות?', size=76)
        return o
    if t < T_EYE:
        s = t - T_IN; cut = ease((s - 2.6) / 1.0); mix = ease((s - 4.2) / 1.6)
        o = Overlay(kit.mosaic(cells(t, cut, mix), t, CUTS), S); o.hud('בתוך הבצל' if s < 2.6 else 'הילוך איטי', 'play')
        o.label(60, 240, 214, 114, 'תאי הבצל', 'שני חומרים, כל אחד בתא שלו', ease((s - .3) / .5) * (s < 2.5))
        o.label(135, 250, 214, 114, 'הסכין קורעת את התאים', 'והחומרים נפגשים', ease((s - 2.9) / .5) * (s < 5.6))
        o.label(150, 180, 214, 114, 'נוצר גז', 'שעולה ישר לעיניים', ease((s - 5.8) / .5))
        return o
    if t < T_TIP:
        s = t - T_EYE; gas = ease(s / 1.5); sting = ease((s - 2.4) / .8) * (1 - .6 * ease((s - 7.5) / 1.5)); tears = ease((s - 5.6) / 1.4)
        bl = 1 if (2.9 < s < 3.1 or 4.0 < s < 4.2) else 0
        o = Overlay(kit.mosaic(eye(t, gas, sting, tears, bl), t, CUTS), S); o.hud('בעין', 'play')
        o.label(100, 262, 214, 114, 'הגז פוגש את הלחות בעין', 'ונהיה חומצה חלשה', ease((s - 2.5) / .5) * (s < 5.4))
        o.label(204, 196, 20, 114, 'בלוטת הדמעות', 'שוטפת את העין', ease((s - 5.7) / .5) * (s < 8.6), side='l')
        if s > 8.6: o.title(80, 'הדמעות הן', 'מערכת השטיפה', size=74)
        return o
    if t < T_END:
        s = t - T_TIP
        o = Overlay(kit.mosaic(board(t, 1, .25), t, CUTS), S); o.hud('הטריק', 'play')
        o.title(84, 'בצל מהמקרר', 'וסכין חדה: פחות גז', size=64)
        return o
    return kit.endcard(END0, t - T_END, 'שלחו למי שבוכה', 'מכל בצל', S)
CUTS = (T_IN, T_EYE, T_TIP, T_END); END0 = board(0, 1, 0)
sy = kit.music(DUR, T_END, 7, lambda t0: t0 > 1.2 and (t0 < T_IN or T_TIP < t0 < T_END))
sy.noise(.9, .08, .4); sy.thump(.95, .4, 140); sy.sweep(T_IN - .3, .5, 1200, 150, .06)
sy.noise(T_IN + 2.8, .2, .2); sy.sweep(T_IN + 4.2, 1.6, 300, 900, .03, .3); sy.sweep(T_EYE, .5, 1800, 300, .06)
for k in range(20): sy.note(1700, T_EYE + 2.4 + k * .14, .04, .03, dec=30)
for k in range(8): sy.note(900 - k * 60, T_EYE + 5.8 + k * .3, .2, .04, tri=True)
kit.run('onion', frame_, DUR, sy, 'o')
