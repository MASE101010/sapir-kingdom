# legs.py: the bedroom shot with the lower leg and foot (see cramp.py for how it was measured and painted), shared by videos.
import math, random
import numpy as np
from px4 import HF, BAYER, chaikin
import kit
from kit import W, H, hexa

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

