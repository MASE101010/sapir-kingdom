# "עור ברווז: מה קורה בעור": goosebumps. The forearm is a painted limb (kit.cel), the skin is a layered section.
# Usage: python3 goose.py OUTDIR [--frames t1,t2,...] [--scale 8] [--safe]
import sys, math, random
import numpy as np
from px3 import Px
from px4 import HF, Overlay, zoom, ease, SAFE, BAYER, chaikin
import kit
from kit import W, H, hexa

OUT, ONLY, S = kit.args()
R = random.Random(9)
T_IN, T_FUR, T_OUT, T_END, DUR = 4.0, 16.0, 24.0, 29.6, 33.0
SKIN = ['#5a2014', '#b4502c', '#ec9666', '#f8b080', '#fdd2aa']
WOOLC = ['#1c2440', '#2a3660', '#3a4a82', '#5064a4', '#6c82c0', '#8ea2d8']
SOFA = ['#3a2a28', '#54403a', '#6e574c', '#87705f', '#9f8a76', '#b6a48e']

# ---------------- the forearm ----------------
AX = [(-20, 452), (30, 404), (70, 362), (108, 318), (142, 276), (172, 236), (196, 204), (216, 176), (240, 146), (270, 112), (300, 80)]
LW_ = [62, 62, 60, 56, 49, 41, 36, 35, 44, 54, 56]
RW_ = [58, 58, 56, 51, 44, 37, 33, 33, 41, 50, 52]
_r = random.Random(2); HAIRS = [(_r.uniform(.12, .66), _r.uniform(-.78, .78), _r.random()) for _ in range(70)]
def arm(g=0.0, wind=0.0, warm=0.0, tsec=0.0):
    """g: goosebumps 0..1"""
    h = HF(W, H); X, Y = h.xx.astype(np.float32), h.yy.astype(np.float32)
    sofa = h.mat(SOFA, levels=[.15, .33, .52, .74, .93]); wool = h.mat(WOOLC, levels=[.14, .30, .48, .68, .88]); skin = h.mat(SKIN)
    z = 2.5 * np.sin(X / 47 + Y / 71) + 2 * np.sin(X / 29 - Y / 53) + 1.2 * (((X + Y * .6) // 3) % 2)      # an armrest with a woven look
    for (cx, cy, an, L, wd, am) in [(60, 150, -.7, 60, 6, 4), (210, 330, -.75, 70, 6, 4), (230, 440, -.2, 50, 5, 3), (40, 250, -.9, 40, 5, 3.5)]:
        u_ = (X - cx) * math.cos(an) + (Y - cy) * math.sin(an); v_ = -(X - cx) * math.sin(an) + (Y - cy) * math.cos(an); z += am * np.exp(-(u_ / L) ** 4 - (v_ / wd) ** 2)
    h.add(np.ones((H, W), bool), z, sofa)
    leg, hg, par = h.limb(AX, LW_, RW_, k=.6)
    h.add(leg, hg, skin, z0=7)
    # a rolled-up sleeve at the elbow end
    sl = h.poly([(-10, 300), (48, 356), (104, 420), (130, 490), (-10, 490)], 3)
    hs = HF.inflate(sl, 30) * .7 + 44 + 3.5 * np.sin((X - Y) / 6) + 2 * np.sin((X + Y) / 15)
    h.add(sl, hs, wool)
    cuff, _ = h.seg_dist(chaikin([(-10, 300), (48, 356), (104, 420), (130, 490)], 3, closed=False)); cm = sl & (cuff < 11)
    h.Z[cm] = (52 + 5 * np.sqrt(np.clip(1 - ((cuff - 5.5) / 5.5) ** 2, 0, 1)) + 1.5 * ((X - Y) // 4 % 2))[cm]
    img = h.render(light=(.52, -.48, .70), amb=.40, shadow=.5, ao=.5, crease=3.6, dither=.9, down=2, rim=True, soft=3.0).astype(np.float32)
    vis = h.M == skin
    def stroke(pts, r0, r1): return h.tube(pts, r0, 1.0, fade=lambda q: 1 - (1 - r1 / r0) * q) > 0
    hi = stroke([(96, 300), (150, 240), (196, 186), (222, 152)], 4.2, 1.6) | stroke([(226, 138), (252, 108), (268, 92)], 2.0, 1.2) | (h.ell(222, 182, 5, 4, -.8) < 1)
    shade = (leg & (cuff < 26)) | stroke([(236, 150), (262, 122)], 1.6, 1.0) | stroke([(206, 196), (214, 178)], 1.4, 1.0)
    # every hair has its place on the arm: along the axis and across it
    ax = np.array(chaikin(AX, 2, closed=False)); seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ax, axis=0), axis=1))]; seg /= seg[-1]
    bumps = np.zeros((H, W), bool); bsh = np.zeros((H, W), bool); hairs = np.zeros((H, W), bool)
    for (t_, u_, ph) in HAIRS:
        i = int(np.searchsorted(seg, t_)); c = ax[i]; d_ = ax[min(i + 1, len(ax) - 1)] - ax[i - 1]; d_ = d_ / np.linalg.norm(d_); n_ = np.array([-d_[1], d_[0]])
        w_ = np.interp(t_, np.linspace(0, 1, len(LW_)), (np.array(LW_) + np.array(RW_)) / 2)
        p = c + n_ * u_ * w_; x0, y0 = int(p[0]) // 2 * 2, int(p[1]) // 2 * 2
        if not (0 <= x0 < W - 4 and 4 <= y0 < H - 4) or not vis[y0, x0]: continue
        k = np.clip(g * 1.5 - ph * .5, 0, 1)
        ln = 9 - 4 * k; hd = d_ * (1 - k) + np.array([.15, -1.0]) * k; hd = hd / np.linalg.norm(hd)        # lying along the arm, then standing
        for q in np.arange(0, ln, 1.0):
            xx, yy = int(p[0] + hd[0] * q) // 2 * 2, int(p[1] + hd[1] * q) // 2 * 2
            if 0 <= xx < W - 2 and 0 <= yy < H - 2: hairs[yy:yy + 2, xx:xx + 2] = True
        if k > .35: bumps[y0:y0 + 2, x0 + 2:x0 + 4] = True; bsh[y0 + 2:y0 + 4, x0:x0 + 2] = True
    kit.cel(img, vis, leg, SKIN, shade=shade | (bsh & vis), hi=hi | (bumps & vis), lines=None)
    hm = hairs & (vis | np.roll(vis, 2, 0) | np.roll(vis, -2, 1)); img[hm] = (150, 86, 50)
    if warm > 0: img = img * (1 + warm * np.array([.10, .05, -.04]))
    else: img = img * (1 - .10 * (1 - warm) * np.array([1.0, .7, .2]) * .6) + np.array([0, 4, 12]) * .6       # a cold room
    if wind > 0:                                                         # cold air: pale streaks and flakes drifting across
        rs = random.Random(5)
        for k in range(16):
            y0 = rs.uniform(60, 440); sp = rs.uniform(70, 130); L = rs.uniform(18, 40); x0 = ((tsec * sp + rs.uniform(0, 400)) % (W + 80)) - 40
            yy = int(y0 + 6 * math.sin(x0 / 30 + k)) // 2 * 2
            for xx in range(int(x0) // 2 * 2, int(x0 + L), 2):
                if 0 <= xx < W - 2 and ((xx // 2) % 5 != 4): img[yy:yy + 2, xx:xx + 2] = img[yy:yy + 2, xx:xx + 2] * (1 - .6 * wind) + np.array([214, 236, 255]) * .6 * wind
    return np.clip(img, 0, 255).astype(np.uint8)

# ---------------- the skin, cut open ----------------
p0 = Px(W, H); X, Y = p0.xx.astype(np.float32), p0.yy.astype(np.float32)
def tex(ramp, step, seed, soft=3.5):
    p = Px(W, H); kit.cells(p, np.ones((H, W), bool), step, ramp, random.Random(seed), soft=soft); return p.img.copy()
T_EPI = tex(kit.EPI, 8, 7, 2.6); T_FAT = tex(kit.FAT, 15, 6, 5)
AIR = (14, 22, 40)
def skin(t, g=0.0, fire=0.0, fur=0, cold=1.0, heat=0.0):
    """g: how far the tiny muscles have pulled 0..1; fur: 0 = our sparse hair, 1 = an animal's coat"""
    p = Px(W, H); p.img[:] = AIR
    exits = [104, 232] if not fur else list(range(18, 270, 26))
    ys = 152 + 2.5 * np.sin(X / 23) + np.zeros_like(Y)
    for ex in exits: ys = ys - 9 * g * np.exp(-((X - ex - 5) / 15) ** 2) + 3.5 * g * np.exp(-((X - ex + 64) / 12) ** 2) * (not fur)
    body = Y >= ys
    m = body & (Y < ys + 5); p.paint(m, kit.CORN, np.clip(.5 + .4 * np.sin(X / 3), 0, 1), outline=None)
    m = body & (Y >= ys + 5) & (Y < ys + 24 + 4 * np.sin(X / 11)); p.img[m] = T_EPI[m]
    m = body & (Y >= ys + 24 + 4 * np.sin(X / 11)) & (Y < 336); p.paint(m, kit.DERM, np.clip(.45 + .25 * np.sin(X / 17 + Y / 9) + .12 * np.sin(X / 5 - Y / 13), 0, 1), outline=None)
    m = Y >= 336 + 5 * np.sin(X / 19); p.img[m] = T_FAT[m]
    vy = 300 + 4 * np.sin(X / 31); m = np.abs(Y - vy) < 4.5; p.paint(m, kit.VES, np.clip(1 - np.abs(Y - vy) / 4.5, 0, 1), outline=None)
    for k in range(0, W + 16, 17):
        x = (k + t * 30) % (W + 16) - 8; mm = p.ell(x, 300 + 4 * math.sin(x / 31), 4, 2.6); p.paint(mm, ['#b51e30', '#f06a6a', '#ff9a90'], .6, outline=None)
    pts = {}
    for j, ex in enumerate(exits):
        ey = 152 + 2.5 * math.sin(ex / 23) - 4 * g
        f = np.array([62 - 54 * g, 150.0]); f = f / np.linalg.norm(f)                                    # the follicle swings upright about its mouth
        E = np.array([ex, ey]); bulb = E + f * (150 if not fur else 120); mid = E + f * 88; top = E - f * (96 if not fur else 120)
        m = p.capsule(*(E + f * 6), *bulb, 7.5, 9.5); p.paint(m, ['#6a2a5a', '#9a4a86', '#c47ab0', '#e2a6d0'], p.volume(m, R=6), outline='self')   # the sheath
        m = p.ell(bulb[0], bulb[1], 11, 9); p.paint(m, ['#6a2a5a', '#9a4a86', '#c47ab0'], p.volume(m, R=7), outline='self')
        m = p.capsule(*bulb, *top, 3.2, 1.6); p.paint(m, ['#2a1408', '#4a2812', '#7a4a24'], .55, outline=None)                              # the hair itself
        if not fur:
            A = np.array([ex - 64, 152 + 2.5 * math.sin((ex - 64) / 23) + 30 + 3.5 * g])
            gl = E + f * 46 + np.array([-13, 2]); m = p.ell(gl[0], gl[1], 10, 8) | p.ell(gl[0] - 6, gl[1] + 8, 7, 6); p.paint(m, kit.FAT, p.volume(m, R=6), outline='self')  # oil gland
            th = 5 + 3.5 * g
            m = p.capsule(*A, *mid, th * .7, th); p.paint(m, kit.MUS, np.clip(.5 + .35 * np.sin(((X - A[0]) * (mid[0] - A[0]) + (Y - A[1]) * (mid[1] - A[1])) / 30), 0, 1), outline='self')
            pts[j] = dict(E=E, A=A, mid=mid, top=top, bulb=bulb, mm=(A + mid) / 2)
        else: pts[j] = dict(E=E, top=top)
    if not fur:
        q = pts[0]; n0 = np.array([8.0, 470.0]); n1 = q['mm'] + np.array([-4, 10])
        for (a, b) in ((n0, np.array([40.0, 330.0])), (np.array([40.0, 330.0]), n1)):
            m = p.capsule(*a, *b, 3.4, 2.8); p.paint(m, kit.NERVE, .6, outline='self')
        m = p.ell(n1[0], n1[1], 6, 4.5); p.paint(m, kit.NERVE, p.volume(m, R=4), outline='self')
        if fire > 0:
            for k in range(3):
                u_ = ((t * (1.2 + 1.5 * fire) + k / 3) % 1)
                c = n0 + (np.array([40.0, 330.0]) - n0) * min(1, u_ * 2) if u_ < .5 else np.array([40.0, 330.0]) + (n1 - np.array([40.0, 330.0])) * (u_ - .5) * 2
                mm = p.ell(c[0], c[1], 4.5, 4.5); p.img[mm] = (255, 255, 235)
    else:                                                                # the coat traps a layer of still air: warm dots held between the hairs
        rs = random.Random(3)
        for k in range(150):
            x, y = rs.uniform(4, 266), rs.uniform(70, 148)
            xx, yy = int(x + 2 * math.sin(t * 1.5 + k)), int(y + 1.5 * math.cos(t * 1.2 + k * 2))
            if g > .5 and p.img[yy, xx].sum() < 120: p.img[yy:yy + 2, xx:xx + 2] = (255, 170, 80) if k % 3 else (255, 220, 140)
    if cold > 0 and not fur:
        rs = random.Random(8)
        for k in range(10):
            y0 = rs.uniform(84, 136); sp = rs.uniform(60, 120); L = rs.uniform(16, 34); x0 = ((t * sp + rs.uniform(0, 400)) % (W + 60)) - 30
            for xx in range(int(x0), int(x0 + L), 2):
                yy = int(y0 + 4 * math.sin(xx / 22 + k))
                if 0 <= xx < W - 2 and p.img[yy, xx].sum() < 120: p.img[yy:yy + 2, xx:xx + 2] = (150, 196, 236)
    return np.repeat(np.repeat(p.img[1::2, 1::2], 2, 0), 2, 1), pts

CUTS = (T_IN, T_FUR, T_OUT, T_END)
def frame(t):
    o = frame_(t)
    if '--safe' in sys.argv: o.guides()
    return o
def frame_(t):
    if t < T_IN:                                                         # 1. a cold draught, and the arm answers
        g = ease((t - 1.3) / 1.2)
        img = arm(g, wind=ease(t / .6), tsec=t)
        z = 1 + 1.6 * ease((t - 3.0) / .9)
        o = Overlay(kit.mosaic(zoom(img, z, 150, 262), t, CUTS), S)
        if t < 3.3: o.title(84, 'עור ברווז?', 'זה מה שקורה בעור', size=80)
        return o
    if t < T_FUR:                                                        # 2. the mechanism
        s = t - T_IN
        fire = ease((s - 3.2) / .6) * (s < 9); g = ease((s - 4.8) / 1.6)
        img, pts = skin(t, g, fire); q = pts[0]
        o = Overlay(kit.mosaic(img, t, CUTS), S); o.hud('בתוך העור' if s < 3.2 else 'הילוך איטי', 'play')
        o.label(q['top'][0] + 14, q['top'][1] + 26, 214, 114, 'שערה', None, ease((s - .3) / .5) * (s < 3.0))
        o.label(q['mm'][0], q['mm'][1], 214, 226, 'שריר זעיר', 'מחובר לכל שערה', ease((s - 1.0) / .5) * (s < 3.0))
        o.label(34, 372, 214, 386 - 60, 'עצב', None, ease((s - 1.7) / .5) * (s < 3.0))
        o.label(34, 372, 214, 114, 'קר לכם? מתרגשים?', 'העצב שולח פקודה', ease((s - 3.3) / .5) * (s < 5.0))
        o.label(q['mm'][0], q['mm'][1], 214, 114, 'השריר מתכווץ', 'ומיישר את השערה', ease((s - 5.2) / .5) * (s < 8.4))
        o.label(q['E'][0] + 8, q['E'][1] - 2, 214, 114, 'העור סביבה מתרומם', 'זאת הגבשושית', ease((s - 8.6) / .5))
        return o
    if t < T_OUT:                                                        # 3. what it was for
        s = t - T_FUR; g = ease((s - 1.2) / 1.6)
        img, pts = skin(t, g, 0, fur=1)
        o = Overlay(kit.mosaic(img, t, CUTS), S); o.hud('אצל חיות עם פרווה', 'play')
        o.label(96, 112, 214, 232, 'הפרווה מתנפחת', 'וכולאת שכבת אוויר חם', ease((s - 3.0) / .5) * (s < 6.2))
        if s > 6.3: o.title(232, 'אצלנו נשאר', 'רק הרפלקס', size=78)
        return o
    if t < T_END:                                                        # 4. warm again
        s = t - T_OUT; g = 1 - ease((s - 1.2) / 2.0)
        img = arm(g, wind=0, warm=ease(s / 1.5), tsec=t)
        o = Overlay(kit.mosaic(img, t, CUTS), S)
        o.title(84, 'מתחממים?', 'השריר מרפה והעור מתיישר', size=60)
        return o
    s = t - T_END
    img = (ARM0 * (1 - .72 * ease(s / .5))).astype(np.uint8)
    o = Overlay(kit.mosaic(img, t, CUTS), S)
    o.title(176, 'שלחו למי שתמיד', 'קר לו', size=80)
    o.text(W / 2, 250, '@sapirkingdom', 44, (214, 224, 236), 'ma', '500', 5)
    return o
ARM0 = arm(0, warm=1)

if ONLY:
    for t in ONLY: frame(t).frame().save(f'{OUT}/g{t}.png')
    sys.exit()
sy = kit.Synth(DUR)
sy.song(T_END, 116, [(57, 'm'), (53, 'M'), (48, 'M'), (55, 'M')], [76, None, 72, 76, 79, None, 77, None, 76, 72, 69, None, 72, 74, 76, None], lambda t0: t0 < T_IN or T_FUR < t0 < T_END)
sy.sweep(.1, 1.2, 1400, 500, .03, .2); sy.sweep(T_IN - .3, .5, 1200, 150, .06)
for k in range(14): sy.note(1500, T_IN + 3.2 + k * .12, .04, .03, dec=30)
sy.sweep(T_IN + 4.8, 1.6, 200, 560, .04, .3); sy.note(1046, T_IN + 6.4, .25, .05)
sy.sweep(T_FUR, .5, 1800, 300, .06); sy.sweep(T_FUR + 1.2, 1.6, 200, 560, .04, .3)
for k, f in enumerate([1046, 1318, 1568]): sy.note(f, T_FUR + 6.3 + k * .08, .3, .05)
for k, f in enumerate([523, 659, 784, 1046]): sy.note(f, T_END + .1 + k * .12, .5, .05, .25)
kit.render(OUT, 'goose', frame, DUR, S, sy)
