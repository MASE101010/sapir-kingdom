# "מה קורה באוזן כשמנקים עם מקלון" in the 8-bit science style: a pixel-art cross section that plays the process,
# labels with leader lines, a time HUD (rewind / fast forward), chiptune music and effects. Drawn at 180x320 and
# scaled x6 with nearest neighbour to 1080x1920. Usage: python3 ear.py OUTDIR  -> OUTDIR/ear.mp4
import sys, math, subprocess, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
W, H, S, FPS, DUR = 180, 320, 6, 30, 32.0
F = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', s)
F7, F9, F12 = F(7), F(9), F(12)
rnd = random.Random(7)

C = dict(sky1=(118, 196, 230), sky2=(170, 222, 240), hill=(86, 160, 90), hill2=(62, 132, 76), grass=(74, 150, 70),
         skin=(232, 168, 140), skin2=(206, 136, 112), skinD=(170, 100, 84), hair=(70, 46, 36), shirt=(196, 182, 140),
         bg=(12, 16, 22), epi=(214, 96, 120), epi2=(236, 130, 150), derm=(200, 110, 130), dermL=(222, 140, 156),
         bone=(232, 196, 120), boneL=(250, 220, 150), boneD=(176, 140, 80), canal=(60, 20, 30), wax=(214, 160, 40),
         waxD=(160, 110, 20), drum=(250, 214, 220), mid=(26, 18, 30), oss=(240, 230, 210), white=(255, 255, 255),
         red=(230, 40, 50), green=(70, 220, 110), gold=(255, 200, 60), hud=(220, 230, 240), towel=(90, 150, 220))

def text(d, xy, s, f=F7, fill=C['white'], anchor='ra', stroke=0):
    d.text(xy, s, font=f, fill=fill, anchor=anchor, direction='rtl', features=['-kern'], stroke_width=stroke, stroke_fill=(0, 0, 0))

def label(d, x, y, tx, ty, s, s2=None, k=1):
    """a leader line from (x,y) to the label at (tx,ty); k grows it 0..1"""
    if k <= 0: return
    ex, ey = x + (tx - x) * min(1, k * 2), y + (ty - y) * min(1, k * 2)
    d.line([(x, y), (ex, ey)], fill=C['white'])
    d.point((x, y), fill=C['gold'])
    if k > .5:
        text(d, (tx + 1, ty - 9), s, F7, C['white'], 'ra', 1)
        if s2: text(d, (tx + 1, ty - 1), s2, F7, C['gold'], 'ra', 1)

# ---------- the outdoor scene: a head in profile, facing left, the ear in the middle ----------
def outdoor(img, t, tool=0.0, towel=0.0, dark=0.0):
    d = ImageDraw.Draw(img)
    for y in range(0, 150, 6): d.rectangle([0, y, W, y + 6], fill=tuple(int(C['sky1'][i] + (C['sky2'][i] - C['sky1'][i]) * y / 150) for i in range(3)))
    for x in range(0, W, 2):
        h1 = 150 + int(10 * math.sin(x / 23 + 1) + 6 * math.sin(x / 9)); d.line([(x, h1), (x, 200)], fill=C['hill2']); d.line([(x + 1, h1), (x + 1, 200)], fill=C['hill2'])
        h2 = 175 + int(8 * math.sin(x / 17 + 2)); d.rectangle([x, h2, x + 1, H], fill=C['hill'])
    for i in range(30): x, y = random.Random(i).randrange(W), 200 + random.Random(i + 99).randrange(120); d.point((x, y), fill=(250, 230, 90) if i % 3 else (240, 120, 140))
    # head (right part of the frame), neck, shirt
    d.ellipse([70, 40, 230, 230], fill=C['skin']); d.rectangle([110, 200, 200, 300], fill=C['skin'])
    d.polygon([(80, 300), (230, 290), (230, 320), (60, 320)], fill=C['shirt'])
    d.ellipse([70, 34, 240, 120], fill=C['hair']); d.rectangle([150, 60, 240, 150], fill=C['hair'])
    d.ellipse([60, 120, 84, 150], fill=C['skin'])                                 # nose side
    d.rectangle([84, 114, 92, 120], fill=C['white']); d.rectangle([84, 115, 87, 119], fill=(40, 30, 30)); d.line([(82, 109), (94, 108)], fill=C['hair'], width=2)
    d.line([(80, 172), (92, 174)], fill=C['skinD'], width=2)
    # the ear
    d.ellipse([118, 118, 150, 168], fill=C['skin2']); d.ellipse([124, 126, 144, 160], fill=C['skinD']); d.ellipse([130, 136, 140, 150], fill=(90, 50, 46))
    for y in range(116, 172, 4): d.point((117, y), fill=C['skinD'])
    if tool > 0:                                                                     # a hand brings the swab to the ear
        x = int(-40 + 165 * tool); y = 143
        d.rectangle([x - 60, y - 1, x, y + 1], fill=(240, 240, 240)); d.ellipse([x - 3, y - 4, x + 5, y + 4], fill=C['white'])
        d.ellipse([x - 64, y - 10, x - 40, y + 14], fill=C['skin']); d.rectangle([x - 90, y - 8, x - 56, y + 14], fill=C['skin2'])
    if towel > 0:                                                                    # a towel wipes the outer ear only
        a = towel * 6.28 * 2; x, y = 134 + int(10 * math.cos(a)), 132 + int(14 * math.sin(a))
        d.rectangle([x - 16, y - 12, x + 14, y + 12], fill=C['towel']); d.line([(x - 16, y - 4), (x + 14, y - 4)], fill=(140, 190, 240)); d.line([(x - 16, y + 4), (x + 14, y + 4)], fill=(140, 190, 240))
    if dark > 0:
        img.paste(Image.blend(img, Image.new('RGB', img.size, (0, 0, 0)), dark * .75))

# ---------- the cross section of the ear canal ----------
CY, CT, CB = 175, 150, 200          # canal centre, top and bottom wall
DX = 150                             # eardrum x
def section(img, t, swab=None, waxes=(), drum=0.0, flow=0.0, flash=0.0, plug=0.0):
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, H], fill=C['bg'])
    # bone / cartilage blocks above and below (like the fat cells of the reference)
    for row, (y0, y1) in enumerate([(66, 118), (232, 290)]):
        for i in range(14):
            for j in range(4):
                x = i * 14 + (j % 2) * 7 - 4; y = y0 + j * 12
                d.polygon([(x, y + 2), (x + 6, y), (x + 13, y + 3), (x + 12, y + 11), (x + 4, y + 12), (x, y + 8)], fill=C['bone'], outline=C['boneD'])
                d.point((x + 4, y + 4), fill=C['boneL'])
    d.rectangle([0, 290, W, 300], fill=(150, 60, 70)); d.rectangle([0, 300, W, 308], fill=(110, 40, 56)); d.rectangle([0, 308, W, H], fill=(60, 24, 36))
    # skin walls (epidermis + dermis) with cells
    for (ya, yb, up) in [(118, CT, True), (CB, 232, False)]:
        d.rectangle([0, ya, DX, yb], fill=C['derm'])
        for x in range(0, DX, 6):
            for y in range(ya + 2, yb - 2, 5): d.rectangle([x + (y % 2) * 3, y, x + 3 + (y % 2) * 3, y + 2], fill=C['dermL'])
        ys = yb - 3 if up else ya
        for x in range(-6, DX, 5):
            xx = int((x - flow * 2) % (DX + 6)) - 3                                       # the skin cells drift outward with flow
            d.rectangle([xx, ys, xx + 3, ys + 2], fill=C['epi2'] if (x // 5) % 2 else C['epi'])
        # glands that make the wax
        for gx in (26, 58):
            gy = ya + 6 if up else yb - 10
            d.ellipse([gx, gy, gx + 6, gy + 5], fill=C['waxD'])
    # the canal
    d.rectangle([0, CT, DX, CB], fill=C['canal'])
    for hx in range(4, 40, 6):                                                           # hairs at the entrance
        d.line([(hx, CT), (hx + 4, CT + 6)], fill=C['hair']); d.line([(hx + 2, CB), (hx + 6, CB - 6)], fill=C['hair'])
    # eardrum, middle ear, the three little bones
    bulge = int(6 * drum)
    d.rectangle([DX + 2, 118, W, 232], fill=C['mid'])
    pts = [(DX + 1 + int(bulge * math.sin(math.pi * (y - CT + 6) / (CB - CT + 12))), y) for y in range(CT - 6, CB + 7)]
    d.line(pts, fill=C['red'] if flash > 0 and int(t * 10) % 2 else C['drum'], width=2)
    d.rectangle([DX + 10 + bulge, CY - 4, DX + 14 + bulge, CY + 2], fill=C['oss']); d.rectangle([DX + 14 + bulge, CY - 8, DX + 18 + bulge, CY - 4], fill=C['oss']); d.rectangle([DX + 18, CY - 10, DX + 24, CY - 7], fill=C['oss'])
    # wax
    for (x, y, r) in waxes:
        d.ellipse([x - r, y - r, x + r, y + r], fill=C['wax']); d.point((int(x - r / 2), int(y - r / 2)), fill=(250, 210, 100))
    w = int(26 * plug)
    if w > 3:                                                                           # the compacted plug
        d.rectangle([DX - w, CT + 2, DX - 1, CB - 2], fill=C['waxD']); d.rectangle([DX - w, CT + 4, DX - w + 3, CB - 4], fill=C['wax'])
    if swab is not None:
        x = swab; d.rectangle([x - 120, CY - 2, x - 8, CY + 1], fill=(235, 235, 235)); d.ellipse([x - 12, CY - 7, x + 3, CY + 7], fill=C['white']); d.point((x - 6, CY - 4), fill=(210, 210, 210))
    if flash > 0: img.paste(Image.blend(img, Image.new('RGB', img.size, C['red']), .18 * flash))

def hud(d, s, k=1):
    if k <= 0: return
    text(d, (W - 6, 6), s, F9, C['hud'], 'ra')

def title(d, s, s2=None, y=24):
    for i, line in enumerate([s] + ([s2] if s2 else [])):
        text(d, (W // 2, y + i * 15), line, F12, C['white'] if i == 0 else C['gold'], 'ma', 2)

# ---------- the timeline ----------
WAX0 = [(28, CT + 7, 6), (42, CB - 7, 7), (54, CT + 6, 4), (66, CB - 6, 5), (36, CY, 4), (78, CT + 7, 4), (90, CB - 5, 4)]
def ease(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)

def frame(t):
    img = Image.new('RGB', (W, H)); d = ImageDraw.Draw(img)
    if t < 3.2:                                                              # 1. the hook
        outdoor(img, t, tool=ease((t - .4) / 2.4)); d = ImageDraw.Draw(img)
        title(d, 'מנקים אוזניים', 'עם מקלון?', 18)
    elif t < 15.0:                                                           # 2. what the swab really does
        s = t - 3.2
        push = ease((s - 2.2) / 5.5)                                         # the swab goes in
        swab = None if s < 1.6 else int(-10 + (DX - 30) * ease((s - 1.6) / 1.2) * .45 + (DX - 18) * push * .55)
        waxes = []
        for (x, y, r) in WAX0:
            nx = x
            if swab is not None and swab + 4 > x: nx = min(DX - 6 - r, swab + 4 + (x - 20) * .15)
            ny = y + (CY - y) * ease((nx - x) / 60)
            waxes.append((nx, ny, r * (1 - .4 * plugk(s))))
        drum = ease((s - 8.2) / 1.0); flash = 1 if 8.6 < s < 10.6 else 0
        section(img, t, swab, waxes, drum, 0, flash, plugk(s)); d = ImageDraw.Draw(img)
        hud(d, '▶ בזמן אמת')
        label(d, 40, CB - 6, 110, 50, 'שעוות אוזן', 'מגינה מאבק וחיידקים', ease((s - .3) / .6) * (s < 2.4))
        label(d, DX + 1, CT - 2, 172, 50, 'עור התוף', None, ease((s - .9) / .6) * (s < 2.4))
        label(d, (swab or 0) - 20, CY, 120, 50, 'המקלון דוחף', 'את השעווה פנימה', ease((s - 3.4) / .6) * (s < 8.2))
        label(d, DX - 12, CB - 2, 120, 300, 'פקק שעווה', 'האוזן נסתמת', ease((s - 8.0) / .6))
        label(d, DX + 3, CT + 4, 172, 50, 'לחץ על עור התוף', None, ease((s - 9.0) / .6))
        if s > 8.6 and s < 9.4: img = img.transform(img.size, Image.AFFINE, (1, 0, rnd.choice([-1, 1]), 0, 1, rnd.choice([-1, 1])))
    elif t < 16.2:                                                           # 3. rewind
        k = (t - 15.0) / 1.2; s = 11.8 * (1 - ease(k))
        section(img, t, None, WAX0, 0); d = ImageDraw.Draw(img)
        for y in range(0, H, 4): d.line([(0, y + int(t * 90) % 4), (W, y + int(t * 90) % 4)], fill=(255, 255, 255) if y % 16 == 0 else (0, 0, 0))
        hud(d, '◀◀ אחורה')
    elif t < 25.2:                                                           # 4. without a swab: the skin carries the wax out
        s = t - 16.2; flow = s * 4 + ease((s - 2) / 4) * 120                  # faster during the fast forward
        out = ease((s - 2.0) / 5.0)
        waxes = [(x - out * (x + 14), y, r) for (x, y, r) in WAX0]
        section(img, t, None, waxes, 0, flow); d = ImageDraw.Draw(img)
        hud(d, '▶▶ שבועיים' if 2 < s < 7 else '▶ בלי מקלון')
        for i in range(4):                                                   # arrows showing the outward walk
            ax = int((DX - 10 - (s * 22 + i * 36) % (DX - 10)))
            for ay in (CT + 3, CB - 4): d.line([(ax, ay), (ax - 6, ay)], fill=C['green']); d.point((ax - 5, ay - 1), fill=C['green']); d.point((ax - 5, ay + 1), fill=C['green'])
        label(d, 90, CT - 1, 160, 50, 'העור נודד החוצה', 'ולוקח איתו את השעווה', ease((s - .4) / .6))
        title(d, 'האוזן מנקה את עצמה', None, 262) if s > 7.2 else None
    elif t < 29.0:                                                           # 5. back outside: only the outer ear
        s = t - 25.2
        outdoor(img, t, towel=ease(s / 3.2)); d = ImageDraw.Draw(img)
        title(d, 'מנגבים רק מבחוץ ✓', 'וסתום? לרופא', 18)
    else:                                                                    # 6. the end card
        s = t - 29.0
        outdoor(img, t, dark=min(1, s / .5)); d = ImageDraw.Draw(img)
        title(d, 'שלחו למי שמנקה', 'אוזניים עם מקלון', 118)
        d.text((W // 2, 168), '@sapirkingdom', font=F9, fill=C['hud'], anchor='ma', direction='ltr')
    return img.resize((W * S, H * S), Image.NEAREST)

def plugk(s): return ease((s - 6.8) / 1.4)

# ---------- render ----------
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W*S}x{H*S}', '-r', str(FPS), '-i', '-',
                      '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'fast', f'{OUT}/ear_v.mp4'], stdin=subprocess.PIPE)
for i in range(int(DUR * FPS)):
    p.stdin.write(frame(i / FPS).tobytes())
    if i in (30, 200, 330, 470, 600, 800, 900): frame(i / FPS).save(f'{OUT}/f{i}.png')
p.stdin.close(); p.wait()

# ---------- chiptune + effects ----------
SR = 44100; n = int(DUR * SR); tt = np.arange(n) / SR; mix = np.zeros(n)
sq = lambda f, tt, duty=.5: np.where((tt * f) % 1 < duty, 1.0, -1.0)
def note(f, t0, d, v=.06, duty=.5, kind='sq'):
    a, b = int(t0 * SR), min(n, int((t0 + d) * SR)); x = tt[a:b] - t0
    w = sq(f, x, duty) if kind == 'sq' else 2 * np.abs(2 * ((x * f) % 1) - 1) - 1
    env = np.minimum(1, x / .005) * np.exp(-x * 3)
    mix[a:b] += w * env * v
bpm = 132; beat = 60 / bpm
prog = [57, 53, 48, 55]                                                     # Am F C G (midi roots)
mf = lambda m: 440 * 2 ** ((m - 69) / 12)
tense = lambda t: 8.6 + 3.2 < t < 15.0
for k in range(int(DUR / beat)):
    t0 = k * beat
    if t0 > 29.5: break
    root = prog[(k // 8) % 4]
    note(mf(root - 12), t0, beat * .9, .07, .5, 'tri')                      # bass
    arp = [0, 3, 7, 12] if root in (57,) else [0, 4, 7, 12]
    for j in range(2): note(mf(root + 12 + arp[(k * 2 + j) % 4]), t0 + j * beat / 2, beat / 2 * .8, .035, .25)
    if k % 2 == 0:                                                          # noise hat
        a = int(t0 * SR); m = min(n, a + 1200); mix[a:m] += np.random.uniform(-1, 1, m - a) * np.exp(-np.arange(m - a) / 300) * .03
def sweep(t0, d, f0, f1, v=.08):
    a, b = int(t0 * SR), min(n, int((t0 + d) * SR)); x = tt[a:b] - t0; f = f0 + (f1 - f0) * x / d
    mix[a:b] += sq(1, np.cumsum(f) / SR) * v * (1 - x / d)
def thump(t0, v=.25):
    a = int(t0 * SR); m = min(n, a + 9000); x = np.arange(m - a) / SR
    mix[a:m] += np.sin(2 * np.pi * (90 - 300 * x) * x) * np.exp(-x * 18) * v
sweep(.4, .6, 300, 900); sweep(3.2, .4, 900, 200)                           # swab in, cut to the section
for k in range(6): sweep(5.6 + k * .9, .25, 200, 120, .05)                  # squish while pushing
thump(11.8, .3); thump(12.3, .25); sweep(11.8, 1.5, 1400, 1300, .03)        # pressure + ringing
sweep(15.0, 1.2, 1600, 200, .07)                                            # rewind
sweep(18.2, .5, 400, 1600, .05)                                             # fast forward
for k, f in enumerate([1046, 1318, 1568]): note(f, 25.4 + k * .09, .3, .06)  # ding ✓
for k, f in enumerate([523, 659, 784, 1046]): note(f, 29.1 + k * .12, .4, .05)
mix = np.clip(mix * .9, -1, 1)
import wave
with wave.open(f'{OUT}/ear.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{OUT}/ear_v.mp4', '-i', f'{OUT}/ear.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', f'{OUT}/ear.mp4'], check=True)
print('done', OUT)
