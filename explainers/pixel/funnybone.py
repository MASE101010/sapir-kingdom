# "העצם המצחיקה": the funny bone is a nerve. Usage: python3 funnybone.py OUTDIR [--frames ...] [--scale 8] [--safe]
import sys, math, random
import numpy as np
from px3 import Px
from px4 import HF, Overlay, zoom, ease
from hand3 import Hand
from head4 import RAMP
import kit
from kit import W, H, hexa

OUT, ONLY, S = kit.args()
R = random.Random(3)
T_IN, T_HAND, T_OUT, T_END, DUR = 4.0, 17.0, 24.5, 29.6, 33.0
SKIN = ['#5a2014', '#b4502c', '#ec9666', '#f8b080', '#fdd2aa']
WOOD = ['#4a2a16', '#6b3f20', '#8a5529', '#a46a35', '#bd8145', '#d39a5c']
SHIRT = ['#12283a', '#1c3c56', '#285474', '#366e94', '#4a8ab2']
p0 = Px(W, H); X, Y = p0.xx.astype(np.float32), p0.yy.astype(np.float32)
T_BONE = kit.tex(kit.MARROW, 9, 5, 2.8); T_EPI = kit.tex(kit.EPI, 8, 7, 2.6)
def bolt(img, pts, rs, col=(255, 214, 80)):
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for k in range(n + 1):
            x, y = int(x0 + (x1 - x0) * k / n) // 2 * 2, int(y0 + (y1 - y0) * k / n) // 2 * 2
            if 0 <= x < W - 4 and 0 <= y < H - 4: img[y:y + 4, x:x + 4] = col; img[y:y + 2, x:x + 2] = (255, 252, 220)
def elbow(t, hit=0.0, zap=0.0):
    """a bent arm from the side, the elbow coming down on the corner of a table"""
    h = HF(W, H); img = np.zeros((H, W, 3), np.float32)
    v = .5 + .2 * np.sin(X / 40 + Y / 90) + .1 * ((Y // 6) % 2); pal = np.array([(60, 74, 96), (72, 88, 112), (86, 104, 130)], np.float32); img[:] = pal[np.clip((v * 3).astype(int), 0, 2)]
    dy = 10 - 36 * (1 - hit)
    up, hu, _ = h.limb([(30, -40 + dy), (58, 70 + dy), (86, 170 + dy), (112, 262 + dy)], [44, 44, 40, 34], [40, 40, 38, 34])
    fo, hf_, _ = h.limb([(112, 262 + dy), (170, 214 + dy), (232, 160 + dy), (300, 104 + dy)], [34, 33, 27, 23], [30, 29, 25, 22])
    arm = up | fo
    sl = up & (Y < 150 + dy + .3 * X)
    table = (Y > 300) & (X < 200) | (Y > 300 + (X - 200) * 3) & (X >= 200) & (Y > 300)
    sh = np.roll(arm, (8, -6), (0, 1)) & ~arm & ~table; img[sh] *= .6
    g = .5 + .25 * np.sin(Y * .5 + 3 * np.sin(X / 23)) ; wp = hexa(WOOD).astype(np.float32); img[table] = wp[np.clip((g * 4 + 1).astype(int), 0, 5)][table]
    img[table & (Y < 306)] = wp[5]; img[table & (Y > 330) & (Y < 334)] = wp[0]
    stroke = lambda pts, r0, r1: h.tube(pts, r0, 1.0, fade=lambda q: 1 - (1 - r1 / r0) * q) > 0
    hi = stroke([(150, 214 + dy), (210, 164 + dy), (262, 122 + dy)], 3.6, 1.4) | stroke([(50, 160 + dy), (72, 220 + dy)], 3, 1.4) | (h.ell(110, 284 + dy, 6, 5) < 1)
    shade = stroke([(120, 236 + dy), (150, 250 + dy), (200, 214 + dy)], 2.4, 1.2)
    kit.cel(img, arm & ~sl, arm, SKIN, shade=shade, hi=hi)
    kit.cel(img, sl, sl, SHIRT, hi=sl & (((X + Y) // 8) % 5 == 0))
    if hit > .95 and zap > 0:
        rs = random.Random(int(t * 14)); c = (112, 296)
        for k in range(9):
            an = math.pi + k * math.pi / 8; bolt(img, [(c[0] + 12 * math.cos(an), c[1] + 8 * math.sin(an)), (c[0] + (22 + 8 * rs.random()) * math.cos(an), c[1] + (16 + 6 * rs.random()) * math.sin(an))], rs, (255, 255, 255))
        pts = [(118, 268)] + [(118 + 30 * k + rs.uniform(-5, 5), 268 - 26 * k + rs.uniform(-7, 7) + 8) for k in range(1, 7)]
        bolt(img, pts[:2 + int(5 * zap)], rs)
    return np.clip(kit.big(img), 0, 255).astype(np.uint8)

def section(t, press=0.0, burst=0.0):
    """the back of the elbow, cut across: the nerve lies in a groove of the bone with only skin over it"""
    p = Px(W, H); p.img[:] = (14, 22, 40)
    dip = 20 * press * np.exp(-((X - 135) / 30) ** 2)
    top = 150 + dip + 1.5 * np.sin(X / 6)
    m = (Y >= top) & (Y < top + 6); p.paint(m, kit.CORN, .6, outline=None)
    m = (Y >= top + 6) & (Y < top + 24); p.img[m] = T_EPI[m]
    m = (Y >= top + 24); p.paint(m, kit.DERM, np.clip(.45 + .25 * np.sin(X / 17 + Y / 9), 0, 1), outline=None)
    for cx in (40, 232):                                                   # muscle on both sides: padding everywhere but here
        m = p.ell(cx, 250, 58, 46) & (Y > top + 24); p.paint(m, kit.MUS, np.clip(.5 + .35 * np.sin((X - cx) / 4 + (Y - 250) / 30), 0, 1), outline='self')
    bone = (Y > 262 - 30 * np.exp(-((X - 60) / 46) ** 2) - 34 * np.exp(-((X - 214) / 44) ** 2) + 6 * np.exp(-((X - 135) / 22) ** 2)) | (Y > 300)
    p.img[bone] = T_BONE[bone]
    shell = bone & ~np.roll(bone, 5, 0); p.paint(shell, kit.BONE, .75, outline=None)
    ny = 236 + 20 * press * .55; rr = 15 - 7 * press
    nerve = p.ell(135, ny, 17 + 4 * press, rr)
    p.paint(nerve, kit.NERVE, p.volume(nerve, R=9), outline='self')
    for (ox, oy) in ((-7, -3), (5, -5), (-1, 5), (8, 4), (-10, 5)):
        mm = p.ell(135 + ox, ny + oy * (rr / 15), 3.2, 2.6 * rr / 15) & nerve; p.img[mm] = (255, 236, 150) if burst == 0 or int(t * 14 + ox) % 2 else (255, 255, 255)
    if press > 0:                                                          # the corner of the table coming down
        w = p.poly([(135, 146 + 20 * press), (40, 30), (230, 30)], 0) & (Y < top); p.paint(w, WOOD, np.clip(.4 + .3 * np.sin(X / 7), 0, 1), outline='self')
    if burst > 0:
        rs = random.Random(int(t * 14))
        for k in range(int(12 * burst)):
            an = rs.uniform(0, 2 * math.pi); r0 = rs.uniform(18, 30)
            x0, y0 = 135 + r0 * math.cos(an), ny + r0 * .8 * math.sin(an)
            for j in range(5):
                xx, yy = int(x0 + j * 2 * math.cos(an)), int(y0 + j * 2 * math.sin(an))
                if 0 < xx < W - 2 and 0 < yy < H - 2: p.img[yy:yy + 2, xx:xx + 2] = (255, 230, 90) if k % 2 else (255, 255, 255)
    return kit.big(p.img)

def hand(t, tingle=0.0):
    h = HF(W, H); Xh, Yh = h.xx, h.yy
    wood = h.mat(WOOD); skin = h.mat(RAMP['skin']); nail = h.mat(RAMP['nail'], spec=.5, shin=30)
    plank = (Xh + 20) // 74; groove = np.minimum((Xh + 20) % 74, 74 - (Xh + 20) % 74)
    h.add(np.ones((H, W), bool), .55 * np.sin(Yh * .16 + 3 * np.sin(Xh / 19 + plank * 2.1) + plank * 1.7) - 2.4 * np.clip(1 - groove / 1.6, 0, 1), wood)
    a = Hand('flat', left=False, cm=14.5).view(90, 0, 0); a.put((0, 0, 0), (135, 420, 0)); a.draw(h, skin, nail, z0=13)
    img = h.render(ink=(30, 14, 16), crease=1.15, shadow=.5, ao=.35)
    pk = [a.P(q)[:2] for q in a.f['pinky']['p']]; rg = [a.P(q)[:2] for q in a.f['ring']['p']]
    if tingle > 0:
        rs = random.Random(int(t * 14)); nr = np.random.RandomState(int(t * 14)); wrist = a.P((0, -2.6, 0))[:2]
        path = [wrist, (pk[0] + wrist) / 2 + nr.uniform(-4, 4, 2), pk[0], pk[1], pk[2], pk[3]]
        bolt(img, [tuple(q) for q in path[:2 + int(4 * min(1, tingle * 1.5))]], rs)
        for k in range(int(60 * tingle)):
            src = rs.choice([pk, pk, rg]); i = rs.randrange(3); f = rs.random(); c = src[i] + (src[i + 1] - src[i]) * f + nr.uniform(-7, 7, 2)
            x, y = int(c[0]) // 2 * 2, int(c[1]) // 2 * 2
            if 0 < x < W - 4 and 0 < y < H - 4: img[y:y + 2, x:x + 2] = (255, 255, 255) if k % 3 else (255, 214, 80)
    return img, (float(pk[1][0]), float(pk[1][1]))

def frame_(t):
    if t < T_IN:
        hit = ease((t - 1.0) / .25); img = elbow(t, hit, ease((t - 1.3) / .8) * (t < 3.2))
        if 1.25 < t < 1.7: img = np.roll(img, R.choice([-3, 3]), 1)
        o = Overlay(kit.mosaic(zoom(img, 1 + 1.4 * ease((t - 3.1) / .8), 112, 280), t, CUTS), S)
        if t < 3.3: o.title(84, 'מכה במרפק?', 'זאת בכלל לא עצם', size=76)
        return o
    if t < T_HAND:
        s = t - T_IN; press = ease((s - 6.0) / .3) * (1 - ease((s - 10.6) / .8)); burst = ease((s - 6.2) / .3) * (1 - ease((s - 11.5) / 1.2))
        img = section(t, press, burst)
        if 6.0 < s < 6.6: img = np.roll(img, R.choice([-3, 3]), 1)
        o = Overlay(kit.mosaic(img, t, CUTS), S); o.hud('בתוך המרפק' if s < 6 else 'הילוך איטי', 'play')
        o.label(196, 300, 214, 350 - 30, 'עצם הזרוע', None, ease((s - .3) / .5) * (s < 5.6))
        o.label(140, 236, 214, 114, 'עצב', 'רץ מהכתף עד האצבעות', ease((s - 1.1) / .5) * (s < 3.4))
        o.label(135, 170, 214, 114, 'כאן אין שריר שמגן עליו', 'רק עור דק', ease((s - 3.6) / .5) * (s < 5.6))
        o.label(140, 240, 214, 320, 'המכה מועכת את העצב', 'אל העצם', ease((s - 6.4) / .4) * (s < 9.2))
        o.label(150, 232, 214, 320, 'והוא יורה אותות חשמל', 'לשני הכיוונים', ease((s - 9.4) / .5))
        return o
    if t < T_OUT:
        s = t - T_HAND; img, c = hand(t, ease((s - .5) / 1.2) * (1 - ease((s - 5.8) / 1.4)))
        o = Overlay(kit.mosaic(img, t, CUTS), S); o.hud('לאן זה מגיע', 'play')
        o.label(c[0] - 4, c[1], 20, 114, 'הזרת וחצי מהקמיצה', 'שם העצב הזה מסתיים', ease((s - 1.4) / .5) * (s < 5.6), side='l')
        if s > 5.8: o.title(100, 'לכן הנימול', 'מגיע עד האצבעות', size=72)
        return o
    if t < T_END:
        s = t - T_OUT; o = Overlay(kit.mosaic(elbow(t, 0), t, CUTS), S)
        o.title(330 - 40, 'זה חולף תוך שניות', 'העצב לא נפגע', size=64)
        return o
    return kit.endcard(END0, t - T_END, 'שלחו למי שתמיד', 'נתקע במרפק', S)
CUTS = (T_IN, T_HAND, T_OUT, T_END); END0 = elbow(0, 0)
sy = kit.music(DUR, T_END, 2, lambda t0: T_HAND < t0 < T_END)
sy.thump(1.25, .5, 160); sy.noise(1.25, .06, .4)
for k in range(16): sy.note(1300 + 900 * ((k * 5) % 7) / 7, 1.35 + k * .09, .04, .035, dec=40)
sy.sweep(T_IN - .3, .5, 1200, 150, .06); sy.thump(T_IN + 6.0, .5, 160); sy.noise(T_IN + 6.0, .06, .4)
for k in range(50): sy.note(1300 + 900 * ((k * 5) % 7) / 7, T_IN + 6.2 + k * .1, .04, .03, dec=40)
for k in range(40): sy.note(1500 + 700 * ((k * 3) % 5) / 5, T_HAND + .5 + k * .12, .04, .025, dec=40)
for k, f in enumerate([1046, 1318, 1568]): sy.note(f, T_HAND + 5.8 + k * .08, .3, .05)
kit.run('funnybone', frame_, DUR, sy, 'f')
