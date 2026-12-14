# "מה קורה באוזן כשמנקים עם מקלון", fourth build: px4 height-field engine for the outdoor scene (head4.py),
# the layered cross-section at the same native resolution (270x480), and a crisp full-resolution overlay.
# Usage: python3 ear4.py OUTDIR [--frames t1,t2,...] [--scale 8]     (8 = 2160x3840, 4 = 1080x1920)
import sys, math, os, random, subprocess, wave
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
from px3 import Px
from px4 import Overlay, zoom, ease, SAFE
import head4

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
ONLY = [float(x) for x in sys.argv[sys.argv.index('--frames') + 1].split(',')] if '--frames' in sys.argv else None
S = int(sys.argv[sys.argv.index('--scale') + 1]) if '--scale' in sys.argv else 8
W, H, FPS, K = 270, 480, 30, 1.25
R = random.Random(5)

BG = (10, 13, 19)
EPI = ['#7d2346', '#a8345f', '#cc4f78', '#e27395', '#f39bb6']
CORN = ['#d9b79a', '#f1d6bc', '#fbe9d8']
DERM = ['#a2405f', '#bd5874', '#d3738b', '#e391a5']
CART = ['#4c5f8f', '#6680b2', '#89a4cf', '#b4c8e6', '#dbe6f5']
BONE = ['#7a4f1c', '#a8722a', '#d39d3e', '#efc461', '#fde39a']
FAT = ['#8b6224', '#b98a36', '#dfb553', '#f4d47e', '#fff0b8']
VES = ['#5e0a18', '#93182a', '#c72a3b', '#ea5a5c']
VEIN = ['#11363f', '#1e5562', '#317985', '#58a2a6']
MUS = ['#561626', '#7d2638', '#a33a4c', '#c65a68']
NERVE = ['#2c5f47', '#3f8462', '#5ea87f', '#8ccda4']
GLAND = ['#6e4410', '#9d6820', '#cb9234', '#ebbf62']
MID = ['#0e0a15', '#171021', '#21172d']
OSS = ['#8f8470', '#bdb29a', '#e2dac4', '#faf5e8']
COCH = ['#7d5f86', '#a582ad', '#cbaacf']
DRUM = ['#8c7484', '#bda6b5', '#e2d2dc', '#fbf3f8']
WAX = ['#5c3406', '#8e5810', '#c3841e', '#e8b540', '#fde08a']
LUM = ['#1b0710', '#2a0c18', '#3a1322']
hexa = lambda ramp: np.array([[int(c[k:k + 2], 16) for k in (1, 3, 5)] for c in ramp], np.uint8)

# ---------------- the cross section, authored in "section units" (1 unit = K native pixels) ----------------
DX = 160                                   # the eardrum sits left of the right-hand buttons of the apps
p0 = Px(W, H); X, Y = p0.xx / K, p0.yy / K
yc = 212 + 4 * np.sin(X / 36)
hh = 18 - 5 * np.clip(X / DX, 0, 1)
off = Y - yc; a = np.abs(off)
top = 118 + 5 * np.sin(X / 24) + 2 * np.sin(X / 9)
tissue = Y > top
_q = np.clip((92 - X) / 24, 0, 1); td = 8 + 14 * _q * _q * (3 - 2 * _q)      # thick skin over cartilage thins smoothly over bone
ell = lambda cx, cy, rx, ry, rot=0.0: p0.ell(cx * K, cy * K, rx * K, ry * K, rot)
ycat = lambda x: 212 + 4 * math.sin(x / 36)
hhat = lambda x: 18 - 5 * min(1, max(0, x / DX))

def cells(p, mask, step, ramp, rnd, light=(-.6, -.6), soft=3.5, j=.32):
    pts = []; y = 100; row = 0
    while y < H / K + step:
        x = -step + (step / 2 if row % 2 else 0)
        while x < W / K + step: pts.append((x + rnd.uniform(-j, j) * step, y + rnd.uniform(-j, j) * step)); x += step
        y += step * .86; row += 1
    pts = np.array(pts)
    d, i = cKDTree(pts).query(np.stack([X.ravel(), Y.ravel()], 1), k=2)
    edge = ((d[:, 1] - d[:, 0]) / 2).reshape(H, W)
    dx = (X.ravel() - pts[i[:, 0], 0]).reshape(H, W); dy = (Y.ravel() - pts[i[:, 0], 1]).reshape(H, W)
    v = np.clip(.12 + .95 * np.clip(edge / soft, 0, 1) + (light[0] * dx + light[1] * dy) / (step * 1.2), 0, 1)
    p.paint(mask, ramp, v, outline=None)
    p.img[mask & (edge < .62)] = (hexa(ramp)[0] * .7).astype(np.uint8)
    # a small specular dot on every cell, as on wet tissue
    p.img[mask & (np.hypot(dx + step * .2, dy + step * .22) < .9) & (edge > 2.2)] = hexa(ramp)[-1]

def build_static():
    p = p0; rnd = random.Random(9)
    p.img[:] = BG
    cart = tissue & (X < 78 + 5 * np.sin(Y / 11) + 2 * np.sin(Y / 3.1)) & (off < 74)
    p.paint(cart, CART, np.clip(.45 + .25 * np.sin(X / 17 + Y / 23) + .1 * np.sin(Y / 5), 0, 1), outline=None)
    for k in range(64):                                                   # chondrocytes in their lacunae
        cx, cy = rnd.uniform(0, 82), rnd.uniform(118, 300)
        m = ell(cx, cy, 2.6, 1.8) & cart
        p.paint(m, ['#33426e', '#4c5f8f', '#7088b8'], p.volume(m, R=2.5), outline=None)
    bone = tissue & ~cart & (off < 74)
    cells(p, bone, 10, BONE, rnd)
    p.paint(tissue & (Y < top + 2), ['#b0566c', '#d47e8f'], .6, outline=None)
    ves = (off >= 74) & (off < 84)
    p.paint(ves, VES, np.clip(.25 + .75 * (1 - np.abs(off - 79) / 5), 0, 1), outline=None)
    vein = (off >= 84) & (off < 90)
    p.paint(vein, VEIN, np.clip(.2 + .8 * (1 - np.abs(off - 87) / 3), 0, 1), outline=None)
    cells(p, (off >= 90) & (off < 146), 13, FAT, rnd, soft=4.5)
    mus = off >= 146
    p.paint(mus, MUS, np.clip(.3 + .45 * (np.sin(off / 1.9 + np.sin(X / 20) * 2) * .5 + .5), 0, 1), outline=None)
    nx = 128 + 8 * np.sin(Y / 26)
    nerve = (off > 32) & (np.abs(X - nx) < 3.6)
    p.paint(nerve, NERVE, np.clip(1 - np.abs(X - nx + 1.2) / 3.6, 0, 1), outline='self', out_side=(1, 0))
    midc = (X > DX - 2) & ell(DX + 28, 208, 36, 50) & tissue
    p.paint(midc, MID, np.clip(.4 + .3 * np.sin(Y / 13), 0, 1), outline='self', out_side=(-1, -1))
    rr = np.hypot(X - 196, Y - 242); ang = np.arctan2(Y - 242, X - 196)
    coch = (X > 172) & (rr < 21) & (np.abs(((rr - ang * 2.4) % 7) - 3.5) < 1.8) & tissue & ~midc
    p.paint(coch, COCH, np.clip(1 - rr / 21, 0, 1), outline=None)
    der = (a >= hh + 6) & (a < hh + 6 + td) & (X <= DX)
    p.paint(der, DERM, np.clip(.45 + .25 * np.sin(X / 13 + Y / 7), 0, 1), outline=None)
    p.paint(der & (np.abs(np.sin(X / 4.2 + 2.2 * np.sin(Y / 6) + Y / 9)) < .1), DERM, .1, outline=None)
    for gx in (14, 31, 48, 65):
        for sgn in (-1, 1):
            gy = ycat(gx) + sgn * (hhat(gx) + 17)
            m = ell(gx, gy, 5, 3.6, .25 * sgn); p.paint(m, GLAND, p.volume(m, R=4), outline='self')
            duct = (np.abs(X - gx) < .5) & (np.abs(Y - (gy - sgn * 7)) < 4.5); p.img[duct] = (120, 76, 24)
    for fx in (7, 23, 39, 56):
        for sgn in (-1, 1):
            y0 = ycat(fx) + sgn * (hhat(fx) + 5)
            hair = (np.abs((X - fx) - (Y - y0) * sgn * .35) < .6) & ((Y - y0) * sgn > 0) & ((Y - y0) * sgn < 15)
            p.img[hair] = (52, 28, 24)
            m = ell(fx + 5.5, y0 + sgn * 15, 2.4, 2); p.paint(m, ['#3a2018', '#5a3424'], .5, outline=None)
    return p.img.copy()

STATIC = build_static()
LUMEN = (a < hh) & (X <= DX + 2)
EPIM = (a >= hh) & (a < hh + 6) & (X <= DX)
EY, EX = np.nonzero(EPIM); EXu = X[EPIM]; ED = ((a - hh) * np.sign(off))[EPIM]
_r = random.Random(3)
ESEEDS = np.array([(x + _r.uniform(-1, 1), d + _r.uniform(-.6, .6)) for x in np.arange(-30, W / K + 40, 4.2) for d in (-4.5, -1.5, 1.5, 4.5)])
ETREE = cKDTree(ESEEDS)
NOISE = np.random.RandomState(2).rand(H, W)
LUT_EPI, LUT_CORN = hexa(EPI), hexa(CORN)
OSSICLES = [(DX + 10, 196, 3.2, 10, .3), (DX + 19, 188, 5.5, 4.8, 0), (DX + 27, 202, 2.4, 6, -.4)]

def section(t, swab=None, waxes=(), plug=0.0, drum=0.0, flow=0.0, red=0.0):
    p = Px(W, H); p.img[:] = STATIC
    p.paint(LUMEN, LUM, np.clip(.25 + .7 * (1 - a / np.maximum(hh, 1)), 0, 1), outline=None)
    for k in range(0, int(W / K) + 8, 7):                                 # red blood cells flowing
        x = (k + t * 9) % (W / K + 8) - 4
        m = ell(x, ycat(x) + 79 + 1.5 * math.sin(k), 2.6, 1.8)
        p.paint(m, ['#b51e30', '#f06a6a', '#ff9a90'], .6, outline=None)
    q = np.stack([(EXu + flow) % (W / K + 70) - 30, ED], 1)                # the lining cells drift outward
    d, i = ETREE.query(q, k=2); edge = (d[:, 1] - d[:, 0]) / 2
    lv = np.clip((.15 + .9 * np.clip(edge / 1.5, 0, 1)) * len(EPI), 0, len(EPI) - 1).astype(int)
    col = LUT_EPI[lv]; col[edge < .42] = LUT_EPI[0]; col[d[:, 0] < .8] = (110, 30, 70)
    corn = np.abs(ED) < 1.1
    col[corn] = LUT_CORN[(((EXu[corn] + flow) % 4) > 1).astype(int) + 1]
    p.img[EY, EX] = col
    for (cx, cy, rx, ry, rot) in OSSICLES:                                # the hammer follows the eardrum
        m = ell(cx + (5 * drum if cx < DX + 15 else 2 * drum), cy, rx, ry, rot); p.paint(m, OSS, p.volume(m, R=4), outline='self')
    if plug > 0:
        x0 = DX - 26 * plug + 2 * np.sin(Y / 2.5)
        m = LUMEN & (X > x0)
        p.paint(m, WAX, np.clip(.25 + .45 * (1 - a / np.maximum(hh, 1)) + .2 * (NOISE > .7) - .2 * (X > DX - 3), 0, 1), outline='self', out_side=(-1, 1))
    for (wx, wy, r) in waxes:
        m = ell(wx, wy, r * 1.15, r) & LUMEN
        if m.any(): p.paint(m, WAX, p.volume(m, R=r * K * .9), outline='self')
    if swab is not None:
        st = LUMEN & (np.abs(Y - yc) < 1.6) & (X < swab - 5)
        p.paint(st, ['#9ea4b3', '#d5d9e2', '#f3f5f8'], np.clip(1 - np.abs(Y - yc + .4) / 1.8, 0, 1), outline=None)
        m = ell(swab, ycat(swab), 8, 7)
        cv_ = p.volume(m, R=8)
        p.paint(m, ['#9aa0ad', '#c6cbd5', '#e6e9ef', '#ffffff'], np.clip(np.where(((p.xx * 3 + p.yy * 5) % 7 == 0), cv_ - .25, cv_), 0, 1), outline='self')
    xd = DX + .16 * off + drum * 6 * np.cos(np.clip(off / (hh + 7), -1.5, 1.5))
    dm = (np.abs(X - xd) < 1.3) & (a < hh + 7)
    p.paint(dm, DRUM if not (red and int(t * 8) % 2) else ['#7a1020', '#c42a3a', '#ff6a6a', '#ffb0b0'], np.clip(.55 + .4 * np.cos(off / 7), 0, 1), outline=None)
    p.img[(X > xd + 1.3) & (X <= DX + 9) & (a < hh + 6) & LUMEN] = (20, 14, 27)
    return p.img

# ---------------- timeline ----------------
WAX0 = [(18, 199, 5), (29, 223, 5.5), (39, 201, 3.6), (48, 221, 4.4), (24, 212, 3.2), (57, 200, 3.2), (66, 220, 3.6)]
def plugk(s): return ease((s - 6.6) / 1.6)
T_IN, T_REW, T_FF, T_OUT, T_END, DUR = 4.0, 16.0, 17.2, 26.6, 30.6, 33.6
HEAD = head4.Head()
CX, CY = head4.CANAL
u2 = lambda x, y: (x * K, y * K)                                         # section units -> native pixels
def zmap(x, y, z, cx, cy):
    if z <= 1.001: return x, y
    ww, hh_ = W / z, H / z
    x0 = min(max(cx - ww / 2, 0), W - ww); y0 = min(max(cy - hh_ / 2, 0), H - hh_)
    return (x - int(x0)) * z, (y - int(y0)) * z

def mos(img, t):
    f = max(0.0, max(1 - abs(t - c) / .2 for c in (T_IN, T_OUT, T_END)))
    b = 1 + int(f * 9)
    if b <= 1: return img
    iy = np.minimum((np.arange(H) // b) * b + b // 2, H - 1); ix = np.minimum((np.arange(W) // b) * b + b // 2, W - 1)
    return img[iy][:, ix]

def frame(t):
    o = frame_(t)
    if '--safe' in sys.argv: o.guides()
    return o

def frame_(t):
    if t < T_IN:                                                           # 1. the hook, outside
        k = min(1.0, max(0.0, (t - .25) / 2.4))
        if t > 2.75: k = 1 - .085 * abs(math.sin((t - 2.75) * 7))       # twisting the swab in the ear
        img = HEAD.frame(k)
        z = 1 + 1.3 * ease((t - 2.5) / 1.3)
        o = Overlay(mos(zoom(img, z, CX + 7, CY + 2), t), S)
        o.title(72, 'מנקים אוזניים', 'עם מקלון?')
        return o
    if t < T_REW:                                                          # 2. what the swab really does
        s = t - T_IN
        push = ease((s - 2.0) / 5.6)
        swab = None if s < 1.4 else -12 + 46 * ease((s - 1.4) / 1.0) + (DX - 22 - 34) * push
        waxes = []
        for (x, y, r) in WAX0:
            nx = x
            if swab is not None and swab + 8 > x - r: nx = min(DX - 7, swab + 8 + r + (x - 16) * .07)
            waxes.append((nx, y + (ycat(nx) - y) * ease((nx - x) / 56), r * (1 - .5 * plugk(s))))
        if plugk(s) > .95: waxes = []
        drum = ease((s - 8.4) / .9); red = 1 if 8.7 < s < 11.0 else 0
        img = section(t, swab, waxes, plugk(s), drum, 0, red)
        z = 1 + .9 * ease((s - 8.0) / 1.2) - .9 * ease((s - 11.2) / .8)
        zc = u2(DX - 10, 212)
        img = zoom(img, z, *zc)
        if 8.7 < s < 9.4: img = np.roll(img, R.choice([-2, 2]), 1)
        o = Overlay(mos(img, t), S); o.hud('בזמן אמת', 'play')
        if z < 1.05:
            o.label(*u2(29, 222), 106, 128, 'שעוות אוזן', 'מגינה מאבק וחיידקים', ease((s - .2) / .6) * (s < 2.7))
            o.label(*u2(65, 180), 164, 172, 'בלוטות', 'מייצרות את השעווה', ease((s - .8) / .6) * (s < 2.7))
            o.label(*u2(DX - 1, 197), 218, 110, 'עור התוף', None, ease((s - 1.3) / .6) * (s < 2.7))
            if swab is not None: o.label(*u2(max(4, swab - 20), ycat(max(4, swab - 20))), 210, 128, 'המקלון לא מוציא', 'הוא דוחף פנימה', ease((s - 3.2) / .6) * (s < 7.9))
            o.label(*u2(DX - 9, 224), 176, 350, 'פקק שעווה', 'האוזן נסתמת', ease((s - 11.5) / .6))
        elif z > 1.6:
            px_, py_ = zmap(*u2(DX + 2, 200), z, *zc)
            o.label(px_, py_, 216, 128, 'לחץ על עור התוף', 'כאב, וסכנה לקרע', ease((s - 9.0) / .6))
        return o
    if t < T_FF:                                                           # 3. rewind
        img = section(t, None, WAX0).copy()
        for y in range(0, H, 3):
            if (y // 3) % 5 == 0: img[y] = np.roll(img[y], int(6 * math.sin(y * .3 + t * 40)), 0)
        img[(np.arange(H) + int(t * 110)) % 22 < 1] = 232
        o = Overlay(img, S); o.hud('אחורה', 'rew'); o.title(96, 'ומה קורה', 'בלי מקלון?')
        return o
    if t < T_OUT:                                                          # 4. the ear cleans itself
        s = t - T_FF
        ff = 2 < s < 7.2
        flow = s * 2.4 + 120 * ease((s - 2) / 5)
        out = ease((s - 2.0) / 5.0)
        img = section(t, None, [(x - out * (x + 14), y, r) for (x, y, r) in WAX0], 0, 0, flow).copy()
        for i in range(5):                                                 # arrows riding the lining
            ax = DX - 10 - (s * 22 + i * 36) % (DX - 10)
            for sgn in (-1, 1):
                ay = int((ycat(ax) + sgn * (hhat(ax) - 2.5)) * K); axp = int(ax * K)
                img[ay:ay + 1, max(0, axp - 8):axp] = (96, 244, 136); img[ay - 1:ay + 2, max(0, axp - 7):max(1, axp - 5)] = (96, 244, 136)
        o = Overlay(mos(img, t), S); o.hud('שבועיים' if s > 2 else 'בלי מקלון', 'ff' if ff else 'play', bar=out if s > 2 else None)
        o.label(*u2(90, 193), 216, 138, 'העור זז לאט החוצה', 'ולוקח איתו את השעווה', ease((s - .4) / .6))
        if s > 7.4: o.title(306, 'האוזן מנקה', 'את עצמה')
        return o
    if t < T_END:                                                          # 5. only the outside
        s = t - T_OUT; ang = s * 3.6
        img = HEAD.frame(0, towel=(196 + 4 * math.cos(ang), 214 + 9 * math.sin(ang)))
        o = Overlay(mos(zoom(img, 1.5 - .4 * ease(s / 1.6), CX - 10, CY + 20), t), S)
        o.title(72, 'מנגבים רק מבחוץ', 'סתום? הולכים לרופא', size=74)
        return o
    s = t - T_END                                                          # 6. end card
    img = (HEAD0 * (1 - .74 * ease(s / .5))).astype(np.uint8)
    o = Overlay(mos(img, t), S)
    o.title(176, 'שלחו למי שמנקה', 'אוזניים עם מקלון')
    o.text(W / 2, 246, '@sapirkingdom', 44, (214, 224, 236), 'ma', '500', 5)
    return o
HEAD0 = HEAD.frame(0)

# ---------------- render ----------------
if ONLY:
    for t in ONLY: frame(t).frame().save(f'{OUT}/f{t}.png')
    sys.exit()
pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W*S}x{H*S}', '-r', str(FPS), '-i', '-',
                       '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '17', '-preset', 'veryfast', '-tune', 'animation', f'{OUT}/v.mp4'], stdin=subprocess.PIPE)
for i in range(int(DUR * FPS)):
    pr.stdin.write(frame(i / FPS).frame().tobytes())
    if i % 90 == 0: print('frame', i, flush=True)
pr.stdin.close(); pr.wait()

SR = 44100; n = int(DUR * SR); tt = np.arange(n) / SR; mix = np.zeros(n)
sq = lambda ph, duty=.5: np.where(ph % 1 < duty, 1.0, -1.0)
mf = lambda m: 440 * 2 ** ((m - 69) / 12)
def note(f, t0, d, v=.05, duty=.5, tri=False, dec=3):
    a_, b = int(t0 * SR), min(n, int((t0 + d) * SR)); x = tt[a_:b] - t0
    w = (2 * np.abs(2 * ((x * f) % 1) - 1) - 1) if tri else sq(x * f, duty)
    mix[a_:b] += w * np.minimum(1, x / .004) * np.exp(-x * dec) * v
bt = 60 / 124; prog = [(57, 'm'), (53, 'M'), (48, 'M'), (55, 'M')]
lead = [76, 74, 72, 74, 76, 76, 76, None, 74, 74, 74, None, 76, 79, 79, None]
for k in range(int(T_END / bt) + 1):
    t0 = k * bt; root, q = prog[(k // 8) % 4]
    note(mf(root - 12), t0, bt * .95, .08, tri=True, dec=1.5)
    ch = [0, 3, 7, 12] if q == 'm' else [0, 4, 7, 12]
    for j in range(2): note(mf(root + 12 + ch[(k * 2 + j) % 4]), t0 + j * bt / 2, bt / 2 * .8, .028, .25, dec=5)
    if T_FF < t0 < T_OUT or t0 < T_IN:
        m = lead[k % 16]
        if m: note(mf(m), t0, bt * .9, .03, .125, dec=2.5)
    a_ = int(t0 * SR); m2 = min(n, a_ + 1400); mix[a_:m2] += np.random.uniform(-1, 1, m2 - a_) * np.exp(-np.arange(m2 - a_) / 260) * (.045 if k % 2 else .02)
    if T_IN + 8.4 < t0 < T_REW and k % 2 == 0: note(mf(root - 24), t0, bt, .06, .5, dec=6)
def sweep(t0, d, f0, f1, v=.06, duty=.5):
    a_, b = int(t0 * SR), min(n, int((t0 + d) * SR)); x = tt[a_:b] - t0; f = f0 + (f1 - f0) * x / d
    mix[a_:b] += sq(np.cumsum(f) / SR, duty) * v * (1 - x / d)
def thump(t0, v=.3):
    a_ = int(t0 * SR); m = min(n, a_ + 9000); x = np.arange(m - a_) / SR
    mix[a_:m] += np.sin(2 * np.pi * (110 - 400 * x) * x) * np.exp(-x * 16) * v
sweep(.3, .8, 300, 1000, .05); sweep(T_IN - .3, .5, 1200, 150, .06)
for k in range(6): sweep(T_IN + 2.2 + k * .9, .22, 260, 120, .05, .3)
thump(T_IN + 8.7); thump(T_IN + 9.2, .25); sweep(T_IN + 8.7, 2.0, 1500, 1400, .02)
sweep(T_REW, T_FF - T_REW, 1800, 150, .06); sweep(T_FF + 2.0, .6, 300, 1800, .05)
for k, f in enumerate([1046, 1318, 1568]): note(f, T_OUT + .1 + k * .08, .3, .05)
for k, f in enumerate([523, 659, 784, 1046]): note(f, T_END + .1 + k * .12, .5, .05, .25)
mix = np.clip(mix * .85, -1, 1)
with wave.open(f'{OUT}/a.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{OUT}/v.mp4', '-i', f'{OUT}/a.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', f'{OUT}/ear4.mp4'], check=True)
print('done')
