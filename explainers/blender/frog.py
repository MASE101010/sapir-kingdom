"""The frogs of 9008, and the animals of the forest who shout at them (front is -y, feet on z=0). A frog stands about 1.45 tall at scale 1: a head with
eyes on top and real lids, a wide mouth, round ear discs on the sides of the head, four rubber limbs whose hands and feet go to any point in the world."""
import math
from mathutils import Vector as V, Matrix, Euler
from rig import M, ball, cone, cyl, box, empty, dome, tube, torus, mats
from crab import stick, REC, SMOOTH, hide
from donkey import eye, set_eye, blink
def hand(mat, tip, parent, r, foot=False):                         # a pad with long fingers that end in balls (pointing along -y, palm down)
    h = empty((0, 0, 0), parent); ball((0, 0, 0), (r, r * (1.15 if foot else .9), r * .62), mat, h, seg=24)
    for a in (-.62, 0, .62): L = r * (2.3 if foot else 1.7); x, y = math.sin(a) * L, -math.cos(a) * L; tube([(0, 0, 0), (x * .5, y * .5, r * .12), (x, y, 0)], r * .27, mat, h); ball((x, y, 0), (r * .42, r * .42, r * .32), tip, h, seg=16)
    return h
def make_frog(name, main, light, dark, scale=1, scarf=None):
    m = mats(); c = {'scale': scale}; G = M(name, main, .42, sss=.25); B = M(name + 'b', light, .55, sss=.3); D = M(name + 'd', dark, .5, sss=.2); root = c['root'] = empty(); b = c['body'] = empty((0, 0, 0), root)
    ball((0, 0, .5), (.34, .29, .4), G, b, seg=48); ball((0, -.06, .47), (.29, .26, .35), B, b, seg=48)
    h = c['head'] = empty((0, -.02, .86), b); ball((0, 0, .16), (.47, .37, .28), G, h, seg=56); ball((0, -.045, .07), (.44, .35, .215), B, h, seg=56)
    for s in (-1, 1):
        ball((s * .45, .06, .18), (.055, .13, .13), D, h, rot=(0, 0, -s * .12), seg=28); ball((s * .49, .06, .18), (.032, .08, .08), B, h, seg=20)           # the ears: round discs
        ball((s * .06, -.352, .235), (.014, .012, .012), D, h, seg=10); ball((s * .31, -.27, .1), (.07, .04, .045), m['BLUSH'], h, seg=18)
    for x, y, z, r in ((-.16, .16, .4, .07), (.12, .22, .37, .055), (.0, .1, .435, .045)): ball((x, y, z), (r, r, r * .35), D, h, rot=(-.4, 0, 0), seg=18)
    c['smile'] = tube([(-.3, -.262, .1), (-.18, -.372, .035), (0, -.412, .012), (.18, -.372, .035), (.3, -.262, .1)], .014, m['BROW'], h)
    j = c['jaw'] = empty((0, -.3, .05), h); ball((0, 0, 0), (.2, .1, .1), m['MOUTH'], j, seg=36); ball((0, -.055, -.05), (.12, .065, .04), m['TONGUE'], j, seg=24)
    c['eyes'] = [eye(h, (s * .23, -.09, .42), .172, G, s * .16, D) for s in (-1, 1)]; [setattr(e['b'], 'scale', (.1, .03, .026)) for e in c['eyes']]; c['tears'] = [ball((0, 0, 0), .04, m['TEAR'], h, seg=14) for _ in range(2)]
    if scarf:
        K = M(name + 's', scarf, .9, sheen=1); torus((0, -.01, .84), .235, .066, K, b, scale=(1.05, 1, 1)); c['tailk'] = empty((.1, .2, .84), b); c['tail'] = [ball((0, 0, 0), (.08, .05, .06), K, c['tailk'], seg=16) for _ in range(9)]
    c['limb'] = [(cyl((0, 0, 0), .07, 1, G, root, v=20), cyl((0, 0, 0), .058, 1, G, root, v=20), ball((0, 0, 0), .072, G, root, seg=18), hand(G, D, root, .085)) for _ in (0, 1)] + [(cyl((0, 0, 0), .1, 1, G, root, v=20), cyl((0, 0, 0), .07, 1, G, root, v=20), ball((0, 0, 0), .1, G, root, seg=20), hand(G, D, root, .1, True)) for _ in (0, 1)]
    return c
def pose_frog(c, t, pos=(0, 0, 0), yaw=0, pitch=0, roll=0, look=(0, 0), lid=.08, low=0, brow=0, mouth=0, sad=0, head=(0, 0, 0), hands=(None, None), feet=(None, None), grip=None, squash=0, wind=0, step=0, dist=0, tear=0, shake=0, ph=0, blinks=True, grow=1, aim=None):
    """hands, feet: a point in the world, ('l', x, y, z) in her own space, or None. grip: the way fingers point out of the wall (world), when she climbs. head: turn, nod, tilt. aim: a point (her own space, right side) both hands point at."""
    r = c['root']; s = c['scale'] * grow; r.location = pos; r.rotation_euler = (pitch, roll, yaw); r.scale = (s * (1 + .12 * squash), s * (1 + .12 * squash), s * (1 - .18 * squash)); mw = Matrix.LocRotScale(V(pos), Euler((pitch, roll, yaw)), V(r.scale)); inv = mw.inverted(); b = c['body']
    q = dist * 6 / s; b.location = (math.sin(t * 38) * .02 * shake, 0, math.sin(t * 2.1 + ph) * .01 + abs(math.sin(q)) * .06 * step); b.rotation_euler = (0, math.sin(q) * .06 * step, 0); c['head'].rotation_euler = (head[1], head[2], head[0]); close = max(lid, blink(t, ph) if blinks else 0)
    for i, e in enumerate(c['eyes']): sd = -1 if i == 0 else 1; set_eye(e, sd, look, close, low, brow); e['b'].location = (0, -.155, .125 + .03 * max(0, brow) - .1 * close)
    mo = max(0, mouth); c['jaw'].scale = (.55 + .45 * min(1, mo * 1.6), 1, .12 + 1.05 * mo) if mo > .06 else (0, 0, 0); c['jaw'].location = (0, -.3, .055 - .05 * mo); c['smile'].scale = (0, 0, 0) if mo > .06 else (1, 1, 1 - 1.75 * sad); c['smile'].location = (0, 0, .11 * sad)
    for i, o in enumerate(c['tears']): u = (t * .8 + i * .5) % 1; k = (1 - u * .4) * tear; o.location = ((-1 if i == 0 else 1) * (.27 + .03 * u), -.36, .3 - u * .34); o.scale = (.036 * k, .03 * k, .05 * k)
    if 'tail' in c:
        for i, o in enumerate(c['tail']): u = (i + .5) / 9; o.location = (.05 * math.sin(t * 3 - i) + wind * u * .62, .05 + .05 * u, -.4 * u * (1 - .85 * wind) + wind * .07 * math.sin(t * 13 - i * 1.3)); o.rotation_euler = (0, .3 * math.sin(t * 3 - i), 0)
    bl = V(b.location)
    for i, (a1, a2, el, pw) in enumerate(c['limb']):
        sd = -1 if i % 2 == 0 else 1; arm = i < 2; so = (V((sd * .27, -.05, .72)) if arm else V((sd * .24, .02, .27))) + bl; g = hands[i] if arm else feet[i - 2]; free = g is None
        if free:
            p = q + (0 if sd > 0 else math.pi); g = V((sd * .47 + .01 * math.sin(t * 2 + i), -.16 + .12 * math.sin(p) * step, .36)) if arm else V((sd * .3, -.1 - .17 * math.cos(p) * step, .055 + max(0, math.sin(p)) * .16 * step))
        else: g = V(g[1:]) if g[0] == 'l' else inv @ V(g)
        key = (id(c), i)
        if REC[0] is not None: REC[0].setdefault(key, []).append((g.copy(), V((0, 0, 1)))); continue
        if key in SMOOTH: g = SMOOTH[key][0]
        gap = (g - so).length; mid = (so + g) / 2 + (V((sd * .2, .0, -.36)) if arm and aim else V((sd * .16, .05, -.08)) if arm else V((sd * .22, -.12, .1))) * max(.15, 1 - gap * .8); stick(a1, so, mid); stick(a2, mid, g); el.location = mid; pw.location = g; pw.rotation_mode = 'QUATERNION'
        if grip is not None and not (free or (hands[i] if arm else feet[i - 2])[0] == 'l'):                 # on the wall: palms to it, fingers up
            n = (inv.to_3x3() @ V(grip)).normalized(); up = (inv.to_3x3() @ V((0, 0, 1))).normalized(); y = -(up if arm else (up * .75 + n.cross(up) * (.6 * sd)).normalized()); y = (y - n * y.dot(n)).normalized(); x = y.cross(n); pw.rotation_quaternion = Matrix((x, y, n)).transposed().to_quaternion()
        elif arm and aim: d = (V((sd * aim[0], aim[1], aim[2])) - g).normalized(); pw.rotation_quaternion = (-d).to_track_quat('Y', 'Z')
        elif arm: d = (g - mid).normalized(); pw.rotation_quaternion = (-d).to_track_quat('Y', 'Z')
        else: pw.rotation_quaternion = Euler((0, 0, sd * .3)).to_quaternion()
# ------------------------------------------------------------------ the crowd: one round body, five kinds
def make_critter(kind, main, light, dark, scale=1):
    m = mats(); c = {'scale': scale, 'kind': kind}; G = M(kind, main, .85, sss=.12, sheen=.8); B = M(kind + 'b', light, .85, sss=.2, sheen=.6); D = M(kind + 'd', dark, .8, sheen=.4); root = c['root'] = empty(); b = c['body'] = empty((0, 0, 0), root)
    ball((0, 0, .5), (.42, .37, .46), G, b, seg=48); ball((0, -.09, .46), (.33, .31, .38), B, b, seg=40); [ball((s * .2, -.1, .08), (.17, .24, .1), D if kind == 'owl' else G, root, seg=24) for s in (-1, 1)]
    h = c['head'] = empty((0, -.03, .96), b); ball((0, 0, .18), (.44, .4, .38), G, h, seg=56); c['ears'] = []
    if kind == 'owl':
        [ball((s * .17, -.24, .2), (.23, .17, .24), B, h, seg=32) for s in (-1, 1)]; cone((0, -.45, .1), .075, .17, m['BEAK'], h, rot=(math.radians(110), 0, 0)); [cone((s * .27, .0, .54), .1, .26, D, h, rot=(0, s * .5, 0)) for s in (-1, 1)]
    else:
        ball((0, -.3, .06), (.2 if kind != 'fox' else .16, .19 if kind != 'fox' else .27, .15), B, h, seg=36); ball((0, -.48 if kind != 'fox' else -.56, .12), (.06, .045, .045), M(kind + 'n', (60, 38, 44), .3), h, seg=18)
    for s in (-1, 1):
        if kind == 'rabbit': e = empty((s * .17, .05, .48), h); ball((0, 0, .32), (.11, .07, .37), G, e, seg=28); ball((0, -.04, .31), (.065, .045, .28), M('rabp%d' % s, (248, 178, 182), .85, sss=.3), e, seg=24)
        elif kind == 'mouse': e = empty((s * .34, .06, .44), h); ball((0, 0, .08), (.22, .07, .22), G, e, seg=32); ball((0, -.04, .08), (.155, .05, .155), M('moup%d' % s, (248, 178, 182), .85, sss=.3), e, seg=28)
        elif kind == 'fox': e = empty((s * .26, .04, .44), h); cone((0, 0, .14), .16, .4, G, e, scale=(1, .55, 1)); cone((0, -.045, .12), .1, .28, D, e, scale=(1, .5, 1))
        elif kind == 'hedgehog': e = empty((s * .33, -.04, .42), h); ball((0, 0, 0), (.1, .06, .1), B, e, seg=20)
        else: e = empty((s * .3, 0, .4), h)
        c['ears'].append(e); ball((s * .3, -.28, .08), (.07, .045, .045), m['BLUSH'], h, seg=16)
    if kind == 'hedgehog':
        for i in range(70):
            a = i * 2.39996; z = 1 - (i + .5) / 70 * 1.75; r_ = math.sqrt(max(0, 1 - z * z)); x, y = r_ * math.cos(a), r_ * math.sin(a)
            if y < .02 and z < .86: continue
            n = V((x, y, z)); q = V((0, .02, .2)) + V((x * .42, y * .39, z * .38)); o = cone(q + n * .09, .062, .26, D, h, v=8); o.rotation_euler = (n + V((0, .3, 0))).to_track_quat('Z', 'Y').to_euler(); q2 = V((0, .05, .52)) + V((x * .4, y * .36, z * .44))
            if y > .15 and z < .7: o = cone(q2 + n * .08, .065, .27, D, b, v=8); o.rotation_euler = (n + V((0, .2, -.2))).to_track_quat('Z', 'Y').to_euler()
    if kind == 'fox': ball((.12, .42, .42), (.16, .34, .19), G, b, rot=(.7, 0, -.3), seg=28); ball((.2, .68, .66), (.12, .16, .13), B, b, rot=(.7, 0, -.3), seg=24)
    if kind == 'rabbit': ball((0, .38, .34), .12, B, b, seg=24); [box((s * .035, -.475, -.045), (.06, .02, .08), m['WHITE'], h, bevel=.012) for s in (-1, 1)]
    c['mouthO'] = ball((0, -.43, -.03), (.09, .05, .07), m['MOUTH'], h, seg=24); c['smile'] = tube([(-.12, -.43, .0), (-.06, -.475, -.045), (.06, -.475, -.045), (.12, -.43, .0)], .012, m['BROW'], h); bw = M(kind + 'w', tuple(int(x * .55) for x in main), .8)
    c['eyes'] = [eye(h, (s * .17, -.29, .25), .13 if kind != 'owl' else .15, G, s * .2, bw) for s in (-1, 1)]; W = D if kind == 'owl' else G
    c['arms'] = [(cyl((0, 0, 0), .085, 1, W, root, v=20), cyl((0, 0, 0), .075, 1, W, root, v=20), ball((0, 0, 0), .09, W, root, seg=18), ball((0, 0, 0), (.11, .1, .11), D if kind == 'fox' else W, root, seg=24)) for _ in (0, 1)]; return c
def pose_critter(c, t, pos=(0, 0, 0), yaw=0, pitch=0, look=(0, 0), lid=.08, low=0, brow=0, mouth=0, sad=0, head=(0, 0, 0), hands=(None, None), squash=0, hop=0, ph=0):
    r = c['root']; s = c['scale']; p = V(pos) + V((0, 0, hop)); r.location = p; r.rotation_euler = (0, 0, yaw); r.scale = (s * (1 + .1 * squash), s * (1 + .1 * squash), s * (1 - .16 * squash)); inv = Matrix.LocRotScale(p, Euler((0, 0, yaw)), V(r.scale)).inverted(); b = c['body']; b.rotation_euler = (pitch, 0, 0); b.location = (0, 0, math.sin(t * 2 + ph) * .012); R = Euler((pitch, 0, 0)).to_matrix()
    c['head'].rotation_euler = (head[1], head[2], head[0]); close = max(lid, blink(t, ph))
    for i, e in enumerate(c['eyes']): set_eye(e, -1 if i == 0 else 1, look, close, low, brow)
    for i, e in enumerate(c['ears']): sd = -1 if i == 0 else 1; e.rotation_euler = (-.1 * mouth + .06 * math.sin(t * 5 + i), sd * (.14 + .1 * mouth + .5 * sad * (c['kind'] == 'rabbit')) + .04 * math.sin(t * 2.4 + i * 2 + ph), 0)
    owl = c['kind'] == 'owl'; c['mouthO'].scale = (.09 * (1 + .3 * mouth), .05, .012 + .1 * mouth) if mouth > .06 else (0, 0, 0); c['mouthO'].location = (0, -.4 if owl else -.43, -.03 - .04 * mouth); c['smile'].scale = (0, 0, 0) if mouth > .06 or owl else (1, 1, 1 - 1.9 * sad); c['smile'].location = (0, 0, -.05 * sad)
    for i, (a1, a2, el, pw) in enumerate(c['arms']):
        sd = -1 if i == 0 else 1; so = R @ V((sd * .34, -.04, .72)) + V(b.location); g = hands[i]; g = V((sd * .5, -.14, .36 + .015 * math.sin(t * 2 + ph + i))) if g is None else V(g[1:]) if g[0] == 'l' else inv @ V(g); key = (id(c), i)
        if REC[0] is not None: REC[0].setdefault(key, []).append((g.copy(), V((0, 0, 1)))); continue
        if key in SMOOTH: g = SMOOTH[key][0]
        mid = (so + g) / 2 + V((sd * .12, .04, -.08)) * max(.2, 1 - (g - so).length * .7); stick(a1, so, mid); stick(a2, mid, g); el.location = mid; pw.location = g
