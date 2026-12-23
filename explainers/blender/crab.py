"""A crab for the story films (front is -y, feet on z=0, about .95 tall at scale 1): eyes on stalks with real lids, a mouth, two claws
that pinch and reach for any point in the world, six legs of two parts whose feet stay on what they stand on."""
import math
from mathutils import Vector as V, Matrix, Euler
import rig
from rig import M, ball, cyl, empty, dome, tube, mats
def stick(o, a, b, r=1):                                        # a unit rod between two points
    a, b = V(a), V(b); d = b - a; o.location = (a + b) / 2; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); o.scale = (r, r, max(d.length, .001))
def make_crab(name, main, light, scale=1, spots=True):
    m = mats(); C = M(name, main, .38, sss=.25); C2 = M(name + '2', light, .5, sss=.25); D = M(name + 'd', tuple(int(x * .74) for x in main), .45, sss=.2); c = {'scale': scale}; root = c['root'] = empty(); body = c['body'] = empty((0, 0, 0), root)
    ball((0, 0, .44), (.52, .4, .29), C, body, seg=56); ball((0, -.1, .37), (.45, .33, .2), C2, body, seg=48)
    if spots:
        for x, y, z, r in ((-.27, .06, .66, .06), (.05, .16, .71, .075), (.29, .1, .645, .05)): ball((x, y, z), (r, r, r * .45), D, body, seg=20)
    c['mouthO'] = ball((0, -.415, .36), (.085, .03, .05), m['MOUTH'], body, seg=24); c['smile'] = tube([(-.13, -.408, .395), (-.07, -.436, .35), (.07, -.436, .35), (.13, -.408, .395)], .013, m['BROW'], body)
    for s in (-1, 1): ball((s * .27, -.33, .41), (.065, .035, .045), m['BLUSH'], body, seg=20)
    c['eyes'], c['lidsU'], c['lidsL'], c['brows'], c['tears'], c['stalk'], c['ec'] = [], [], [], [], [], [], []
    for s in (-1, 1):
        c['stalk'].append(cyl((s * .16, -.17, .72), .055, .3, C, body)); ec = empty((s * .185, -.2, .92), body); ec.rotation_euler = (0, 0, s * .12); c['ec'].append(ec); e = empty((0, 0, 0), ec); ball((0, 0, 0), .16, m['WHITE'], e, seg=48)
        ball((0, -.126, 0), (.096, .032, .096), m['IRIS'], e, seg=32); ball((0, -.143, 0), (.062, .018, .062), m['PUPIL'], e, seg=32); ball((s * -.03 + .012, -.156, .042), (.024, .01, .024), m['GLINT'], e, seg=12); ball((.03, -.156, -.036), (.012, .007, .012), m['GLINT'], e, seg=10)
        c['eyes'].append(e); c['lidsU'].append(dome(.173, C, ec)); c['lidsL'].append(dome(.171, C, ec, bottom=True)); c['brows'].append(ball((0, -.13, .225), (.09, .035, .024), D, ec, seg=16)); c['tears'].append(ball((0, 0, 0), .035, m['TEAR'], body, seg=14))
    c['claws'] = []; c['arms'] = []; c['legs'] = []
    for s in (-1, 1):
        k = empty((0, 0, 0), root); ball((0, 0, .1), (.17, .125, .17), C, k, seg=32); ball((-.085 * s, 0, .3), (.075, .085, .17), C, k, rot=(0, -.16 * s, 0), seg=28); p = empty((.075 * s, 0, .19), k); ball((.0, 0, .13), (.06, .07, .16), D, p, rot=(0, .1 * s, 0), seg=28); ball((0, -.09, .1), (.1, .06, .09), C2, k, seg=20); c['claws'].append((k, p))
        c['arms'].append((cyl((0, 0, 0), .07, 1, D, root, v=20), cyl((0, 0, 0), .06, 1, D, root, v=20), ball((0, 0, 0), .078, C, root, seg=20)))
        for i in range(3): c['legs'].append((s, i, cyl((0, 0, 0), .046, 1, C, root, v=16), cyl((0, 0, 0), .032, 1, D, root, v=16), ball((0, 0, 0), .05, C, root, seg=16), ball((0, 0, 0), .034, D, root, seg=12)))
    return c
REC = [None]; SMOOTH = {}                                       # story films blend each claw over a fifth of a second, so it never snaps from one hold to the next
def smooth(run, t, span=.17, n=7):
    REC[0] = {}; ws = [math.cos((k / (n - 1) - .5) * math.pi * .92) for k in range(n)]
    for k in range(n): run(t + (k / (n - 1) - .5) * 2 * span)
    got = REC[0]; REC[0] = None; SMOOTH.clear()
    for key, v in got.items():
        w = ws[-len(v):] if len(v) < n else ws; q = sum(w); wr = sum((a * b for (a, _), b in zip(v, w)), V((0, 0, 0))) / q; d = sum((a * b for (_, a), b in zip(v, w)), V((0, 0, 0))); SMOOTH[key] = (wr, d.normalized())
def hide(c): c['root'].scale = (0, 0, 0)
def pose_crab(c, t, pos=(0, 0, 0), yaw=0, roll=0, pitch=0, look=(0, 0), lid=0, low=0, brow=0, mouth=0, sad=0, claws=(None, None), pinch=(.25, .25), step=0, dist=0, tear=0, squash=0, blink=True, hang=0, ph=0, grow=1):
    """claws: a point in the world, or ('l', x, y, z) in the crab's own space, or None (resting). pinch 0 closed .. 1 open. step: how much it walks, dist: how far it went (sideways)."""
    r = c['root']; s_ = c['scale'] * grow; r.location = pos; r.rotation_euler = (pitch, roll, yaw); r.scale = (s_ * (1 + .1 * squash), s_ * (1 + .1 * squash), s_ * (1 - .16 * squash)); mw = Matrix.LocRotScale(V(pos), Euler((pitch, roll, yaw)), V(r.scale)); inv = mw.inverted()
    b = math.sin(t * 2.1 + ph) * .012; q = dist * 7 / s_; bob = abs(math.sin(q)) * .035 * step; c['body'].location = (0, 0, b + bob - .1 * hang); c['body'].rotation_euler = (0, math.sin(q) * .05 * step, 0)
    bt = ((t * .29 + .31 * ph + .2) % 1) / .29 - 3.1; bl = max(0, 1 - abs(bt) / .11) if blink else 0; bl = bl * bl * (3 - 2 * bl); close = max(lid, bl)
    for i, e in enumerate(c['eyes']):
        sd = -1 if i == 0 else 1; e.rotation_euler = (-look[1] * .5, 0, -look[0] * .5); c['lidsU'][i].rotation_euler = (math.radians(-62 + 156 * close), 0, 0); c['lidsL'][i].rotation_euler = (math.radians(64 - 64 * max(low, close * .5)), 0, 0)
        tilt = math.sin(t * 1.6 + i + ph) * .03; c['ec'][i].location = (sd * .185 + look[0] * .03, -.2, .92 - lid * .05 + look[1] * .02); c['ec'][i].rotation_euler = (0, tilt, sd * .12); stick(c['stalk'][i], (sd * .15, -.13, .6), c['ec'][i].location, 1); c['brows'][i].rotation_euler = (0, sd * brow * .55, 0); c['brows'][i].location = (0, -.14, .225 + (.02 if brow > 0 else 0) - lid * .03)
        u = (t * .8 + i * .5) % 1; k = (1 - u * .4) if tear else 0; c['tears'][i].location = (sd * .2, -.36, .78 - u * .4); c['tears'][i].scale = (k, k, k * 1.4)
    mo = max(.0, mouth); c['mouthO'].scale = (.085 * (1 + .25 * mo), .03, .012 + .075 * mo) if mo > .06 else (0, 0, 0); c['smile'].scale = (0, 0, 0) if mo > .06 else (1, 1, 1 - 1.9 * sad); c['smile'].location = (0, 0, .74 * sad if sad else 0)
    for i, (k, p) in enumerate(c['claws']):
        sd = -1 if i == 0 else 1; sh = V((sd * .4, -.1, .47 + b + bob)); g = claws[i]
        if g is None: g = V((sd * (.68 + .02 * math.sin(t * 1.9 + ph + i)), -.33, .42 + .03 * math.sin(t * 2.3 + ph + i * 2))); d = V((sd * .12, -.35, 1))
        elif g[0] == 'l': g = V(g[1:]); d = (g - sh).normalized() * .8 + V((0, -.12, .5))
        else: g = inv @ V(g); d = (g - sh).normalized() + V((0, 0, .12))
        d.normalize(); wr = g - d * (.3 if claws[i] is not None else 0)
        if REC[0] is not None: REC[0].setdefault((id(c), i), []).append((wr.copy(), d.copy())); continue
        if (id(c), i) in SMOOTH: wr, d = SMOOTH[(id(c), i)]
        mid = (sh + wr) / 2 + V((sd * .12, -.06, -.1)) * (1 if (wr - sh).length < .8 else .3); stick(c['arms'][i][0], sh, mid); stick(c['arms'][i][1], mid, wr); c['arms'][i][2].location = mid
        k.location = wr; k.rotation_mode = 'QUATERNION'; k.rotation_quaternion = d.to_track_quat('Z', 'Y'); p.rotation_euler = (0, sd * (.05 + .75 * pinch[i]), 0)
        k.rotation_quaternion = k.rotation_quaternion @ Euler((0, 0, math.pi if False else 0)).to_quaternion()
    for sd, i, a1, a2, kn, ft in c['legs']:
        p = q + (i * 2.1 + (0 if sd > 0 else math.pi)); y = (-.12 + .16 * i); hip = V((sd * .36, y, .36 + b)); lift = max(0, math.sin(p)) * .1 * step; sw = math.cos(p) * .09 * step
        foot = V((sd * (.68 - .05 * i) + sw, y * 1.7 + .02, lift)); knee = V((sd * (.62 - .04 * i) + sw * .5, y * 1.4, .4 + lift * .8))
        if hang: w = math.sin(t * 9 + i * 1.7 + sd) * .07 * hang; foot = foot.lerp(V((sd * (.5 - .04 * i) + w, y * 1.6, -.02 + w)), hang); knee = knee.lerp(V((sd * .58, y * 1.4, .25)), hang)
        stick(a1, hip, knee); stick(a2, knee, foot); kn.location = knee; ft.location = foot
