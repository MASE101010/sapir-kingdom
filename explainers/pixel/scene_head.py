# The outdoor close-up for the ear video: a head in profile (facing left) with the ear in the centre, a meadow
# behind, and (optionally) a hand bringing a cotton swab to the ear. Native 216x384, drawn with px3.
import numpy as np
from px3 import Px, chaikin

W, H = 216, 384
SKIN = ['#4a1a22', '#7a2f2e', '#a94a3e', '#cf6e56', '#e8957a', '#f6bc9c', '#fdd9bf']
SKIN_D = ['#3a1219', '#5e2228', '#843933', '#a9503f']
HAIR = ['#170e0e', '#2a1814', '#3e251b', '#583424', '#74482f']
SHIRT = ['#2b3d52', '#3d5670', '#557393', '#7394b2', '#9bb7cf']
SKY = ['#6fb5e0', '#8ecbe9', '#b2def0', '#d3ecf5']
HILL_FAR = ['#7fa7b9', '#95bac7']
GREEN = ['#1f5a35', '#2b7240', '#3c8a4a', '#55a457', '#79bd68']
TREE = ['#173f2a', '#21573a', '#2f7146', '#438b54', '#62a566']
COTTON = ['#9aa0ad', '#c6cbd5', '#e6e9ef', '#ffffff']
STICK = ['#8d93a3', '#c3c7d2', '#eceef3']

EAR_HOLE = (150, 213)

def background(p, rnd):
    y = p.yy.astype(float)
    p.paint(np.ones((H, W), bool), SKY, np.clip(1 - y / 170, 0, 1), outline=None)
    for (cx, cy, rx, ry) in [(40, 40, 22, 6), (58, 36, 14, 7), (20, 92, 16, 4), (120, 70, 18, 5)]:
        m = p.ell(cx, cy, rx, ry); p.paint(m, ['#cfe3ee', '#e9f3f8', '#ffffff'], np.clip(1 - (p.yy - cy + ry) / (2 * ry) * .8, 0, 1), outline=None)
    far = p.yy > 150 + 10 * np.sin(p.xx / 26) + 5 * np.sin(p.xx / 9 + 1)
    p.paint(far, HILL_FAR, .3 + .4 * (p.yy < 160), outline=None)
    mid = p.yy > 176 + 12 * np.sin(p.xx / 33 + 2)
    p.paint(mid, GREEN, np.clip(.75 - (p.yy - 176) / 120, .3, .8), outline=None)
    for (tx, ty, r) in [(18, 176, 13), (40, 170, 10), (6, 186, 9), (70, 182, 8)]:
        m = p.ell(tx, ty, r, r * 1.15); v = p.volume(m, R=r * .9)
        p.paint(m, TREE, v, outline='self', out_side=(1, 1))
        p.img[ty + int(r * 1.1):ty + int(r * 1.1) + 6, tx - 1:tx + 1] = (60, 40, 30)
    near = p.yy > 212 + 6 * np.sin(p.xx / 19)
    p.paint(near, GREEN, np.clip(.62 - (p.yy - 212) / 400, .25, .7), outline=None)
    # grass dashes and flowers (the reference texture: short light dashes, little 3x3 flowers)
    for i in range(420):
        x, yy = rnd.randrange(0, W), rnd.randrange(200, H)
        if near[yy, x]: p.img[yy, x:x + rnd.choice([1, 2, 2, 3])] = (121, 189, 104) if rnd.random() < .7 else (85, 164, 87)
    for i in range(46):
        x, yy = rnd.randrange(2, W - 2), rnd.randrange(214, H - 2)
        if not near[yy, x]: continue
        c = [(250, 214, 72), (246, 128, 112), (255, 255, 255)][i % 3]
        p.img[yy, x - 1:x + 2] = c; p.img[yy - 1:yy + 2, x] = c; p.img[yy, x] = (200, 120, 40)
        p.img[yy + 2:yy + 5, x] = (40, 110, 55)

def head(p):
    # profile polygon, facing left; the back of the head runs off the right edge
    prof = [(66, -10), (60, 30), (52, 78), (47, 104), (52, 116), (44, 126), (34, 140), (22, 157), (25, 163), (36, 168),
            (40, 176), (34, 184), (41, 191), (37, 199), (44, 207), (41, 222), (48, 236), (72, 248), (100, 252), (122, 262),
            (128, 300), (124, 384), (240, 384), (240, -10)]
    m = p.poly(prof, smooth=3)
    v = p.volume(m, R=46, light=(-.75, -.45), amb=.3)
    v = v - .10 * (p.xx > 150) * np.clip((p.xx - 150) / 60, 0, 1)
    # under the jaw is in shadow, the cheek bone catches light
    jaw = p.poly([(72, 248), (100, 252), (122, 262), (128, 300), (150, 292), (150, 262), (120, 250), (90, 246)], smooth=3)
    v = np.where(jaw & m, v - .18, v)
    p.paint(m, SKIN, np.clip(v, 0, 1), outline='self', out_side=(-1, 1))
    # nostril, mouth line, lip shading, eye
    p.img[164:166, 31:34] = (90, 34, 36)
    p.paint(p.line_mask([(36, 186), (44, 188), (49, 187)], smooth=0), SKIN_D, .3, outline=None)
    p.paint(p.ell(39, 194, 3, 2.5), ['#a94a3e', '#c4614f'], .6, outline=None)
    p.paint(p.poly([(46, 120), (55, 117), (58, 121), (52, 124)], smooth=1), ['#ffffff', '#ffffff'], .5, outline=None)
    p.img[119:123, 47:50] = (40, 26, 26)
    p.paint(p.line_mask([(44, 116), (52, 114), (60, 117)], smooth=1), ['#2a1814'], .5, outline=None)    # lashes/lid
    p.paint(p.line_mask([(40, 106), (52, 101), (66, 104)], smooth=2, width=2), HAIR, .4, outline=None)  # brow
    p.paint(p.line_mask([(60, 128), (68, 140)], smooth=0), SKIN_D, .5, outline=None)                     # crease
    # hair: everything above the hairline, plus the back of the head behind the ear
    hl = [(56, -10), (58, 40), (70, 64), (96, 74), (118, 84), (128, 110), (132, 150), (136, 170), (142, 160), (160, 150),
          (184, 160), (198, 190), (200, 240), (196, 300), (240, 300), (240, -10)]
    hm = p.poly(hl, smooth=3) & m
    hv = p.volume(hm, R=40, light=(-.7, -.6), amb=.2)
    strands = np.sin((p.xx * .55 + p.yy * .9) / 1.6 + np.sin(p.yy / 9) * 2) > .82
    hv = np.where(strands, hv - .22, hv)
    p.paint(hm, HAIR, np.clip(hv, 0, 1), outline='self', out_side=(-1, 1))
    # the ear
    ear = [(148, 160), (164, 162), (178, 172), (186, 192), (184, 212), (176, 230), (166, 244), (156, 254), (147, 252),
           (142, 242), (140, 228), (138, 214), (139, 196), (140, 178)]
    em = p.poly(ear, smooth=3)
    ev = p.volume(em, R=9, light=(-.7, -.5), amb=.3)
    p.paint(em, SKIN, np.clip(ev + .05, 0, 1), outline='self', out_side=(1, 1))
    # the inner rim (scapha) is a groove, the antihelix a ridge, the concha a bowl
    sc = p.poly([(150, 168), (166, 170), (176, 182), (178, 200), (174, 218), (166, 232), (162, 230), (168, 214),
                 (170, 198), (166, 182), (156, 175), (148, 174)], smooth=2)
    p.paint(sc, SKIN, np.clip(p.volume(sc, R=3) * .45 + .12, 0, 1), outline=None)
    con = p.poly([(150, 196), (160, 192), (166, 204), (164, 222), (156, 232), (148, 228), (146, 214)], smooth=3)
    cv_ = 1 - p.volume(con, R=7, light=(.7, .5))
    p.paint(con, SKIN, np.clip(.12 + cv_ * .38, 0, 1), outline=None)
    anti = p.poly([(150, 182), (160, 180), (168, 190), (168, 204), (162, 192), (152, 190)], smooth=2)
    p.paint(anti, SKIN, np.clip(p.volume(anti, R=3) + .15, 0, 1), outline=None)
    hole = p.ell(EAR_HOLE[0] + 1, EAR_HOLE[1], 2.6, 3.6)
    p.fill(hole, (40, 14, 18)); p.img[EAR_HOLE[1] - 4, EAR_HOLE[0] + 1:EAR_HOLE[0] + 4] = (70, 28, 30)
    trag = p.poly([(136, 206), (142, 204), (145, 212), (141, 222), (136, 220)], smooth=2)
    p.paint(trag, SKIN, np.clip(p.volume(trag, R=4) + .1, 0, 1), outline='self', out_side=(1, 1))
    lobe = p.ell(152, 246, 7, 6)
    p.paint(lobe & em, SKIN, np.clip(p.volume(lobe & em, R=5) + .1, 0, 1), outline=None)
    # the shirt
    sh = p.poly([(104, 384), (106, 336), (130, 322), (170, 318), (216, 326), (240, 330), (240, 384)], smooth=2)
    sv = p.volume(sh, R=24, light=(-.6, -.7))
    folds = p.line_mask([(140, 340), (146, 360), (150, 384)], smooth=1) | p.line_mask([(188, 336), (184, 360)], smooth=1)
    p.paint(sh, SHIRT, np.clip(np.where(folds, sv - .25, sv), 0, 1), outline='self', out_side=(-1, 1))
    collar = p.poly([(106, 336), (130, 322), (170, 318), (170, 324), (132, 328), (110, 342)], smooth=1)
    p.paint(collar, SHIRT, .25, outline=None)

def hand_swab(p, k, tip=EAR_HOLE):
    """the swab and the pinching hand; k 0..1 moves it from the lower left to the ear"""
    ex, ey = tip
    sx, sy = 20 + (ex - 6 - 20) * k, 330 + (ey - 330) * k                 # cotton tip position
    ang = np.arctan2(ey - 300, ex - 60); ux, uy = np.cos(ang), np.sin(ang)
    L = 54
    bx, by = sx - L * ux, sy - L * uy
    stick = p.capsule(bx, by, sx - 4 * ux, sy - 4 * uy, 1.3)
    p.paint(stick, STICK, p.volume(stick, R=1.5), outline='self', out_side=(1, 1))
    cot = p.capsule(sx - 4 * ux, sy - 4 * uy, sx + 2 * ux, sy + 2 * uy, 3.2)
    cv_ = p.volume(cot, R=3)
    fib = ((p.xx * 3 + p.yy * 5) % 7 == 0)
    p.paint(cot, COTTON, np.clip(np.where(fib, cv_ - .2, cv_), 0, 1), outline='self', out_side=(1, 1))
    # the hand holds the far end: a fist with the thumb along the stick and the index finger under it
    hx, hy = bx + 10 * ux, by + 10 * uy
    nx, ny = -uy, ux                                                         # normal (pointing down-right of the stick)
    wrist = p.capsule(hx - 2 + 3 * nx, hy + 8, hx - 46, H + 10, 10.5, 16)
    palm = p.ell(hx - 4 * ux + 8 * nx, hy - 4 * uy + 8 * ny, 14, 12, ang + .3)
    fingers = []
    for j, r in enumerate([4.6, 4.6, 4.3, 3.8]):                           # curled fingers, knuckles toward the stick
        cx, cy = hx - (j * 5.8 - 4) * ux + 11 * nx, hy - (j * 5.8 - 4) * uy + 11 * ny
        fingers.append(p.capsule(cx, cy, cx + 5 * nx - 1 * ux, cy + 5 * ny - 1 * uy, r))
    index = p.capsule(hx - 2 * ux + 5 * nx, hy - 2 * uy + 5 * ny, hx + 12 * ux + 3 * nx, hy + 12 * uy + 3 * ny, 4.3, 3.6)
    thumb = p.capsule(hx - 10 * ux - 3.5 * nx, hy - 10 * uy - 3.5 * ny, hx + 10 * ux - 3 * nx, hy + 10 * uy - 3 * ny, 4.8, 3.8)
    sleeve = p.capsule(hx - 50, H - 4, hx - 62, H + 80, 22, 24)
    p.paint(sleeve, SHIRT, p.volume(sleeve, R=14, light=(-.5, -.8)), outline='self', out_side=(1, 1))
    for part, R in [(wrist, 10), (palm, 10)] + [(f, 4) for f in fingers] + [(index, 4)]:
        p.paint(part, SKIN, np.clip(p.volume(part, R=R, light=(-.6, -.75), amb=.25) + .05, 0, 1), outline='self', out_side=(1, 1))
    # nails on the index and thumb tips, knuckle creases
    for (cx, cy) in [(hx + 11 * ux + 3 * nx, hy + 11 * uy + 3 * ny)]:
        p.paint(p.ell(cx, cy, 2.2, 1.6, ang), ['#e8b6a4', '#f6d5c8'], .6, outline=None)
    p.paint(thumb, SKIN, np.clip(p.volume(thumb, R=4, light=(-.6, -.75), amb=.3) + .1, 0, 1), outline='self', out_side=(1, 1))
    p.paint(p.ell(hx + 9.5 * ux - 3 * nx, hy + 9.5 * uy - 3 * ny, 2.4, 1.7, ang), ['#e8b6a4', '#f9dccf'], .7, outline=None)

def scene(k_swab=0.0, seed=3):
    import random
    p = Px(W, H); rnd = random.Random(seed)
    background(p, rnd); head(p)
    if k_swab > 0: hand_swab(p, k_swab)
    return p

if __name__ == '__main__':
    import sys
    from PIL import Image
    out = sys.argv[1]
    for k in (0, .6, 1):
        scene(k).image().resize((W * 3, H * 3), Image.NEAREST).save(f'{out}/head_{k}.png')
