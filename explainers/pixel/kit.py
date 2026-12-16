# kit.py: what every pixel video shares: tissue textures for cross-sections, the mosaic cut, zoom mapping,
# the render loop (frames → ffmpeg) and a small chiptune synthesiser.
import sys, os, math, random, subprocess, wave
import numpy as np
from scipy.spatial import cKDTree

W, H, FPS = 270, 480, 30
BG = (10, 13, 19)
EPI = ['#7d2346', '#a8345f', '#cc4f78', '#e27395', '#f39bb6']
CORN = ['#d9b79a', '#f1d6bc', '#fbe9d8']
DERM = ['#a2405f', '#bd5874', '#d3738b', '#e391a5']
CART = ['#4c5f8f', '#6680b2', '#89a4cf', '#b4c8e6', '#dbe6f5']
BONE = ['#7a4f1c', '#a8722a', '#d39d3e', '#efc461', '#fde39a']
MARROW = ['#7a1c24', '#a8303a', '#cf4c50', '#ea7a6e', '#f8b09a']
FAT = ['#8b6224', '#b98a36', '#dfb553', '#f4d47e', '#fff0b8']
VES = ['#5e0a18', '#93182a', '#c72a3b', '#ea5a5c']
VEIN = ['#11363f', '#1e5562', '#317985', '#58a2a6']
MUS = ['#561626', '#7d2638', '#a33a4c', '#c65a68', '#e58a8e']
NERVE = ['#6e4410', '#9d6820', '#cb9234', '#ebbf62', '#fbe08a']
TENDON = ['#a89a78', '#cfc3a0', '#ebe2c4', '#fbf6e2']
FLUID = ['#a8862a', '#d0ac3e', '#ecd062', '#fbe88e', '#fff6c4']
hexa = lambda ramp: np.array([[int(c[k:k + 2], 16) for k in (1, 3, 5)] for c in ramp], np.uint8)

def args():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    only = [float(x) for x in sys.argv[sys.argv.index('--frames') + 1].split(',')] if '--frames' in sys.argv else None
    S = int(sys.argv[sys.argv.index('--scale') + 1]) if '--scale' in sys.argv else 8
    return out, only, S

def cells(p, mask, step, ramp, rnd, light=(-.6, -.6), soft=3.5, j=.32, y0=0, X=None, Y=None):
    """a tissue of cells (Voronoi): fat, spongy bone, epidermis"""
    X = p.xx if X is None else X; Y = p.yy if Y is None else Y
    pts = []; y = y0; row = 0
    while y < Y.max() + step:
        x = -step + (step / 2 if row % 2 else 0)
        while x < X.max() + step: pts.append((x + rnd.uniform(-j, j) * step, y + rnd.uniform(-j, j) * step)); x += step
        y += step * .86; row += 1
    pts = np.array(pts)
    d, i = cKDTree(pts).query(np.stack([X.ravel(), Y.ravel()], 1), k=2)
    edge = ((d[:, 1] - d[:, 0]) / 2).reshape(X.shape)
    dx = (X.ravel() - pts[i[:, 0], 0]).reshape(X.shape); dy = (Y.ravel() - pts[i[:, 0], 1]).reshape(X.shape)
    v = np.clip(.12 + .95 * np.clip(edge / soft, 0, 1) + (light[0] * dx + light[1] * dy) / (step * 1.2), 0, 1)
    p.paint(mask, ramp, v, outline=None)
    p.img[mask & (edge < .62)] = (hexa(ramp)[0] * .7).astype(np.uint8)
    p.img[mask & (np.hypot(dx + step * .2, dy + step * .22) < .9) & (edge > 2.2)] = hexa(ramp)[-1]

def mosaic(img, t, cuts):
    f = max(0.0, max(1 - abs(t - c) / .2 for c in cuts)); b = 1 + int(f * 9)
    if b <= 1: return img
    h, w = img.shape[:2]
    iy = np.minimum((np.arange(h) // b) * b + b // 2, h - 1); ix = np.minimum((np.arange(w) // b) * b + b // 2, w - 1)
    return img[iy][:, ix]

def zmap(x, y, z, cx, cy):
    """where a native point lands after px4.zoom(img, z, cx, cy)"""
    if z <= 1.001: return x, y
    ww, hh = W / z, H / z
    x0 = min(max(cx - ww / 2, 0), W - ww); y0 = min(max(cy - hh / 2, 0), H - hh)
    return (x - int(x0)) * z, (y - int(y0)) * z

def tape(img, t):
    """the rewind look: torn scan lines and a rolling white bar"""
    img = img.copy()
    for y in range(0, H, 3):
        if (y // 3) % 5 == 0: img[y] = np.roll(img[y], int(6 * math.sin(y * .3 + t * 40)), 0)
    img[(np.arange(H) + int(t * 110)) % 22 < 1] = 232
    return img

class Synth:
    def __init__(s, dur, sr=44100):
        s.sr = sr; s.n = int(dur * sr); s.tt = np.arange(s.n) / sr; s.mix = np.zeros(s.n)
    @staticmethod
    def mf(m): return 440 * 2 ** ((m - 69) / 12)
    def note(s, f, t0, d, v=.05, duty=.5, tri=False, dec=3):
        a, b = int(t0 * s.sr), min(s.n, int((t0 + d) * s.sr))
        if b <= a: return
        x = s.tt[a:b] - t0
        w = (2 * np.abs(2 * ((x * f) % 1) - 1) - 1) if tri else np.where((x * f) % 1 < duty, 1.0, -1.0)
        s.mix[a:b] += w * np.minimum(1, x / .004) * np.exp(-x * dec) * v
    def sweep(s, t0, d, f0, f1, v=.06, duty=.5):
        a, b = int(t0 * s.sr), min(s.n, int((t0 + d) * s.sr))
        if b <= a: return
        x = s.tt[a:b] - t0; f = f0 + (f1 - f0) * x / d
        s.mix[a:b] += np.where((np.cumsum(f) / s.sr) % 1 < duty, 1.0, -1.0) * v * (1 - x / d)
    def thump(s, t0, v=.3, f=110):
        a = int(t0 * s.sr); m = min(s.n, a + 9000); x = np.arange(m - a) / s.sr
        s.mix[a:m] += np.sin(2 * np.pi * (f - 400 * x) * x) * np.exp(-x * 16) * v
    def noise(s, t0, d=.03, v=.05):
        a = int(t0 * s.sr); m = min(s.n, a + int(d * s.sr)); s.mix[a:m] += np.random.uniform(-1, 1, m - a) * np.exp(-np.arange(m - a) / (d * s.sr / 5)) * v
    def song(s, t_end, bpm, prog, lead=None, lead_when=lambda t: True, hat=True):
        """bass, arpeggio, hi-hat and an optional lead. prog: [(root midi, 'm' | 'M')], two bars each"""
        bt = 60 / bpm
        for k in range(int(t_end / bt) + 1):
            t0 = k * bt; root, q = prog[(k // 8) % len(prog)]
            s.note(s.mf(root - 12), t0, bt * .95, .08, tri=True, dec=1.5)
            ch = [0, 3, 7, 12] if q == 'm' else [0, 4, 7, 12]
            for j in range(2): s.note(s.mf(root + 12 + ch[(k * 2 + j) % 4]), t0 + j * bt / 2, bt / 2 * .8, .028, .25, dec=5)
            if lead and lead_when(t0) and lead[k % len(lead)]: s.note(s.mf(lead[k % len(lead)]), t0, bt * .9, .03, .125, dec=2.5)
            if hat: s.noise(t0, .03, .045 if k % 2 else .02)
    def save(s, path):
        m = np.clip(s.mix * .85, -1, 1)
        with wave.open(path, 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(s.sr); w.writeframes((m * 32767).astype(np.int16).tobytes())

def render(out, name, frame, dur, S, synth):
    pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W*S}x{H*S}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '17', '-preset', 'veryfast', '-tune', 'animation', f'{out}/v.mp4'], stdin=subprocess.PIPE)
    for i in range(int(dur * FPS)):
        pr.stdin.write(frame(i / FPS).frame().tobytes())
        if i % 150 == 0: print('frame', i, flush=True)
    pr.stdin.close(); pr.wait()
    synth.save(f'{out}/a.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{out}/v.mp4', '-i', f'{out}/a.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest',
                    '-movflags', '+faststart', f'{out}/{name}.mp4'], check=True)
    print('done')

def cel(img, vis, full, ramp, shade=None, hi=None, lines=None, shift=(5, -3), d=2):
    """paint a body part the way a pixel artist does, on the big-pixel grid: ramp = [outline, rim/inner line, shade, base,
    highlight]. A flat base, one shade band on the side away from the light (the part of the shape that its own copy,
    shifted toward the light, does not cover), authored shade and highlight shapes, a dithered row between base and
    shade, an outline that is dark on the shadow side. vis: where the part is visible; full: its whole shape."""
    V = vis[::d, ::d]; F = full[::d, ::d]; hh, ww = F.shape
    def sh(m, dx, dy):
        o = np.zeros_like(m); o[max(0, dy):hh + min(0, dy), max(0, dx):ww + min(0, dx)] = m[max(0, -dy):hh - max(0, dy), max(0, -dx):ww - max(0, dx)]; return o
    idx = np.full((hh, ww), 3)
    band = F & ~sh(F, shift[0], shift[1])
    if shade is not None: band |= shade[::d, ::d]
    idx[band] = 2
    chk = (np.add.outer(np.arange(hh), np.arange(ww)) % 2 == 0); s2 = idx == 2
    idx[(idx == 3) & (sh(s2, 1, 0) | sh(s2, -1, 0) | sh(s2, 0, 1) | sh(s2, 0, -1)) & chk] = 2
    if hi is not None: idx[hi[::d, ::d] & (idx == 3)] = 4
    if lines is not None: idx[lines[::d, ::d]] = 1
    inner = sh(F, 1, 0) & sh(F, -1, 0) & sh(F, 0, 1) & sh(F, 0, -1); ol = F & ~inner
    sx = 1 if shift[0] > 0 else -1
    idx[ol] = 1; idx[ol & (~sh(F, sx, 0) | ~sh(F, 0, -1))] = 0
    pal = hexa(ramp).astype(img.dtype)
    up = np.repeat(np.repeat(pal[idx], d, 0), d, 1); vm = np.repeat(np.repeat(V, d, 0), d, 1)
    img[vm] = up[vm]; return img

# ---------- shared scaffolding for a video file ----------
def tex(ramp, step, seed, soft=3.5):
    from px3 import Px
    p = Px(W, H); cells(p, np.ones((H, W), bool), step, ramp, random.Random(seed), soft=soft); return p.img.copy()
def big(img): return np.repeat(np.repeat(img[1::2, 1::2], 2, 0), 2, 1)
def endcard(img, s, l1, l2, S, size=76):
    from px4 import Overlay, ease
    o = Overlay((img * (1 - .74 * ease(s / .5))).astype(np.uint8), S)
    o.title(176, l1, l2, size=size); o.text(W / 2, 246, '@sapirkingdom', 44, (214, 224, 236), 'ma', '500', 5); return o
PROGS = [[(50, 'm'), (58, 'M'), (53, 'M'), (48, 'M')], [(52, 'm'), (48, 'M'), (55, 'M'), (50, 'M')], [(57, 'm'), (53, 'M'), (48, 'M'), (55, 'M')],
         [(55, 'M'), (52, 'm'), (57, 'm'), (50, 'M')], [(53, 'M'), (50, 'm'), (55, 'M'), (48, 'M')], [(48, 'M'), (57, 'm'), (53, 'M'), (55, 'M')]]
def music(dur, t_end, seed, lead_when=lambda t: True, bpm=None):
    rs = random.Random(seed); sy = Synth(dur); prog = PROGS[seed % len(PROGS)]
    scale = [0, 2, 4, 7, 9, 12, 14, 16]; root = prog[0][0] + 24
    lead = [root + rs.choice(scale) if rs.random() < .62 else None for _ in range(16)]
    sy.song(t_end, bpm or rs.choice([112, 114, 116, 118, 120]), prog, lead, lead_when)
    for k, f in enumerate([523, 659, 784, 1046]): sy.note(f, t_end + .1 + k * .12, .5, .05, .25)
    return sy
def run(name, frame_, dur, synth, pre='f'):
    out, only, S = args()
    def frame(t):
        o = frame_(t)
        if '--safe' in sys.argv: o.guides()
        return o
    if only:
        for t in only: frame(t).frame().save(f'{out}/{pre}{t}.png')
        return
    render(out, name, frame, dur, S, synth)
def arrow(o, x, y, ang, k=1.0, col=(255, 255, 255), L=15):
    """a fat arrow drawn crisp in the overlay; ang in degrees, 0 = right, 90 = down"""
    S_, u = o.S, o.u; a = math.radians(ang); ca, sa = math.cos(a), math.sin(a); hw = 7
    pts = [(-L * .5, -hw * .4), (L * .1, -hw * .4), (L * .1, -hw), (L * .6, 0), (L * .1, hw), (L * .1, hw * .4), (-L * .5, hw * .4)]
    o.d.polygon([((x + (px * ca - py * sa) * k) * S_, (y + (px * sa + py * ca) * k) * S_) for px, py in pts], fill=col, outline=(8, 10, 16), width=max(1, int(4 * u)))
