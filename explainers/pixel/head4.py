# head4.py: the outdoor close-up for the ear video, modelled as height fields and lit by px4.
# A head in profile (facing left) with an anatomically built ear (helix, antihelix with both crura, scapha,
# triangular fossa, concha, tragus, antitragus, intertragic notch, lobule, canal) and a right hand that pinches a
# cotton swab (back of the hand to the camera: index along the stick, thumb above, three curled fingers).
import math, random
import numpy as np
from px4 import HF, ease
from hand3 import Hand

W, H = 270, 480
CANAL = (159.0, 238.0)                       # the opening of the ear canal on screen
A = np.array([.50, -.866]); N = np.array([.866, .50])   # the hand axis (toward the ear) and its normal (thumb is on -N)

RAMP = dict(
    skin=['#6b2f2c', '#b96a54', '#d98f72', '#f2b898', '#f2b898', '#fbd8c0'],
    lip=['#6e2430', '#a84050', '#cc6468', '#e28a86', '#f0a8a0'],
    hair=['#0a0606', '#120b09', '#1a100d', '#1a100d', '#2b1b14', '#4d3324'],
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
        st = .55 * np.sin(phi * 44 + 1.2 * np.sin(rr / 17)) + 1.5 * np.sin(phi * 13 + rr / 40)
        h.add(hair, hh + 2.6 + st + HF.inflate(hair, 9, .3), m['hair'])
        brow = h.poly([(48, 185), (58, 178), (74, 175), (90, 178), (99, 186), (86, 183), (66, 185), (52, 191)], 2) & head
        h.add(brow, hh + 1.6 + .8 * np.sin((X * 1.1 + Y) * 1.3), m['hair'])
        # ----- the eye in profile: the ball sits in the socket, the cornea leads, the lids wrap it as a wedge -----
        eye = h.poly([(55, 200), (61, 196), (70, 196), (77, 200), (82, 206), (72, 210), (61, 210), (55, 206)], 1) & head
        h.decal(eye, m['sclera']); h.Z[eye] = (hh + .8 * np.clip(1 - h.ell(64, 203, 12, 8), 0, 1))[eye]
        iris = (h.ell(60.2, 203.2, 4.0, 6.2) < 1) & eye
        h.flat(iris, '#7a4a22'); h.flat((h.ell(60.2, 203.2, 4.0, 6.2) > .62) & iris, '#3a200e')
        h.flat((h.ell(59.2, 203.4, 1.9, 3.2) < 1) & eye, '#0c0606')
        h.flat((X >= 59) & (X <= 60) & (Y >= 199) & (Y <= 200), '#ffffff')
        h.flat(eye & (Y <= 198) & ~iris, '#b9b4bc')                                   # the lid's shadow on the white
        lid, _ = h.seg_dist([(50, 199.5), (55, 198.6), (61, 195.2), (70, 194.8), (77, 198.6), (84, 206.4)])
        h.flat((lid < 1.25) & head, '#1c0d0c')                                        # the upper lid and lashes, one thick line
        h.flat((h.seg_dist([(50, 197.5), (53, 199.5)])[0] < .7), '#1c0d0c')
        fold, _ = h.seg_dist([(57, 191.6), (66, 189.6), (76, 191.4), (85, 198)]); h.flat((fold < .6) & head, '#9a5040')
        low, _ = h.seg_dist([(57, 209.6), (63, 211.2), (72, 211.0), (82, 207)]); h.flat((low < .6) & head, '#9a5040')
        bag, _ = h.seg_dist([(60, 215.5), (70, 216.5), (79, 213)]); h.flat((bag < .5) & head, '#d98f72')
        h.flat((h.ell(37.5, 264.5, 3.6, 1.9, .3) < 1) & head, '#3a1418')              # nostril
        wing, _ = h.seg_dist([(49, 252), (53.5, 258), (53, 265), (48, 269)]); h.flat((wing < .6) & head, '#8a4034')
        mouth, _ = h.seg_dist([(39.5, 302), (46, 301.2), (55, 302.6), (58, 304.5)]); h.flat((mouth < .7) & head, '#4a1820')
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
    def hand(s, h, P, hold='swab', elev=120, roll=50, pitch=10, off=(-7.0, 54.0), cm=11):
        """the left hand, built by hand3 from its skeleton. With a swab, P is the swab's tip and the pinch sits `off` away;
        without, P is where the knuckles of the fist go"""
        m = s.m; P = np.asarray(P, float)
        if hold == 'swab':
            hd = Hand('pen', cm=cm).view(elev, roll, pitch)
            hd.put(hd.pinch, (P[0] + off[0], P[1] + off[1], 0.0))
            hd.draw(h, m['skin'], m['nail'], z0=64.0)
            hd.swab(h, m['stick'], m['cotton'], (P[0], P[1], 31.0), z0=64.0, back=1.0)
        else:
            hd = Hand('fist', cm=cm).view(elev, roll, pitch)
            hd.put(hd.f['middle']['p'][1], (P[0], P[1], 0.0))
            hd.draw(h, m['skin'], m['nail'], z0=50.0)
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
            s.hand(h, tipp)
        if towel is not None:
            c = np.array(towel, float)
            s.hand(h, c + np.array([-4.0, 30.0]), hold=None, elev=80, roll=10); s.towel(h, c)
        return h.render(ink=(30, 14, 16), crease=1.15, shadow=.5, ao=.35)

if __name__ == '__main__':
    import sys
    from PIL import Image
    out = sys.argv[1]; hd = Head()
    ims = [hd.frame(0), hd.frame(.55), hd.frame(1), hd.frame(0, towel=(184, 226))]
    S = np.concatenate(ims, 1)
    Image.fromarray(np.repeat(np.repeat(S, 4, 0), 4, 1)).save(f'{out}/head4.png')
    e = ims[2][150:330, 20:200]; Image.fromarray(np.repeat(np.repeat(e, 8, 0), 8, 1)).save(f'{out}/ear_zoom.png')
