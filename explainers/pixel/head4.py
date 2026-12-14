# head4.py: the outdoor close-up for the ear video, modelled as height fields and lit by px4.
# A head in profile (facing left) with an anatomically built ear (helix, antihelix with both crura, scapha,
# triangular fossa, concha, tragus, antitragus, intertragic notch, lobule, canal) and a right hand that pinches a
# cotton swab (back of the hand to the camera: index along the stick, thumb above, three curled fingers).
import math, random
import numpy as np
from px4 import HF, ease

W, H = 270, 480
CANAL = (159.0, 238.0)                       # the opening of the ear canal on screen
A = np.array([.50, -.866]); N = np.array([.866, .50])   # the hand axis (toward the ear) and its normal (thumb is on -N)

RAMP = dict(
    skin=['#6b2f2c', '#b96a54', '#d98f72', '#f2b898', '#f2b898', '#fbd8c0'],
    lip=['#6e2430', '#a84050', '#cc6468', '#e28a86', '#f0a8a0'],
    hair=['#0c0707', '#170e0c', '#170e0c', '#241612', '#3a251b', '#5a3b29'],
    nail=['#b9837a', '#e3b3a6', '#f7d8cd', '#fff0ea'],
    shirt=['#16323a', '#1f4a54', '#2c6670', '#3f8690', '#5aa6ad', '#86c6c8'],
    stick=['#8088a0', '#b9c0d0', '#e4e8f0', '#ffffff'],
    cotton=['#8a90a2', '#b4bac8', '#d8dce6', '#f2f4f8', '#ffffff'],
    towel=['#5d6f8c', '#8496b2', '#aebdd4', '#d2dcea', '#ecf1f7', '#ffffff'],
    towel2=['#143c6e', '#1f5696', '#2f74bc', '#4c94d8', '#78b4ea', '#a8d0f6'],
    canal=['#14060a', '#241012', '#3a1a1a'],
    sclera=['#8e8a92', '#c9c6cc', '#f1eff0', '#ffffff'],
    cloud=['#b9d3e6', '#d6e6f1', '#eef5fa', '#ffffff'],
    tree=['#123624', '#1b4c30', '#27653c', '#38804a', '#52a05c', '#78bd72'],
    trunk=['#3a2418', '#5a3a26'],
)

def background(seed=3):
    b = HF(W, H); rnd = random.Random(seed); X, Y = b.xx, b.yy
    sky = np.array([(96, 170, 226), (118, 188, 234), (142, 204, 240), (170, 220, 245), (198, 234, 249)], np.uint8)
    b.col[:] = sky[np.clip((Y / 215 * 5 + ((X + Y) % 2) * .35).astype(int), 0, 4)]
    cl = b.mat(RAMP['cloud'], lit=.8); tr = b.mat(RAMP['tree']); tk = b.mat(RAMP['trunk'])
    for (cx, cy, parts) in [(34, 64, [(0, 0, 20, 7), (14, -5, 13, 8), (-12, -3, 10, 6), (26, 2, 12, 5)]),
                            (20, 136, [(0, 0, 16, 5), (10, -3, 9, 5)]), (96, 24, [(0, 0, 18, 6), (-12, 3, 12, 4), (12, -4, 10, 6)])]:
        m = np.zeros((H, W), bool)
        for (ox, oy, rx, ry) in parts: m |= b.ell(cx + ox, cy + oy, rx, ry) < 1
        m &= Y < cy + 5
        b.add(m, HF.inflate(m, 6), cl)
    far = Y > 196 + 10 * np.sin(X / 30) + 5 * np.sin(X / 11 + 1)
    b.col[far] = (124, 164, 190); b.col[far & (Y > 206 + 8 * np.sin(X / 23 + 2))] = (104, 148, 170)
    mid = Y > 226 + 12 * np.sin(X / 41 + 2.4)
    g = np.array([(31, 92, 54), (41, 112, 62), (55, 134, 70), (74, 156, 80), (100, 178, 92)], np.uint8)
    b.col[mid] = g[np.clip((3.9 - (Y - 226) / 28).astype(int), 2, 4)][mid]
    for (tx, ty, r) in [(20, 222, 15), (44, 214, 11), (2, 236, 10), (78, 228, 9), (112, 224, 12)]:
        m = np.zeros((H, W), bool)
        for k in range(5): m |= b.ell(tx + rnd.uniform(-.5, .5) * r, ty + rnd.uniform(-.5, .4) * r, r * rnd.uniform(.55, .8), r * rnd.uniform(.5, .75)) < 1
        b.add((np.abs(X - tx) < 1.6) & (Y > ty) & (Y < ty + r * 1.5), 1.0, tk, z0=-2)
        b.add(m, HF.inflate(m, r * .6), tr)
    near = Y > 268 + 7 * np.sin(X / 24)
    b.col[near] = g[np.clip((3.6 - (Y - 268) / 85).astype(int), 0, 3)][near]
    img = b.render(light=(-.55, -.6, .58), amb=.35, shadow=.3, ao=.3, steps=10)
    for i in range(700):                                       # grass dashes
        x, y = rnd.randrange(0, W - 3), rnd.randrange(232, H)
        if (near | mid)[y, x] and b.M[y, x] < 0: img[y, x:x + rnd.choice([1, 2, 2, 3])] = (121, 192, 104) if rnd.random() < .65 else (86, 166, 88)
    for i in range(60):                                        # flowers
        x, y = rnd.randrange(2, W - 2), rnd.randrange(274, H - 6)
        c = [(250, 214, 72), (246, 128, 112), (255, 255, 255), (236, 150, 220)][i % 4]
        img[y, x - 1:x + 2] = c; img[y - 1:y + 2, x] = c; img[y, x] = (214, 130, 40); img[y + 2:y + 6, x] = (34, 100, 52)
    return img

class Head:
    """builds the static head once; frame() adds the hand / towel and renders"""
    def __init__(s):
        s.bg = background()
        h = HF(W, H); h.col[:] = s.bg
        s.m = {k: h.mat(v, **({'spec': .5, 'shin': 30} if k == 'nail' else {'lit': .5} if k == 'canal' else {})) for k, v in RAMP.items()}
        s.build(h)
        s.Z0, s.M0, s.post0 = h.Z.copy(), h.M.copy(), list(h.post)
        s.h = h
    def build(s, h):
        m = s.m; X, Y = h.xx, h.yy
        # ----- neck, shirt -----
        neck = h.poly([(98, 338), (102, 400), (94, 490), (280, 490), (280, 280), (215, 280), (150, 286)], 2)
        nh = HF.inflate(neck, 45, .42) + h.tube([(186, 300), (156, 372), (122, 446)], 12, 3.2)
        h.add(neck, nh, m['skin'], z0=-14)
        sh = h.poly([(56, 490), (72, 452), (104, 434), (150, 444), (205, 430), (262, 414), (280, 418), (280, 490)], 2)
        shh = HF.inflate(sh, 14) + h.tube([(74, 452), (104, 436), (150, 446), (205, 432), (264, 416)], 4, 3) \
            - h.tube([(150, 448), (158, 470), (160, 490)], 2.5, 2.5) - h.tube([(214, 434), (206, 462)], 2.5, 2) - h.tube([(104, 440), (112, 466), (108, 490)], 2.5, 2)
        h.add(sh, shh, m['shirt'], z0=-5)
        # ----- the skull and face -----
        prof = [(150, 46), (108, 56), (78, 80), (60, 112), (51, 150), (45, 180), (49, 196), (40, 222), (29, 246), (22, 256),
                (26, 265), (40, 270), (45, 273), (40, 286), (35, 295), (41, 302), (37, 310), (43, 322), (40, 338), (46, 352),
                (62, 359), (84, 355), (118, 338), (146, 316), (160, 296), (172, 294), (190, 298), (216, 318), (250, 328), (300, 330), (300, 30)]
        head = h.poly(prof, 2)
        hh = HF.inflate(head, 30)
        hh += h.gauss(98, 240, 34, 18, 1.6, -.25)                         # cheekbone
        hh += h.gauss(72, 205, 13, 8, -3.6) + h.gauss(66, 187, 17, 5, 2.4, -.1)   # eye socket, brow ridge
        hh += h.gauss(110, 172, 20, 20, -1.6)                            # temple
        hh += h.gauss(43, 259, 6, 5, 2.6) - h.tube([(51, 250), (54, 262), (49, 268)], 2.2, 1.8)   # the wing of the nose and its crease
        hh -= h.tube([(54, 268), (62, 286), (60, 306)], 3, 1.3)           # nasolabial fold
        hh += h.gauss(43, 293, 5, 4, 1.6) + h.gauss(44, 311, 5, 4, 1.9) - h.tube([(40, 302), (56, 301)], 1.6, 1.8)   # lips, the mouth line
        hh += h.gauss(54, 340, 10, 9, 2.2)                                # chin
        hh += h.tube([(60, 352), (100, 340), (140, 318), (156, 296)], 9, 2.0)   # the edge of the jaw
        s.head_h = hh; s.head = head
        h.add(head, hh, m['skin'])
        h.decal(h.poly([(35, 290), (44, 291), (51, 299), (52, 303), (45, 311), (38, 312), (41, 302)], 1) & head, m['lip'])
        # ----- hair: strands radiate from the crown, modulating the height so the light breaks into locks -----
        hl = [(50, 106), (64, 112), (76, 128), (90, 150), (100, 172), (112, 186), (127, 194), (134, 212), (136, 242), (146, 240),
              (148, 202), (160, 184), (176, 180), (192, 190), (202, 214), (206, 250), (212, 300), (224, 324), (300, 328), (300, 20), (40, 20)]
        hair = h.poly(hl, 2) & head
        phi = np.arctan2(Y - 20, X - 300); rr = np.hypot(X - 300, Y - 20)
        st = 1.0 * np.sin(phi * 70 + 1.6 * np.sin(rr / 13)) + 1.4 * np.sin(phi * 17 + rr / 34)
        h.add(hair, hh + 2.6 + st + HF.inflate(hair, 9, .3), m['hair'])
        brow = h.poly([(52, 186), (66, 180), (86, 179), (95, 185), (84, 187), (62, 191)], 2) & head
        h.add(brow, hh + 1.4 + .8 * np.sin((X + Y) * 1.3), m['hair'])
        # ----- the eye, seen from the side -----
        eye = h.poly([(57, 202), (64, 198), (72, 198), (77, 204), (70, 207), (61, 207)], 1)
        h.decal(eye & head, m['sclera'])
        h.flat((h.ell(61, 202.5, 3.2, 4.2) < 1) & eye, '#3a2a22'); h.flat((h.ell(60.3, 202.5, 1.6, 2.4) < 1) & eye, '#0c0808')
        h.flat((np.abs(Y - 199) < .6) & (X == 60), '#ffffff')
        lid, _ = h.seg_dist([(54, 201), (60, 197.6), (70, 196.6), (79, 203)]); h.flat((lid < .75) & head, '#2a1512')
        h.flat((X >= 52) & (X <= 55) & (np.abs(Y - 200 - (55 - X) * .6) < .6), '#1a0e0c')
        h.flat((h.ell(37.5, 264, 3, 1.7, .3) < 1) & head, '#4a1a20')      # nostril
        # ----- the ear -----
        s.ear(h)
    def ear(s, h, O=(172.0, 233.0), E=82.0, rot=.20):
        m = s.m; c, si = math.cos(rot), math.sin(rot)
        dx, dy = (h.xx - O[0]) / E, (h.yy - O[1]) / E
        u, v = c * dx + si * dy + .40, -si * dx + c * dy + .50
        T = lambda pts: [(O[0] + E * (c * (a - .4) - si * (b - .5)), O[1] + E * (si * (a - .4) + c * (b - .5))) for a, b in pts]
        el = lambda cu, cv, ru, rv: ((u - cu) / ru) ** 2 + ((v - cv) / rv) ** 2
        g = lambda cu, cv, su, sv, amp: amp * E * np.exp(-.5 * (((u - cu) / su) ** 2 + ((v - cv) / sv) ** 2))
        outline = [(.17, .15), (.27, .03), (.42, -.01), (.58, .03), (.70, .16), (.745, .32), (.72, .48), (.64, .64), (.52, .78),
                   (.42, .92), (.32, 1.0), (.20, .98), (.13, .88), (.13, .74), (.105, .62), (.10, .50), (.12, .38), (.135, .26)]
        mask = h.poly(T(outline), 3)
        base = HF.inflate(mask, .07 * E, .6) + np.clip(u - .12, 0, 1) * .15 * E           # the auricle stands away from the head toward the back
        fade = lambda p: np.clip(p / .07, 0, 1) * np.clip((1 - p) / .22, 0, 1)
        helix = h.tube(T([(.37, .475), (.27, .445), (.185, .37), (.165, .25), (.225, .11), (.34, .045), (.48, .04), (.60, .09), (.675, .22),
                          (.69, .36), (.66, .50), (.585, .64), (.50, .74), (.44, .82)]), .058 * E, .07 * E, 3, fade)
        stem = h.tube(T([(.43, .745), (.50, .65), (.545, .53), (.54, .40), (.49, .29)]), .07 * E, .05 * E, 3, lambda p: .55 + .45 * np.sin(np.pi * np.clip(p * 1.1, 0, 1)))
        sup = h.tube(T([(.49, .29), (.44, .19), (.37, .125)]), .055 * E, .034 * E, 2, lambda p: 1 - .75 * p)
        inf = h.tube(T([(.515, .345), (.42, .315), (.31, .30), (.245, .295)]), .042 * E, .042 * E, 2, lambda p: 1 - .5 * p)
        ridges = np.maximum.reduce([helix, stem, sup, inf])
        bowl = -.125 * E * np.clip(1 - el(.345, .555, .155, .195), 0, 1) ** .55            # the concha
        bowl -= .03 * E * np.clip(1 - el(.39, .20, .07, .07), 0, 1)                        # triangular fossa
        canal = el(.245, .575, .052, .062)
        bowl -= .09 * E * np.clip(1 - canal, 0, 1) ** .5
        bumps = g(.155, .565, .042, .075, .085) + g(.375, .775, .05, .04, .055) + g(.265, .895, .10, .085, .05)   # tragus, antitragus, lobule
        z = base + ridges + bowl * (1 - np.clip(helix / (.03 * E), 0, 1)) + bumps
        s.ear_mask = mask
        h.Z[mask] = (z + 29.0)[mask]; h.M[mask] = m['skin']
        h.decal((canal < .8) & mask & (g(.155, .565, .042, .075, .085) < .03 * E), m['canal'])
        # the head just behind the ear: a hairless strip of skin, as on a real short haircut
        return mask
    # ----- the hand -----
    def hand(s, h, P, hold='swab', K=1.8):
        """P is the tip of the index finger; K scales the hand (1.8 = a real adult hand next to this head)"""
        m = s.m; P = np.asarray(P, float)
        pt = lambda al, nu: tuple(P + K * (al * A + nu * N))
        wrist = np.array(pt(-54, 15))
        mk, hgt = h.capsule(tuple(wrist - 6 * K * A), (wrist[0] - 14, 560), 13.5 * K, 17 * K)
        h.add(mk, hgt * .45, m['skin'], z0=33)
        back = h.poly([pt(-28, -9), pt(-26, 31), pt(-40, 33), pt(-58, 29), pt(-62, 2), pt(-46, -9)], 2)
        bh = HF.inflate(back, 10 * K, .7)
        for (al, nu) in [(-30, -2), (-31, 8), (-33, 17), (-36, 25)]: bh += h.gauss(*pt(al, nu), 3.2 * K, 3.2 * K, 2.6)   # knuckles
        bh -= h.tube([pt(-35, 3), pt(-52, 8)], 2.2 * K, 1.1) + h.tube([pt(-37, 13), pt(-54, 16)], 2.2 * K, 1.1)          # hollows between the tendons
        h.add(back, bh, m['skin'], z0=35.5)
        def finger(pts, radii, z0, creases=()):
            for (a, b), (r0, r1) in zip(zip(pts[:-1], pts[1:]), zip(radii[:-1], radii[1:])):
                mk, hg = h.capsule(pt(*a), pt(*b), r0 * K, r1 * K)
                for (al, half) in creases:
                    hg = hg - h.tube([pt(al, a[1] - half), pt(al, a[1] + half)], 1.5, 1.6, 0) - h.tube([pt(al - 1.6, a[1] - half * .7), pt(al - 1.6, a[1] + half * .7)], 1.2, .9, 0)
                h.add(mk, hg * .8, m['skin'], z0=z0)
        ang = math.atan2(A[1], A[0])
        finger([(-30, -14), (-15, -13), (-1, -7.5)], [6.2, 5.4, 4.5], 30.5)                                      # thumb, behind the stick
        tn = (h.ell(*pt(-3.2, -8.4), 3.4 * K, 2.6 * K, ang + .38) < 1) & (h.Z > 30.5 + 2.2 * K) & (h.M == m['skin'])
        h.decal(tn, m['nail'])
        if hold == 'swab':
            tip = np.array(CANAL) if s._tip is None else s._tip
            mk, hg = h.capsule(pt(-12, -4), tuple(tip - 8 * A), 1.6)
            h.add(mk, hg, m['stick'], z0=37.5)
            mk, hg = h.capsule(tuple(tip - 12 * A), tuple(tip + 1.0 * A), 3.6, 3.2)
            h.add(mk, hg + .6 * (((h.xx * 3 + h.yy * 5) % 7) == 0), m['cotton'], z0=36.5)
        finger([(-30, -2), (-14, -3.5), (-5, -1), (2, 1.5)], [5.7, 5.0, 4.5, 3.9], 38.0, creases=[(-14, 5.5), (-5, 4.6)])   # index
        nm = (h.ell(*pt(.6, 1.0), 3.3 * K, 2.5 * K, ang + .3) < 1) & (h.Z > 38.0 + 2.0 * K) & (h.M == m['skin'])
        h.decal(nm, m['nail'])
        finger([(-31, 8), (-15.5, 9)], [5.8, 5.3], 37.4); finger([(-33, 17), (-19.5, 18)], [5.4, 4.9], 36.8); finger([(-36, 25), (-25.5, 26)], [4.7, 4.2], 36.2)
        for (al, nu, r) in [(-14, 9.5, 4.6), (-18, 18.5, 4.2), (-24, 26.5, 3.6)]:                                 # the folded middle phalanges, tucked under
            mk, hg = h.capsule(pt(al, nu), pt(al - 9, nu + 2.5), r * K, r * .9 * K); h.add(mk, hg * .7, m['skin'], z0=32.5)
    def towel(s, h, c):
        m = s.m; cx, cy = c
        pts = [(cx - 15, cy - 12), (cx - 2, cy - 17), (cx + 12, cy - 13), (cx + 18, cy - 1), (cx + 16, cy + 14), (cx + 20, cy + 40), (cx + 8, cy + 46),
               (cx - 2, cy + 26), (cx - 14, cy + 20), (cx - 19, cy + 4)]
        mk = h.poly(pts, 2)
        hg = HF.inflate(mk, 7) + h.tube([(cx - 10, cy - 6), (cx + 2, cy + 6), (cx + 10, cy + 40)], 4, 2.6) - h.tube([(cx + 8, cy - 9), (cx + 11, cy + 10)], 3, 2.2)
        stripe = (((h.xx * .5 + h.yy) // 4) % 4 == 0)
        h.add(mk, hg, m['towel'], z0=47)
        h.decal(mk & stripe & (h.M == m['towel']), m['towel2'])
    # ----- a frame -----
    def frame(s, k_swab=0.0, towel=None, tip=None):
        h = s.h; h.Z[:] = s.Z0; h.M[:] = s.M0; h.post = list(s.post0); s._tip = None
        if k_swab > 0:
            off = (1 - ease(k_swab)) * np.array([-50.0, 150.0])
            tipp = np.array(CANAL) + off; s._tip = tipp
            s.hand(h, tipp - 62 * A + 7 * N)
        if towel is not None:
            c = np.array(towel, float)
            s.hand(h, c + np.array([-2.0, 34.0]), hold=None); s.towel(h, c)
        return h.render(ink=(30, 14, 16), crease=1.15, shadow=.5, ao=.35)

if __name__ == '__main__':
    import sys
    from PIL import Image
    out = sys.argv[1]; hd = Head()
    ims = [hd.frame(0), hd.frame(.55), hd.frame(1), hd.frame(0, towel=(184, 226))]
    S = np.concatenate(ims, 1)
    Image.fromarray(np.repeat(np.repeat(S, 4, 0), 4, 1)).save(f'{out}/head4.png')
    e = ims[2][170:300, 96:226]; Image.fromarray(np.repeat(np.repeat(e, 8, 0), 8, 1)).save(f'{out}/ear_zoom.png')
