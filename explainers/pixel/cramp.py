# "התכווצות ברגל באמצע הלילה": the night leg cramp. The leg is built from 3D capsules in the px4 z-buffer,
# the muscle fibre is a layered section with sliding filaments.
# Usage: python3 cramp.py OUTDIR [--frames t1,t2,...] [--scale 8] [--safe]
import sys, math, random
import numpy as np
from px3 import Px
from px4 import HF, Overlay, zoom, ease, SAFE
from hand3 import Hand
from head4 import RAMP
import kit
from kit import W, H, hexa

OUT, ONLY, S = kit.args()
R = random.Random(6)
T_IN, T_FIX, T_OUT, T_END, DUR = 4.0, 16.0, 24.0, 29.6, 33.0

# ---------------- the bed at night ----------------
SHEET = ['#6f6a5e', '#8f897a', '#aba594', '#c4beac', '#d9d4c4', '#ebe7da']
BLANKET = ['#16301f', '#1f4429', '#2a5a35', '#387243', '#4b8a54', '#66a46a']
def bed(cramp=0.0, stretch=0.0, hand=0.0, night=True):
    h = HF(W, H); X, Y = h.xx, h.yy
    sheet = h.mat(SHEET); bl = h.mat(BLANKET); skin = h.mat(RAMP['skin']); nail = h.mat(RAMP['nail'], spec=.4, shin=30)
    folds = 2.6 * np.sin((X * .8 - Y * .45) / 21 + 1.2 * np.sin(Y / 55)) + 1.1 * np.sin((X + Y * .3) / 37 + 2) + 3 * np.exp(-((X - Y * .55 - 40) / 26) ** 2)
    h.add(np.ones((H, W), bool), folds, sheet)
    def cap(a, b, r0, r1, mat=skin, sq=.7):
        mk, zc, up, t, n = Hand.cap(h, np.array(a, float), np.array(b, float), r0, r1)
        z = zc + up * sq; m = mk & (z > h.Z); h.Z[m] = z[m]; h.M[m] = mat; return m, t, n
    # the leg: knee under the blanket (upper left), ankle lower right. Lengths in pixels, about 7.5 px per cm
    knee = np.array([36, 108.0]); d = np.array([.50, .866]); n = np.array([-.866, .50])        # n points to the calf side
    ank = knee + d * 186
    cap((*knee - d * 80, 30), (*knee, 32), 56, 46)                                          # the thigh end
    cap((*knee, 32), (*(knee + d * 100), 26), 42, 31)                                       # shin, upper
    cap((*(knee + d * 100), 26), (*ank, 19), 31, 19.5)                                      # shin, lower
    b0 = knee + d * 16 + n * (15 + 5 * cramp); b1 = knee + d * (96 - 18 * cramp) + n * (11 + 5 * cramp)
    cap((*b0, 28), (*b1, 25), 34 + 7 * cramp, 27 + 6 * cramp)                               # the calf: shorter and harder in a cramp
    cap((*(knee + d * 122), 18), (*(ank + d * 10 + n * 7), 16), 8, 7)                      # Achilles tendon
    cap((*(ank - n * 15), 21), (*(ank - n * 15 + d * 2), 21), 9.5, 9.5)                     # ankle bone
    pf = cramp * .55 - stretch * .85                                                        # the foot points (+) or is pulled back (-)
    fa = math.radians(52) + pf; fd = np.array([math.cos(fa) * 1.0, math.sin(fa)]); fd = np.array([-d[1] * math.cos(pf + .15) + d[0] * math.sin(pf + .15) * -1, d[0] * math.cos(pf + .15) + d[1] * math.sin(pf + .15)]) * np.array([-1, 1])
    fd = np.array([math.cos(math.radians(38) + pf * .9), math.sin(math.radians(38) + pf * .9)])
    heel = ank + d * 17 + n * 9
    cap((*heel, 16), (*(heel + d * 1), 16), 20, 20)                                         # heel
    ball = ank + d * 10 + fd * 104
    cap((*(ank + d * 5), 19), (*ball, 15), 21, 18, sq=.6)                                 # the foot
    cap((*(heel + fd * 10 + n * 2), 12), (*(ball + n * 8), 11), 15, 11, sq=.6)                 # the sole's edge
    fn = np.array([-fd[1], fd[0]])
    curl = cramp * .9 - stretch * .3
    for i, (off, L, r) in enumerate([(-17, 31, 9.6), (-4.5, 27, 6.6), (5, 24, 6.0), (13.5, 20, 5.5), (21, 16, 5.0)]):   # toes, the big one first
        base = ball + fn * off + fd * (11 - abs(off) * .3 - i * 1.6)
        td = fd * math.cos(curl) ; tip = base + td * L * (1 - .25 * curl)
        m, t, nn = cap((*base, 14), (*tip, 14 - 7 * curl), r, r * .9)
        nm = m & (t > .55) & (nn[2] > .72); h.M[nm] = nail
    # the blanket over the knee
    bm = h.poly([(-10, -10), (200, -10), (170, 50), (128, 104), (92, 142), (46, 172), (-10, 186)], 3)
    hb = HF.inflate(bm, 26) + 44 + 3 * np.sin(X / 13 + Y / 9) + 2.5 * np.sin(X / 29 - Y / 21)
    h.add(bm, hb, bl)
    st, _ = h.seg_dist([(200, -10), (170, 50), (128, 104), (92, 142), (46, 172), (-10, 186)])
    h.flat((np.abs(st - 5) < .6) & bm & ((X + Y) % 5 < 3), '#9cc79a')                       # the stitched hem
    if hand > 0:                                                                            # a hand pulls the toes toward the knee
        g = Hand('relaxed', left=False, cm=9.5).view(205, -20, 10)
        tp = ball + fd * 14; g.put(g.f['middle']['p'][2], (tp[0] + 90 * (1 - hand), tp[1] + 40 * (1 - hand), 0)); g.draw(h, skin, nail, z0=34)
    img = h.render(ink=(30, 14, 16), crease=1.15, shadow=.5, ao=.35).astype(np.float32)
    if False:                                           # the spasm: short white bolts off the calf
        cx, cy = (b0 + b1) / 2 + n * 50 + d * 30
        for i, (ox, oy, L) in enumerate([(-22, -30, 13), (-2, 2, 17), (14, 34, 13)]):
            x0, y0 = cx + ox, cy + oy
            for k in range(L):
                xx, yy = int(x0 - k * .87 + (2 if (k // 4) % 2 else -2)), int(y0 + k * .5)
                if 0 <= xx < W - 1 and 0 <= yy < H - 1: img[yy:yy + 2, xx:xx + 2] = 255
    # night: cool shade, a warm pool of lamp light from the top right
    glow = np.clip(1.15 - np.hypot(X - 250, Y - 40) / 420, 0, 1)[..., None]
    img = img * (np.array([.66, .66, .80]) * (1 - glow) + np.array([1.06, .96, .78]) * glow)
    wall = Y < 58 + .06 * X
    img[wall] = np.array([26, 22, 30]) + glow[wall] * np.array([70, 50, 20])
    lamp = (np.abs(X - 244) < 12 + (Y - 30) * .45) & (Y > 22) & (Y < 52); img[lamp] = (255, 214, 120)
    img[(np.abs(X - 244) < 2) & (Y >= 52) & (Y < 64)] = (60, 44, 30)
    img[(X > 168) & (X < 216) & (Y > 60) & (Y < 80)] = (10, 8, 8)
    return np.clip(img, 0, 255).astype(np.uint8), (float(b1[0]), float(b1[1] + 10)), ball

# ---------------- inside the muscle ----------------
p0 = Px(W, H); X, Y = p0.xx.astype(np.float32), p0.yy.astype(np.float32)
WX0, WX1, WY0, WY1 = 26, 216, 168, 334
_r = random.Random(11)
CA = [(_r.uniform(WX0 + 6, WX1 - 6), _r.uniform(WY0 + 6, WY1 - 6), _r.random(), _r.choice([(WX0 + 14, WY0 + 14), (WX1 - 14, WY0 + 14), (WX0 + 14, WY1 - 14), (WX1 - 14, WY1 - 14)])) for _ in range(120)]
def fibres(p, c, t):
    """the muscle bundle around the window: long fibres with cross stripes that crowd together as it contracts"""
    row = ((Y - 96) // 24); yc = 96 + row * 24 + 12; a = np.abs(Y - yc)
    per = 5.0 * (1 - .32 * c)
    stripe = (np.sin((X - 122 + row * 7) / per * 2 * math.pi) > .55)
    v = np.clip(.78 - a / 17 - .16 * stripe + .08 * np.sin(X / 31 + row), 0, 1)
    m = (Y >= 96) & (a < 11); p.paint(m, kit.MUS, v, outline=None)
    p.img[(Y >= 96) & (a >= 11)] = (58, 16, 30)
    for k in range(9):                                                   # nuclei on the edge of each fibre
        x = (k * 67 + 23) % W; y = 96 + ((k * 5) % 16) * 24 + 2
        mm = p.ell(x, y, 5, 1.6); p.paint(mm, ['#4a1a4a', '#7a3a7a'], .6, outline=None)
def muscle(t, c=0.0, ca=0.0, fire=0.0, flow=1.0, hurt=0.0):
    """c: contraction 0..1; ca: calcium in the fibre 0..1; fire: how hard the nerve fires 0..1; flow: blood flow 0..1"""
    p = Px(W, H); p.img[:] = kit.BG
    fibres(p, c, t)
    # the capillary under the window
    cy = 356 + 2 * np.sin(X / 28); m = np.abs(Y - cy) < 7 - 2.5 * c
    p.paint(m, kit.VES, np.clip(1 - np.abs(Y - cy) / 7, 0, 1), outline=None)
    for k in range(0, W + 16, 15):
        x = (k + t * 34 * flow + 20 * flow) % (W + 16) - 8
        mm = p.ell(x, 356 + 2 * math.sin(x / 28), 4.6, 3.2 - 1.2 * c); p.paint(mm, ['#b51e30', '#f06a6a', '#ff9a90'], .6, outline=None)
    # the window: one fibre opened
    win = (X > WX0) & (X < WX1) & (Y > WY0) & (Y < WY1)
    rc = 10; corner = np.zeros_like(win)
    for (cx, cy2) in ((WX0 + rc, WY0 + rc), (WX1 - rc, WY0 + rc), (WX0 + rc, WY1 - rc), (WX1 - rc, WY1 - rc)):
        corner |= ((X - cx) * (1 if cx < 120 else -1) < 0) & ((Y - cy2) * (1 if cy2 < 250 else -1) < 0) & (np.hypot(X - cx, Y - cy2) > rc)
    win &= ~corner
    ring = np.zeros_like(win)
    for dy, dx in ((2, 0), (-2, 0), (0, 2), (0, -2), (1, 1), (-1, -1), (1, -1), (-1, 1)): ring |= np.roll(win, (dy, dx), (0, 1))
    ring &= ~win
    p.img[win] = (36, 10, 24)
    p.img[ring] = (255, 96, 96) if (hurt and int(t * 8) % 2) else (226, 130, 150)
    L = 84 * (1 - .36 * c); zx = [121 - L, 121, 121 + L]
    for z in zx:                                                         # Z lines
        m = win & (np.abs(X - z - 1.5 * np.sin(Y / 2.2)) < 1.2); p.img[m] = (236, 196, 120)
    rows = np.arange(WY0 + 16, WY1 - 26, 20)
    for i, y in enumerate(rows):
        for sx in (zx[0] + L / 2, zx[1] + L / 2):                        # thick filaments with their heads
            m = win & (np.abs(X - sx) < 24) & (np.abs(Y - y) < 2); p.paint(m, ['#8e1f30', '#c8384a', '#f0707a'], np.clip(.9 - np.abs(Y - y) / 2.2, 0, 1), outline=None)
            hd = win & (np.abs(X - sx) < 23) & (np.abs(X - sx) > 4) & (np.abs(np.abs(Y - y) - 3.5) < 1) & ((X + int(t * 22 * c) * (1 if 1 else 1)) % 5 < 2); p.img[hd] = (240, 112, 122)
        for z in zx:                                                     # thin filaments, anchored on the Z lines
            for dy in (-7, 7):
                m = win & (np.abs(X - z) < 31) & (np.abs(X - z) > 1) & (np.abs(Y - y - dy) < 1.1)
                p.img[m] = (250, 226, 130); p.img[m & (X % 4 < 1)] = (190, 150, 60)
    for (cx, cy2) in ((WX0 + 15, WY1 - 13), (WX1 - 15, WY1 - 13), (121, WY1 - 12)):          # mitochondria
        m = p.ell(cx, cy2, 13, 6.5) & win; p.paint(m, ['#8a4a10', '#c47a22', '#eaa84a'], p.volume(m, R=6), outline='self')
        p.img[m & (np.abs(Y - cy2 - 3 * np.sin((X - cx) * .9)) < .8) & (np.abs(X - cx) < 9)] = (255, 226, 160)
    for (cx, cy2) in ((WX0 + 2, WY0 + 4), (WX1 - 2, WY0 + 4), (WX0 + 1, WY1 - 40), (WX1 - 1, WY1 - 40)):   # the calcium stores (SR): a lace of tubes
        for k in range(7):
            an = k * .9 + cx; ex, ey = cx + 9 * math.cos(an), cy2 + 9 * math.sin(an * 1.3)
            e = ((X - ex) / 7) ** 2 + ((Y - ey) / 5.5) ** 2; m = (e < 1) & (e > .45); p.img[m] = (226, 138, 60) if ca < .5 else (255, 190, 90)
    for (x, y, ph, home) in CA:                                          # calcium ions: out of the stores when ca rises, pumped home when it falls
        k = np.clip(ca * 1.6 - ph * .6, 0, 1)
        if k <= 0: continue
        px_, py_ = home[0] + (x - home[0]) * k + 2 * math.sin(t * 5 + ph * 40), home[1] + (y - home[1]) * k + 2 * math.cos(t * 4 + ph * 30)
        xi, yi = int(px_), int(py_)
        if WX0 + 2 < xi < WX1 - 3 and WY0 + 2 < yi < WY1 - 3: p.img[yi:yi + 2, xi:xi + 2] = (255, 244, 150); p.img[yi, xi] = (255, 255, 255)
    # the nerve: trunk, three end feet on the fibre, pulses running down
    nx = 121 + 4 * np.sin(Y / 17)
    trunk = (Y < WY0 - 20) & (np.abs(X - nx) < 5)
    p.paint(trunk, kit.NERVE, np.clip(1 - np.abs(X - nx + 1.5) / 5, 0, 1), outline='self')
    for dx in (-17, 0, 17):
        br = p.capsule(121 + 4 * math.sin((WY0 - 20) / 17), WY0 - 22, 121 + dx, WY0 - 7, 3.2, 3.2); p.paint(br, kit.NERVE, .55, outline='self')
        ft = p.ell(121 + dx, WY0 - 4, 7, 5); p.paint(ft, kit.NERVE, p.volume(ft, R=5), outline='self')
    if fire > 0:
        for k in range(4):
            yp = ((t * (60 + 80 * fire) + k * 22) % 88) + 80
            m = (trunk | (Y > WY0 - 24) & (Y < WY0)) & (np.abs(Y - yp) < 2.5) & (np.abs(X - nx) < 22) & (p.img.sum(-1) > 380)
            p.img[m] = (255, 255, 235)
        if int(t * (6 + 10 * fire)) % 2:
            for dx in (-17, 0, 17):
                for an in (-1.9, -1.57, -1.2):
                    x, y = int(121 + dx + 10 * math.cos(an)), int(WY0 - 4 - 10 * math.sin(-an)); 
                    p.img[max(0, y - 16):y - 12, x] = (255, 255, 255)
    return p.img

def arrows(o, y, k, inward=False):
    if k <= 0: return
    S_, u = o.S, o.u
    for (x, d) in ((34, -1), (208, 1)):
        d2 = -d if inward else d
        cx, cy = x * S_, y * S_; L, hw = 15 * S_ * d2, 7 * S_
        pts = [(cx - L * .5, cy - hw * .4), (cx + L * .1, cy - hw * .4), (cx + L * .1, cy - hw), (cx + L * .6, cy), (cx + L * .1, cy + hw), (cx + L * .1, cy + hw * .4), (cx - L * .5, cy + hw * .4)]
        o.d.polygon(pts, fill=(255, 255, 255), outline=(8, 10, 16), width=max(1, int(4 * u)))

def clock(o, z=1.0):
    if z > 1.05: return
    o.text(192, 62, '3:00', 34, (255, 150, 40), 'ma', '700', 0)
CUTS = (T_IN, T_OUT, T_END)
def frame(t):
    o = frame_(t)
    if '--safe' in sys.argv: o.guides()
    return o
def frame_(t):
    if t < T_IN:                                                         # 1. 3:00, the calf locks
        cr = ease((t - 1.5) / .5) * (1 - .08 * abs(math.sin(t * 9)))
        img, calf, _ = bed(cr)
        if 1.5 < t < 2.3: img = np.roll(img, R.choice([-2, 0, 2]), 1)
        z = 1 + 1.1 * ease((t - 2.9) / 1.0)
        o = Overlay(kit.mosaic(zoom(img, z, calf[0], calf[1]), t, CUTS), S); clock(o, z)
        if t < 3.3: o.title(96, 'התכווצות ברגל', 'באמצע הלילה?', size=80)
        return o
    if t < T_FIX:                                                        # 2. why it locks
        s = t - T_IN
        fire = ease((s - 3.2) / .8); ca = ease((s - 4.2) / 1.6); c = ease((s - 5.2) / 1.6)
        flow = 1 - .85 * c
        img = muscle(t, c, ca, fire, flow, hurt=s > 6.8)
        if 6.8 < s < 7.3: img = np.roll(img, R.choice([-2, 2]), 1)
        o = Overlay(kit.mosaic(img, t, CUTS), S); o.hud('בתוך השריר' if s < 3.2 else 'הילוך איטי', 'play')
        arrows(o, 250, 5.4 < s < 8.6, inward=True)
        o.label(118, 120, 214, 124, 'עצב', 'נותן לשריר פקודות', ease((s - .3) / .5) * (s < 3.0))
        o.label(60, 236, 214, 160, 'סיב שריר, מבפנים', 'חוטים שמחליקים זה על זה', ease((s - 1.1) / .5) * (s < 3.0))
        o.label(121, 162, 214, 124, 'העצב יורה', 'בלי הפסקה', ease((s - 3.3) / .5) * (s < 5.3))
        o.label(70, 200, 214, 124, 'סידן מציף את הסיב', 'והחוטים ננעלים', ease((s - 5.4) / .5) * (s < 8.6))
        o.label(150, 356, 214, 124, 'השריר נתקע מכווץ', 'הדם מתקשה לעבור, וזה כואב', ease((s - 8.8) / .5))
        return o
    if t < T_OUT:                                                        # 3. the stretch
        s = t - T_FIX
        fire = 1 - ease((s - 1.4) / 1.2); ca = 1 - ease((s - 2.6) / 2.2); c = 1 - ease((s - 3.2) / 2.4)
        img = muscle(t, c, ca, fire, 1 - .85 * c, hurt=s < 1.2)
        o = Overlay(kit.mosaic(img, t, CUTS), S); o.hud('מתיחה', 'play', bar=1 - c)
        arrows(o, 250, .5 < s < 6.0)
        o.label(121, 162, 214, 124, 'מותחים את השריר', 'והעצב נרגע', ease((s - .6) / .5) * (s < 3.2))
        o.label(WX0 + 16, WY0 + 16, 214, 124, 'הסידן נשאב חזרה', 'והחוטים משתחררים', ease((s - 3.3) / .5) * (s < 6.2))
        if s > 6.3: o.title(120, 'השריר משתחרר', 'והדם חוזר לזרום', size=74)
        return o
    if t < T_END:                                                        # 4. what to do
        s = t - T_OUT
        st = ease((s - .8) / 1.0) * (1 - .06 * abs(math.sin(s * 3)))
        img, calf, ball = bed(.9 * (1 - ease((s - 1.0) / 2.2)), st, ease(s / .8))
        o = Overlay(kit.mosaic(img, t, CUTS), S); clock(o)
        o.title(96, 'מושכים את כף הרגל', 'לכיוון הברך, ומחזיקים', size=66)
        return o
    s = t - T_END
    img = (BED0 * (1 - .7 * ease(s / .5))).astype(np.uint8)
    o = Overlay(kit.mosaic(img, t, CUTS), S)
    o.title(176, 'שלחו למי שמתעורר', 'מהתכווצויות בלילה', size=72)
    o.text(W / 2, 246, '@sapirkingdom', 44, (214, 224, 236), 'ma', '500', 5)
    return o
BED0 = bed(0)[0]

if ONLY:
    for t in ONLY: frame(t).frame().save(f'{OUT}/c{t}.png')
    sys.exit()
sy = kit.Synth(DUR)
sy.song(T_END, 112, [(52, 'm'), (48, 'M'), (55, 'M'), (50, 'M')], [76, None, 79, 76, 74, None, 71, None, 76, 79, 83, None, 81, 79, 76, None], lambda t0: T_FIX + 3 < t0 < T_OUT or T_OUT < t0 < T_END)
sy.thump(1.5, .4); sy.sweep(1.5, .9, 900, 1300, .05, .3); sy.sweep(T_IN - .3, .5, 1200, 150, .06)
for k in range(22): sy.note(1400, T_IN + 3.2 + k * .13, .04, .035, dec=30)
sy.sweep(T_IN + 5.2, 1.6, 300, 120, .05, .3); sy.thump(T_IN + 6.8, .35)
sy.sweep(T_FIX + .5, 2.5, 200, 600, .03, .3)
for k, f in enumerate([1046, 1318, 1568]): sy.note(f, T_FIX + 6.3 + k * .08, .3, .05)
for k, f in enumerate([523, 659, 784, 1046]): sy.note(f, T_END + .1 + k * .12, .5, .05, .25)
kit.render(OUT, 'cramp', frame, DUR, S, sy)
