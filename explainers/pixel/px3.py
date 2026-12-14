# px3.py: the pixel-art engine, third generation, modelled on hand-made 8-bit science reels.
# Principles taken from the reference (zoomed and studied pixel by pixel):
#  * flat cel bands, 4-6 tones per material, hue-shifted (shadows go redder/cooler, lights go warmer/paler);
#  * band borders are clean and slightly staggered, with at most a 1-px checker between two bands;
#  * forms are lit by a light from the upper left: every shape is "inflated" from its silhouette (distance field)
#    so arms, fingers, heads and cells get round, believable volume without hand painting each pixel;
#  * outlines are selective: the darkest tone of the shape's own ramp on the shadow side, none on the lit side;
#  * folds and creases are 1-px lines one tone darker; texture comes from sparse dashes, never noise.
# A shape is a polygon (smoothed control points) or a boolean mask. Draw order is back to front.
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt, binary_erosion, gaussian_filter

def chaikin(pts, it=3, closed=True):
    p = np.asarray(pts, float)
    for _ in range(it):
        q = p if not closed else np.vstack([p, p[:1]])
        a, b = q[:-1], q[1:]
        n = np.empty((len(a) * 2, 2)); n[0::2] = .75 * a + .25 * b; n[1::2] = .25 * a + .75 * b
        p = n if closed else np.vstack([p[:1], n, p[-1:]])
    return p

def hexrgb(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

class Px:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.img = np.zeros((h, w, 3), np.uint8)
        self.yy, self.xx = np.mgrid[0:h, 0:w]
        self.checker = ((self.xx + self.yy) % 2).astype(bool)
    # ---------- masks ----------
    def poly(self, pts, smooth=3, closed=True):
        p = chaikin(pts, smooth, closed) if smooth else np.asarray(pts, float)
        im = Image.new('1', (self.w, self.h), 0); ImageDraw.Draw(im).polygon([tuple(x) for x in p], fill=1)
        return np.array(im, bool)
    def ell(self, cx, cy, rx, ry, rot=0.0):
        x, y = self.xx - cx, self.yy - cy
        if rot: x, y = x * np.cos(rot) + y * np.sin(rot), -x * np.sin(rot) + y * np.cos(rot)
        return (x / rx) ** 2 + (y / ry) ** 2 <= 1
    def capsule(self, x0, y0, x1, y1, r0, r1=None):
        r1 = r0 if r1 is None else r1
        dx, dy = x1 - x0, y1 - y0; L2 = dx * dx + dy * dy + 1e-9
        t = np.clip(((self.xx - x0) * dx + (self.yy - y0) * dy) / L2, 0, 1)
        px, py = x0 + t * dx, y0 + t * dy
        return (self.xx - px) ** 2 + (self.yy - py) ** 2 <= (r0 + (r1 - r0) * t) ** 2
    def line_mask(self, pts, smooth=2, width=1):
        p = chaikin(pts, smooth, False) if smooth else np.asarray(pts, float)
        im = Image.new('1', (self.w, self.h), 0); ImageDraw.Draw(im).line([tuple(x) for x in p], fill=1, width=width)
        return np.array(im, bool)
    # ---------- shading ----------
    def volume(self, mask, R=None, light=(-.62, -.55), amb=.18, flat=0.0, rim=0.0, bias=0.0):
        """light value 0..1 for an inflated shape: R is the radius of the bevel (bigger = rounder)"""
        if not mask.any(): return np.zeros(mask.shape, np.float32)
        d = distance_transform_edt(mask)
        R = R or max(2.0, float(d.max()))
        k = np.clip(d / R, 0, 1); hgt = np.sqrt(1 - (1 - k) ** 2) * R
        hs = gaussian_filter(hgt, 1.0)
        gy, gx = np.gradient(hs)
        nz = np.ones_like(gx)
        n = np.sqrt(gx * gx + gy * gy + nz * nz)
        lx, ly = light; lz = np.sqrt(max(.05, 1 - lx * lx - ly * ly))
        lam = np.clip((-gx * lx - gy * ly + nz * lz) / n, 0, 1)
        v = amb + (1 - amb) * lam
        v = v * (1 - flat) + flat * .7 + bias
        if rim: v += rim * (k < .25) * (gx * lx + gy * ly > 0)
        return np.clip(v, 0, 1).astype(np.float32)
    # ---------- painting ----------
    def paint(self, mask, ramp, value, outline='self', checker=True, out_side=(1, 1), lit_line=False):
        """ramp: list of colours dark->light; value: float array or scalar. Band edges get a 1-px checker."""
        if not mask.any(): return
        R = np.array([hexrgb(c) if isinstance(c, str) else c for c in ramp], np.uint8); n = len(R)
        v = value if isinstance(value, np.ndarray) else np.full(mask.shape, value, np.float32)
        f = np.clip(v, 0, .9999) * n
        lv = np.floor(f).astype(int)
        if checker:                                          # a checker strip on the border between two bands
            fr = f - lv
            up = (fr > .82) & self.checker; dn = (fr < .18) & ~self.checker
            lv = lv + up - dn
        lv = np.clip(lv, 0, n - 1)
        self.img[mask] = R[lv[mask]]
        if outline:
            sx, sy = out_side
            edge = mask & ~binary_erosion(mask, border_value=0)
            # selective outline: shadow side (down/right by default) gets the darkest tone, the lit side keeps its band
            shadow = np.zeros_like(mask)
            if sx > 0: shadow |= mask & ~np.roll(mask, -1, 1)
            if sx < 0: shadow |= mask & ~np.roll(mask, 1, 1)
            if sy > 0: shadow |= mask & ~np.roll(mask, -1, 0)
            if sy < 0: shadow |= mask & ~np.roll(mask, 1, 0)
            col = R[0] if outline == 'self' else np.array(hexrgb(outline) if isinstance(outline, str) else outline, np.uint8)
            self.img[edge & shadow] = col
            if lit_line: self.img[edge & ~shadow] = R[max(0, n - 4)]
            else: self.img[edge & ~shadow] = R[np.clip(lv[edge & ~shadow] - 1, 0, n - 1)]
    def fill(self, mask, colour):
        self.img[mask] = hexrgb(colour) if isinstance(colour, str) else colour
    def darken(self, mask, ramp_from, ramp_to):
        """turn pixels of one colour into another (for 1-px fold lines: one tone darker)"""
        pass
    def tone_line(self, mask, k=.72):
        self.img[mask] = (self.img[mask].astype(np.float32) * k).astype(np.uint8)
    def image(self): return Image.fromarray(self.img)

# ---------- a 5x7 Hebrew pixel font (glyph rows, '#' = on; yoff < 0 for ascenders, extra rows for descenders) ----------
G = {
 'א': (0, ["#...#", "##..#", ".#.#.", "..#..", ".#.#.", "#..##", "#...#"]),
 'ב': (0, ["####.", "...#.", "...#.", "...#.", "...#.", "...#.", "#####"]),
 'ג': (0, ["###.", "..#.", "..#.", "..#.", ".##.", "#.#.", "..#."]),
 'ד': (0, ["#####", "...#.", "...#.", "...#.", "...#.", "...#.", "...#."]),
 'ה': (0, ["#####", "....#", "....#", "#...#", "#...#", "#...#", "#...#"]),
 'ו': (0, ["##", ".#", ".#", ".#", ".#", ".#", ".#"]),
 'ז': (0, ["####", ".#..", ".#..", "..#.", "..#.", "..#.", "..#."]),
 'ח': (0, ["#####", "#...#", "#...#", "#...#", "#...#", "#...#", "#...#"]),
 'ט': (0, ["#..##", "#.#.#", "#...#", "#...#", "#...#", "#...#", "#####"]),
 'י': (0, ["##", ".#", ".#", "..", "..", "..", ".."]),
 'כ': (0, ["####.", "....#", "....#", "....#", "....#", "....#", "####."]),
 'ך': (0, ["#####", "....#", "....#", "....#", "....#", "....#", "....#", "....#", "....#"]),
 'ל': (-2, ["#....", "#....", "#####", "....#", "....#", "...#.", "..#..", "..#..", "..#.."]),
 'מ': (0, ["#.##.", ".#..#", "#...#", "#...#", "#...#", "#...#", "#.###"]),
 'ם': (0, ["#####", "#...#", "#...#", "#...#", "#...#", "#...#", "#####"]),
 'נ': (0, ["##.", ".#.", ".#.", ".#.", ".#.", ".#.", "###"]),
 'ן': (0, ["##", ".#", ".#", ".#", ".#", ".#", ".#", ".#", ".#"]),
 'ס': (0, ["#####", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."]),
 'ע': (0, ["#...#", "#...#", ".#..#", ".#..#", "..#.#", "...##", "#####"]),
 'פ': (0, ["#####", "#...#", "##..#", "....#", "....#", "....#", "#####"]),
 'ף': (0, ["#####", "#...#", "##..#", "....#", "....#", "....#", "....#", "....#", "....#"]),
 'צ': (0, ["#...#", ".#..#", "..#.#", "...#.", "..#..", ".#...", "#####"]),
 'ץ': (0, ["#...#", ".#..#", "..#.#", "...#.", "...#.", "...#.", "...#.", "...#.", "...#."]),
 'ק': (0, ["#####", "....#", "#...#", "#...#", "#..#.", "#....", "#....", "#....", "#...."]),
 'ר': (0, ["####.", "....#", "....#", "....#", "....#", "....#", "....#"]),
 'ש': (0, ["#.#.#", "#.#.#", "#.#.#", "#.#.#", "#.#.#", "#.##.", "####."]),
 'ת': (0, ["#####", ".#..#", ".#..#", ".#..#", ".#..#", ".#..#", "##..#"]),
 '?': (0, [".##.", "#..#", "...#", "..#.", ".#..", "....", ".#.."]),
 '!': (0, ["#", "#", "#", "#", "#", ".", "#"]),
 '.': (0, [".", ".", ".", ".", ".", ".", "#"]),
 ',': (0, ["..", "..", "..", "..", "..", ".#", ".#", "#."]),
 ':': (0, [".", "#", ".", ".", ".", "#", "."]),
 '-': (0, ["...", "...", "...", "###", "...", "...", "..."]),
 "'": (0, ["#", "#", "."]),
 '"': (0, ["#.#", "#.#", "..."]),
 '◀': (0, ["...#", "..##", ".###", "####", ".###", "..##", "...#"]),
 '▶': (0, ["#...", "##..", "###.", "####", "###.", "##..", "#..."]),
 '✓': (0, [".....", "....#", "...#.", "#.#..", ".#...", ".....", "....."]),
}
for d, rows in {'0': [".##.", "#..#", "#..#", "#..#", "#..#", "#..#", ".##."], '1': [".#", "##", ".#", ".#", ".#", ".#", ".#"],
                '2': [".##.", "#..#", "...#", "..#.", ".#..", "#...", "####"], '3': ["###.", "...#", "...#", ".##.", "...#", "...#", "###."],
                '4': ["#..#", "#..#", "#..#", "####", "...#", "...#", "...#"], '5': ["####", "#...", "###.", "...#", "...#", "#..#", ".##."],
                '6': [".##.", "#...", "###.", "#..#", "#..#", "#..#", ".##."], '7': ["####", "...#", "..#.", ".#..", ".#..", ".#..", ".#.."],
                '8': [".##.", "#..#", "#..#", ".##.", "#..#", "#..#", ".##."], '9': [".##.", "#..#", "#..#", ".###", "...#", "...#", ".##."]}.items():
    G[d] = (0, rows)

def text_size(s, scale=1):
    w = 0
    for ch in s:
        if ch == ' ': w += 3; continue
        g = G.get(ch)
        if g: w += len(g[1][0]) + 1
    return max(0, w - 1) * scale, 9 * scale

def draw_text(px, x_right, y, s, col=(255, 255, 255), scale=1, outline=(0, 0, 0), rtl=True, align='right'):
    """draws s with its right edge at x_right (rtl) or centred / left. Latin and digits run left to right."""
    tw, _ = text_size(s, scale)
    if align == 'center': x_right = x_right + tw // 2
    if align == 'left': x_right = x_right + tw
    # split into runs: Hebrew/punct (rtl) and digits (ltr inside rtl text)
    runs, cur, cd = [], '', None
    for ch in s:
        dg = ch.isdigit()
        if cd is None or dg == cd or ch == ' ': cur += ch; cd = dg if ch != ' ' and cd is None else cd
        else: runs.append((cur, cd)); cur, cd = ch, dg
    runs.append((cur, cd))
    pts = []
    x = x_right
    for run, isdig in runs:
        chars = list(run) if not isdig else list(reversed(run))
        for ch in chars:
            if ch == ' ': x -= 3 * scale; continue
            g = G.get(ch)
            if not g: continue
            yo, rows = g; gw = len(rows[0])
            x -= gw * scale
            for r, row in enumerate(rows):
                for c, v in enumerate(row):
                    if v == '#':
                        gx = c if not (rtl and ch in '◀▶') else c
                        pts.append((x + gx * scale, y + (r + yo) * scale))
            x -= scale
    H, W = px.img.shape[:2]
    if outline is not None:
        for (gx, gy) in pts:
            for dx in range(-1, scale + 1):
                for dy in range(-1, scale + 1):
                    xx, yy = gx + dx, gy + dy
                    if 0 <= xx < W and 0 <= yy < H: px.img[yy, xx] = outline
    for (gx, gy) in pts:
        px.img[max(0, gy):min(H, gy + scale), max(0, gx):min(W, gx + scale)] = col
    return tw
