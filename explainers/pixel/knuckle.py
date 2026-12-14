# "מפוקקים אצבעות? זה מה שקורה בפנים": the knuckle crack. Hands from hand3 (skeleton), the joint as a layered section.
# Usage: python3 knuckle.py OUTDIR [--frames t1,t2,...] [--scale 8] [--safe]
import sys, math, random
import numpy as np
from px3 import Px
from px4 import HF, Overlay, zoom, ease, SAFE
from hand3 import Hand
from head4 import RAMP
import kit
from kit import W, H, hexa

OUT, ONLY, S = kit.args()
R = random.Random(4)
T_IN, T_FF, T_OUT, T_END, DUR = 4.0, 16.0, 24.0, 29.6, 33.0

# ---------------- the two hands on a table ----------------
WOOD = ['#4a2a16', '#6b3f20', '#8a5529', '#a46a35', '#bd8145', '#d39a5c']
def hands(k_in=1.0, pull=0.0, glow=0.0):
    h = HF(W, H); X, Y = h.xx, h.yy
    wood = h.mat(WOOD); skin = h.mat(RAMP['skin']); nail = h.mat(RAMP['nail'], spec=.5, shin=30)
    plank = (X + 20) // 74
    grain = .55 * np.sin(Y * .16 + 3 * np.sin(X / 19 + plank * 2.1) + plank * 1.7) + .3 * np.sin(Y * .51 + X * .07 + plank)
    groove = np.minimum((X + 20) % 74, 74 - (X + 20) % 74)
    h.add(np.ones((H, W), bool), grain - 2.4 * np.clip(1 - groove / 1.6, 0, 1), wood)
    a = Hand('flat', left=False, cm=13).view(90, 0, 0); a.put((0, 0, 0), (166, 452, 0)); a.draw(h, skin, nail, z0=13)
    tip = a.P(a.f['index']['p'][3]); mcp = a.P(a.f['index']['p'][0])
    b = Hand('pen', cm=13).view(12, 25, 0)
    b.put(b.pinch, (tip[0] - 2 - 130 * (1 - k_in), tip[1] - 2 - 5 * pull + 30 * (1 - k_in), 0)); b.draw(h, skin, nail, z0=34)
    img = h.render(ink=(30, 14, 16), crease=1.15, shadow=.5, ao=.35)
    if glow > 0:                                                        # the crack: a burst of short rays at the knuckle
        for i in range(10):
            an = i * math.pi / 5 + .3; r0, r1 = 9 + 6 * (1 - glow), 13 + 12 * (1 - glow)
            for r in np.arange(r0, r1, .5):
                x, y = int(mcp[0] + r * math.cos(an)), int(mcp[1] + r * math.sin(an))
                if 0 <= x < W and 0 <= y < H: img[y, x] = (255, 255, 255)
    return img, (float(mcp[0]), float(mcp[1]))

# ---------------- the joint, cut open ----------------
p0 = Px(W, H); X, Y = p0.xx.astype(np.float32), p0.yy.astype(np.float32)
YC = 244
def tex(ramp, step, seed, soft=3.5):
    p = Px(W, H); kit.cells(p, np.ones((H, W), bool), step, ramp, random.Random(seed), soft=soft); return p.img.copy()
T_BONE = tex(kit.MARROW, 8, 5, 2.6); T_FAT = tex(kit.FAT, 13, 6, 4.5); T_EPI = tex(kit.EPI, 7, 7, 2.4)
def static():
    p = Px(W, H); p.img[:] = kit.BG
    wav = 3 * np.sin(X / 21) + 1.5 * np.sin(X / 8)
    top = 100 + wav
    m = (Y >= top) & (Y < top + 5); p.paint(m, kit.CORN, np.clip(.5 + .4 * np.sin(X / 3), 0, 1), outline=None)
    m = (Y >= top + 5) & (Y < 124 + 4 * np.sin(X / 9)); p.img[m] = T_EPI[m]
    m = (Y >= 124 + 4 * np.sin(X / 9)) & (Y < 148); p.paint(m, kit.DERM, np.clip(.45 + .25 * np.sin(X / 13 + Y / 7), 0, 1), outline=None)
    m = (np.abs(Y - 140 - 2 * np.sin(X / 30)) < 3); p.paint(m, kit.VES, np.clip(1 - np.abs(Y - 140 - 2 * np.sin(X / 30)) / 3, 0, 1), outline=None)
    for (y0, y1) in ((148, 164), (328, 342)):                           # extensor and flexor tendons
        m = (Y >= y0) & (Y < y1); p.paint(m, kit.TENDON, np.clip(.5 + .4 * np.sin(Y * 1.6 + np.sin(X / 14)), 0, 1), outline=None)
        p.img[(Y == y0) | (Y == y1 - 1)] = (120, 108, 84)
    m = (Y >= 164) & (Y < 328); p.paint(m, ['#b8566c', '#d0788a', '#e39aa6', '#f0b4bc'], np.clip(.5 + .3 * np.sin(X / 26 + Y / 15), 0, 1), outline=None)
    m = Y >= 342; p.img[m] = T_FAT[m]
    m = np.abs(Y - 372 - 3 * np.sin(X / 24)) < 4; p.paint(m, kit.VES, np.clip(1 - np.abs(Y - 372 - 3 * np.sin(X / 24)) / 4, 0, 1), outline=None)
    m = Y >= 420; p.paint(m, kit.DERM, np.clip(.45 + .25 * np.sin(X / 13 + Y / 7), 0, 1), outline=None)
    return p.img
STATIC = static()
_r = random.Random(8); GAS = [(_r.uniform(70, 200), _r.uniform(178, 312), _r.random()) for _ in range(150)]
def joint(t, g=0.0, bub=0.0, gas=1.0, flash=0.0):
    """g: how far the bones are pulled apart 0..1; bub: the size of the gas cavity 0..1; gas: how much gas is dissolved 0..1"""
    p = Px(W, H); p.img[:] = STATIC
    cl, cr = 98 - 4 * g, 98 + 8 * g; rh = 50
    dl = np.hypot(X - cl, Y - YC); dr = np.hypot(X - cr, Y - YC)
    capsule = (((X - 136 - 2 * g) / (70 + 4 * g)) ** 2 + ((Y - YC) / 72) ** 2 < 1)
    wall = (((X - 136 - 2 * g) / (74 + 4 * g)) ** 2 + ((Y - YC) / 77) ** 2 < 1) & ~capsule
    p.paint(wall, ['#6a2a5a', '#9a4a86', '#c47ab0'], .55, outline=None)
    p.paint(capsule, kit.FLUID, np.clip(.45 + .3 * np.sin(X / 17 + Y / 11 + t * .8) + .12 * np.sin(Y / 4 - t), 0, 1), outline=None)
    left = ((X < cl) & (np.abs(Y - YC) < 38 + 3 * np.cos(X / 30))) | (dl < rh)
    flare = 39 + 21 * np.exp(-np.clip(X - cr - rh - 12, 0, None) / 16)
    right = (dr > rh + 14) & (np.abs(Y - YC) < flare) & (X > cr)
    sh = int(round(-4 * g)); p.img[left] = np.roll(T_BONE, sh, 1)[left]
    sh = int(round(8 * g)); p.img[right] = np.roll(T_BONE, sh, 1)[right]
    for (bone, sgn) in ((left, 1), (right, -1)):                        # the hard shell of each bone
        shell = bone & ~np.roll(bone, 2, 0) | bone & ~np.roll(bone, -2, 0) | bone & ~np.roll(bone, 2 * sgn, 1) | bone & ~np.roll(bone, -2 * sgn, 1)
        p.paint(shell, kit.BONE, .75, outline=None)
    cart_l = (dl >= rh) & (dl < rh + 6) & (X > cl + 22)
    cart_r = (dr >= rh + 8) & (dr < rh + 14) & (np.abs(Y - YC) < flare) & (X > cr)
    for m, d0 in ((cart_l, dl - rh), (cart_r, dr - rh - 8)):
        p.paint(m, kit.CART, np.clip(.35 + .5 * np.sin(d0 / 6 * math.pi), 0, 1), outline=None)
        p.img[m & (np.abs(((np.arctan2(Y - YC, X - cl) * 14) % 1) - .5) < .1) & (d0 > 1.5) & (d0 < 4.5)] = hexa(kit.CART)[1]
    fluid = capsule & ~left & ~right & ~cart_l & ~cart_r
    bx = (cl + rh + 6 + cr + rh + 8) / 2
    for (x, y, ph) in GAS:                                               # dissolved gas, drifting
        if ph > gas: continue
        xx, yy = int(x + 2 * math.sin(t * 1.3 + ph * 30)), int(y + 2 * math.cos(t * 1.1 + ph * 20))
        if 0 <= xx < W - 1 and fluid[yy, xx]: p.img[yy, xx] = (255, 255, 255); p.img[yy, xx + 1] = (190, 232, 248)
    if bub > 0:
        rx, ry = 2.5 + 8.5 * bub * (.5 + .5 * g) + 2 * bub, 6 + 24 * bub
        e = ((X - bx) / rx) ** 2 + ((Y - YC) / ry) ** 2
        m = (e < 1) & ~left & ~right
        p.paint(m, ['#7fb6d8', '#b4dcf0', '#e2f4fc', '#ffffff'], np.clip(1.05 - e + .25 * ((X - bx) < 0), 0, 1), outline=None)
        p.img[(e >= 1) & (e < 1.0 + 2.6 / max(rx, 3)) & ~left & ~right & ~cart_l & ~cart_r] = (40, 90, 130)
        hl = (((X - bx + rx * .3) / (rx * .25 + .6)) ** 2 + ((Y - YC + ry * .45) / (ry * .2 + 1)) ** 2 < 1) & m; p.img[hl] = (255, 255, 255)
    if flash > 0:
        for i in range(12):
            an = i * math.pi / 6 + .2
            for r in np.arange(30 + 16 * (1 - flash), 40 + 34 * (1 - flash), .5):
                x, y = int(bx + r * math.cos(an)), int(YC + r * math.sin(an) * 1.2)
                if 0 <= x < W and 0 <= y < H: p.img[y, x] = (255, 255, 255)
    return p.img, bx

def arrows(o, g, k):
    """two white arrows pulling the bones apart, drawn crisp in the overlay"""
    if k <= 0: return
    S_, u = o.S, o.u
    for (x, d) in ((26, -1), (214, 1)):
        cx, cy = (x + d * 4 * g) * S_, YC * S_; L, hw = 15 * S_ * d, 7 * S_
        pts = [(cx - L * .5, cy - hw * .4), (cx + L * .1, cy - hw * .4), (cx + L * .1, cy - hw), (cx + L * .6, cy), (cx + L * .1, cy + hw), (cx + L * .1, cy + hw * .4), (cx - L * .5, cy + hw * .4)]
        o.d.polygon(pts, fill=(255, 255, 255), outline=(8, 10, 16), width=max(1, int(4 * u)))

CUTS = (T_IN, T_OUT, T_END)
def frame(t):
    o = frame_(t)
    if '--safe' in sys.argv: o.guides()
    return o
def frame_(t):
    if t < T_IN:                                                         # 1. the hook
        k = ease((t - .2) / 1.1); pull = ease((t - 1.9) / .35)
        img, mcp = hands(k, pull, max(0, 1 - abs(t - 2.5) / .45) if t > 2.2 else 0)
        z = 1 + 1.6 * ease((t - 2.9) / 1.0)
        if 2.25 < t < 2.5: img = np.roll(img, R.choice([-2, 2]), 1)
        o = Overlay(kit.mosaic(zoom(img, z, mcp[0], mcp[1]), t, CUTS), S)
        if t < 3.3: o.title(72, 'מפוקקים אצבעות?', 'זה מה שקורה בפנים', size=76)
        return o
    if t < T_FF:                                                         # 2. pull, pop
        s = t - T_IN
        g = ease((s - 3.4) / 2.0) - ease((s - 9.6) / 1.6)
        pop = s >= 5.5
        bub = (min(1, (s - 5.5) / .12) * (1 - .25 * ease((s - 9.6) / 1.6))) if pop else 0
        img, bx = joint(t, g, bub, 1 - .75 * (bub > 0), max(0, 1 - (s - 5.5) / .5) if pop else 0)
        if 5.5 <= s < 5.9: img = np.roll(img, R.choice([-3, 3]), 1)
        o = Overlay(kit.mosaic(img, t, CUTS), S); o.hud('הילוך איטי', 'play')
        arrows(o, g, (3.2 < s < 9.4))
        o.label(118, 200, 196, 128, 'מפרק האצבע', 'שתי עצמות נפגשות', ease((s - .3) / .5) * (s < 3.2))
        o.label(152, 244, 216, 166, 'סחוס', None, ease((s - .9) / .5) * (s < 3.2))
        o.label(140, 300, 206, 392 - 40, 'נוזל המפרק', 'משמן, ומלא גז מומס', ease((s - 1.5) / .5) * (s < 3.2))
        o.label(bx, 290, 214, 128, 'מושכים את האצבע', 'הלחץ במפרק צונח', ease((s - 3.5) / .5) * (s < 5.4))
        o.label(bx + 2, YC - 14, 214, 128, 'נוצרת בועת גז', 'זה הקנאק ששומעים', ease((s - 5.7) / .4) * (s < 9.6))
        o.label(bx + 2, YC + 10, 214, 128, 'העצמות לא נשברות', 'ולא נשחקות', ease((s - 10.0) / .5))
        return o
    if t < T_OUT:                                                        # 3. twenty minutes
        s = t - T_FF; q = ease((s - 1.0) / 5.2)
        img, bx = joint(t * (1 + 3 * (s > 1)), 0, .75 * (1 - q), .25 + .75 * q)
        if s < .5: img = kit.tape(img, t)
        mins = int(round(20 * q))
        o = Overlay(kit.mosaic(img, t, CUTS), S)
        o.hud('דקה' if mins <= 1 else f'{mins} דקות', 'ff' if 1 < s < 6.2 else 'play', bar=q)
        o.label(bx, YC + 6, 214, 128, 'הגז נמס בחזרה', 'לאט לאט, בתוך הנוזל', ease((s - 1.2) / .5) * (s < 6.3))
        if s > 6.3: o.title(300, 'כ-20 דקות', 'עד הקנאק הבא')
        return o
    if t < T_END:                                                        # 4. and is it bad for you?
        s = t - T_OUT
        img, mcp = hands(1, .5 + .5 * math.sin(s * 2.2), 0)
        o = Overlay(kit.mosaic(zoom(img, 1.35 - .35 * ease(s / 1.4), mcp[0], mcp[1]), t, CUTS), S)
        if s < 2.3: o.title(72, 'וזה מזיק?', size=84)
        else: o.title(72, 'מחקרים לא מצאו', 'קשר לדלקת מפרקים', size=72)
        return o
    s = t - T_END
    img = (HANDS0 * (1 - .74 * ease(s / .5))).astype(np.uint8)
    o = Overlay(kit.mosaic(img, t, CUTS), S)
    o.title(176, 'שלחו למי שמפוקק', 'אצבעות כל היום', size=76)
    o.text(W / 2, 246, '@sapirkingdom', 44, (214, 224, 236), 'ma', '500', 5)
    return o
HANDS0 = hands(1, 0, 0)[0]

if ONLY:
    for t in ONLY: frame(t).frame().save(f'{OUT}/k{t}.png')
    sys.exit()
sy = kit.Synth(DUR)
sy.song(T_END, 118, [(50, 'm'), (58, 'M'), (53, 'M'), (48, 'M')], [74, None, 77, 74, 72, None, 70, None, 74, 77, 81, None, 79, 77, 74, None], lambda t0: t0 < T_IN or T_FF < t0 < T_OUT)
sy.sweep(.2, .8, 300, 900, .05)
for t0 in (2.3, T_IN + 5.5):
    sy.noise(t0, .05, .5); sy.thump(t0, .45, 180); sy.note(1900, t0, .05, .12, dec=40)
sy.sweep(T_IN - .3, .5, 1200, 150, .06); sy.sweep(T_IN + 3.4, 2.0, 200, 520, .03, .3)
sy.sweep(T_FF, .5, 1800, 300, .06); sy.sweep(T_FF + 1.0, 5.2, 400, 1500, .025)
for k, f in enumerate([1046, 1318, 1568]): sy.note(f, T_FF + 6.3 + k * .08, .3, .05)
for k, f in enumerate([523, 659, 784, 1046]): sy.note(f, T_END + .1 + k * .12, .5, .05, .25)
kit.render(OUT, 'knuckle', frame, DUR, S, sy)
