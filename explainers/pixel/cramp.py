# "התכווצות ברגל באמצע הלילה": the night leg cramp. The leg is built from 3D capsules in the px4 z-buffer,
# the muscle fibre is a layered section with sliding filaments.
# Usage: python3 cramp.py OUTDIR [--frames t1,t2,...] [--scale 8] [--safe]
import sys, math, random
import numpy as np
from px3 import Px
from px4 import HF, Overlay, zoom, ease, SAFE, BAYER, chaikin
from hand3 import Hand
from head4 import RAMP
import kit
from kit import W, H, hexa

OUT, ONLY, S = kit.args()
R = random.Random(6)
T_IN, T_FIX, T_OUT, T_END, DUR = 4.0, 16.0, 24.0, 29.6, 33.0

# ---------------- the bed at night ----------------
SHEET = ['#57493a', '#766751', '#8f806a', '#a8997f', '#bdaf95', '#d3c8b0']
BLANKET = ['#172416', '#263a25', '#375034', '#4b6844', '#62805a', '#7f9a72']
HEM = ['#263a25', '#46623f', '#6b8862', '#8ba680', '#a8bf9a']
SKIN = ['#5a2014', '#b4502c', '#ec9666', '#f8b080', '#fdd2aa']
# the lower leg and foot seen from above, measured along its axis: station, half-width to the calf side, to the shin side
AXIS = [(76, 76), (88, 109), (94, 125), (99, 141), (105, 157), (110, 172), (115, 188), (121, 204), (126, 220), (132, 236), (137, 252), (143, 268), (148, 284),
        (154, 300), (159, 312), (165, 325), (171, 337), (176, 350), (182, 362), (188, 374), (193, 387), (199, 399)]
LW = [40, 43, 48, 49, 48, 45, 41, 35, 29, 26, 23, 22, 22, 36, 44, 43, 37, 31, 28, 29, 31, 24]
RW = [38, 40, 42, 43, 44, 44, 43, 39, 34, 31, 30, 28, 27, 28, 27, 25, 24, 23, 20, 19, 19, 16]
TOES = [((171, 402), (199, 432), 11.5), ((186, 397), (214, 426), 8.6), ((197, 391), (225, 419), 8.0), ((206, 385), (232, 410), 7.4), ((213, 379), (238, 400), 6.6)]
DIG = {'3': ['###', '..#', '###', '..#', '###'], '0': ['###', '#.#', '#.#', '#.#', '###'], ':': ['.', '#', '.', '#', '.']}
def bed(cramp=0.0, stretch=0.0, hand=0.0, night=True, spark=0.0, aim=0.0, tsec=0.0):
    """the bedroom shot. Everything comes from measurements of a real leg seen from above: the limb is its axis plus the
    half-width to each side, a round cross-section, then the forms on it (calf belly, shin crest, ankle bone, tendons)"""
    h = HF(W, H); X, Y = h.xx.astype(np.float32), h.yy.astype(np.float32)
    sheet = h.mat(SHEET, levels=[.15, .33, .52, .74, .93]); bl = h.mat(BLANKET, levels=[.14, .30, .48, .68, .88]); hemm = h.mat(HEM, levels=[.2, .42, .66, .9])
    skin = h.mat(SKIN, spec=.6, shin=20, lit=.86, levels=[.05, .20, .50, .968]); nail = h.mat(['#5a2014', '#b4502c', '#f0a47c', '#fcc8a6', '#ffe6d2'], spec=.6, shin=14, lit=.9, levels=[.05, .2, .42, .8])
    # ----- the sheet: slow swells and a few long wrinkles, each a ridge that catches the lamp and throws a shade -----
    rs = random.Random(11); z = 2.5 * np.sin(X / 52 + Y / 83 + 1) + 2.0 * np.sin(X / 37 - Y / 61)
    for (cx, cy, an, L, wd, am) in [(40, 250, -.5, 46, 5, 4.5), (60, 330, -.2, 60, 6, 4), (30, 410, -.1, 50, 5, 3.5), (150, 455, -.05, 80, 6, 3.5), (232, 200, -.45, 44, 5, 4.5),
                                    (238, 262, -.3, 40, 4.5, 4), (236, 330, -.15, 46, 5, 4), (110, 300, -1.0, 26, 4, 3.5), (96, 356, -.7, 30, 4, 3.5), (226, 420, .1, 40, 5, 3), (30, 170, -.3, 36, 5, 4), (252, 146, -.4, 30, 4, 3.5)]:
        u_ = (X - cx) * math.cos(an) + (Y - cy) * math.sin(an); v_ = -(X - cx) * math.sin(an) + (Y - cy) * math.cos(an)
        z += am * np.exp(-(u_ / L) ** 4 - (v_ / wd) ** 2)
    h.add(np.ones((H, W), bool), z, sheet)
    # ----- the leg -----
    ank = np.array(AXIS[13], float); fs = 1 - .2 * stretch
    def P(p, foot=True): q = np.array(p, float); return tuple(ank + (q - ank) * fs) if foot else tuple(q)
    bul = np.array([.3, .6, .9, 1, 1, .8, .5, .2] + [0] * 14)
    axis = [P(p, i > 13) for i, p in enumerate(AXIS)]
    lw = np.array(LW, float) + cramp * 11 * bul; rw = np.array(RW, float) + cramp * 5 * bul
    leg, hg, par = h.limb(axis, lw, rw, k=.62)
    C = np.array((96 - 5 * cramp, 150.0))
    hg = hg + h.gauss(C[0] - 14, C[1], 13 + 4 * cramp, 34 - 5 * cramp, 3 + 11 * cramp, .32)                  # the outer head of the calf
    hg = hg + h.gauss(C[0] + 16, C[1] + 16, 10, 30, 2 + 5 * cramp, .32)                                      # its inner head
    hg = hg + h.tube([(112, 112), (128, 180), (146, 250), (156, 292)], 4.2, 3.0)                             # the crest of the shin bone: the long highlight
    hg = hg + h.gauss(*P((158, 290)), 6, 8, 6) - h.tube([P((136, 250)), P((141, 276)), P((150, 298))], 4, 2.6)   # ankle bone, and the hollow beside the heel cord
    hg = hg + h.tube([P((170, 318)), P((184, 350)), P((196, 384))], 5, 3.0)                                  # the ridge of the instep
    for i, (tb, _, _) in enumerate(TOES):                                                                    # tendons to the toes
        hg = hg + h.tube([P((160 + i * 3, 322 - i * 2)), P(((162 + tb[0]) / 2 + 3, (320 + tb[1]) / 2 - 2)), P(tb)], 2.4, 1.5 + .9 * cramp, fade=lambda q: np.clip(q * 4, 0, 1))
    if cramp > 0:                                                                                            # the knot: a groove between the two heads, taut fibres
        al = (X - C[0]) * .32 + (Y - C[1]) * .95; ac = (X - C[0]) * .95 - (Y - C[1]) * .32
        ext = np.clip(1 - (al / 44) ** 2 - (ac / 34) ** 2, 0, 1)
        hg = hg - cramp * 3.0 * np.exp(-((ac - 3 - al * .1) / 2.2) ** 2) * (ext > .05) + cramp * 1.0 * np.sin(ac * .5 + al * .16) * ext
    h.add(leg, hg, skin, z0=7)
    curl = .3 * cramp
    ends = []; toesm = np.zeros((H, W), bool); nails = np.zeros((H, W), bool); seps = np.zeros((H, W), bool)
    for i, (tb, tp, r) in enumerate(TOES):
        a_ = np.array(P(tb)); b_ = np.array(P(tp)); b_ = a_ + (b_ - a_) * (1 - curl) * fs ** .5; ends.append((a_, b_, r))
        m_, hh_ = h.capsule(a_, b_, r, r * .9); h.add(m_, hh_ * .75, skin, z0=9 + i * .6); toesm |= m_
        nails |= (h.ell(*(a_ + (b_ - a_) * .88), r * .42, r * .30, .8) < 1) & m_
    for i in range(4):                                                                                       # the dark line between two toes, as an artist draws it
        (a0, b0_, r0), (a1, b1_, r1) = ends[i], ends[i + 1]
        w0 = r0 / (r0 + r1); p0_ = a0 + (a1 - a0) * w0; p1_ = b0_ + (b1_ - b0_) * w0
        d_, _ = h.seg_dist([tuple(p0_ + (p1_ - p0_) * .50), tuple(p0_ + (p1_ - p0_) * .96)]); seps |= d_ < 1.1
    # ----- the blanket: heavy folds running down to a thick hem -----
    bpts = [(-10, -10), (150, -10), (184, 56), (206, 140), (203, 172), (188, 176), (168, 140), (136, 108), (92, 92), (40, 90), (-10, 106)]
    hemline = bpts[3:]
    bm = h.poly(bpts, 3)
    ang = np.arctan2(Y + 30, X + 60); rad = np.hypot(X + 60, Y + 30)
    hb = HF.inflate(bm, 26) * .8 + 46 + 5.5 * np.sin(ang * 23 + 1.4 * np.sin(rad / 37)) * np.clip(rad / 120, .3, 1) + 2.5 * np.sin(ang * 51 + rad / 23)
    h.add(bm, hb, bl)
    st, _ = h.seg_dist(chaikin(hemline, 3, closed=False))
    hem = bm & (st < 8); h.M[hem] = hemm; h.Z[hem] = (46 + 6 + 4.5 * np.sqrt(np.clip(1 - ((st - 4) / 4) ** 2, 0, 1)))[hem]
    h.flat(hem & (np.abs(st - 6.2) < 1.0) & (((X + Y) // 2) % 4 < 2), HEM[1])                                # the stitching
    img = h.render(light=(.52, -.48, .70), amb=.40, shadow=.5, ao=.5, crease=3.6, dither=.9, down=2, rim=True, soft=3.0).astype(np.float32)
    # ----- the leg is painted the way a pixel artist paints it, not lit: a flat base, one shade band on the side away
    # from the lamp, a few highlight strokes on the ridges, short inner lines, a two-tone outline. Clean shapes, no noise -----
    vis = (h.M == skin)[::2, ::2]; full = (leg | toesm)[::2, ::2]; hh2, ww2 = full.shape
    def sh(m, dx, dy):
        o = np.zeros_like(m); o[max(0, dy):hh2 + min(0, dy), max(0, dx):ww2 + min(0, dx)] = m[max(0, -dy):hh2 - max(0, dy), max(0, -dx):ww2 - max(0, dx)]; return o
    def stroke(pts, r0, r1): return (h.tube(pts, r0, 1.0, fade=lambda q: 1 - (1 - r1 / r0) * q) > 0)[::2, ::2]
    idx = np.full((hh2, ww2), 3)
    band = full & ~sh(full, 5, -3); band |= full & ~sh(full, 9, -4) & (par < .42)[::2, ::2]                   # wider on the calf
    band |= stroke([P((138, 252)), P((143, 278)), P((151, 300))], 2.6, 1.4)                                  # the hollow beside the heel cord
    band |= stroke([P((152, 297)), P((159, 301)), P((166, 295))], 1.6, 1.2)                                  # under the ankle bone
    if cramp > .4:
        for o_ in (-13, -3, 8): band |= stroke([(C[0] + o_ - 6, C[1] - 26), (C[0] + o_, C[1]), (C[0] + o_ + 9, C[1] + 30)], 1.5, 1.0)   # taut fibres
    idx[band] = 2; idx[(st < 22)[::2, ::2]] = 2
    chk = (np.add.outer(np.arange(hh2), np.arange(ww2)) % 2 == 0); s2 = idx == 2
    idx[(idx == 3) & (sh(s2, 1, 0) | sh(s2, -1, 0) | sh(s2, 0, 1) | sh(s2, 0, -1)) & chk] = 2                 # one dithered row softens the border
    hi = stroke([(126, 128), (133, 182), (147, 250), (155, 286)], 4.4, 1.5) | stroke([P((171, 318)), P((184, 350)), P((195, 382))], 3.4, 1.4) \
        | stroke([P((163, 332)), P((172, 356)), P((180, 378))], 1.5, 1.0) | (h.ell(*P((159, 289)), 3.6, 4.6) < 1)[::2, ::2] | nails[::2, ::2]
    idx[hi & (idx == 3)] = 4
    idx[(st < 9)[::2, ::2]] = 1; idx[seps[::2, ::2]] = 1
    inner = sh(full, 1, 0) & sh(full, -1, 0) & sh(full, 0, 1) & sh(full, 0, -1); ol = full & ~inner
    idx[ol] = 1; idx[ol & (~sh(full, 1, 0) | ~sh(full, 0, -1))] = 0
    pal_ = np.array([[int(c[k:k + 2], 16) for k in (1, 3, 5)] for c in SKIN], np.float32)
    up = np.repeat(np.repeat(pal_[idx], 2, 0), 2, 1); vm = np.repeat(np.repeat(vis, 2, 0), 2, 1); img[vm] = up[vm]
    if cramp > 0:
        al = (X - C[0]) * .32 + (Y - C[1]) * .95; ac = (X - C[0]) * .95 - (Y - C[1]) * .32
        wgt_ = np.clip(1.3 - (al / 70) ** 2 - (ac / 52) ** 2, 0, 1) * cramp * .5 * (h.M == skin)
        img = img * (1 - wgt_[..., None]) + (img * np.array([1.0, .68, .60]) + np.array([20, 0, 0])) * wgt_[..., None]
    # ----- the night table: wall, lamp with a dithered halo, a wooden top, the clock -----
    B4 = BAYER[(h.yy.astype(int) // 2) % 4, (h.xx.astype(int) // 2) % 4]
    back = h.M == sheet
    edge = 132 + (X - 190) * .32                                                                             # the far edge of the mattress
    room = back & (Y < edge) & (X > 150)
    gl = np.clip(1.2 - np.hypot(X - 246, (Y - 58) * 1.15) / 82, 0, 1)
    pal = np.array([(34, 22, 18), (52, 34, 24), (76, 52, 30), (108, 78, 40), (146, 110, 54), (188, 150, 76)], np.float32)
    gi = np.clip(np.floor(gl * 5 + (B4 - .5) * 1.0), 0, 5).astype(int)
    img[room] = pal[gi][room]
    top = room & (Y > 92) & (Y < 100); img[top] = (pal[np.clip(gi + 1, 0, 5)] * np.array([1.1, .9, .7]))[top]   # the table top catches the light
    front = room & (Y >= 100); img[front] = (pal[np.clip(gi - 1, 0, 5)] * .82)[front]
    img[front & (np.abs(Y - 112 - (X - 190) * .1) < 1.2)] = (24, 16, 12); img[front & (np.abs(X - 236) < 5) & (np.abs(Y - 121) < 2)] = (196, 150, 60)
    img[back & (Y >= edge) & (Y < edge + 3) & (X > 150)] = (222, 212, 190)                                   # the lit rim of the mattress
    for (y0, y1, hw, col) in [(26, 34, 11, (255, 226, 150)), (34, 44, 14, (255, 216, 130)), (44, 56, 17, (246, 196, 104))]:   # the shade, brighter toward its top
        m_ = room & (Y >= y0) & (Y < y1) & (np.abs(X - 246) < hw + (Y - y0) * .28); img[m_] = col
        img[m_ & (np.abs(X - 244) < hw * .3)] = (255, 244, 196)
    img[room & (np.abs(X - 246) < 2.5) & (Y >= 56) & (Y < 80)] = (150, 112, 56); img[room & (np.abs(X - 246) < 9) & (Y >= 80) & (Y < 92)] = (132, 96, 46)
    cx0, cy0 = 210, 68
    img[room & (X >= cx0) & (X < cx0 + 40) & (Y >= cy0) & (Y < cy0 + 20)] = (16, 10, 8)
    xo = cx0 + 4
    for chh in '3:00':
        g = DIG[chh]
        for ry, row in enumerate(g):
            for rx, c in enumerate(row):
                if c == '#': img[cy0 + 5 + ry * 2:cy0 + 7 + ry * 2, xo + rx * 2:xo + rx * 2 + 2] = (255, 158, 44)
        xo += len(g[0]) * 2 + 3
    def line(x0, y0, x1, y1, col, w=2):
        nn_ = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for k in range(nn_ + 1):
            xx, yy = int(round(x0 + (x1 - x0) * k / nn_)) // 2 * 2, int(round(y0 + (y1 - y0) * k / nn_)) // 2 * 2
            if 0 <= xx < W - w and 0 <= yy < H - w: img[yy:yy + w, xx:xx + w] = col
    if spark > 0:                                                        # the nerve storm: a ring and bolts around the calf
        rr = 50 + 10 * (1 - spark); r2 = random.Random(int(tsec * 12))
        for k in range(72):
            an = k * math.pi / 36; line(C[0] + rr * math.cos(an), C[1] + rr * math.sin(an), C[0] + rr * math.cos(an + .09), C[1] + rr * math.sin(an + .09), (255, 244, 214))
        for k in range(13):
            an = k * 2 * math.pi / 13 + r2.uniform(-.1, .1); r0 = rr + 4; px_, py_ = C[0] + r0 * math.cos(an), C[1] + r0 * math.sin(an)
            for j in range(4):
                r1 = r0 + 8; an2 = an + r2.uniform(-.28, .28); qx, qy = C[0] + r1 * math.cos(an2), C[1] + r1 * math.sin(an2)
                line(px_, py_, qx, qy, (255, 196, 50), 4); line(px_, py_, qx, qy, (255, 248, 200), 2); px_, py_, r0 = qx, qy, r1
    if aim > 0:
        s_ = 14 + 8 * (1 - aim)
        for sx_ in (-1, 1):
            for sy_ in (-1, 1):
                cx_, cy_ = C[0] + sx_ * s_, C[1] + sy_ * s_
                line(cx_, cy_, cx_ - sx_ * 8, cy_, (255, 255, 255)); line(cx_, cy_, cx_, cy_ - sy_ * 8, (255, 255, 255))
    tip = np.array(P(TOES[1][1]))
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

def clock(o, z=1.0): pass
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
        if t < 3.3: o.text(64, 322, 'התכווצות ברגל', 50, (255, 255, 255), 'ma', '800', 8); o.text(64, 338, 'באמצע הלילה?', 50, (255, 208, 70), 'ma', '800', 8)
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
        o.text(68, 324, 'מושכים את כף הרגל', 40, (255, 255, 255), 'ma', '800', 7); o.text(68, 338, 'לכיוון הברך, ומחזיקים', 40, (255, 208, 70), 'ma', '800', 7)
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
