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
def bed(cramp=0.0, stretch=0.0, hand=0.0, night=True, spark=0.0, aim=0.0, tsec=0.0):
    h = HF(W, H); X, Y = h.xx, h.yy
    sheet = h.mat(SHEET); bl = h.mat(BLANKET); skin = h.mat(RAMP['skin']); nail = h.mat(RAMP['nail'], spec=.4, shin=30)
    folds = 2.6 * np.sin((X * .8 - Y * .45) / 21 + 1.2 * np.sin(Y / 55)) + 1.1 * np.sin((X + Y * .3) / 37 + 2) + 3 * np.exp(-((X - Y * .55 - 40) / 26) ** 2)
    h.add(np.ones((H, W), bool), folds, sheet)
    # ----- the leg, from its anatomy (about 6.5 px per cm): a tibia 40 cm long, the calf widest a third of the way down,
    # a narrow ankle with both malleoli, the heel behind it, five metatarsal rays fanning to the toes -----
    from scipy.ndimage import gaussian_filter
    zb = np.full((H, W), -1e4, np.float32)
    def B(a, b, r0, r1, sq=.7):
        mk, zc, up, _, _ = Hand.cap(h, np.array(a, float), np.array(b, float), r0, r1)
        np.maximum(zb, np.where(mk, zc + up * sq, -1e4), out=zb)
    K = np.array([60.0, 66.0]); d = np.array([.28, .96]); n = np.array([-.96, .28]); LL = 188     # n points to the calf side
    A = K + d * LL
    ts = [-.25, 0, .14, .28, .45, .62, .80, .93, 1.0]; ws = [42, 35, 39 + 5 * cramp, 41 + 7 * cramp, 35 + 3 * cramp, 27, 20.5, 18, 19]; os_ = [0, 2, 5, 7, 5, 2, 0, 0, 0]
    zs_ = [34, 32, 31, 30, 27, 24, 21, 19, 19]
    P = [K + d * LL * tt + n * o for tt, o in zip(ts, os_)]
    for i in range(len(ts) - 1): B((*P[i], zs_[i]), (*P[i + 1], zs_[i + 1]), ws[i], ws[i + 1], .62)
    g0 = K + d * LL * (.06 + .05 * cramp) + n * (17 + 9 * cramp); g1 = K + d * LL * (.43 - .10 * cramp) + n * (11 + 10 * cramp)
    B((*g0, 27 + 8 * cramp), (*g1, 25 + 8 * cramp), 31 + 9 * cramp, 23 + 13 * cramp, .7); B((*(g0 - n * (30 + 4 * cramp) + d * 8), 30 + 6 * cramp), (*(g1 - n * (22 + 6 * cramp) - d * 6), 27 + 6 * cramp), 22 + 7 * cramp, 17 + 9 * cramp, .7)                             # the calf muscle: shorter, rounder and harder in a cramp
    B((*(K + d * LL * .05 - n * 13), 40), (*(K + d * LL * .9 - n * 5), 26), 11, 7, .6)    # the crest of the shin bone
    B((*(K + d * LL * .58 + n * 15), 20), (*(A + d * 12 + n * 15), 17), 8, 7, .7)          # Achilles tendon
    pass               # heel
    B((*(A - n * 17 - d * 3), 21), (*(A - n * 17 - d * 1), 21), 9.5, 9.5, .8)               # outer malleolus
    B((*(A + n * 15 - d * 6), 20), (*(A + n * 15 - d * 4), 20), 8.5, 8.5, .8)               # inner malleolus
    # the foot from its outer side: heel behind the ankle, the arch, the ball, five toes stepping back from the little one
    ph = math.radians(34 + 26 * cramp - 30 * stretch)                                       # how far the foot points away from the shin
    u = math.cos(ph) * (-n) + math.sin(ph) * d; v = -math.sin(ph) * (-n) + math.cos(ph) * d
    Fp = lambda a_, b_: A + u * a_ + v * b_
    B((*Fp(-17, 17), 15), (*Fp(-19, 22), 14), 18, 17, .75)                                  # heel
    B((*Fp(-4, 2), 19), (*Fp(40, 13), 19), 20, 15, .7); B((*Fp(40, 13), 19), (*Fp(80, 24), 17), 15, 12.5, .7)   # the instep down to the toes
    B((*Fp(-16, 24), 15), (*Fp(26, 22), 15), 15, 10.5, .7); B((*Fp(26, 22), 15), (*Fp(78, 30), 15), 10.5, 11, .7)   # the outer edge of the sole, with its arch
    B((*Fp(22, 16), 16), (*Fp(70, 24), 16), 13, 12, .6)
    lm = zb > -1e3
    wgt = gaussian_filter(lm.astype(np.float32), 1.7) + 1e-6; zsm = gaussian_filter(np.where(lm, zb, 0), 1.7) / wgt
    C = (g0 + g1) / 2 - n * (10 + 2 * cramp)                                                # the middle of the calf
    if cramp > 0:                                                                           # the knotted muscle: a groove between its two heads, taut fibres
        along = (X - C[0]) * d[0] + (Y - C[1]) * d[1]; across = (X - C[0]) * n[0] + (Y - C[1]) * n[1]
        ext = np.clip(1 - (along / (52 - 6 * cramp)) ** 2 - (across / 44) ** 2, 0, 1)
        zsm = zsm - cramp * 3.2 * np.exp(-((across + 2 + along * .12) / 2.2) ** 2) * (ext > .1)
        zsm = zsm + cramp * 1.1 * np.sin(across * .55 + along * .16) * ext
    m = lm & (zsm > h.Z); h.Z[m] = zsm[m]; h.M[m] = skin
    ball = Fp(84, 26); b0, b1 = g0, g1
    curl = cramp * .95 - stretch * .2
    for i, (a_, b_, L, r, z_) in enumerate([(100, 15, 27, 9.6, 7), (96, 19, 22, 7.2, 12), (92, 23, 20, 6.6, 17), (87, 27, 17, 6.0, 22), (81, 31, 14, 5.6, 27)]):   # big toe (far) to little toe (near)
        base = Fp(a_ - 10, b_); td = u * math.cos(curl * 1.1) + v * math.sin(curl * 1.1)
        tip = base + td * (L + 8) * (1 - .25 * curl)
        mk, zc, up, tt, nn = Hand.cap(h, np.array((*base, z_)), np.array((*tip, z_ - 1)), r, r * .9)
        z = zc + up * .75; mm = mk & (z > h.Z); h.Z[mm] = z[mm]; h.M[mm] = skin
        side = (h.xx - base[0]) * (-v[0]) + (h.yy - base[1]) * (-v[1])                    # toward the top of the toe
        h.M[mm & (tt > .66) & (side > r * .32) & (nn[2] > .35)] = nail
    # the blanket over the knee
    bm = h.poly([(-10, -10), (178, -10), (160, 26), (124, 50), (64, 64), (-10, 68)], 3)
    hb = HF.inflate(bm, 26) + 52 + 3 * np.sin(X / 13 + Y / 9) + 2.5 * np.sin(X / 29 - Y / 21)
    h.add(bm, hb, bl)
    st, _ = h.seg_dist([(178, -10), (160, 26), (124, 50), (64, 64), (-10, 68)])
    h.flat((np.abs(st - 5) < .6) & bm & ((X + Y) % 5 < 3), '#9cc79a')                       # the stitched hem
    if hand > 0:                                                                            # a hand pulls the toes toward the knee
        g = Hand('relaxed', left=False, cm=6.8).view(250, -25, 10)
        tp = ball + u * 22 - v * 4; g.put(g.f['middle']['p'][2], (tp[0] + 60 * (1 - hand), tp[1] - 90 * (1 - hand), 0)); g.draw(h, skin, nail, z0=34)
    img = h.render(ink=(30, 14, 16), crease=1.15, shadow=.5, ao=.35).astype(np.float32)
    if cramp > 0:                                                                           # the cramped calf flushes red
        along = (X - C[0]) * d[0] + (Y - C[1]) * d[1]; across = (X - C[0]) * n[0] + (Y - C[1]) * n[1]
        wgt_ = np.clip(1.25 - (along / 62) ** 2 - (across / 50) ** 2, 0, 1) * cramp * .5 * (h.M == skin)
        img = img * (1 - wgt_[..., None]) + (img * np.array([1.02, .62, .56]) + np.array([24, 0, 0])) * wgt_[..., None]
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
    wall = (Y < 34 + .04 * X) & ~((h.M == bl) | (h.M == skin))
    img[wall] = np.array([26, 22, 30]) + glow[wall] * np.array([70, 50, 20])
    stand = (X > 156) & (Y < 94) & (Y >= 34 + .04 * X) & ~((h.M == bl) | (h.M == skin)); img[stand] = (52, 36, 26); img[stand & (Y > 88)] = (30, 20, 16)
    lamp = (np.abs(X - 244) < 10 + (Y - 30) * .45) & (Y > 26) & (Y < 54); img[lamp] = (255, 214, 120)
    img[(np.abs(X - 244) < 2) & (Y >= 54) & (Y < 70)] = (90, 66, 40)
    img[(X > 166) & (X < 216) & (Y > 66) & (Y < 86)] = (10, 8, 8)
    def line(x0, y0, x1, y1, col, w=1):
        nn_ = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for k in range(nn_ + 1):
            xx, yy = int(round(x0 + (x1 - x0) * k / nn_)), int(round(y0 + (y1 - y0) * k / nn_))
            if 0 <= xx < W - w and 0 <= yy < H - w: img[yy:yy + w, xx:xx + w] = col
    if spark > 0:                                                                           # the nerve storm: a ring and bolts around the calf
        rr = 44 + 10 * (1 - spark); rs = random.Random(int(tsec * 12))
        for k in range(72):
            an = k * math.pi / 36; line(C[0] + rr * math.cos(an), C[1] + rr * math.sin(an), C[0] + rr * math.cos(an + .09), C[1] + rr * math.sin(an + .09), (255, 244, 214), 2)
        for k in range(13):
            an = k * 2 * math.pi / 13 + rs.uniform(-.1, .1); r0 = rr + 3; px_, py_ = C[0] + r0 * math.cos(an), C[1] + r0 * math.sin(an)
            for j in range(4):
                r1 = r0 + 7; an2 = an + rs.uniform(-.28, .28); qx, qy = C[0] + r1 * math.cos(an2), C[1] + r1 * math.sin(an2)
                line(px_, py_, qx, qy, (255, 196, 50), 3); line(px_, py_, qx, qy, (255, 248, 200), 1); px_, py_, r0 = qx, qy, r1
    if aim > 0:                                                                             # the viewfinder that takes us inside
        s_ = 13 + 8 * (1 - aim)
        for sx_ in (-1, 1):
            for sy_ in (-1, 1):
                cx_, cy_ = C[0] + sx_ * s_, C[1] + sy_ * s_
                line(cx_, cy_, cx_ - sx_ * 7, cy_, (255, 255, 255), 2); line(cx_, cy_, cx_, cy_ - sy_ * 7, (255, 255, 255), 2)
    return np.clip(img, 0, 255).astype(np.uint8), (float(C[0]), float(C[1])), ball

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
    o.text(191, 68.5, '3:00', 36, (255, 150, 40), 'ma', '700', 0)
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
