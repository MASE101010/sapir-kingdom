# px4.py: the pixel-art engine, fourth generation. Forms are not painted, they are MODELLED and LIT:
#   * every object is a height field (how far each pixel rises toward the viewer) in a shared z-buffer;
#   * one directional light: Lambert shading from the surface normals, cast shadows by marching the height field
#     toward the light, ambient occlusion from the local height deficit, optional specular for wet/glossy materials;
#   * the continuous light value is quantised into each material's hue-shifted ramp (cel bands), cleaned with a
#     3x3 mode filter, and outlined only where depth jumps, darkest on the shadow side;
#   * text and leader lines are drawn afterwards at full output resolution with a real font, so they stay crisp.
# Native canvas 270x480, upscaled by nearest neighbour (x8 = 2160x3840, x4 = 1080x1920).
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import distance_transform_edt, gaussian_filter, median_filter

HERE = os.path.dirname(os.path.abspath(__file__))

def hexrgb(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def chaikin(pts, it=2, closed=True):
    p = np.asarray(pts, float)
    for _ in range(it):
        q = np.vstack([p, p[:1]]) if closed else p
        a, b = q[:-1], q[1:]
        n = np.empty((len(a) * 2, 2)); n[0::2] = .75 * a + .25 * b; n[1::2] = .25 * a + .75 * b
        p = n if closed else np.vstack([p[:1], n, p[-1:]])
    return p
def ease(t): t = min(1.0, max(0.0, t)); return t * t * (3 - 2 * t)

BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) + .5) / 16

class HF:
    def __init__(s, w, h):
        s.w, s.h = w, h
        s.yy, s.xx = np.mgrid[0:h, 0:w].astype(np.float32)
        s.Z = np.full((h, w), -1e4, np.float32); s.M = np.full((h, w), -1, np.int16)
        s.col = np.zeros((h, w, 3), np.uint8)             # the unlit background
        s.ramps, s.props, s.levels = [], [], {}
        s.post = []                                       # flat decals painted after lighting: (mask, rgb)
        s.noline = np.zeros((h, w), bool)                  # pixels that never take ink (e.g. soft materials)
    # ----- materials -----
    def mat(s, ramp, spec=0.0, shin=24, lit=1.0, levels=None):
        s.ramps.append(np.array([hexrgb(c) for c in ramp], np.uint8)); s.props.append((spec, shin, lit))
        if levels is not None: s.levels[len(s.ramps) - 1] = levels
        return len(s.ramps) - 1
    # ----- geometry helpers (masks and height fields) -----
    def poly(s, pts, smooth=2):
        p = chaikin(pts, smooth) if smooth else np.asarray(pts, float)
        im = Image.new('1', (s.w, s.h), 0); ImageDraw.Draw(im).polygon([tuple(q) for q in p], fill=1)
        return np.array(im, bool)
    def ell(s, cx, cy, rx, ry, rot=0.0):
        x, y = s.xx - cx, s.yy - cy
        if rot: x, y = x * np.cos(rot) + y * np.sin(rot), -x * np.sin(rot) + y * np.cos(rot)
        return (x / rx) ** 2 + (y / ry) ** 2
    def seg_dist(s, pts, closed=False):
        """distance to a polyline and the arc parameter 0..1 of the nearest point"""
        p = np.asarray(pts, float); best = np.full((s.h, s.w), 1e9, np.float32); par = np.zeros((s.h, s.w), np.float32)
        segs = list(zip(p[:-1], p[1:])) + ([(p[-1], p[0])] if closed else [])
        L = [np.hypot(*(b - a)) for a, b in segs]; tot = sum(L) + 1e-9; acc = 0
        for (a, b), l in zip(segs, L):
            d = b - a; t = np.clip(((s.xx - a[0]) * d[0] + (s.yy - a[1]) * d[1]) / (l * l + 1e-9), 0, 1)
            dist = np.hypot(s.xx - (a[0] + t * d[0]), s.yy - (a[1] + t * d[1]))
            m = dist < best; best[m] = dist[m]; par[m] = ((acc + t * l) / tot)[m]; acc += l
        return best, par
    def tube(s, pts, r, h, smooth=2, fade=None):
        """a rounded ridge along a curve: returns its height field (0 outside)"""
        p = chaikin(pts, smooth, closed=False) if smooth else pts
        d, par = s.seg_dist(p)
        rr = r if fade is None else r * fade(par)
        hh = h if fade is None else h * fade(par)
        return hh * np.sqrt(np.clip(1 - (d / np.maximum(rr, 1e-3)) ** 2, 0, 1))
    def capsule(s, a, b, r0, r1=None):
        """a tapered capsule: (mask, height)"""
        r1 = r0 if r1 is None else r1
        ax, ay = a; bx, by = b; dx, dy = bx - ax, by - ay
        t = np.clip(((s.xx - ax) * dx + (s.yy - ay) * dy) / (dx * dx + dy * dy + 1e-9), 0, 1)
        d = np.hypot(s.xx - (ax + t * dx), s.yy - (ay + t * dy)); r = r0 + (r1 - r0) * t
        return d <= r, np.sqrt(np.clip(r * r - d * d, 0, None))
    def limb(s, axis, left, right, k=.6, smooth=2):
        """a limb from its skeleton: stations along an axis with the half-width to each side (measured from anatomy).
        Returns (mask, height, t): a rounded cross-section everywhere (no flat top), t = 0..1 along the axis"""
        ax = np.asarray(axis, float); pl, pr = [], []
        for i in range(len(ax)):
            d = ax[min(i + 1, len(ax) - 1)] - ax[max(i - 1, 0)]; d = d / (np.linalg.norm(d) + 1e-9); p = np.array([-d[1], d[0]])
            pl.append(tuple(ax[i] + p * left[i])); pr.append(tuple(ax[i] - p * right[i]))
        mask = s.poly(pl + pr[::-1], smooth)
        dist, par = s.seg_dist(chaikin([tuple(a) for a in ax], 2, closed=False))
        seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ax, axis=0), axis=1))]; seg = seg / seg[-1]
        w = np.interp(par, seg, (np.asarray(left, float) + np.asarray(right, float)) / 2)
        from scipy.ndimage import distance_transform_edt
        e = distance_transform_edt(mask)
        return mask, k * np.sqrt(np.clip(w * w - np.clip(w - e, 0, None) ** 2, 0, None)), par
    @staticmethod
    def inflate(mask, R, k=1.0):
        d = distance_transform_edt(mask); q = np.clip(d / R, 0, 1)
        return (k * R * np.sqrt(1 - (1 - q) ** 2)).astype(np.float32)
    def gauss(s, cx, cy, sx, sy, amp, rot=0.0):
        x, y = s.xx - cx, s.yy - cy
        if rot: x, y = x * np.cos(rot) + y * np.sin(rot), -x * np.sin(rot) + y * np.cos(rot)
        return amp * np.exp(-.5 * ((x / sx) ** 2 + (y / sy) ** 2))
    # ----- building the scene -----
    def add(s, mask, height, mat, z0=0.0):
        z = (height if isinstance(height, np.ndarray) else np.full((s.h, s.w), height, np.float32)) + z0
        m = mask & (z > s.Z); s.Z[m] = z[m]; s.M[m] = mat; return m
    def decal(s, mask, mat): m = mask & (s.M >= 0); s.M[m] = mat
    def flat(s, mask, rgb): s.post.append((mask, hexrgb(rgb) if isinstance(rgb, str) else rgb))
    # ----- lighting -----
    def render(s, light=(-.50, -.55, .67), amb=.30, shadow=.42, ao=.55, outline=True, steps=44, checker=False, ink=None, crease=None, dither=0.0, down=1, rim=False, soft=0.0):
        if down > 1:                                         # big pixels: shade a coarser copy of the scene, then repeat every pixel
            d_ = down; q = HF(s.w // d_, s.h // d_)
            q.Z = s.Z[::d_, ::d_] / d_; q.M = s.M[::d_, ::d_].copy(); q.col = s.col[::d_, ::d_].copy(); q.noline = s.noline[::d_, ::d_].copy()
            q.ramps, q.props, q.levels = s.ramps, s.props, s.levels; q.post = [(m_[::d_, ::d_], c_) for m_, c_ in s.post]
            o_ = q.render(light, amb, shadow, ao, outline, max(8, steps // d_), checker, ink, crease, dither, 1, rim, soft / d_)
            return np.repeat(np.repeat(o_, d_, 0), d_, 1)
        Z = s.Z; fg = s.M >= 0
        L = np.array(light, np.float32); L /= np.linalg.norm(L)
        Zc = np.where(fg, Z, np.where(fg, Z, 0).min() - 4 if fg.any() else 0)
        def mm(a, b): return np.where(a * b > 0, np.where(np.abs(a) < np.abs(b), a, b), 0)     # minmod: never differentiate across a depth jump
        fx = np.zeros_like(Zc); bx = np.zeros_like(Zc); fy = np.zeros_like(Zc); by = np.zeros_like(Zc)
        fx[:, :-1] = Zc[:, 1:] - Zc[:, :-1]; bx[:, 1:] = Zc[:, 1:] - Zc[:, :-1]
        fy[:-1] = Zc[1:] - Zc[:-1]; by[1:] = Zc[1:] - Zc[:-1]
        gx = gaussian_filter(mm(fx, bx), .7); gy = gaussian_filter(mm(fy, by), .7)
        n = np.sqrt(gx * gx + gy * gy + 1)
        lam = np.clip((-gx * L[0] - gy * L[1] + L[2]) / n, 0, 1)
        # cast shadows: march toward the light across the height field
        hyp = float(np.hypot(L[0], L[1])) + 1e-6; ux, uy = L[0] / hyp, L[1] / hyp; rise = L[2] / hyp
        occ = np.zeros((s.h, s.w), bool)
        for t in range(1, steps):
            ox, oy = int(round(ux * t)), int(round(uy * t))
            src = np.full_like(Zc, -1e4)
            ys0, ys1 = max(0, oy), min(s.h, s.h + oy); xs0, xs1 = max(0, ox), min(s.w, s.w + ox)
            src[ys0 - oy:ys1 - oy, xs0 - ox:xs1 - ox] = Zc[ys0:ys1, xs0:xs1]
            occ |= src > Zc + rise * t + 1.6
        aov = np.clip((gaussian_filter(Zc, 3.0) - Zc) / 7.0, 0, 1)
        v = amb + (1 - amb) * lam
        if soft: v = v * (1 - shadow * np.clip(gaussian_filter(occ.astype(np.float32), soft) * 1.25, 0, 1)) - ao * aov   # a penumbra the dither can draw
        else: v = np.where(occ, v * (1 - shadow), v) - ao * aov
        Hh = L + np.array([0, 0, 1], np.float32); Hh /= np.linalg.norm(Hh)
        sp = np.clip((-gx * Hh[0] - gy * Hh[1] + Hh[2]) / n, 0, 1)
        out = s.col.copy(); lvl = np.zeros((s.h, s.w), np.int16)
        chk = ((s.xx + s.yy) % 2).astype(bool)
        for i, R in enumerate(s.ramps):
            m = s.M == i
            if not m.any(): continue
            spec, shin, lit = s.props[i][:3]; levels = s.levels.get(i)
            vv = np.clip((v if lit == 1 else amb + (v - amb) * lit) + spec * sp ** shin * (~occ), 0, .9999)
            f = vv * len(R); l = np.floor(f).astype(np.int16)
            if checker: fr = f - l; l = l + ((fr > .86) & chk) - ((fr < .14) & ~chk)
            if dither: l = np.floor(f + (BAYER[s.yy.astype(int) % 4, s.xx.astype(int) % 4] - .5) * dither).astype(np.int16)   # ordered dithering: soft gradients from few tones
            if levels is not None:                             # hand-picked thresholds: a wide flat base tone, a narrow shade and a narrow highlight, as a pixel artist paints
                l = np.searchsorted(np.asarray(levels, np.float32), vv + (BAYER[s.yy.astype(int) % 4, s.xx.astype(int) % 4] - .5) * dither * .09).astype(np.int16)
            lvl[m] = np.clip(l, 0, len(R) - 1)[m]
        if not dither:
            lvl2 = median_filter(lvl, size=3); same = median_filter(s.M, size=3) == s.M
            lvl = np.where(same, lvl2, lvl)
        for i, R in enumerate(s.ramps):
            m = s.M == i
            if m.any(): out[m] = R[np.clip(lvl[m], 0, len(R) - 1)]
        if outline:                                          # depth-jump outlines, in the object's own darkest tones
            thr = 2.2
            def jump(dy, dx):
                nb = np.full_like(Zc, 1e4)
                ys0, ys1 = max(0, -dy), min(s.h, s.h - dy); xs0, xs1 = max(0, -dx), min(s.w, s.w - dx)
                nb[ys0:ys1, xs0:xs1] = Zc[ys0 + dy:ys1 + dy, xs0 + dx:xs1 + dx]
                return fg & (Zc - nb > thr)
            sx_ = -1 if L[0] > 0 else 1                      # the dark line falls on the side away from the light
            dark = jump(0, sx_) | jump(1, 0); soft = (jump(0, -sx_) | jump(-1, 0)) & ~dark
            for i, R in enumerate(s.ramps):
                m = s.M == i
                if not m.any(): continue
                out[m & dark] = R[0]
                ms = m & soft; out[ms] = R[1] if rim else R[np.clip(lvl[ms] - 2, 0, len(R) - 1)]
        if crease is not None:                               # line art in the grooves: where the surface is sharply concave
            lap = gaussian_filter(Zc, .8, mode='nearest')
            lap = (np.roll(lap, 1, 0) + np.roll(lap, -1, 0) + np.roll(lap, 1, 1) + np.roll(lap, -1, 1) - 4 * lap)
            cr = fg & (lap > crease) & ~s.noline
            for i, R in enumerate(s.ramps):
                m = (s.M == i) & cr
                if m.any(): out[m] = R[0] if ink is None else ink
        if ink is not None:                                  # inked silhouettes on every side, as in hand-drawn cel art
            thr = 3.4; e = np.zeros((s.h, s.w), bool)
            for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
                nb = np.full_like(Zc, 1e4)
                ys0, ys1 = max(0, -dy), min(s.h, s.h - dy); xs0, xs1 = max(0, -dx), min(s.w, s.w - dx)
                nb[ys0:ys1, xs0:xs1] = Zc[ys0 + dy:ys1 + dy, xs0 + dx:xs1 + dx]
                e |= fg & (Zc - nb > thr)
            out[e & ~s.noline] = ink
        for mask, rgb in s.post: out[mask] = rgb
        return out

# ---------------- camera and the crisp overlay ----------------
def zoom(img, z, cx, cy):
    h, w = img.shape[:2]
    if z <= 1.001: return img
    ww, hh = w / z, h / z
    x0 = min(max(cx - ww / 2, 0), w - ww); y0 = min(max(cy - hh / 2, 0), h - hh)
    return np.asarray(Image.fromarray(img).crop((int(x0), int(y0), int(x0 + ww), int(y0 + hh))).resize((w, h), Image.NEAREST))

_fonts = {}
def font(size, weight='700'):
    k = (size, weight)
    if k not in _fonts: _fonts[k] = ImageFont.truetype(f'{HERE}/fonts/Rubik-{weight}.ttf', size)
    return _fonts[k]

# Social safe zone on a 1080x1920 frame, in native pixels (1080 / 4): everything a viewer must read stays inside it.
# Instagram Reels, TikTok and YouTube Shorts cover the top (~250 px), the bottom (~480 px: caption, audio, buttons)
# and the right edge (~190 px: like / comment / share). Left margin 64 px.
SAFE = (16, 66, 222, 358)          # x0, y0, x1, y1

class Overlay:
    """text, leader lines and HUD at output resolution. Coordinates are given in native pixels and scaled by S."""
    def __init__(s, native, S):
        s.S = S; s.im = Image.fromarray(np.repeat(np.repeat(native, S, 0), S, 1)); s.d = ImageDraw.Draw(s.im)
        s.W, s.H = s.im.size; s.u = s.W / 1080.0                       # 1 unit = one 1080p pixel
    def text(s, x, y, t, size=40, fill=(255, 255, 255), anchor='ra', weight='700', stroke=5):
        f = font(int(size * s.u), weight)
        s.d.text((x * s.S, y * s.S), t, font=f, fill=fill, anchor=anchor, direction='rtl' if any('֐' <= c <= '׿' for c in t) else 'ltr',
                 stroke_width=int(stroke * s.u), stroke_fill=(8, 10, 16))
    def label(s, x, y, tx, ty, t1, t2=None, k=1.0, side='r'):
        """a leader from the point (x, y) to a text block whose corner is (tx, ty); k 0..1 grows it"""
        if k <= 0: return
        S, u = s.S, s.u; k1 = min(1, k * 1.8)
        ax, ay = (x + .5) * S, (y + .5) * S; bx, by = ax + (tx * S - ax) * k1, ay + (ty * S - ay) * k1
        s.d.line([(ax, ay), (bx, by)], fill=(8, 10, 16), width=int(9 * u)); s.d.line([(ax, ay), (bx, by)], fill=(255, 255, 255), width=int(4 * u))
        r = 9 * u; s.d.ellipse([ax - r, ay - r, ax + r, ay + r], fill=(255, 208, 70), outline=(8, 10, 16), width=int(3 * u))
        if k > .55:
            anc = 'rd' if side == 'r' else 'ld'
            if t2:
                s.text(tx, ty - 46 * u / S, t1, 40, (255, 255, 255), anc); s.text(tx, ty - 2 * u / S, t2, 36, (255, 208, 70), anc, '500')
            else: s.text(tx, ty - 2 * u / S, t1, 40, (255, 255, 255), anc)
    def title(s, y, t1, t2=None, size=84):
        s.text(s.W / s.S / 2, y, t1, size, (255, 255, 255), 'ma', '800', 9)
        if t2: s.text(s.W / s.S / 2, y + size * 1.12 * s.u / s.S, t2, size, (255, 208, 70), 'ma', '800', 9)
    def hud(s, t, icon=None, bar=None):
        """the time readout at the top right of the safe zone, with a drawn icon and an optional progress bar 0..1"""
        u = s.u; x, y = SAFE[2] * s.S, (SAFE[1] + 7) * s.S; f = font(int(40 * u), '700')
        s.d.text((x - (70 * u if icon else 0), y), t, font=f, fill=(226, 234, 244), anchor='rm', direction='rtl', stroke_width=int(5 * u), stroke_fill=(8, 10, 16))
        if icon:
            def tri(cx, d):
                p = [(cx - 12 * u * d, y - 15 * u), (cx - 12 * u * d, y + 15 * u), (cx + 12 * u * d, y)]
                s.d.polygon(p, fill=(226, 234, 244), outline=(8, 10, 16))
            if icon == 'play': tri(x - 16 * u, 1)
            if icon == 'ff': tri(x - 34 * u, 1); tri(x - 10 * u, 1)
            if icon == 'rew': tri(x - 34 * u, -1); tri(x - 10 * u, -1)
        if bar is not None:
            w = 250 * u; y2 = y + 34 * u
            s.d.rounded_rectangle([x - w - 3 * u, y2 - 3 * u, x + 3 * u, y2 + 13 * u], radius=6 * u, fill=(8, 10, 16))
            s.d.rounded_rectangle([x - w, y2, x, y2 + 10 * u], radius=4 * u, fill=(52, 60, 76))
            s.d.rounded_rectangle([x - w * max(.02, min(1, bar)), y2, x, y2 + 10 * u], radius=4 * u, fill=(96, 244, 136))
    def guides(s):
        """debug: tint everything outside the social safe zone"""
        x0, y0, x1, y1 = [v * s.S for v in SAFE]
        ov = Image.new('RGBA', s.im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        for box in ([0, 0, s.W, y0], [0, y1, s.W, s.H], [0, y0, x0, y1], [x1, y0, s.W, y1]): d.rectangle(box, fill=(255, 0, 60, 90))
        s.im = Image.alpha_composite(s.im.convert('RGBA'), ov).convert('RGB'); s.d = ImageDraw.Draw(s.im)
    def frame(s): return s.im
