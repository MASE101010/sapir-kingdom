# "התכווצות ברגל באמצע הלילה": the night leg cramp. The leg is built from 3D capsules in the px4 z-buffer,
# the muscle fibre is a layered section with sliding filaments.
# Usage: python3 cramp.py OUTDIR [--frames t1,t2,...] [--scale 8] [--safe]
import sys, math, random
import numpy as np
from px3 import Px
from px4 import HF, Overlay, zoom, ease, SAFE, BAYER
from hand3 import Hand
from head4 import RAMP
import kit
from kit import W, H, hexa

OUT, ONLY, S = kit.args()
R = random.Random(6)
T_IN, T_FIX, T_OUT, T_END, DUR = 4.0, 16.0, 24.0, 29.6, 33.0

# ---------------- the bed at night ----------------
SHEET = ['#57493a', '#766751', '#8f806a', '#a8997f', '#bdaf95', '#d3c8b0']
BLANKET = ['#1f2e1e', '#2c3f2a', '#3a5236', '#4a6644', '#5c7a54', '#718f66', '#8aa67c']
SKIN = ['#3e170e', '#96402a', '#d67c56', '#f2a67c', '#fdcaa4']
NAILC = ['#c98672', '#eeb49e', '#fcd6c4', '#fff0e6']
TX = lambda x, y: ((x - 135) * .8 + 126, (y - 99) * .8 + 64)
LEFT = [(39, 99), (49, 124), (56, 150), (69, 180), (88, 210), (109, 240), (122, 270), (126, 296), (116, 315), (114, 334), (124, 349), (142, 366), (155, 384), (163, 398)]
RIGHT = [(231, 392), (224, 380), (206, 349), (192, 319), (183, 292), (175, 270), (166, 240), (160, 210), (157, 180), (151, 150), (145, 124), (136, 99)]
TOES = [((171, 403), (199, 432), 12.5), ((188, 398), (214, 427), 9.2), ((201, 392), (225, 420), 8.4), ((212, 386), (232, 411), 7.8), ((221, 380), (238, 401), 7.2)]
def bed(cramp=0.0, stretch=0.0, hand=0.0, night=True, spark=0.0, aim=0.0, tsec=0.0):
    """the leg as in the reference: seen from above, calf to the left, the foot's back toward us. Contour first (the silhouette
    is what makes a leg a leg), then the forms inside it: calf belly, shin bone, ankle bones, tendons, toes"""
    h = HF(W, H); X, Y = h.xx.astype(np.float32), h.yy.astype(np.float32)
    sheet = h.mat(SHEET, levels=[.14, .30, .47, .66, .86]); bl = h.mat(BLANKET); skin = h.mat(SKIN, spec=.42, shin=22, levels=[.05, .17, .50, .975]); nail = h.mat(['#3e170e', '#96402a', '#e39672', '#f9c0a0', '#ffe2cc'], spec=.6, shin=14, levels=[.05, .17, .40, .80])
    rs = random.Random(3); z = np.zeros((H, W), np.float32)
    for k in range(26):                                                  # wrinkles of the sheet: long soft ridges
        cx, cy = rs.uniform(0, W), rs.uniform(90, H); an = rs.uniform(-.5, .25); L, wd = rs.uniform(22, 60), rs.uniform(2.2, 4.5)
        u_ = (X - cx) * math.cos(an) + (Y - cy) * math.sin(an); v_ = -(X - cx) * math.sin(an) + (Y - cy) * math.cos(an)
        z += rs.uniform(1.6, 3.4) * np.exp(-(u_ / L) ** 2 - (v_ / wd) ** 2)
    h.add(np.ones((H, W), bool), z + 1.2 * np.sin(X / 41 + Y / 67), sheet)
    ank = np.array(TX(150, 300)); fs = 1 - .2 * stretch
    def P(p, foot=False):
        q = np.array(TX(*p), float)
        return tuple(ank + (q - ank) * fs) if foot else tuple(q)
    bulge = [0, 7, 13, 15, 10, 4, 0]
    left = [P((x - (bulge[i] * cramp if i < 7 else 0), y - (bulge[i] * cramp * .25 if i < 7 else 0)), i > 8) for i, (x, y) in enumerate(LEFT)]
    right = [P((x + (3 * cramp if i > 7 else 0), y), i < 3) for i, (x, y) in enumerate(RIGHT)]
    leg = h.poly(left + right, 2)
    hg = HF.inflate(leg, 30) * .9
    C = np.array(TX(93 - 4 * cramp, 176))
    hg = hg + h.gauss(C[0], C[1], 15 + 5 * cramp, 36 - 6 * cramp, 5 + 13 * cramp, .42)                      # the calf belly
    hg = hg + h.gauss(*TX(120, 170), 9, 34, 3 + 3 * cramp, .30)                                              # its inner head
    hg = hg + h.gauss(*TX(153, 292), 5.5, 7, 5.5) + h.gauss(*TX(127, 300), 6, 9, 3)                          # ankle bones
    hg = hg + h.gauss(*TX(150, 215), 5, 60, 3.2, .22)                                                        # the crest of the shin
    if cramp > 0:
        al = (X - C[0]) * .44 + (Y - C[1]) * .90; ac = (X - C[0]) * .90 - (Y - C[1]) * .44
        ext = np.clip(1 - (al / 40) ** 2 - (ac / 26) ** 2, 0, 1)
        hg = hg - cramp * 2.6 * np.exp(-((ac - 7 - al * .1) / 1.8) ** 2) * (ext > .05) + cramp * .9 * np.sin(ac * .6 + al * .2) * ext
    h.add(leg, hg, skin, z0=8)
    for i, (tb, _, _) in enumerate(TOES):                                # tendons fanning over the back of the foot
        hh_ = h.tube([P((150 + i * 4, 322 - i * 2), True), P(((158 + tb[0]) / 2 + 2, (318 + tb[1]) / 2 - 3), True), P(tb, True)], 2.4, 1.5 + .8 * cramp, fade=lambda q: np.clip(q * 4, 0, 1))
        h.Z[leg] += hh_[leg]
    hh_ = h.tube([P((120, 262)), P((121, 300)), P((118, 328), True)], 3.4, 2.2); h.Z[leg] += hh_[leg]   # Achilles tendon
    curl = .3 * cramp
    for i, (tb, tp, r) in enumerate(TOES):                               # toes, each a small cylinder with a nail
        a_ = np.array(P(tb, True)); b_ = np.array(P(tp, True)); b_ = a_ + (b_ - a_) * (1 - curl) * fs ** .5
        m_, hh_ = h.capsule(a_, b_, r * .92, r * .86); h.add(m_, hh_ * .9, skin, z0=6 + i * 5.2)
        nm = (h.ell(*(a_ + (b_ - a_) * .9), r * .46, r * .34, .75) < 1) & m_ & (h.M == skin); h.M[nm] = nail
    # the blanket: thick, folded, with a paler hem
    bpts = [(-10, -10), (150, -10), (166, 30), (170, 66), (160, 84), (140, 78), (100, 72), (52, 84), (-10, 104)]
    bm = h.poly(bpts, 3)
    hb = HF.inflate(bm, 22) + 40 + 4 * np.sin(X / 11 - Y / 23) + 3 * np.sin(X / 27 + Y / 9)
    h.add(bm, hb, bl)
    st, _ = h.seg_dist([(166, 30), (170, 66), (160, 84), (140, 78), (100, 72), (52, 84), (-10, 104)])
    hem = bm & (st < 6.5); h.Z[hem] += 2.5 * np.sin(np.clip(st[hem] / 6.5, 0, 1) * math.pi)
    img = h.render(light=(.52, -.48, .70), amb=.40, shadow=.46, ao=.5, crease=2.6, dither=.45, down=2, rim=True).astype(np.float32)
    img[hem & (np.abs(st - 3.2) < 1.3)] = img[hem & (np.abs(st - 3.2) < 1.3)] * .55 + np.array([150, 176, 136]) * .45
    if cramp > 0:                                                        # the cramped calf flushes red
        al = (X - C[0]) * .44 + (Y - C[1]) * .90; ac = (X - C[0]) * .90 - (Y - C[1]) * .44
        wgt_ = np.clip(1.3 - (al / 62) ** 2 - (ac / 44) ** 2, 0, 1) * cramp * .55 * (h.M == skin)
        img = img * (1 - wgt_[..., None]) + (img * np.array([1.0, .66, .58]) + np.array([22, 0, 0])) * wgt_[..., None]
    # the night table: a dark wall, a lamp and its dithered pool of light, the clock
    free = ~((h.M == bl) | (h.M == skin))
    wall = (Y < 26 + .05 * X) & (h.M != bl); stand = (X > 172) & (Y >= 26 + .05 * X) & (Y < 96) & (h.M != bl)
    gl = np.clip(1.25 - np.hypot(X - 232, (Y - 46) * 1.2) / 70, 0, 1)
    pal = np.array([(28, 20, 18), (48, 34, 24), (78, 56, 32), (118, 88, 44), (164, 128, 62), (206, 170, 86)], np.float32)
    gi = np.clip(np.floor(gl * 5 + (BAYER[h.yy.astype(int) % 4, h.xx.astype(int) % 4] - .5) * 1.1), 0, 5).astype(int)
    img[wall] = pal[gi][wall]; img[stand] = (pal[np.clip(gi - 1, 0, 5)] * .8)[stand]; img[stand & (Y > 90)] = (22, 16, 14)
    warm = (np.clip(1.1 - np.hypot(X - 232, Y - 60) / 260, 0, 1) * .16)[..., None] * (~wall & ~stand)[..., None]
    img = img * (1 + warm * np.array([1.0, .7, .2]))
    lamp = (np.abs(X - 232) < 11 + (Y - 24) * .42) & (Y > 22) & (Y < 50); img[lamp] = (255, 220, 130); img[lamp & (np.abs(X - 232) < 5)] = (255, 240, 180)
    img[(np.abs(X - 232) < 2) & (Y >= 50) & (Y < 68) & (h.M != bl)] = (120, 90, 50)
    img[(X > 176) & (X < 222) & (Y > 68) & (Y < 86) & (h.M != bl)] = (10, 8, 8)
    def line(x0, y0, x1, y1, col, w=1):
        nn_ = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for k in range(nn_ + 1):
            xx, yy = int(round(x0 + (x1 - x0) * k / nn_)), int(round(y0 + (y1 - y0) * k / nn_))
            if 0 <= xx < W - w and 0 <= yy < H - w: img[yy:yy + w, xx:xx + w] = col
    if spark > 0:                                                        # the nerve storm: a ring and bolts around the calf
        rr = 40 + 10 * (1 - spark); r2 = random.Random(int(tsec * 12))
        for k in range(72):
            an = k * math.pi / 36; line(C[0] + rr * math.cos(an), C[1] + rr * math.sin(an), C[0] + rr * math.cos(an + .09), C[1] + rr * math.sin(an + .09), (255, 244, 214), 2)
        for k in range(13):
            an = k * 2 * math.pi / 13 + r2.uniform(-.1, .1); r0 = rr + 3; px_, py_ = C[0] + r0 * math.cos(an), C[1] + r0 * math.sin(an)
            for j in range(4):
                r1 = r0 + 7; an2 = an + r2.uniform(-.28, .28); qx, qy = C[0] + r1 * math.cos(an2), C[1] + r1 * math.sin(an2)
                line(px_, py_, qx, qy, (255, 196, 50), 3); line(px_, py_, qx, qy, (255, 248, 200), 1); px_, py_, r0 = qx, qy, r1
    if aim > 0:
        s_ = 12 + 8 * (1 - aim)
        for sx_ in (-1, 1):
            for sy_ in (-1, 1):
                cx_, cy_ = C[0] + sx_ * s_, C[1] + sy_ * s_
                line(cx_, cy_, cx_ - sx_ * 6, cy_, (255, 255, 255), 2); line(cx_, cy_, cx_, cy_ - sy_ * 6, (255, 255, 255), 2)
    tip = np.array(P(TOES[1][1], True))
    return np.clip(img, 0, 255).astype(np.uint8), (float(C[0]), float(C[1])), tip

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
    return np.repeat(np.repeat(p.img[1::2, 1::2], 2, 0), 2, 1)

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
    o.text(199, 70, '3:00', 34, (255, 150, 40), 'ma', '700', 0)
CUTS = (T_IN, T_OUT, T_END)
def frame(t):
    o = frame_(t)
    if '--safe' in sys.argv: o.guides()
    return o
def frame_(t):
    if t < T_IN:                                                         # 1. 3:00, the calf locks
        cr = ease((t - 1.5) / .5) * (1 - .08 * abs(math.sin(t * 9)))
        img, calf, _ = bed(cr, spark=(max(0, 1 - abs(t - 1.75) / .5) if 1.3 < t < 2.3 else 0), aim=ease((t - 2.4) / .4) if t > 2.4 else 0, tsec=t)
        if 1.5 < t < 2.3: img = np.roll(img, R.choice([-2, 0, 2]), 1)
        z = 1 + 2.2 * ease((t - 3.0) / .9)
        o = Overlay(kit.mosaic(zoom(img, z, calf[0], calf[1]), t, CUTS), S); clock(o, z)
        if t < 3.3: o.text(68, 308, 'התכווצות ברגל', 60, (255, 255, 255), 'ma', '800', 9); o.text(68, 326, 'באמצע הלילה?', 60, (255, 208, 70), 'ma', '800', 9)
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
        o.title(318, 'מושכים את כף הרגל', 'לכיוון הברך, ומחזיקים', size=60)
        if s > .6:                                                     # an arrow from the toes toward the knee
            bx_, by_ = (ball[0] + 26) * S, (ball[1] + 6) * S; q = S * (1 + .12 * math.sin(s * 5))
            pts = [(-4, 30), (-4, 6), (-11, 6), (0, -12), (11, 6), (4, 6), (4, 30)]
            ca, sa = math.cos(-.35), math.sin(-.35)
            o.d.polygon([(bx_ + (x * ca - y * sa) * q, by_ + (x * sa + y * ca) * q) for x, y in pts], fill=(96, 244, 136), outline=(8, 10, 16), width=max(1, int(4 * o.u)))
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
