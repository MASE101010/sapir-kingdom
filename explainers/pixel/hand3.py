# hand3.py: a human hand built from its skeleton, in centimetres, posed by joint angles and seen from any side.
# Rules, not drawing: bone lengths and joint positions follow adult hand anthropometry (hand length about 18.5 cm,
# breadth 8.5 cm, index 4.3 + 2.5 + 2.2 cm ...), every finger flexes about its own axis, the thumb reaches its
# target by inverse kinematics (FABRIK), nails sit on the dorsal side of the last phalanx, and the whole hand is
# projected orthographically into the px4 z-buffer as tapered 3D capsules, so the light, the cast shadows, the
# ink lines between the fingers and the occlusion all come from the geometry.
# Local frame: origin at the wrist, x toward the fingertips, y toward the thumb side, z out of the back of the hand.
import math
import numpy as np
from scipy.ndimage import gaussian_filter

def unit(v): v = np.asarray(v, float); return v / (np.linalg.norm(v) + 1e-9)
def rot(v, k, a):
    k = unit(k); v = np.asarray(v, float)
    return v * math.cos(a) + np.cross(k, v) * math.sin(a) + k * np.dot(k, v) * (1 - math.cos(a))

#            MCP joint (cm)        carpal end           phalanges (cm)     radii MCP PIP DIP tip   spread (deg)
FINGERS = dict(
    index=((8.9, 2.55, .15), (1.3, 1.6, 0), (4.3, 2.5, 2.2), (.98, .86, .76, .66), 4),
    middle=((9.4, .55, .30), (1.3, .5, 0), (4.8, 2.9, 2.3), (1.0, .88, .78, .68), 0),
    ring=((8.8, -1.35, .15), (1.3, -.6, 0), (4.4, 2.7, 2.3), (.94, .82, .73, .64), -4),
    pinky=((7.8, -3.0, -.15), (1.3, -1.6, 0), (3.4, 1.9, 2.0), (.80, .70, .62, .55), -9),
)
THUMB = dict(cmc=(2.0, 2.3, -1.0), lens=(4.4, 3.2, 2.7), radii=(1.30, 1.08, .96, .80))
POSES = dict(   # flexion at MCP, PIP, DIP in degrees
    pen=dict(index=(48, 52, 12), middle=(58, 62, 22), ring=(66, 76, 32), pinky=(70, 82, 36)),
    fist=dict(index=(72, 88, 40), middle=(76, 92, 42), ring=(78, 94, 44), pinky=(80, 94, 44)),
    flat=dict(index=(7, 8, 4), middle=(5, 7, 4), ring=(7, 8, 4), pinky=(9, 9, 5)),
    relaxed=dict(index=(22, 30, 14), middle=(28, 36, 16), ring=(34, 42, 18), pinky=(40, 46, 20)),
)

def fabrik(root, target, lens, hint, it=24):
    root = np.asarray(root, float); target = np.asarray(target, float); n = len(lens)
    d = unit(target - root)
    p = [root + d * sum(lens[:i]) + hint * math.sin(math.pi * i / n) * 1.2 for i in range(n + 1)]
    if np.linalg.norm(target - root) >= sum(lens) * .995: target = root + d * sum(lens) * .995
    for _ in range(it):
        p[-1] = target
        for i in range(n - 1, -1, -1): p[i] = p[i + 1] + unit(p[i] - p[i + 1]) * lens[i]
        p[0] = root
        for i in range(n): p[i + 1] = p[i] + unit(p[i + 1] - p[i]) * lens[i]
    return p

class Hand:
    def __init__(s, pose='pen', left=True, cm=12.5):
        s.cm = cm; s.left = left; s.pose_name = pose
        fl = POSES[pose]; s.f = {}
        for name, (mcp, base, lens, radii, spread) in FINGERS.items():
            ph = math.radians(spread); th = 0.0; p = [np.array(mcp, float)]; nrm = []
            for L, a, r1 in zip(lens, fl[name], radii[1:]):
                th += math.radians(a)
                d = np.array([math.cos(th) * math.cos(ph), math.cos(th) * math.sin(ph), -math.sin(th)])
                nrm.append(np.array([math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)]))
                Lc = L - (r1 if len(p) == 3 else 0)                     # the last capsule ends one radius before the tip
                p.append(p[-1] + d * Lc)
            s.f[name] = dict(p=p, r=radii, n=nrm, base=np.array(base, float))
        # ----- the thumb opposes the index tip; a held stick lies between the two pads -----
        ix = s.f['index']; tipc = ix['p'][3]; nd = ix['n'][2]
        o = unit(-nd * .80 + np.array([0, 1.0, 0]) * .60)               # from the index pad toward the thumb pad
        rs = .13                                                         # radius of a swab's stick, cm
        s.pinch = tipc + o * (ix['r'][3] + rs)
        cmc = np.array(THUMB['cmc'], float)
        if pose == 'pen':
            tt = s.pinch + o * (rs + THUMB['radii'][3]) - np.array([.35, 0, 0])
        else:
            tt = ix['p'][1] + np.array([-.6, 1.2, -1.4]) if pose == 'fist' else cmc + (np.array([5.6, 5.4, -.9]) if pose == 'flat' else np.array([6.6, 4.2, -2.6]))
        lens = list(THUMB['lens']); lens[2] -= THUMB['radii'][3]
        tp = fabrik(cmc, tt, lens, hint=np.array([.0, 1.0, -.25]))
        s.thumb = dict(p=tp, r=THUMB['radii'])
        s.thumb_n = unit(tp[3] - s.pinch) if pose == 'pen' else unit(np.array([.2, .55, .8]) if pose == 'flat' else np.array([.2, .9, .4]))
        # the stick rests in the web between thumb and index and passes through the pinch
        web = np.array(FINGERS['index'][0]) + np.array([-1.3, 1.0, .75])
        s.stick_dir = unit(s.pinch - web); s.web = web
        s.M = np.eye(3); s.T = np.zeros(3)
    # ----- where the hand is and how we look at it -----
    def view(s, elev=60, roll=0, pitch=0, yaw=0):
        """elev: screen angle of the fingers' direction (degrees above the +x axis); roll: turn about the hand's long
        axis (positive shows the thumb side); pitch: fingertips toward (+) the camera"""
        a = math.radians(elev)
        ex = np.array([math.cos(a), -math.sin(a), 0.0]); ez = np.array([0, 0, 1.0])
        ey = np.cross(ez, ex) if s.left else np.cross(ex, ez)            # left hand, back to the camera: the thumb is clockwise of the fingers
        ex2, ey2, ez2 = ex, ey, ez
        for (axis, ang) in ((ex, roll * (1 if s.left else -1)), (ey, -pitch), (ez, yaw)):
            r = math.radians(ang)
            ex2, ey2, ez2 = rot(ex2, axis, r), rot(ey2, axis, r), rot(ez2, axis, r)
        s.M = np.stack([ex2, ey2, ez2], 1) * s.cm
        return s
    def P(s, p): return s.M @ np.asarray(p, float) + s.T
    def put(s, local, screen):
        """translate so that a local point lands on a screen point (x, y, z)"""
        s.T = np.asarray(screen, float) - s.M @ np.asarray(local, float); return s
    # ----- drawing -----
    @staticmethod
    def cap(h, a, b, r0, r1):
        ax, ay, az = a; bx, by, bz = b; dx, dy = bx - ax, by - ay
        t = np.clip(((h.xx - ax) * dx + (h.yy - ay) * dy) / (dx * dx + dy * dy + 1e-6), 0, 1)
        ox, oy = h.xx - (ax + t * dx), h.yy - (ay + t * dy)
        r = r0 + (r1 - r0) * t; d2 = ox * ox + oy * oy; up = np.sqrt(np.clip(r * r - d2, 0, None))
        return d2 <= r * r, az + t * (bz - az), up, t, (ox / r, oy / r, up / r)
    def draw(s, h, skin, nail, zs=.62, z0=0.0, forearm=True, wrist_ext=18, hide=()):
        cm = s.cm; own = np.zeros(h.Z.shape, bool)
        def put(mask, zc, up, mat=skin):
            z = z0 + zs * (zc + up); m = mask & (z > h.Z); h.Z[m] = z[m]; h.M[m] = mat; own[m] = True; return m
        # ----- the body of the hand: metacarpals, thenar and hypothenar pads, fused by a small blur -----
        zb = np.full(h.Z.shape, -1e4, np.float32)
        def body(a, b, r0, r1):
            mk, zc, up, _, _ = s.cap(h, s.P(a), s.P(b), r0 * cm, r1 * cm)
            z = np.where(mk, zc + up, -1e4); np.maximum(zb, z, out=zb)
        for name, f in s.f.items():
            body(f['base'] + np.array([0, 0, -.2]), f['p'][0] + np.array([-.25, 0, -.35]), 1.25, 1.18 if name != 'pinky' else 1.0)
        cmc = s.thumb['p'][0]; tm = s.thumb['p'][1]
        body(cmc, tm, 1.55, 1.25)                                                       # thenar eminence
        body((cmc + tm) / 2 + np.array([.3, -.6, .2]), s.f['index']['p'][0] + np.array([-2.6, .2, -.6]), 1.25, 1.1)   # the web
        body(np.array([1.6, -2.3, -.5]), np.array([6.6, -3.0, -.5]), 1.35, 1.1)        # hypothenar
        body(np.array([.2, .9, -.1]), np.array([.2, -.9, -.1]), 1.75, 1.75)            # the wrist end
        bm = zb > -1e3
        if bm.any():
            w = gaussian_filter(bm.astype(np.float32), 1.6) + 1e-6
            zsm = gaussian_filter(np.where(bm, zb, 0), 1.6) / w
            for name, f in s.f.items():                                                # knuckles stand out of the back
                c = s.P(f['p'][0] + np.array([-.1, 0, .0])); rr = f['r'][0] * cm * 1.02
                d2 = (h.xx - c[0]) ** 2 + (h.yy - c[1]) ** 2
                zsm = np.maximum(zsm, np.where(d2 < rr * rr, c[2] + np.sqrt(np.clip(rr * rr - d2, 0, None)), -1e4))
            put(bm, zsm, 0)
        if forearm:
            e = math.radians(wrist_ext)
            fd = unit(np.array([-math.cos(e), 0.0, -math.sin(e)]))
            for (a, b, r0, r1, sq) in [(np.array([.6, 0, -.1]), fd * 9, 2.75, 3.3, .72), (fd * 9, fd * 30, 3.3, 4.6, .8)]:
                mk, zc, up, _, _ = s.cap(h, s.P(a), s.P(b), r0 * cm, r1 * cm)
                put(mk, zc, up * sq)
            c = s.P(np.array([-.3, -2.2, .1])); d2 = (h.xx - c[0]) ** 2 + (h.yy - c[1]) ** 2; rr = .9 * cm; put(d2 < rr * rr, c[2], np.sqrt(np.clip(rr * rr - d2, 0, None)))   # the head of the ulna
        # ----- fingers, far ones first is not needed: the z-buffer sorts them -----
        def digit(p, r, nrm, nailn, name):
            for i in range(3):
                a, b = s.P(p[i]), s.P(p[i + 1])
                mk, zc, up, t, (nx, ny, nz) = s.cap(h, a, b, r[i] * cm, r[i + 1] * cm)
                m = put(mk, zc, up)
                L = math.hypot(b[0] - a[0], b[1] - a[1]) + 1e-6
                nd = unit(s.M @ nrm[i]); facing = nx * nd[0] + ny * nd[1] + nz * nd[2]
                if i > 0:                                                              # skin folds over the knuckle
                    band = m & (np.abs(t * L - .6) < .55) & (facing > .25) & (t > 0)
                    h.Z[band] -= 1.6
                if i == 2:
                    nn = unit(s.M @ nailn); fn = nx * nn[0] + ny * nn[1] + nz * nn[2]
                    ax = unit(b - a); side = np.cross(ax, nn); sd = nx * side[0] + ny * side[1] + nz * side[2]
                    along = ((h.xx - a[0]) * (b[0] - a[0]) + (h.yy - a[1]) * (b[1] - a[1])) / L       # px from the DIP joint, unclipped
                    nm = m & (fn > .50) & (np.abs(sd) < .74) & (along > L * .38) & (along < L + r[3] * cm * .55)
                    h.M[nm] = nail; h.Z[nm] += .5
        for name, f in s.f.items():
            if name in hide: continue
            digit(f['p'], f['r'], f['n'], f['n'][2], name)
        tp = s.thumb['p']
        if 'thumb' not in hide: digit(tp, s.thumb['r'], [s.thumb_n] * 3, s.thumb_n, 'thumb')
        s.own = own
        return own
    def swab(s, h, stick_mat, cotton_mat, tip, zs=.62, z0=0.0, back=3.4):
        """the swab from behind the web to the tip (a screen point x, y, z, already in buffer depth)"""
        cm = s.cm; p0 = s.P(s.pinch); p0 = np.array([p0[0], p0[1], z0 + zs * p0[2]])
        tip = np.asarray(tip, float); d = unit(tip - p0); bk = p0 - d * back * cm
        def seg(a, b, r, mat, bump=0):
            mk, zc, up, t, _ = s.cap(h, a, b, r, r)
            z = zc + up + bump; m = mk & (z > h.Z); h.Z[m] = z[m]; h.M[m] = mat
        seg(bk, tip - d * 6, 1.5, stick_mat)
        tex = .6 * (((h.xx * 3 + h.yy * 5) % 7) == 0)
        seg(tip - d * 11, tip, 3.5, cotton_mat, tex)
        if back > 2: seg(bk - d * 9, bk + d * 2, 3.5, cotton_mat, tex)
