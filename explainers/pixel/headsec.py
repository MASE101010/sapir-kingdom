# headsec.py: the head cut down the middle, facing left: skull, brain, nose cavity, palate, tongue, throat.
# One drawing for every video that happens in the head (brain freeze, sneeze, yawn). Flat layers on the big-pixel grid.
import math, random
import numpy as np
from px3 import Px
import kit
from kit import W, H, hexa

SKIN = ['#5a2014', '#b4502c', '#ec9666', '#f8b080', '#fdd2aa']
FLESH = ['#8a2f48', '#b04a62', '#cc6a7e', '#e08c9a']
BRAIN = ['#a8506e', '#d07a92', '#eaa2b2', '#f8c8d0']
AIR = (26, 14, 30)
p0 = Px(W, H); X, Y = p0.xx.astype(np.float32), p0.yy.astype(np.float32)
A = dict(palate=(112, 292), nose=(96, 262), nostril=(46, 284), stem=(186, 250), forehead=(96, 150), brain=(170, 150), throat=(176, 380), mouth=(60, 316),
         tongue=(112, 322), lips=(52, 316))
def head(jaw=0.0, tongue_up=0.0, eye_shut=0.0, bg=(16, 22, 38), brain_tint=None, lean=0.0):
    """jaw: 0 closed .. 1 wide open (pixels of drop = 34 * jaw); tongue_up 0..1 presses the tongue to the palate"""
    p = Px(W, H); p.img[:] = bg; j = 34 * jaw
    prof = [(120, 70), (190, 58), (250, 108), (258, 220), (232, 330), (236, 490), (120, 490), (114, 376 + j * .8), (72, 368 + j), (56, 338 + j), (64, 326 + j * .7),
            (66, 312), (52, 304), (58, 288), (32, 276), (56, 220), (58, 196), (70, 124)]
    hd = p.poly(prof, 2)
    p.paint(hd, FLESH, np.clip(.5 + .2 * np.sin(X / 23 + Y / 31), 0, 1), outline=None)
    inner = hd.copy()
    for dy, dx in ((5, 0), (-5, 0), (0, 5), (0, -5), (4, 4), (-4, -4), (4, -4), (-4, 4)): inner &= np.roll(hd, (dy, dx), (0, 1))
    rim = hd & ~inner; p.paint(rim, SKIN[1:], .55, outline=None)                         # the skin, all the way round
    hair = hd & (((X - 176) / 96) ** 2 + ((Y - 96) / 74) ** 2 < 1) & (Y < 150 + (X - 120) * .5) & ~inner
    sk = (((X - 166) / 90) ** 2 + ((Y - 150) / 80) ** 2 < 1) & inner
    br = (((X - 168) / 78) ** 2 + ((Y - 150) / 66) ** 2 < 1)
    p.paint(sk & ~br, kit.BONE, .7, outline=None)
    v = .5 + .3 * np.sin(X / 6 + 2.5 * np.sin(Y / 9)) + .2 * np.sin(Y / 5 + 2 * np.sin(X / 11))
    p.paint(br, BRAIN, np.clip(v, 0, 1), outline='self')
    cb = p.ell(214, 212, 26, 18); p.paint(cb, BRAIN, np.clip(.5 + .4 * np.sin(Y / 2.2), 0, 1), outline='self')      # cerebellum
    st = p.capsule(186, 204, 196, 300, 11, 8); p.paint(st, ['#c08a5a', '#e0b282', '#f4d4a8'], .6, outline='self')     # brainstem and cord
    if brain_tint is not None:
        col, k = brain_tint; m = br | cb; p.img[m] = (p.img[m] * (1 - k) + np.array(col) * k).astype(np.uint8)
    # spine
    for k in range(5):
        m = p.poly([(214, 300 + k * 38), (238, 304 + k * 38), (238, 330 + k * 38), (214, 328 + k * 38)], 1) & hd; p.paint(m, kit.BONE, .6, outline='self')
    # the airways: nose cavity, mouth, throat, windpipe
    nose = p.poly([(48, 286), (66, 262), (108, 240), (150, 246), (166, 270), (160, 286), (70, 290)], 2) & hd
    p.img[nose] = AIR
    for (cx, cy, rx) in ((104, 256, 26), (112, 272, 30)):                                # the shelves inside the nose
        m = p.ell(cx, cy, rx, 4.5) & nose; p.paint(m, FLESH[1:], .7, outline=None)
    pal = p.poly([(66, 292), (140, 290), (142, 298), (68, 300)], 1); p.paint(pal, kit.BONE, .75, outline='self')      # hard palate
    soft = p.capsule(142, 295, 164, 306 + 4 * jaw, 4.5, 3.5); p.paint(soft, FLESH[1:], .8, outline='self')
    mouth = p.poly([(62, 302), (160, 302), (172, 320), (168, 344 + j), (76, 348 + j), (60, 330 + j * .6)], 2) & hd
    p.img[mouth] = AIR
    thr = p.poly([(160, 286), (176, 286), (188, 330), (190, 490), (166, 490), (164, 344)], 2) & hd; p.img[thr] = AIR
    ty = 328 + j * .75 - 22 * tongue_up * (1 - jaw)
    tg = (p.ell(112, ty, 48, 15 + 5 * tongue_up) | p.ell(150, ty + 14, 22, 20)) & (mouth | thr); p.paint(tg, ['#9a2a44', '#c8485e', '#e8707e', '#f89aa0'], p.volume(tg, R=9), outline='self')
    for (x0, y0) in ((66, 300), (70, 326 + j)):                                           # front teeth
        m = p.poly([(x0, y0), (x0 + 7, y0), (x0 + 6, y0 + 9), (x0 + 1, y0 + 9)], 0) if y0 < 310 else p.poly([(x0, y0 + 10), (x0 + 7, y0 + 10), (x0 + 6, y0 + 1), (x0 + 1, y0 + 1)], 0)
        p.img[m] = (250, 246, 236)
    # the face: eye, brow, lips
    if eye_shut > .5: p.img[(np.abs(Y - 206) < 1.5) & (X > 62) & (X < 80)] = hexa(SKIN)[0]
    else:
        e = p.poly([(62, 206), (72, 198), (82, 204), (74, 211)], 1); p.img[e] = (250, 246, 240); p.img[p.ell(68, 205, 3.2, 4.4) & e] = (60, 34, 14)
    p.img[(np.abs(Y - 190 + (X - 62) * .12) < 2) & (X > 60) & (X < 88)] = (48, 26, 16)
    p.img[hair] = (48, 26, 16)
    ol = hd & ~(np.roll(hd, 2, 0) & np.roll(hd, -2, 0) & np.roll(hd, 2, 1) & np.roll(hd, -2, 1)); p.img[ol] = hexa(SKIN)[0]
    p.masks = dict(hd=hd, nose=nose, mouth=mouth, thr=thr, br=br | cb, air=nose | mouth | thr)
    return p
def path(p, pts, r, ramp, v=.6):
    for a, b in zip(pts[:-1], pts[1:]):
        m = p.capsule(*a, *b, r); p.paint(m, ramp, v, outline='self')
def pulses(p, pts, t, n=3, speed=1.2, col=(255, 255, 235), r=4.5):
    L = len(pts) - 1
    for k in range(n):
        u = (t * speed + k / n) % 1; i = min(L - 1, int(u * L)); f = u * L - i
        p.img[p.ell(pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f, r, r)] = col
if __name__ == '__main__':
    import sys
    from PIL import Image
    ims = [kit.big(head(j, tu).img) for j, tu in ((0, 0), (.5, 0), (1, 0), (0, 1))]
    Image.fromarray(np.concatenate(ims, 1)).resize((270 * 8, 960), Image.NEAREST).save(sys.argv[1])
