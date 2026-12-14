# "מה קורה באוזן כשמנקים עם מקלון", third build on the px3 engine: native 216x384 (x5 = 1080x1920),
# clean cel bands, selective outlines, a pixel Hebrew font. Usage: python3 ear3.py OUTDIR [--frames t1,t2]
import sys, math, os, random, subprocess, wave
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
from px3 import Px, draw_text, text_size
import scene_head as SH

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
ONLY = [float(x) for x in sys.argv[sys.argv.index('--frames') + 1].split(',')] if '--frames' in sys.argv else None
W, H, S, FPS = 216, 384, 5, 30
R = random.Random(5)
def ease(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)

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

# ---------------- static cross section ----------------
DX = 182
p0 = Px(W, H); X, Y = p0.xx.astype(float), p0.yy.astype(float)
yc = 212 + 4 * np.sin(X / 36)
hh = 18 - 5 * np.clip(X / DX, 0, 1)
off = Y - yc; a = np.abs(off)
top = 118 + 5 * np.sin(X / 24) + 2 * np.sin(X / 9)
tissue = Y > top
td = np.where(X < 92, 22, 8)

def cells(p, mask, step, ramp, rnd, light=(-.6, -.6), soft=3.5, line=True, j=.32):
    pts = []
    y = Y[mask].min() - step if mask.any() else 0; row = 0
    while y < H + step:
        x = -step + (step / 2 if row % 2 else 0)
        while x < W + step: pts.append((x + rnd.uniform(-j, j) * step, y + rnd.uniform(-j, j) * step)); x += step
        y += step * .86; row += 1
    pts = np.array(pts)
    d, i = cKDTree(pts).query(np.stack([X.ravel(), Y.ravel()], 1), k=2)
    edge = ((d[:, 1] - d[:, 0]) / 2).reshape(H, W)
    dx = (X.ravel() - pts[i[:, 0], 0]).reshape(H, W); dy = (Y.ravel() - pts[i[:, 0], 1]).reshape(H, W)
    v = np.clip(.12 + .95 * np.clip(edge / soft, 0, 1) + (light[0] * dx + light[1] * dy) / (step * 1.2), 0, 1)
    p.paint(mask, ramp, v, outline=None)
    if line: p.img[mask & (edge < .75)] = np.array([int(ramp[0][k:k + 2], 16) for k in (1, 3, 5)], np.uint8) * .7
    return edge, d[:, 0].reshape(H, W)

def build_static():
    p = p0; rnd = random.Random(9)
    p.img[:] = BG
    cart = tissue & (X < 90 + 5 * np.sin(Y / 11)) & (off < 74)
    v = np.clip(.45 + .25 * np.sin(X / 17 + Y / 23) + .1 * np.sin(Y / 5), 0, 1)
    p.paint(cart, CART, v, outline=None)
    for k in range(60):                                                   # chondrocytes in their lacunae
        cx, cy = rnd.uniform(0, 92), rnd.uniform(118, 300)
        m = p.ell(cx, cy, 3, 2) & cart
        p.paint(m, ['#3c4c78', '#56699b'], .3, outline=None); p.img[int(cy), int(cx)] = (190, 205, 235) if cart[int(cy) % H, int(cx) % W] else p.img[int(cy), int(cx)]
    bone = tissue & ~cart & (off < 74)
    cells(p, bone, 10, BONE, rnd)
    peri = tissue & (Y < top + 2)
    p.paint(peri, ['#b0566c', '#d47e8f'], .6, outline=None)
    ves = (off >= 74) & (off < 84)
    p.paint(ves, VES, np.clip(.25 + .75 * (1 - np.abs(off - 79) / 5), 0, 1), outline=None)
    for k in range(0, W, 7):                                              # red blood cells drifting
        m = p.ell(k + 3 * math.sin(k), yc[0, min(k, W - 1)] + 79, 2.6, 1.8)
        p.paint(m & ves, ['#b51e30', '#f06a6a', '#ff9a90'], .6, outline=None)
    vein = (off >= 84) & (off < 90)
    p.paint(vein, VEIN, np.clip(.2 + .8 * (1 - np.abs(off - 87) / 3), 0, 1), outline=None)
    fat = (off >= 90) & (off < 146)
    cells(p, fat, 13, FAT, rnd, soft=4.5)
    mus = off >= 146
    p.paint(mus, MUS, np.clip(.3 + .45 * (np.sin(off / 1.9 + np.sin(X / 20) * 2) * .5 + .5), 0, 1), outline=None)
    nx = 150 + 8 * np.sin(Y / 26)
    nerve = (off > 32) & (np.abs(X - nx) < 3.6)
    p.paint(nerve, NERVE, np.clip(1 - np.abs(X - nx + 1.2) / 3.6, 0, 1), outline='self', out_side=(1, 0))
    # middle ear, ossicles, cochlea
    midc = (X > DX - 2) & p.ell(DX + 28, 208, 36, 50) & tissue
    p.paint(midc, MID, np.clip(.4 + .3 * np.sin(Y / 13), 0, 1), outline='self', out_side=(-1, -1))
    for (cx, cy, rx, ry, rot) in [(DX + 10, 196, 3.2, 10, .3), (DX + 19, 188, 5.5, 4.8, 0), (DX + 27, 202, 2.4, 6, -.4)]:
        m = p.ell(cx, cy, rx, ry, rot); p.paint(m, OSS, p.volume(m, R=3), outline='self')
    rr = np.hypot(X - 214, Y - 240); ang = np.arctan2(Y - 240, X - 214)
    coch = (X > 196) & (rr < 21) & (np.abs(((rr - ang * 2.4) % 7) - 3.5) < 1.8) & tissue & ~midc
    p.paint(coch, COCH, np.clip(1 - rr / 21, 0, 1), outline=None)
    # dermis lining the canal with collagen squiggles, glands, hair follicles
    der = (a >= hh + 6) & (a < hh + 6 + td) & (X <= DX)
    p.paint(der, DERM, np.clip(.45 + .25 * np.sin(X / 13 + Y / 7), 0, 1), outline=None)
    sq = der & (np.abs(np.sin(X / 4.2 + 2.2 * np.sin(Y / 6) + Y / 9)) < .1)
    p.paint(sq, DERM, .1, outline=None)
    for gx in (16, 36, 56, 76):
        for sgn in (-1, 1):
            gy = 212 + 4 * math.sin(gx / 36) + sgn * (hh[0, gx] + 17)
            m = p.ell(gx, gy, 5, 3.6, .25 * sgn); p.paint(m, GLAND, p.volume(m, R=3), outline='self')
            p.img[int(gy), gx - 1:gx + 2] = (90, 50, 14)
    for fx in (8, 27, 46, 66):
        for sgn in (-1, 1):
            y0 = 212 + 4 * math.sin(fx / 36) + sgn * (hh[0, fx] + 5)
            pts = [(fx + k * .35, y0 + sgn * k) for k in range(15)]
            for (u, w_) in pts: p.img[int(w_), int(u)] = (52, 28, 24)
            m = p.ell(fx + 5.5, y0 + sgn * 15, 2.4, 2); p.paint(m, ['#3a2018', '#5a3424'], .5, outline=None)
    return p.img.copy()

STATIC = build_static()
LUMEN = (a < hh) & (X <= DX + 2)
EPIM = (a >= hh) & (a < hh + 6) & (X <= DX)
EY, EX = np.nonzero(EPIM); ED = ((a - hh) * np.sign(off))[EPIM]
_r = random.Random(3)
ESEEDS = np.array([(x + _r.uniform(-1, 1), d + _r.uniform(-.6, .6)) for x in np.arange(-30, W + 40, 4.2) for d in (-4.5, -1.5, 1.5, 4.5)])
ETREE = cKDTree(ESEEDS)
NOISE = np.random.RandomState(2).rand(H, W)

def section(t, swab=None, waxes=(), plug=0.0, drum=0.0, flow=0.0, red=0.0):
    p = Px(W, H); p.img[:] = STATIC
    # lumen with a soft dark gradient
    p.paint(LUMEN, LUM, np.clip(.25 + .7 * (1 - a / np.maximum(hh, 1)), 0, 1), outline=None)
    # epithelium cells drifting outward
    q = np.stack([(EX + flow) % (W + 70) - 30, ED], 1)
    d, i = ETREE.query(q, k=2); edge = (d[:, 1] - d[:, 0]) / 2
    lut = np.array([[int(c[k:k + 2], 16) for k in (1, 3, 5)] for c in EPI], np.uint8)
    lv = np.clip((.15 + .9 * np.clip(edge / 1.5, 0, 1)) * len(EPI), 0, len(EPI) - 1).astype(int)
    col = lut[lv]; col[edge < .5] = lut[0]; col[d[:, 0] < .9] = (110, 30, 70)
    corn = np.abs(ED) < 1.1
    cl = np.array([[int(c[k:k + 2], 16) for k in (1, 3, 5)] for c in CORN], np.uint8)
    col[corn] = cl[((EX[corn] + int(flow)) % 4 > 0).astype(int) + 1]
    p.img[EY, EX] = col
    if plug > 0:
        x0 = DX - 26 * plug + 2 * np.sin(Y / 2.5)
        m = LUMEN & (X > x0)
        p.paint(m, WAX, np.clip(.25 + .45 * (1 - a / np.maximum(hh, 1)) + .2 * (NOISE > .7) - .2 * (X > DX - 3), 0, 1), outline='self', out_side=(-1, 1))
    for (wx, wy, r) in waxes:
        m = p.ell(wx, wy, r * 1.15, r) & LUMEN
        p.paint(m, WAX, p.volume(m, R=r * .9), outline='self')
    if swab is not None:
        st = LUMEN & (np.abs(Y - yc) < 1.6) & (X < swab - 5)
        p.paint(st, ['#9ea4b3', '#d5d9e2', '#f3f5f8'], np.clip(1 - np.abs(Y - yc) / 1.8, 0, 1), outline=None)
        cy = 212 + 4 * math.sin(swab / 36)
        m = p.ell(swab, cy, 8, 7)
        cv_ = p.volume(m, R=6)
        p.paint(m, ['#9aa0ad', '#c6cbd5', '#e6e9ef', '#ffffff'], np.clip(np.where(((X * 3 + Y * 5) % 7 == 0), cv_ - .25, cv_), 0, 1), outline='self')
    xd = DX + .16 * off + drum * 6 * np.cos(np.clip(off / (hh + 7), -1.5, 1.5))
    dm = (np.abs(X - xd) < 1.4) & (a < hh + 7)
    p.paint(dm, DRUM if not (red and int(t * 8) % 2) else ['#7a1020', '#c42a3a', '#ff6a6a', '#ffb0b0'], np.clip(.55 + .4 * np.cos(off / 7), 0, 1), outline=None)
    p.img[(X > xd + 1.4) & (X <= DX + 9) & (a < hh + 6) & LUMEN] = (20, 14, 27)
    return p

# ---------------- labels, HUD, camera ----------------
def label(p, x, y, tx, ty, s, s2=None, k=1.0):
    if k <= 0: return
    k2 = min(1, k * 1.7); ex, ey = x + (tx - x) * k2, y + (ty - y) * k2
    n = int(max(abs(ex - x), abs(ey - y))) + 1
    for i in range(n):
        u, v = round(x + (ex - x) * i / n), round(y + (ey - y) * i / n)
        if 0 <= v < H and 0 <= u < W - 1: p.img[v, u] = (255, 255, 255); p.img[v, u + 1] = (0, 0, 0)
    p.img[max(0, int(y) - 1):int(y) + 2, max(0, int(x) - 1):int(x) + 2] = (255, 214, 80)
    if k > .6:
        draw_text(p, int(tx) + 2, int(ty) - 21, s, (255, 255, 255))
        if s2: draw_text(p, int(tx) + 2, int(ty) - 11, s2, (255, 200, 80))
def hud(p, s): draw_text(p, W - 6, 6, s, (214, 224, 236))
def title(p, s1, s2=None, y=22):
    draw_text(p, W // 2, y, s1, (255, 255, 255), scale=2, align='center')
    if s2: draw_text(p, W // 2, y + 22, s2, (255, 204, 70), scale=2, align='center')
def cam(p, z, cx, cy):
    if z <= 1.001: return p
    w, h = W / z, H / z
    x0 = min(max(cx - w / 2, 0), W - w); y0 = min(max(cy - h / 2, 0), H - h)
    im = Image.fromarray(p.img).crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((W, H), Image.NEAREST)
    q = Px(W, H); q.img[:] = np.asarray(im); return q

# ---------------- timeline ----------------
WAX0 = [(20, 199, 5), (32, 223, 5.5), (43, 201, 3.6), (53, 221, 4.4), (27, 212, 3.2), (64, 200, 3.2), (75, 220, 3.6)]
def plugk(s): return ease((s - 6.6) / 1.6)
T_IN, T_REW, T_FF, T_OUT, T_END, DUR = 3.6, 15.6, 16.8, 26.2, 30.0, 33.0
HEAD0 = SH.scene(0).img.copy()
def frame(t):
    if t < T_IN:
        k = ease((t - .2) / 2.6)
        p = SH.scene(k) if k > 0 else None
        if p is None: p = Px(W, H); p.img[:] = HEAD0
        p = cam(p, 1 + 1.4 * ease((t - 2.2) / 1.4), SH.EAR_HOLE[0], SH.EAR_HOLE[1])
        title(p, 'מנקים אוזניים', 'עם מקלון?', 20)
        return p
    if t < T_REW:
        s = t - T_IN
        push = ease((s - 2.0) / 5.6)
        swab = None if s < 1.4 else -12 + 46 * ease((s - 1.4) / 1.0) + (DX - 22 - 34) * push
        waxes = []
        for (x, y, r) in WAX0:
            nx = x
            if swab is not None and swab + 8 > x - r: nx = min(DX - 7, swab + 8 + r + (x - 16) * .07)
            nyc = 212 + 4 * math.sin(nx / 36)
            waxes.append((nx, y + (nyc - y) * ease((nx - x) / 56), r * (1 - .5 * plugk(s))))
        if plugk(s) > .95: waxes = []
        drum = ease((s - 8.4) / .9); red = 1 if 8.7 < s < 11.0 else 0
        p = section(t, swab, waxes, plugk(s), drum, 0, red)
        z = 1 + .9 * ease((s - 8.0) / 1.2) - .9 * ease((s - 11.2) / .8)
        p = cam(p, z, DX - 10, 212)
        if 8.7 < s < 9.4: p.img[:] = np.roll(p.img, R.choice([-2, 2]), 1)
        hud(p, '▶ בזמן אמת')
        if z < 1.05:
            label(p, 34, 222, 120, 52, 'שעוות אוזן', 'מגינה מאבק וחיידקים', ease((s - .2) / .6) * (s < 2.6))
            label(p, 76, 178, 200, 86, 'בלוטות', 'מייצרות את השעווה', ease((s - .8) / .6) * (s < 2.6))
            label(p, DX - 1, 196, 210, 52, 'עור התוף', None, ease((s - 1.2) / .6) * (s < 2.6))
            sx = int(swab) - 18 if swab is not None else 0
            label(p, sx, 212, 140, 52, 'המקלון לא מוציא', 'הוא דוחף פנימה', ease((s - 3.2) / .6) * (s < 7.9))
            label(p, DX - 8, 224, 124, 330, 'פקק שעווה', 'האוזן נסתמת', ease((s - 11.4) / .6))
        else:
            label(p, W // 2 + 22, H // 2 - 14, 200, 52, 'לחץ על עור התוף', 'כאב וסכנה לקרע', ease((s - 9.0) / .6) * (z > 1.6))
        return p
    if t < T_FF:
        p = section(t, None, WAX0)
        for y in range(0, H, 3):
            if (y // 3) % 5 == 0: p.img[y] = np.roll(p.img[y], int(5 * math.sin(y * .3 + t * 40)), 0)
        p.img[(np.arange(H) + int(t * 100)) % 20 < 1] = 230
        hud(p, '◀◀ אחורה'); title(p, 'בלי מקלון', None, 40)
        return p
    if t < T_OUT:
        s = t - T_FF
        ff = 2 < s < 7.2
        flow = s * 2.4 + 120 * ease((s - 2) / 5)
        out = ease((s - 2.0) / 5.0)
        p = section(t, None, [(x - out * (x + 14), y, r) for (x, y, r) in WAX0], 0, 0, flow)
        hud(p, '▶▶ שבועיים' if ff else '▶ בלי מקלון')
        for i in range(5):
            ax = int(DX - 10 - (s * 22 + i * 36) % (DX - 10))
            for ay in (yc[0, ax] - hh[0, ax] + 2, yc[0, ax] + hh[0, ax] - 3):
                ay = int(ay); p.img[ay, max(0, ax - 6):ax] = (90, 240, 130); p.img[ay - 1, max(0, ax - 5)] = (90, 240, 130); p.img[ay + 1, max(0, ax - 5)] = (90, 240, 130)
        label(p, 96, 192, 190, 52, 'העור זז לאט החוצה', 'ולוקח איתו את השעווה', ease((s - .4) / .6))
        if s > 7.6: title(p, 'האוזן מנקה', 'את עצמה', 318)
        return p
    if t < T_END:
        s = t - T_OUT
        p = SH.scene(0); towel(p, s / 3.6)
        p = cam(p, 1.6 - .6 * ease(s / 1.5), SH.EAR_HOLE[0], SH.EAR_HOLE[1])
        title(p, 'מנגבים רק מבחוץ', 'סתום? לרופא', 20)
        return p
    s = t - T_END
    p = Px(W, H); p.img[:] = (HEAD0 * (1 - .72 * ease(s / .5))).astype(np.uint8)
    title(p, 'שלחו למי שמנקה', 'אוזניים עם מקלון', 150)
    return p

def towel(p, k):
    ang = k * 6.28 * 2.2; cx, cy = SH.EAR_HOLE[0] + 10 + 6 * math.cos(ang), SH.EAR_HOLE[1] + 4 + 10 * math.sin(ang)
    m = p.ell(cx, cy, 20, 15, .4 + .2 * math.sin(ang)) & ~p.ell(SH.EAR_HOLE[0] + 2, SH.EAR_HOLE[1], 7, 9)
    v = p.volume(m, R=8)
    v = np.where(((p.xx + p.yy) // 4) % 3 == 0, v - .2, v)
    p.paint(m, ['#1f4d86', '#2f69aa', '#4d8bcb', '#7db0e2', '#b2d2f2'], np.clip(v, 0, 1), outline='self')

# ---------------- render ----------------
def up(p): return np.repeat(np.repeat(p.img, S, 0), S, 1)
if ONLY:
    for t in ONLY: Image.fromarray(up(frame(t))).save(f'{OUT}/f{t}.png')
    sys.exit()
pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W*S}x{H*S}', '-r', str(FPS), '-i', '-',
                       '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '15', '-preset', 'medium', '-tune', 'animation', f'{OUT}/v.mp4'], stdin=subprocess.PIPE)
for i in range(int(DUR * FPS)): pr.stdin.write(up(frame(i / FPS)).tobytes())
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
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{OUT}/v.mp4', '-i', f'{OUT}/a.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', f'{OUT}/ear3.mp4'], check=True)
print('done')
