# "מה קורה באוזן כשמנקים עם מקלון" in the 8-bit science style, second build: native 270x480 pixel art (x4 to
# 1080x1920), cells, dithering and outlines from px.py, a camera that pushes in, Hebrew labels with leader lines.
# Usage: python3 ear2.py OUTDIR [--frames t1,t2,...]
import sys, math, os, random, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import distance_transform_edt
from px import Canvas, ellipse, ball_shade, voronoi, jitter_grid, noise2

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
ONLY = [float(x) for x in sys.argv[sys.argv.index('--frames') + 1].split(',')] if '--frames' in sys.argv else None
W, H, S, FPS, DUR = 270, 480, 4, 30, 33.0
R = random.Random(11)

RAMPS = {
  'bg': [(8, 11, 16), (12, 16, 22), (16, 21, 28)],
  'lumen': [(26, 8, 16), (40, 13, 24), (56, 20, 34), (72, 28, 44)],
  'corneum': [(214, 180, 150), (236, 206, 176), (250, 228, 204)],
  'epi': [(150, 46, 86), (186, 66, 112), (214, 96, 138), (236, 132, 166), (250, 176, 200)],
  'nuc': [(110, 24, 60), (140, 36, 76)],
  'derm': [(168, 70, 104), (192, 92, 124), (212, 116, 146), (228, 140, 166)],
  'dermL': [(222, 138, 162), (238, 166, 186)],
  'cart': [(86, 104, 150), (114, 136, 182), (148, 170, 210), (186, 204, 232), (220, 230, 246)],
  'lac': [(60, 74, 120), (78, 94, 140)],
  'bone': [(140, 94, 34), (186, 136, 52), (222, 176, 76), (244, 206, 112), (255, 232, 168)],
  'boneO': [(104, 66, 24), (120, 78, 30)],
  'peri': [(196, 120, 140), (226, 156, 172)],
  'vessel': [(112, 12, 28), (160, 24, 40), (204, 42, 54), (236, 84, 88)],
  'rbc': [(150, 16, 32), (214, 56, 66), (246, 110, 110)],
  'vein': [(18, 58, 70), (30, 88, 100), (54, 124, 132), (90, 160, 162)],
  'fat': [(170, 126, 40), (214, 170, 64), (240, 204, 104), (254, 230, 160)],
  'muscle': [(96, 22, 42), (132, 38, 60), (168, 58, 80), (196, 90, 104)],
  'nerve': [(56, 116, 86), (92, 156, 116), (136, 196, 150), (186, 228, 190)],
  'gland': [(124, 78, 18), (172, 120, 36), (214, 164, 58), (240, 204, 110)],
  'hairf': [(40, 24, 20), (66, 42, 32), (96, 64, 48)],
  'mid': [(14, 10, 20), (22, 16, 30), (30, 22, 40)],
  'oss': [(150, 138, 116), (198, 188, 160), (232, 226, 200), (252, 248, 232)],
  'coch': [(150, 120, 150), (190, 160, 190), (220, 196, 222)],
  'drum': [(150, 128, 140), (198, 182, 192), (232, 222, 228), (255, 250, 252)],
  'wax': [(104, 60, 8), (156, 98, 18), (206, 148, 36), (240, 194, 84), (255, 232, 156)],
  'cotton': [(164, 170, 182), (204, 210, 220), (234, 238, 244), (255, 255, 255)],
  'stick': [(150, 156, 170), (204, 208, 218), (240, 242, 248)],
  'sky': [(92, 168, 222), (120, 190, 232), (150, 210, 240), (186, 228, 246)],
  'cloud': [(206, 226, 240), (236, 244, 250), (255, 255, 255)],
  'mtn': [(96, 136, 170), (120, 160, 188), (150, 186, 206)],
  'hill': [(52, 112, 64), (72, 140, 76), (98, 168, 88), (134, 194, 104)],
  'tree': [(30, 80, 46), (44, 108, 56), (66, 138, 66), (96, 168, 80)],
  'grass': [(58, 120, 56), (78, 148, 64), (104, 172, 76), (140, 198, 96)],
  'flower': [(250, 226, 80), (246, 130, 150)],
  'skin': [(124, 66, 52), (168, 98, 78), (206, 132, 106), (230, 162, 132), (246, 194, 168)],
  'hole': [(24, 10, 10), (44, 20, 18)],
  'hair': [(26, 18, 16), (46, 32, 26), (72, 50, 38), (102, 74, 54)],
  'eye': [(30, 24, 24), (250, 250, 250)],
  'shirt': [(70, 92, 120), (96, 122, 150), (130, 156, 182), (168, 190, 210)],
  'towel': [(40, 98, 170), (66, 130, 200), (110, 168, 226), (170, 206, 242)],
}
cv = Canvas(W, H, RAMPS)
X, Y = cv.xx, cv.yy
def clamp(v, a=0, b=1): return np.clip(v, a, b)
def ease(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)

# =================== the cross section (static part) ===================
DX = 228
yc = 262 + 5 * np.sin(X / 45)
hh = 24 - 7 * clamp(X / DX)
off = Y - yc; a = np.abs(off)
tdm = np.where(X < 120, 30, 11)                                    # dermis is thick in the cartilage part, thin over bone
top_lim = 150 + 6 * np.sin(X / 30) + 3 * np.sin(X / 11)
n1 = noise2(cv, 40, R); n2 = noise2(cv, 9, R)

def build_section():
    cv.clear('bg')
    tissue = (Y > top_lim)
    cv.put(tissue, 'bone', .5)
    # cartilage (outer part) with lacunae
    cart = tissue & (X < 116 + 6 * np.sin(Y / 13)) & (off < 92)
    cv.put(cart, 'cart', clamp(.35 + .45 * n1 + .2 * n2), outline=False)
    lac = cart & (((X + (Y // 9) * 5) % 13 - 6) ** 2 / 9 + ((Y % 9) - 4) ** 2 / 4 < 1)
    cv.put(lac, 'lac', .5, outline=False)
    # bone: puffy cells
    seeds = jitter_grid(110, W + 10, 130, H + 10, 12, R)
    cid, edge, dx, dy = voronoi(cv, seeds)
    bone = tissue & ~cart & (off < 92)
    sh = clamp(.15 + .9 * clamp(edge / 4.5) - .25 * (dx + dy) / 12 + .1 * n2)
    cv.put(bone, 'bone', sh, outline=False)
    cv.put(bone & (edge < .8), 'boneO', .5, outline=False)
    # periosteum on the top edge
    cv.put(tissue & (Y < top_lim + 3), 'peri', clamp(.3 + .5 * n2), outline=False)
    # below: vessel, vein, fat, muscle
    cv.put((off >= 92) & (off < 104), 'vessel', clamp(.25 + .6 * (1 - np.abs(off - 98) / 6) + .1 * n2), outline=False)
    rbc = (off >= 93) & (off < 103) & ((((X * 1.0 + 3 * np.sin(Y)) % 9) - 4) ** 2 / 6 + ((off - 98) ** 2) / 5 < 1)
    cv.put(rbc, 'rbc', clamp(.3 + .7 * (1 - ((X % 9) - 4) ** 2 / 16)), outline=False)
    cv.put((off >= 104) & (off < 111), 'vein', clamp(.2 + .7 * (1 - np.abs(off - 107.5) / 3.5)), outline=False)
    fseeds = jitter_grid(-10, W + 10, yc.min() + 105, H + 20, 16, R)
    fid, fedge, fdx, fdy = voronoi(cv, fseeds)
    fat = (off >= 111) & (off < 178)
    cv.put(fat, 'fat', clamp(.1 + .9 * clamp(fedge / 5) - .3 * (fdx + fdy) / 16), outline=False)
    cv.put(fat & (fedge < .9), 'boneO', .5, outline=False)
    mus = off >= 178
    cv.put(mus, 'muscle', clamp(.3 + .45 * (np.sin(off / 2.2 + np.sin(X / 25) * 2) * .5 + .5) + .1 * n2), outline=False)
    cv.put(mus & ((off.astype(int) % 7) == 0), 'nuc', .5, outline=False)
    # the nerve (a green tube winding down)
    nx = 196 + 10 * np.sin(Y / 30)
    nerve = (off > 40) & (np.abs(X - nx) < 4)
    cv.put(nerve, 'nerve', clamp(.15 + .85 * (1 - np.abs(X - nx + 1.2) / 4)), outline=True)
    # middle ear cavity, ossicles, cochlea
    midc = (X > DX - 2) & (ellipse(cv, DX + 34, 258, 44, 62) < 1) & tissue
    cv.put(midc, 'mid', clamp(.3 + .4 * n1), outline=True)
    for (cx, cy, rx, ry, rot) in [(DX + 13, -16, 4, 13, .3), (DX + 24, -26, 7, 6, 0), (DX + 34, -10, 3, 7, -.4)]:
        e = ellipse(cv, cx, 262 + cy, rx, ry, rot)
        cv.put(e < 1, 'oss', ball_shade(cv, cx, 262 + cy, rx, ry), outline=True)
    cv.put((ellipse(cv, DX + 17, 254, 9, 2, .9) < 1) & midc, 'oss', .6)
    sp = (X - 268) ** 2 + (Y - 300) ** 2; ang = np.arctan2(Y - 300, X - 268); rr = np.sqrt(sp)
    coch = (X > 238) & (rr < 26) & (np.abs(((rr - ang * 3) % 9) - 4.5) < 2.2)
    cv.put(coch & tissue & ~midc, 'coch', clamp(.3 + .6 * (1 - rr / 26)), outline=True)
    # skin lining the canal: dermis with collagen, glands and hair follicles
    der = (a >= hh + 7) & (a < hh + 7 + tdm) & (X <= DX)
    cv.put(der, 'derm', clamp(.35 + .35 * n1 + .15 * n2), outline=False)
    col = der & (np.abs(np.sin(X / 5 + 5 * n1 + Y / 9)) < .14)
    cv.put(col, 'dermL', .5, outline=False)
    for gx in (20, 44, 70, 96):
        for sgn in (-1, 1):
            gy = 262 + 5 * math.sin(gx / 45) + sgn * (hh[0, 0] + 22)
            e = ellipse(cv, gx, gy, 6, 4, .2 * sgn) < 1
            cv.put(e, 'gland', ball_shade(cv, gx, gy, 6, 4), outline=True)
    for fx in (10, 32, 56, 84):
        for sgn in (-1, 1):
            y0 = 262 + 5 * math.sin(fx / 45) + sgn * (hh[0, int(fx)] + 6)
            for k in range(18):
                px_, py_ = int(fx + k * .45), int(y0 + sgn * k)
                if 0 <= px_ < W and 0 <= py_ < H: cv.mat[py_, px_] = cv.idx['hairf']; cv.sh[py_, px_] = .3
            e = ellipse(cv, fx + 8, y0 + sgn * 19, 3, 2.5) < 1
            cv.put(e, 'hairf', .6)
    cv.put((a < hh) & (X <= DX), 'lumen', clamp(.15 + .55 * (1 - a / np.maximum(hh, 1)) + .1 * n2), outline=False)
    return cv.mat.copy(), cv.sh.copy(), cv.noout.copy()

SEC = build_section()
EPI_SEEDS = jitter_grid(-40, W + 40, -9, 9, 4.6, R, .25)         # in (x, distance from the lumen wall) coordinates
from scipy.spatial import cKDTree
EPI_T = cKDTree(EPI_SEEDS)
epi_band = (a >= hh) & (a < hh + 7) & (X <= DX)
EB_Y, EB_X = np.nonzero(epi_band)
EB_D = (a[epi_band] - hh[epi_band]) * np.sign(off[epi_band])

def draw_epi(flow):
    """the lining cells, drifting outward (toward x=0) by flow pixels"""
    pts = np.stack([(EB_X + flow) % (W + 60) - 30, EB_D], 1)
    d, i = EPI_T.query(pts, k=2)
    edge = (d[:, 1] - d[:, 0]) / 2
    sh = np.clip(.25 + .75 * np.clip(edge / 1.6, 0, 1), 0, 1)
    mat = np.full(len(EB_X), cv.idx['epi'], np.int16)
    nuc = d[:, 0] < 1.0
    mat[nuc] = cv.idx['nuc']
    corn = np.abs(EB_D) < 1.2
    mat[corn] = cv.idx['corneum']; sh[corn] = .4 + .3 * ((EB_X[corn] + int(flow)) % 3 == 0)
    cv.mat[EB_Y, EB_X] = mat; cv.sh[EB_Y, EB_X] = sh; cv.noout[EB_Y, EB_X] = True
    cv.line[EB_Y, EB_X] = edge < .45

def section(t, swab=None, waxes=(), plug=0.0, drum=0.0, flow=0.0, red=0.0):
    cv.mat[:], cv.sh[:], cv.noout[:] = SEC; cv.line[:] = False
    draw_epi(flow)
    lum = (a < hh) & (X <= DX + 2)
    if plug > 0:                                                         # the packed plug against the eardrum
        x0 = DX - 30 * plug + 3 * np.sin(Y / 3)
        m = lum & (X > x0)
        cv.put(m, 'wax', clamp(.2 + .5 * (1 - a / np.maximum(hh, 1)) + .3 * n2 - .2 * (X > DX - 4)), outline=True)
    for (wx, wy, r) in waxes:
        e = ellipse(cv, wx, wy, r * 1.15, r) < 1
        cv.put(e & lum, 'wax', ball_shade(cv, wx, wy, r * 1.15, r), outline=True)
    if swab is not None:
        st = lum & (np.abs(Y - (262 + 5 * np.sin(X / 45))) < 2.2) & (X < swab - 6)
        cv.put(st, 'stick', clamp(.9 - .35 * np.abs(Y - yc) / 2.2), outline=True)
        cyy = 262 + 5 * math.sin(swab / 45)
        e = ellipse(cv, swab, cyy, 9, 8) < 1
        cv.put(e & lum | (ellipse(cv, swab, cyy, 9, 8) < .7), 'cotton', clamp(ball_shade(cv, swab, cyy, 9, 8) * .8 + .25 * n2), outline=True)
    # the eardrum: a tilted membrane that bulges inward under pressure
    yy = off
    xd = DX + .18 * yy + drum * 7 * np.cos(np.clip(yy / (hh + 8), -1.5, 1.5))
    dm = (np.abs(X - xd) < 1.6) & (a < hh + 8)
    cv.put(dm, 'drum', clamp(.5 + .4 * np.cos(yy / 8) + (-.4 if red and int(t * 8) % 2 else 0)), outline=True)
    cv.put((X > xd + 1.6) & (X <= DX + 10) & (a < hh + 7) & (cv.mat == cv.idx['lumen']), 'mid', .4)

# =================== the outdoor scene ===================
def build_outdoor():
    cv.clear('sky')
    cv.put(Y >= 0, 'sky', clamp(1 - Y / 230 + .05 * n2), outline=False)
    for (cx, cy, rx, ry) in [(50, 60, 30, 10), (78, 54, 20, 12), (150, 90, 26, 8), (40, 120, 18, 6)]:
        cv.put(ellipse(cv, cx, cy, rx, ry) < 1, 'cloud', clamp(.4 + .6 * (1 - (Y - cy + ry) / (2 * ry))), outline=False)
    ym = 196 + 24 * noise2(cv, 30, R)[0:1, :] - 12
    cv.put(Y > ym, 'mtn', clamp(.2 + .6 * (1 - (Y - ym) / 40)), outline=False)
    yh = 238 + 14 * np.sin(X / 37) + 6 * np.sin(X / 13)
    cv.put(Y > yh, 'hill', clamp(.9 - (Y - yh) / 60 + .15 * n2), outline=True)
    for (tx, ty, r) in [(20, 236, 14), (44, 230, 11), (100, 244, 16), (128, 238, 10), (8, 250, 9)]:
        cv.put(ellipse(cv, tx, ty, r, r * 1.1) < 1, 'tree', ball_shade(cv, tx, ty, r, r * 1.1, base=.1), outline=True)
    yg = 292 + 6 * np.sin(X / 23)
    cv.put(Y > yg, 'grass', clamp(.75 - (Y - yg) / 260 + .25 * n2 + .15 * (np.sin(X * 1.7 + Y * .3) > .6)), outline=True)
    rf = random.Random(4)
    for i in range(70):
        fx, fy = rf.randrange(0, 160), rf.randrange(300, 480)
        cv.mat[fy, fx] = cv.idx['flower']; cv.sh[fy, fx] = rf.random(); cv.noout[fy, fx] = True
    # the head: profile facing left
    head = (ellipse(cv, 222, 206, 104, 132) < 1) | (ellipse(cv, 186, 292, 70, 52) < 1) | ((X > 184) & (Y > 300)) | (ellipse(cv, 120, 226, 14, 22, .2) < 1)
    dist = distance_transform_edt(head)
    cv.put(head, 'skin', clamp(.95 - .45 * (X - 110) / 160 + .12 * n2 - .3 * (1 - clamp(dist / 7))), outline=True)
    hair = head & (Y < 150 + .55 * (X - 110) + 6 * np.sin(X / 9)) & (ellipse(cv, 236, 150, 130, 100) < 1) & (X > 132)
    cv.put(hair, 'hair', clamp(.2 + .45 * (np.sin((X * .6 + Y) / 2.4) * .5 + .5) * (1 - (Y - 70) / 200) + .15 * n2), outline=True)
    cv.put(head & (Y > 186) & (Y < 280) & (X > 250), 'hair', clamp(.25 + .3 * (np.sin((X + Y * .4) / 2) * .5 + .5)), outline=True)   # sideburn/back hair
    # eye, brow, nostril, mouth
    cv.put(ellipse(cv, 140, 196, 4, 2.4) < 1, 'eye', 1.0, outline=True); cv.put(ellipse(cv, 138, 196, 1.6, 2) < 1, 'eye', 0.0, outline=False)
    cv.put((np.abs(Y - 188 + (X - 136) * .1) < 1.2) & (X > 130) & (X < 150), 'hair', .2, outline=False)
    cv.put(ellipse(cv, 118, 236, 3, 1.6) < 1, 'hole', .3, outline=False)
    cv.put((np.abs(Y - 276 - (X - 122) * .15) < 1) & (X > 120) & (X < 138), 'skin', 0.0, outline=False)
    # the ear
    EX, EY = 200, 236
    cv.put(ellipse(cv, EX, EY, 24, 36, -.15) < 1, 'skin', clamp(ball_shade(cv, EX - 4, EY - 6, 26, 40) * .9 + .1), outline=True)
    cv.put((ellipse(cv, EX + 2, EY + 2, 18, 29, -.15) < 1), 'skin', clamp(.3 + .45 * ball_shade(cv, EX + 6, EY + 6, 18, 29)), outline=True)
    cv.put((ellipse(cv, EX + 4, EY + 6, 12, 18, -.1) < 1), 'skin', .12, outline=True)
    cv.put(ellipse(cv, EX + 1, EY + 6, 5, 6) < 1, 'hole', clamp(.6 * (1 - ellipse(cv, EX + 1, EY + 6, 5, 6))), outline=True)
    cv.put(ellipse(cv, EX - 10, EY + 8, 6, 8) < 1, 'skin', ball_shade(cv, EX - 12, EY + 6, 6, 8), outline=True)   # tragus
    # shirt collar
    cv.put((Y > 430 - .2 * (X - 140)) & (X > 130), 'shirt', clamp(.3 + .4 * (np.sin(X / 9) * .5 + .5) + .2 * n2), outline=True)
    return cv.mat.copy(), cv.sh.copy(), cv.noout.copy()
OUTD = build_outdoor()
EAR_HOLE = (201, 242)

def outdoor(t, tool=0.0, towel=0.0):
    cv.mat[:], cv.sh[:], cv.noout[:] = OUTD; cv.line[:] = False
    if tool > 0:                                                         # hand and swab come in from the lower left
        k = ease(tool); tx, ty = -30 + (EAR_HOLE[0] - 4 + 30) * k, 330 + (EAR_HOLE[1] - 330) * k
        ang = math.atan2(EAR_HOLE[1] - 330, EAR_HOLE[0] + 26)
        ux, uy = math.cos(ang), math.sin(ang)
        along = (X - tx) * ux + (Y - ty) * uy; perp = -(X - tx) * uy + (Y - ty) * ux
        cv.put((along < -6) & (along > -70) & (np.abs(perp) < 2), 'stick', clamp(.9 - .3 * np.abs(perp) / 2), outline=True)
        cv.put((along > -10) & (along < 2) & (np.abs(perp) < 5), 'cotton', clamp(.9 - .4 * np.abs(perp) / 5 + .2 * n2), outline=True)
        hx, hy = tx - 62 * ux, ty - 62 * uy
        cv.put(ellipse(cv, hx, hy, 16, 13, ang) < 1, 'skin', ball_shade(cv, hx, hy, 16, 13), outline=True)
        for j in range(3):
            fx, fy = hx + (8 - j * 7) * ux - 10 * uy, hy + (8 - j * 7) * uy + 10 * ux
            cv.put(ellipse(cv, fx, fy, 5, 4, ang) < 1, 'skin', ball_shade(cv, fx, fy, 5, 4), outline=True)
        cv.put(ellipse(cv, hx - 26 * ux, hy - 26 * uy, 14, 18, ang) < 1, 'shirt', ball_shade(cv, hx - 26 * ux, hy - 26 * uy, 14, 18), outline=True)
    if towel > 0:
        ang = towel * 6.28 * 2.5; cx, cy = 204 + 8 * math.cos(ang), 236 + 12 * math.sin(ang)
        m = (ellipse(cv, cx, cy, 30, 24, .3 + .2 * math.sin(ang)) < 1) & ~(ellipse(cv, 200, 236, 22, 34, -.15) < .55)
        cv.put(m, 'towel', clamp(ball_shade(cv, cx, cy, 20, 16) * .7 + .3 * ((np.sin((X + Y) / 3) > .5) * .6)), outline=True)
        cv.put(ellipse(cv, cx - 30, cy + 30, 16, 14, .4) < 1, 'skin', ball_shade(cv, cx - 30, cy + 30, 16, 14), outline=True)

# =================== text ===================
FT = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', s)
F8, F10, F14 = FT(9), FT(10), FT(14)
def txt(d, xy, s, f, fill, anchor='ra', stroke=1, ltr=False):
    d.fontmode = '1'
    d.text(xy, s, font=f, fill=fill, anchor=anchor, direction='ltr' if ltr else 'rtl', stroke_width=stroke, stroke_fill=(0, 0, 0))
def label(d, x, y, tx, ty, s, s2=None, k=1.0):
    if k <= 0: return
    k2 = min(1, k * 1.6); ex, ey = x + (tx - x) * k2, y + (ty - y) * k2
    n = int(max(abs(ex - x), abs(ey - y))) + 1
    for i in range(n):
        px_, py_ = round(x + (ex - x) * i / n), round(y + (ey - y) * i / n)
        d.point((px_, py_), fill=(255, 255, 255)); d.point((px_ + 1, py_), fill=(0, 0, 0))
    d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=(255, 220, 90))
    if k > .6:
        txt(d, (tx + 2, ty - 21), s, F8, (255, 255, 255))
        if s2: txt(d, (tx + 2, ty - 11), s2, F8, (255, 206, 80))
def hud(d, s):
    txt(d, (W - 8, 10), s, F10, (220, 230, 240), 'ra')
def title(d, a1, a2=None, y=30):
    txt(d, (W // 2, y), a1, F14, (255, 255, 255), 'ma', 2)
    if a2: txt(d, (W // 2, y + 19), a2, F14, (255, 206, 80), 'ma', 2)

def cam(img, z, cx, cy):
    if z <= 1.001: return img
    w, h = W / z, H / z
    x0 = min(max(cx - w / 2, 0), W - w); y0 = min(max(cy - h / 2, 0), H - h)
    return img.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((W, H), Image.NEAREST)

# =================== the timeline ===================
WAX0 = [(26, 248, 6), (40, 276, 7), (54, 250, 4.5), (66, 273, 5.5), (34, 262, 4), (80, 250, 4), (94, 272, 4.5)]
def plugk(s): return ease((s - 6.6) / 1.6)
T_IN, T_REW, T_FF, T_OUT, T_END = 3.4, 15.4, 16.6, 26.0, 29.8
def frame(t):
    if t < T_IN:                                                                     # 1. the hook outside
        outdoor(t, tool=(t - .3) / 2.7)
        img = Image.fromarray(cv.render())
        z = 1 + .9 * ease((t - 1.8) / 1.6); img = cam(img, z, EAR_HOLE[0], EAR_HOLE[1])
        d = ImageDraw.Draw(img); title(d, 'מנקים אוזניים', 'עם מקלון?', 26)
        return img
    if t < T_REW:                                                                    # 2. what the swab does
        s = t - T_IN
        push = ease((s - 2.0) / 5.6)
        swab = None if s < 1.4 else -14 + 60 * ease((s - 1.4) / 1.0) + (DX - 26 - 46) * push
        waxes = []
        for (x, y, r) in WAX0:
            nx = x
            if swab is not None and swab + 9 > x - r: nx = min(DX - 8, swab + 9 + r + (x - 20) * .08)
            nyc = 262 + 5 * math.sin(nx / 45)
            ny = y + (nyc - y) * ease((nx - x) / 70)
            waxes.append((nx, ny, r * (1 - .5 * plugk(s))))
        if plugk(s) > .95: waxes = []
        drum = ease((s - 8.4) / .9); red = 1 if 8.7 < s < 11.0 else 0
        section(t, swab, waxes, plugk(s), drum, 0, red)
        img = Image.fromarray(cv.render())
        z = 1 + .8 * ease((s - 8.0) / 1.2) - .8 * ease((s - 11.2) / .8)
        img = cam(img, z, DX - 14, 262)
        if 8.7 < s < 9.5: img = img.transform(img.size, Image.AFFINE, (1, 0, R.choice([-2, 2]), 0, 1, R.choice([-1, 1])))
        d = ImageDraw.Draw(img)
        hud(d, '▶ בזמן אמת')
        if z < 1.05:
            label(d, 42, 270, 150, 70, 'שעוות אוזן', 'מגינה מאבק וחיידקים', ease((s - .2) / .6) * (s < 2.6))
            label(d, 96, 222, 252, 110, 'בלוטות', 'מייצרות את השעווה', ease((s - .8) / .6) * (s < 2.6))
            label(d, DX - 1, 244, 262, 70, 'עור התוף', None, ease((s - 1.2) / .6) * (s < 2.6))
            sx = int(swab) - 22 if swab is not None else 0
            label(d, sx, 262, 170, 70, 'המקלון לא מוציא', 'הוא דוחף פנימה', ease((s - 3.2) / .6) * (s < 7.9))
            label(d, DX - 10, 282, 150, 400, 'פקק שעווה', 'האוזן נסתמת', ease((s - 11.4) / .6))
        else:
            label(d, W // 2 + 30, H // 2 - 30, 220, 70, 'לחץ על עור התוף', 'כאב, וגם סכנה לקרע', ease((s - 9.0) / .6) * (z > 1.6))
        return img
    if t < T_FF:                                                                     # 3. rewind
        k = (t - T_REW) / (T_FF - T_REW)
        section(t, None, WAX0, 0, 0, 0)
        img = np.array(Image.fromarray(cv.render()))
        for y in range(0, H, 3):
            sh = int(6 * math.sin(y * .3 + t * 40)) if (y // 3) % 5 == 0 else 0
            img[y] = np.roll(img[y], sh, axis=0)
        img[(np.arange(H) + int(t * 120)) % 24 < 2] = 255
        img = Image.fromarray(img); d = ImageDraw.Draw(img); hud(d, '◀◀ אחורה')
        title(d, 'בלי מקלון', None, 40)
        return img
    if t < T_OUT:                                                                    # 4. the self-cleaning ear
        s = t - T_FF
        ff = ease((s - 2.0) / 1.0) - ease((s - 7.0) / 1.0)
        flow = s * 3 + 140 * ease((s - 2) / 5)
        out = ease((s - 2.0) / 5.0)
        waxes = []
        for (x, y, r) in WAX0:
            wall = 1 if y > 262 else -1
            nx = x - out * (x + 16); waxes.append((nx, y, r))
        section(t, None, waxes, 0, 0, flow)
        img = Image.fromarray(cv.render()); d = ImageDraw.Draw(img)
        hud(d, '▶▶ שבועיים' if ff > .5 else '▶ בלי מקלון')
        for i in range(5):                                                         # green arrows on the walls
            ax = int(DX - 12 - (s * 26 + i * 44) % (DX - 12))
            for ay in (yc[0, max(0, ax)] - hh[0, max(0, ax)] + 2, yc[0, max(0, ax)] + hh[0, max(0, ax)] - 3):
                ay = int(ay); d.line([(ax, ay), (ax - 7, ay)], fill=(90, 240, 130)); d.point((ax - 6, ay - 1), fill=(90, 240, 130)); d.point((ax - 6, ay + 1), fill=(90, 240, 130))
        label(d, 120, 238, 230, 70, 'העור זז לאט החוצה', 'ולוקח איתו את השעווה', ease((s - .4) / .6))
        if s > 7.6: title(d, 'האוזן מנקה', 'את עצמה', 396)
        return img
    if t < T_END:                                                                    # 5. only the outside
        s = t - T_OUT
        outdoor(t, towel=s / 3.6)
        img = cam(Image.fromarray(cv.render()), 1.5 - .5 * ease(s / 1.5), 200, 240)
        d = ImageDraw.Draw(img); title(d, 'מנגבים רק מבחוץ', 'ואם סתום, לרופא', 26)
        return img
    s = t - T_END                                                                    # 6. end card
    outdoor(t)
    img = Image.fromarray(cv.render())
    img = Image.blend(img, Image.new('RGB', img.size, (0, 0, 0)), .7 * ease(s / .5))
    d = ImageDraw.Draw(img)
    title(d, 'שלחו למי שמנקה', 'אוזניים עם מקלון', 190)
    txt(d, (W // 2, 246), '@sapirkingdom', F10, (220, 230, 240), 'ma', 1, ltr=True)
    return img

# =================== render ===================
if ONLY:
    for t in ONLY: frame(t).resize((W * S, H * S), Image.NEAREST).save(f'{OUT}/e{t}.png')
    sys.exit()
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W*S}x{H*S}', '-r', str(FPS), '-i', '-',
                      '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '16', '-preset', 'medium', '-tune', 'animation', f'{OUT}/ear2_v.mp4'], stdin=subprocess.PIPE)
for i in range(int(DUR * FPS)):
    p.stdin.write(np.repeat(np.repeat(np.asarray(frame(i / FPS)), S, 0), S, 1).tobytes())
p.stdin.close(); p.wait()

# =================== chiptune and effects ===================
SR = 44100; n = int(DUR * SR); tt = np.arange(n) / SR; mix = np.zeros(n)
sq = lambda ph, duty=.5: np.where(ph % 1 < duty, 1.0, -1.0)
mf = lambda m: 440 * 2 ** ((m - 69) / 12)
def note(f, t0, d, v=.05, duty=.5, tri=False, dec=3):
    a, b = int(t0 * SR), min(n, int((t0 + d) * SR)); x = tt[a:b] - t0
    w = (2 * np.abs(2 * ((x * f) % 1) - 1) - 1) if tri else sq(x * f, duty)
    mix[a:b] += w * np.minimum(1, x / .004) * np.exp(-x * dec) * v
bpm = 124; bt = 60 / bpm
prog = [(57, 'm'), (53, 'M'), (48, 'M'), (55, 'M')]
lead = [76, 74, 72, 74, 76, 76, 76, None, 74, 74, 74, None, 76, 79, 79, None]
for k in range(int(T_END / bt) + 1):
    t0 = k * bt; root, q = prog[(k // 8) % 4]
    tense = T_IN + 8.4 < t0 < T_REW
    note(mf(root - 12), t0, bt * .95, .08, tri=True, dec=1.5)
    ch = [0, 3, 7, 12] if q == 'm' else [0, 4, 7, 12]
    for j in range(2): note(mf(root + 12 + ch[(k * 2 + j) % 4]), t0 + j * bt / 2, bt / 2 * .8, .028, .25, dec=5)
    if T_FF < t0 < T_OUT or t0 < T_IN:
        m = lead[k % 16]
        if m: note(mf(m), t0, bt * .9, .03, .125, dec=2.5)
    a = int(t0 * SR); m2 = min(n, a + 1400); mix[a:m2] += np.random.uniform(-1, 1, m2 - a) * np.exp(-np.arange(m2 - a) / 260) * (.045 if k % 2 else .02)
    if tense and k % 2 == 0: note(mf(root - 24), t0, bt, .06, .5, dec=6)
def sweep(t0, d, f0, f1, v=.06, duty=.5):
    a, b = int(t0 * SR), min(n, int((t0 + d) * SR)); x = tt[a:b] - t0; f = f0 + (f1 - f0) * x / d
    mix[a:b] += sq(np.cumsum(f) / SR, duty) * v * (1 - x / d)
def thump(t0, v=.3):
    a = int(t0 * SR); m = min(n, a + 9000); x = np.arange(m - a) / SR
    mix[a:m] += np.sin(2 * np.pi * (110 - 400 * x) * x) * np.exp(-x * 16) * v
sweep(.3, .8, 300, 1000, .05); sweep(T_IN - .3, .5, 1200, 150, .06)
for k in range(6): sweep(T_IN + 2.2 + k * .9, .22, 260, 120, .05, .3)
thump(T_IN + 8.7); thump(T_IN + 9.2, .25); sweep(T_IN + 8.7, 2.0, 1500, 1400, .02)
sweep(T_REW, T_FF - T_REW, 1800, 150, .06)
sweep(T_FF + 2.0, .6, 300, 1800, .05)
for k, f in enumerate([1046, 1318, 1568]): note(f, T_OUT + .1 + k * .08, .3, .05)
for k, f in enumerate([523, 659, 784, 1046]): note(f, T_END + .1 + k * .12, .5, .05, .25)
mix = np.clip(mix * .85, -1, 1)
with wave.open(f'{OUT}/ear2.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{OUT}/ear2_v.mp4', '-i', f'{OUT}/ear2.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', f'{OUT}/ear2.mp4'], check=True)
print('done')
