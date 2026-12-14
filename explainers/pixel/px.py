# px.py: a small pixel-art toolkit for the 8-bit science style. Everything is drawn into a material map (int) and a
# shade map (0..1) at native resolution; render() turns them into pixels with per-material colour ramps, 4x4 Bayer
# dithering and 1-px dark outlines between materials, so the look stays consistent (no anti-aliasing anywhere).
import numpy as np
from scipy.spatial import cKDTree

BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + .5) / 16 - .5

class Canvas:
    def __init__(self, w, h, ramps):
        self.w, self.h = w, h
        self.ramps = ramps                                   # name -> list of rgb, dark to light
        self.names = list(ramps)
        self.idx = {n: i for i, n in enumerate(self.names)}
        self.lut = []
        for n in self.names: self.lut.append(np.array(ramps[n], dtype=np.float32))
        self.yy, self.xx = np.mgrid[0:h, 0:w].astype(np.float32)
        self.bayer = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]
        self.clear()
    def clear(self, mat=None):
        self.mat = np.zeros((self.h, self.w), np.int16) + (self.idx[mat] if mat else 0)
        self.sh = np.full((self.h, self.w), .5, np.float32)
        self.line = np.zeros((self.h, self.w), bool)       # pixels that take the outline colour
        self.noout = np.zeros((self.h, self.w), bool)
    def put(self, mask, mat, shade, outline=True):
        m = self.idx[mat]; self.mat[mask] = m
        self.sh[mask] = shade[mask] if isinstance(shade, np.ndarray) else shade
        self.noout[mask] = not outline
    def edges(self):
        a = self.mat
        e = np.zeros_like(a, bool)
        e[:-1] |= a[:-1] != a[1:]; e[1:] |= a[1:] != a[:-1]; e[:, :-1] |= a[:, :-1] != a[:, 1:]; e[:, 1:] |= a[:, 1:] != a[:, :-1]
        return e
    def render(self, outline=True):
        out = np.zeros((self.h, self.w, 3), np.float32)
        s = np.clip(self.sh, 0, 1)
        for i, lut in enumerate(self.lut):
            m = self.mat == i
            if not m.any(): continue
            n = len(lut)
            lv = np.clip(np.floor(s[m] * (n - 1) + .5 + self.bayer[m] * .9), 0, n - 1).astype(int)
            out[m] = lut[lv]
        if outline:
            e = self.edges() & ~self.noout
            # outline only on the lower-priority side: keep it one pixel, on the darker material
            out[e] = out[e] * .45
        out[self.line] = out[self.line] * .45
        return np.clip(out, 0, 255).astype(np.uint8)

# ---------- shape helpers (all return boolean masks or float fields) ----------
def ellipse(c, cx, cy, rx, ry, rot=0.0):
    x, y = c.xx - cx, c.yy - cy
    if rot: x, y = x * np.cos(rot) + y * np.sin(rot), -x * np.sin(rot) + y * np.cos(rot)
    return (x / rx) ** 2 + (y / ry) ** 2
def ball_shade(c, cx, cy, rx, ry, light=(-.6, -.7), base=.25):
    """a lit sphere: 1 at the highlight, dark at the rim"""
    x, y = (c.xx - cx) / rx, (c.yy - cy) / ry
    z = np.sqrt(np.clip(1 - x * x - y * y, 0, 1))
    lx, ly = light; lz = np.sqrt(max(0, 1 - lx * lx - ly * ly))
    return np.clip(base + (1 - base) * (x * lx + y * ly + z * lz), 0, 1)
def voronoi(c, seeds, mask=None):
    """nearest seed id and the distance to the cell border for every pixel"""
    tree = cKDTree(seeds)
    pts = np.stack([c.xx.ravel(), c.yy.ravel()], 1)
    d, i = tree.query(pts, k=2)
    d1, d2 = d[:, 0], d[:, 1]
    p0 = seeds[i[:, 0]]
    edge = (d2 - d1) / 2
    return i[:, 0].reshape(c.h, c.w), edge.reshape(c.h, c.w), (pts[:, 0] - p0[:, 0]).reshape(c.h, c.w), (pts[:, 1] - p0[:, 1]).reshape(c.h, c.w)
def jitter_grid(x0, x1, y0, y1, step, rnd, j=.35):
    pts = []
    y = y0; row = 0
    while y < y1:
        x = x0 + (step / 2 if row % 2 else 0)
        while x < x1:
            pts.append((x + rnd.uniform(-j, j) * step, y + rnd.uniform(-j, j) * step)); x += step
        y += step * .86; row += 1
    return np.array(pts, np.float32)
def noise2(c, scale, rnd, oct=3):
    """smooth value noise 0..1"""
    out = np.zeros((c.h, c.w), np.float32); amp = 1; tot = 0
    for o in range(oct):
        s = scale / (2 ** o)
        gh, gw = int(c.h / s) + 3, int(c.w / s) + 3
        g = np.array([[rnd.random() for _ in range(gw)] for _ in range(gh)], np.float32)
        fy, fx = c.yy / s, c.xx / s; iy, ix = fy.astype(int), fx.astype(int); ty, tx = fy - iy, fx - ix
        tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
        v = (g[iy, ix] * (1 - tx) + g[iy, ix + 1] * tx) * (1 - ty) + (g[iy + 1, ix] * (1 - tx) + g[iy + 1, ix + 1] * tx) * ty
        out += v * amp; tot += amp; amp *= .5
    return out / tot
