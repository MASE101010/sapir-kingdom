# face3.py: a human head modelled in 3D (centimetres) and seen from any side: profile, three-quarter, front.
# The skull, jaw, nose, brow ridge, cheekbones, lips, ears, neck and hair are signed-distance volumes blended like
# clay (smooth unions); the camera sphere-traces them into the px4 z-buffer, so light, shadows and ink lines come
# from the geometry. The eyes are real balls in their sockets: iris and pupil are the part of the ball that faces the
# gaze, the lids are the part outside the opening angles, so the look and the expression work from every angle.
# Head frame: x forward (the nose), y up, z toward the person's left. Origin between the ears.
import math
import numpy as np

def smin(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
def ell(p, c, r):
    q = (p - np.asarray(c, np.float32)) / np.asarray(r, np.float32)
    return (np.sqrt((q * q).sum(-1)) - 1) * min(r)
def cap(p, a, b, r0, r1=None):
    a = np.asarray(a, np.float32); b = np.asarray(b, np.float32); r1 = r0 if r1 is None else r1
    ab = b - a; t = np.clip(((p - a) * ab).sum(-1) / (ab * ab).sum(), 0, 1)
    return np.sqrt(((p - a - t[..., None] * ab) ** 2).sum(-1)) - (r0 + (r1 - r0) * t)

EXPR = dict(
    calm=dict(open=(22, 15), brow=0.0, tilt=0.0, mouth=0.0, gaze=(0, 0)),
    shock=dict(open=(40, 22), brow=.75, tilt=-.15, mouth=1.0, gaze=(0, 0)),
    pain=dict(open=(9, 8), brow=-.35, tilt=.55, mouth=.55, gaze=(0, -5)),
    worry=dict(open=(27, 16), brow=.35, tilt=-.5, mouth=.12, gaze=(0, 0)),
    happy=dict(open=(15, 9), brow=.25, tilt=0.0, mouth=.35, gaze=(0, 0), smile=1.0),
)
EYE_Y, EYE_X, EYE_Z, EYE_R = .35, 7.25, 3.15, 1.38
HL_X = [-12, -4.4, -3.3, .7, 1.2, 3.0, 3.8, 5.6, 9, 12]
HL_Y = [-6.8, -6.8, 2.2, 2.2, -2.8, -2.8, 4.5, 5.3, 6.5, 6.5]

class Face:
    def __init__(s, expr='calm', hair=True, **over):
        s.e = dict(EXPR[expr]); s.e.update(over); s.hair = hair
    # ----- the volumes -----
    def skin(s, p):
        ax = np.abs(p[..., 2:3]); q = np.concatenate([p[..., :2], ax], -1)          # mirror: the left side is modelled, the right follows
        d = ell(p, (-1.0, 2.6, 0), (9.7, 8.7, 7.6))                                  # cranium
        d = smin(d, ell(p, (3.6, -2.6, 0), (6.3, 7.6, 6.1)), 1.6)                    # the face mass
        d = smin(d, ell(p, (6.2, -8.7, 0), (3.0, 2.5, 3.2)), 1.5)                    # chin
        d = smin(d, cap(q, (5.6, -9.7, 1.9), (.2, -6.2, 3.7), 1.5, 1.4), 2.0)       # the edge of the jaw to its angle
        d = smin(d, ell(q, (6.5, -2.3, 4.5), (2.3, 1.6, 1.8)), 1.5)                  # cheekbone
        d = smin(d, cap(q, (8.9, 1.75, .6), (7.2, 2.0, 4.2), .95, .7), 1.0)           # brow ridge
        d = smax(d, -(np.sqrt(((q - np.float32((8.7, EYE_Y - .05, EYE_Z))) ** 2).sum(-1)) - 1.5), 1.0)   # eye socket
        d = smin(d, cap(p, (9.0, .9, 0), (11.15, -3.3, 0), .72, 1.02), .7)             # nose: bridge to tip
        d = smin(d, ell(q, (9.9, -3.9, 1.15), (1.05, .85, .85)), .45)                # the wing of the nose
        d = smax(d, -(np.sqrt(((q - np.float32((10.35, -4.6, .65))) ** 2).sum(-1)) - .36), .15)          # nostril
        op = s.e['mouth']; sm = s.e.get('smile', 0)
        my = -6.95 + sm * .35 * np.clip(ax[..., 0] / 2.4, 0, 1) ** 2                 # the corners rise in a smile
        lip = np.stack([p[..., 0], p[..., 1] - my, p[..., 2]], -1)
        d = smin(d, ell(lip, (9.0, .42 + op * .25, 0), (.75, .46, 2.3 + sm * .4)), .4)     # upper lip
        d = smin(d, ell(lip, (8.8, -.55 - op * 1.9, 0), (.8, .56, 2.0 + sm * .3)), .4)    # lower lip (drops with the jaw)
        if op > 0:
            d = smin(d, ell(p, (6.0, -8.7 - op * 1.8, 0), (3.0, 2.5, 3.2)), 1.5)     # the chin follows
            d = smax(d, -ell(lip, (8.5, -.1 - op * .85, 0), (2.2, .1 + op * 1.0, 1.3 + op * .5 + sm * .5)), .25)   # the open mouth
        else:
            d = smax(d, -ell(lip, (9.75, -.04, 0), (.8, .07, 2.3 + sm * .4)), .1)  # the line between closed lips
        d = smin(d, cap(p, (-1.2, -7.5, 0), (-3.2, -22, 0), 5.5, 6.3), 1.6)          # neck
        d = smin(d, cap(q, (1.5, -19, .6), (-2.6, -10.8, 3.5), .9, 1.0), 1.8)          # sternocleidomastoid
        # ear: a tilted shell with a rim and a bowl
        e = q - np.float32((-1.5, -.8, 7.0)); c, si = math.cos(.2), math.sin(.2)
        e = np.stack([e[..., 0] * c + e[..., 2] * si, e[..., 1] + .12 * e[..., 0], -e[..., 0] * si + e[..., 2] * c], -1)
        ear = ell(e, (0, 0, 0), (1.55, 2.9, .55)); ear = smin(ear, ell(e, (.1, -2.4, .05), (.85, .8, .5)), .4)
        ear = smax(ear, -ell(e, (.25, .15, .75), (1.05, 2.15, .62)), .25)            # scapha and concha
        ear = smin(ear, cap(e, (.55, -1.0, .25), (-.35, 1.3, .3), .28), .25)         # antihelix
        ear = smin(ear, ell(e, (1.25, -.55, .1), (.5, .55, .45)), .2)                # tragus
        d = smin(d, ear, .35)
        return d
    def hair_region(s, p): return p[..., 1] - np.interp(p[..., 0], HL_X, HL_Y).astype(np.float32) - .35 * np.cos(p[..., 2] * .55) * (p[..., 0] > 4)
    def hairv(s, p):
        d = ell(p, (-1.3, 3.1, 0), (10.6, 9.5, 8.3))
        d = d + .13 * np.sin(11 * np.arctan2(p[..., 2], p[..., 0] + 3) + 1.2 * p[..., 1]) * np.clip((p[..., 1] - 1) / 4, 0, 1)
        fringe = ell(p, (6.6, 7.6, .8), (3.2, 1.9, 5.6))                            # a lock of hair swept over the forehead
        d = smin(d, fringe, 2.2)
        return smax(d, -(s.hair_region(p) + .2), .5)
    def eyes(s, p):
        ax = np.abs(p[..., 2:3]); q = np.concatenate([p[..., :2], ax], -1)
        return np.sqrt(((q - np.float32((EYE_X, EYE_Y, EYE_Z))) ** 2).sum(-1)) - EYE_R
    def body(s, p, shirt=True):
        d = ell(p, (-3.0, -26.5, 0), (11.5, 10.5, 22)); return smin(d, cap(p, (-2.8, -16.4, 0), (-3.0, -20, 0), 6.8), 1.6)
    def sdf(s, p):
        ds = [s.skin(p), s.eyes(p), s.hairv(p) if s.hair else np.full(p.shape[:-1], 9.0, np.float32), s.body(p)]
        return np.stack(ds, -1)
    # ----- the camera -----
    def draw(s, h, mats, centre, yaw=35, pitch=0, roll=0, cm=13.0, z0=0.0):
        """mats: dict skin, lip, hair, sclera, shirt (px4 material ids); centre: where the head's origin lands on screen.
        yaw 0 = profile looking left, 90 = facing the camera; pitch + = chin up"""
        y, pt, rl = map(math.radians, (yaw, pitch, roll))
        fx = np.array([-math.cos(y), 0, math.sin(y)]); fz = np.array([math.sin(y), 0, math.cos(y)]); fy = np.array([0, 1.0, 0])
        def rx(v, k, a): return v * math.cos(a) + np.cross(k, v) * math.sin(a) + k * (k @ v) * (1 - math.cos(a))
        fx, fy = rx(fx, fz, pt), rx(fy, fz, pt)
        cam = np.array([0, 0, 1.0]); fx, fy, fz = rx(fx, cam, rl), rx(fy, cam, rl), rx(fz, cam, rl)
        R = np.stack([fx, fy, fz], 0).astype(np.float32)                              # rows: head axes in (screen x, up, toward camera)
        s.R = R; s.cm = cm; s.centre = centre
        sx = (h.xx - centre[0]) / cm; su = -(h.yy - centre[1]) / cm
        H, W = sx.shape; act = np.ones(H * W, bool)
        o = np.stack([sx.ravel(), su.ravel(), np.full(H * W, 26.0)], -1).astype(np.float32)
        t = np.zeros(H * W, np.float32); hit = np.zeros(H * W, bool); kind = np.zeros(H * W, np.int8)
        for it in range(70):
            idx = np.nonzero(act)[0]
            if not len(idx): break
            ps = o[idx]; ps[:, 2] -= t[idx]; ph = ps @ R.T
            ds = s.sdf(ph); d = ds.min(-1)
            done = d < .035; hit[idx[done]] = True; kind[idx[done]] = ds[done].argmin(-1); act[idx[done]] = False
            t[idx] += np.where(done, 0, np.maximum(d * .72, .02)); act[idx[t[idx] > 60]] = False
        ps = o.copy(); ps[:, 2] -= t; P = (ps @ R.T).reshape(H, W, 3); hit = hit.reshape(H, W); kind = kind.reshape(H, W)
        z = (z0 + (26.0 - t) * cm).reshape(H, W)
        mat = np.full((H, W), -1, np.int32)
        mat[hit & (kind == 0)] = mats['skin']; mat[hit & (kind == 2)] = mats['hair']; mat[hit & (kind == 3)] = mats['shirt']
        post = []
        # ----- lips -----
        ax = np.abs(P[..., 2]); sm = s.e.get('smile', 0); op = s.e['mouth']
        my = -6.95 + sm * .35 * np.clip(ax / 2.4, 0, 1) ** 2; ly = P[..., 1] - my
        w = np.clip(1 - (ax / (2.45 + sm * .4)) ** 2, 0, 1)
        lips = hit & (kind == 0) & (P[..., 0] > 7.9 - ax * .5) & (ly < .05 + .78 * w) & (ly > -.3 - op * 1.9 - .8 * w) & (w > 0)
        inner = lips & (np.abs(ly + op * .85 + .1) < (op * 1.05 + .06) * np.sqrt(w)) & (P[..., 0] < 9.2 - .5 * (op > 0))
        mat[lips] = mats['lip']
        if op > 0:
            post.append((inner, (58, 16, 22)))
            post.append((inner & (ly > -.55 - op * .1) & (ax < 1.5), (244, 240, 232)))      # upper teeth
            post.append((inner & (ly < -op * 1.75 + .05) & (P[..., 0] > 7.6), (190, 84, 88)))   # tongue
        # ----- eyes: iris, pupil, lids -----
        eye = hit & (kind == 1)
        side = np.sign(P[..., 2]); c = np.stack([np.full_like(side, EYE_X), np.full_like(side, EYE_Y), side * EYE_Z], -1)
        n = (P - c) / EYE_R
        gy, gp = math.radians(s.e['gaze'][0]), math.radians(s.e['gaze'][1])
        g = np.array([math.cos(gp) * math.cos(gy), math.sin(gp), math.cos(gp) * math.sin(gy)], np.float32)
        dot = (n * g).sum(-1)
        el = np.degrees(np.arcsin(np.clip(n[..., 1], -1, 1))); az = np.degrees(np.arctan2(n[..., 2] * side, n[..., 0]))
        up, lo = s.e['open']; span = np.clip(1 - ((az - 6) / 62) ** 2, 0, 1)
        openm = eye & (el < up * span ** .7) & (el > -lo * span ** .7) & (span > 0)
        lid = eye & ~openm
        mat[lid] = mats['skin']; mat[openm] = mats['sclera']
        post.append((openm & (dot > math.cos(math.radians(27))), (122, 74, 34)))
        post.append((openm & (dot > math.cos(math.radians(27))) & (dot < math.cos(math.radians(22))), (58, 32, 14)))
        post.append((openm & (dot > math.cos(math.radians(11))), (12, 6, 6)))
        def grow(m, dy):
            o2 = np.zeros_like(m); o2[max(0, dy):H + min(0, dy)] = m[max(0, -dy):H - max(0, dy)]; return o2
        post.append((lid & (grow(openm, -1) | grow(openm, -2)) & (el > 0), (28, 13, 12)))      # the upper lid and lashes
        post.append((lid & grow(openm, 1) & (el < 0), (154, 80, 64)))                          # the lower lid
        s.eye_open = openm
        # ----- brows: bands of hair on the brow ridge, moved by the expression -----
        br, tl = s.e['brow'], s.e['tilt']; skinm = mat == mats['skin']
        u = (ax - 1.1) / 4.3                                                              # 0 at the inner end, 1 at the outer
        by = 2.25 + br * .9 + tl * (.55 - u) * 1.5 + .55 * np.sin(np.clip(u, 0, 1) * math.pi) * (.6 + br * .5)
        bw = .42 * np.clip(1.15 - u * .75, .2, 1)
        brow = skinm & (u > -.05) & (u < 1.0) & (np.abs(P[..., 1] - by) < bw) & (P[..., 0] > 5.2)
        mat[brow] = mats['hair']
        m = hit & (z > h.Z)
        ez = eye.copy()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): ez |= np.roll(eye, (dy, dx), (0, 1))
        h.noline |= ez & m
        h.Z[m] = z[m]; h.M[m] = mat[m]
        for mk, rgb in post: h.post.append((mk & m, rgb))
        hl = openm & m & (dot > math.cos(math.radians(27)))                                # a catch light, up and toward the light
        if hl.any():
            for sgn in (-1, 1):
                mm = hl & (side == sgn)
                if mm.any():
                    ys, xs = np.nonzero(mm); k = np.argmin(ys * 2 + xs); spot = np.zeros_like(m); spot[ys[k]:ys[k] + 2, xs[k] + 1:xs[k] + 3] = True
                    h.post.append((spot & m, (255, 255, 255)))
        s.P = P; s.hitmask = m
        return m
    def screen(s, p):
        """a head point (cm) → screen x, y, depth"""
        v = s.R.T @ np.asarray(p, np.float32); return np.array([s.centre[0] + v[0] * s.cm, s.centre[1] - v[1] * s.cm, v[2] * s.cm])
