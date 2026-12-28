"""The eagle of 9009, small and grown (front is -y, feet on z=0). The grown one has real wings: every feather is its own blade, laid out on an arm of three bones, and goes by itself
from the folded wing to the open one. wing: 0 folded, 1 open to the end. In the air (pitch about 1.35) the body lies flat and the wings with it. The eaglet is a ball of down."""
import math, random
import numpy as np
import bpy
from mathutils import Vector as V, Matrix, Euler
import rig
from rig import M, ball, cone, cyl, empty, tube, torus, mats, add
from crab import stick, hide
from donkey import eye, set_eye, blink
clamp = lambda x, a=0, b=1: max(a, min(b, x)); lerp = lambda a, b, k: a + (b - a) * k; ease = lambda k: k * k * (3 - 2 * k)
MESH = {}
def blade_mesh(mat):                                               # a feather one long (+y), one wide, with a round tip and a soft ridge
    if mat.name in MESH: return MESH[mat.name]
    n, m = 14, 4; vs, fs = [], []
    for sgn in (1, -1):
        for i in range(n + 1):
            v = i / n; w = .5 * (min(1, .42 + v * 1.6) if v < .4 else 1) * (1 if v < .72 else math.sqrt(max(0, 1 - ((v - .72) / .28) ** 2)))
            for j in range(-m, m + 1): x = j / m; vs.append((x * w, v, sgn * .5 * (1 - x * x) ** .8 * (1 - .75 * v) - .9 * v * v * .5))
    k = 2 * m + 1; off = (n + 1) * k
    for i in range(n):
        for j in range(k - 1): a = i * k + j; fs.append((a, a + 1, a + k + 1, a + k)); b = off + a; fs.append((b + k, b + k + 1, b + 1, b))
    me = bpy.data.meshes.new('blade'); me.from_pydata(vs, [], fs); me.update()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(mat); MESH[mat.name] = me; return me
def blade(mat, parent): o = bpy.data.objects.new('blade', blade_mesh(mat)); bpy.context.scene.collection.objects.link(o); return add(o, parent)
def lay(o, p, d, n, w, l, th=.05):
    y = V(d).normalized(); x = y.cross(V(n)).normalized(); z = x.cross(y); o.matrix_basis = Matrix(((x.x * w, y.x * l, z.x * th, p[0]), (x.y * w, y.y * l, z.y * th, p[1]), (x.z * w, y.z * l, z.z * th, p[2]), (0, 0, 0, 1)))
def hook(parent, mat, mat2, s=1):                                    # the hooked beak: an upper part that bends down at its end, and a lower one on a hinge
    N = 34
    for i in range(N): u = i / (N - 1); r = lerp(.112, .016, u ** 1.25); a = u * 1.45; ball((0, (-.24 - .21 * math.sin(a)) * s, (-.05 - .15 * (1 - math.cos(a)) * 1.25) * s), (r * .92 * s, r * 1.15 * s, r * s), mat, parent, seg=22)
    ball((0, -.24 * s, -.03 * s), (.125 * s, .09 * s, .1 * s), mat2, parent, seg=24); [ball((q * .058 * s, -.315 * s, .012 * s), (.016 * s, .02 * s, .011 * s), M('nst', (90, 58, 20), .7), parent, seg=8) for q in (-1, 1)]
    j = empty((0, -.2 * s, -.115 * s), parent); [ball((0, -.03 * s - .028 * i * s, -.012 * s), ((.075 - .009 * i) * s, .05 * s, (.032 - .003 * i) * s), mat2, j, seg=18) for i in range(6)]; ball((0, -.05 * s, .012 * s), (.05 * s, .09 * s, .018 * s), mats()['MOUTH'], j, seg=16); return j
def down(name, parent, ctr, rad, col, n, L, keep, r=.0017, seed=1):                   # down: thousands of soft hairs that lie a little on the body
    g = np.random.default_rng(seed); d = g.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; d = d[keep(d)]; n = len(d); P0 = np.array(ctr) + d * np.array(rad) * .985; cl = np.stack([np.sin(d[:, 0] * 17 + d[:, 2] * 13), np.sin(d[:, 1] * 19 + d[:, 0] * 7), np.sin(d[:, 2] * 15 + d[:, 1] * 11)], 1); dr = d * .55 + np.array((0, .28, -.62)) + cl * .42 + g.normal(0, .18, (n, 3)); dr /= np.linalg.norm(dr, axis=1)[:, None]; l = L * g.uniform(.65, 1.25, n)[:, None]
    P = np.stack([P0 + (d * .75 + dr * .25) * l * u + dr * l * .55 * u * u for u in (0, .33, .66, 1)], 1); cu = bpy.data.hair_curves.new(name); cu.add_curves([4] * n); cu.attributes['position'].data.foreach_set('vector', P.astype(np.float32).ravel()); a = cu.attributes.get('radius') or cu.attributes.new('radius', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.tile(np.array([1, .9, .6, .15], np.float32) * r, n)); o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(M(name + 'm', col, .9, sheen=.4)); return add(o, parent)
def foot(parent, mat, claw, s=1):
    for a in (-.55, 0, .55, math.pi): L = .13 if a < 3 else .08; ball((math.sin(a) * L * .55 * s, -math.cos(a) * L * .6 * s, .025 * s), (.032 * s, L * .62 * s, .028 * s), mat, parent, rot=(0, 0, a), seg=14); ball((math.sin(a) * L * 1.12 * s, -math.cos(a) * L * 1.15 * s, .018 * s), (.018 * s, .035 * s, .02 * s), claw, parent, rot=(0, 0, a), seg=10)
def scarf(parent, z, R, r, mat, y=0): e = empty((0, y, z), parent); torus((0, 0, 0), R, r, mat, e, scale=(1, .95, 1)); return e
WR, TIP = (1.15, -.12), (1.52, -.02)
def make_eagle(name='eg', main=(122, 76, 46), dark=(70, 44, 32), light=(166, 112, 70), white=(252, 248, 240), scale=1.25, sc=(52, 120, 224), iris=(236, 160, 30)):
    m = mats(); c = {'scale': scale, 'scarf': None}; G = M(name + 'g', main, .82, sss=.1, sheen=.5); D = M(name + 'd', dark, .75, sheen=.35); K = M(name + 'l', light, .82, sss=.1, sheen=.5); W = M(name + 'w', white, .85, sss=.2, sheen=.6); BK = M(name + 'b', (255, 188, 36), .35, sss=.2); BK2 = M(name + 'b2', (246, 160, 22), .4, sss=.2); CL = M(name + 'c', (48, 40, 44), .35)
    r = c['root'] = empty(); b = c['body'] = empty((0, 0, .56), r); rnd = random.Random(5)
    ball((0, .03, .14), (.335, .335, .50), G, b, seg=56); ball((0, -.02, .36), (.40, .37, .34), G, b, seg=48); ball((0, .12, -.18), (.27, .3, .24), G, b, seg=36)
    for row in range(8):                                             # the breast: rows of small feathers, darker and lighter
        z = .52 - row * .098; R_ = lerp(.395, .25, max(0, (.30 - z) / .60) ** 1.15); n_ = 11
        for i in range(n_): a = (i - (n_ - 1) / 2 + (.5 if row % 2 else 0)) * .205; o = blade(K if (row * 2 + i) % 5 else G, b); lay(o, (math.sin(a) * R_ * 1.0, -math.cos(a) * R_ * .955 - .012 + .02 * (row > 4), z), (math.sin(a) * -.10, math.cos(a) * .08 * (1 if z < .3 else -1), -1), (math.sin(a), -math.cos(a), .10), .115, .175, .05)
    c['tail'] = [blade(W, b) for _ in range(7)]
    c['legs'] = []
    for s in (-1, 1): g = empty((s * .17, .02, -.18), b); ball((0, .0, -.06), (.135, .15, .2), G, g, seg=28); [lay(blade(K if i % 2 else G, g), (math.sin(q) * .1, -math.cos(q) * .11, -.06), (math.sin(q) * .1, -math.cos(q) * .1, -1), (math.sin(q), -math.cos(q), 0), .13, .19) for i, q in enumerate((-1.2, -.4, .4, 1.2))]; cyl((0, 0, -.28), .042, .2, BK, g, v=20); f = empty((0, 0, -.38), g); foot(f, BK, CL, 1.35); c['legs'].append((g, f))
    h = c['head'] = empty((0, -.05, .80), b); ball((0, 0, .06), (.315, .32, .305), W, h, seg=56); ball((0, .03, -.12), (.27, .27, .22), W, h, seg=40)
    for i in range(18): a = i / 18 * math.tau; o = blade(W, h); lay(o, (math.sin(a) * .225, -math.cos(a) * .225 + .03, -.10), (math.sin(a) * .55, -math.cos(a) * .55, -1), (math.sin(a), -math.cos(a), .45), .17, .27 + .04 * (i % 2), .06)
    for i, (x, y, z, L) in enumerate(((0, .10, .345, .26), (-.09, .13, .32, .22), (.09, .13, .32, .22), (-.05, .24, .24, .24), (.06, .24, .23, .24), (0, .30, .12, .24))): lay(blade(W, h), (x, y, z), (x * 1.4, 1, .28 - .16 * i * .5), (0, -.25, 1), .13, L, .07)
    old = m['IRIS']; m['IRIS'] = M(name + 'ir', iris, .25, emit=.06); c['eyes'] = [eye(h, (s * .148, -.225, .10), .118, W, s * .30, D) for s in (-1, 1)]; m['IRIS'] = old
    for q in c['eyes']: q['b'].scale = (.115, .05, .032)
    c['jaw'] = hook(h, BK, BK2, 1.12); [ball((s * .235, -.2, -.06), (.05, .03, .035), m['BLUSH'], h, seg=16) for s in (-1, 1)]; c['tears'] = [ball((0, 0, 0), .03, m['TEAR'], h, seg=12) for _ in (0, 1)]
    if sc: S = M(name + 's', sc, .9, sheen=1); c['scarf'] = scarf(b, .685, .265, .062, S, -.03); c['fl'] = [ball((0, 0, 0), (.075, .05, .055), S, b, seg=14) for _ in range(9)]
    c['wings'] = []
    for s in (-1, 1):
        w = {'s': s, 'f': [], 'arm': [ball((0, 0, 0), 1, G, b, seg=20) for _ in range(4)] + [cyl((0, 0, 0), 1, 1, G, b, v=18) for _ in range(3)]}
        def put(mat, u, wd, a, L, wid, hand, off, f, fl): w['f'].append(dict(o=blade(mat, b), u=u, w=wd, a=a, L=L, wid=wid, hand=hand, off=off, f=f, fl=fl))
        for i in range(9): f = i / 8; put(D if i % 2 else M(name + 'd2', tuple(int(x * 1.16) for x in dark), .75, sheen=.35), lerp(.05, 1.08, f), lerp(.02, -.10, f), lerp(.02, .30, f), lerp(.66, .80, f), .215, 0, -.012 * (i % 2), f * .55, .62)
        for i in range(8): f = i / 7; put(D if i % 2 else MESHM(name, dark), lerp(WR[0], TIP[0], f), lerp(WR[1], TIP[1], f), lerp(.42, 1.46, f), lerp(.90, 1.12, math.sin(f * 2.2)), .185, 1, -.012 * (i % 2), .55 + f * .45, .68)
        for i in range(15): f = i / 14; hd = f > .74; g = (f - .74) / .26; put(G, lerp(.02, WR[0], f / .74) if not hd else lerp(WR[0], TIP[0], g), lerp(0, WR[1], f / .74) if not hd else lerp(WR[1], TIP[1], g), lerp(.0, .36, f / .74) if not hd else lerp(.42, 1.35, g), .43, .19, hd, .035, f, .72)
        for i in range(13): f = i / 12; hd = f > .78; g = (f - .78) / .22; put(K, lerp(.0, WR[0], f / .78) if not hd else lerp(WR[0], TIP[0], g), lerp(-.03, WR[1] - .03, f / .78) if not hd else lerp(WR[1], TIP[1], g), lerp(.0, .36, f / .78) if not hd else lerp(.42, 1.2, g), .25, .17, hd, .062, f, .85)
        for i in range(11): f = i / 10; hd = f > .78; g = (f - .78) / .22; put(K, lerp(.02, WR[0], f / .78) if not hd else lerp(WR[0], TIP[0], g), lerp(-.03, WR[1], f / .78) if not hd else lerp(WR[1], TIP[1], g), lerp(.0, .36, f / .78) if not hd else lerp(.42, 1.2, g), .36, .2, hd, -.04, f, .5)
        c['wings'].append(w)
    return c
def MESHM(name, dark): n = name + 'd2'; return bpy.data.materials[n]
def pose_wing(w, k, flap=0, bend=0, sweep=0, rise=0):
    s = w['s']; SH = V((.30, .10, .44)); cf, sf = math.cos(flap), math.sin(flap); cb, sb = math.cos(bend), math.sin(bend); cr, sr = math.cos(rise), math.sin(rise)
    def bendit(p, hand, vec=False):
        x, y, z = p
        if hand: x0 = 0 if vec else WR[0]; x, y = x0 + (x - x0) * cb - y * sb, (x - x0) * sb + y * cb
        x, z = x * cr - z * sr, x * sr + z * cr; return V((x * cf - y * sf, x * sf + y * cf, z))
    for q in w['f']:
        e = ease(clamp(k * 1.3 - .3 * q['f'])); a = q['a'] + sweep * (.3 + .7 * q['hand']); P = bendit((q['u'], q['off'], -q['w']), q['hand']) + SH; d = bendit((math.sin(a), 0, -math.cos(a)), q['hand'], True); n = bendit((0, 1, 0), q['hand'], True)
        f = q['f']; P0 = V((.385 + q['off'] * .9 + .03 * math.sin(f * 3), lerp(-.13, .19, f), lerp(.42, .10, f))); d0 = V((-.13, .30 + .1 * f, -.93)).normalized(); n0 = V((1, .12, -.1)); p = P0.lerp(P, e); d = d0.lerp(d, e); n = n0.lerp(n, e); L = lerp(q['L'] * q['fl'], q['L'], e); lay(q['o'], (p.x * s, p.y, p.z), (d.x * s, d.y, d.z), (n.x * s, n.y, n.z), q['wid'] * lerp(.86, 1, e), L)
    e = lambda f: ease(clamp(k * 1.3 - .3 * f)); pts = [V((.29, .06, .42)).lerp(SH, e(0)), V((.40, .02, .30)).lerp(bendit((.55, 0, .02), 0) + SH, e(.25)), V((.37, .10, .16)).lerp(bendit((WR[0], 0, -WR[1]), 0) + SH, e(.55)), V((.36, .16, .06)).lerp(bendit((TIP[0], 0, -TIP[1]), 1) + SH, e(1))]; pts = [V((p.x * s, p.y, p.z)) for p in pts]; rr = (.12, .095, .075, .04)
    for o, p, r in zip(w['arm'][:4], pts, rr): o.location = p; o.scale = (r, r, r)
    for o, a, b_, r in zip(w['arm'][4:], pts, pts[1:], (.10, .08, .052)): stick(o, a, b_, r)
def pose_eagle(c, t, pos=(0, 0, 0), yaw=0, pitch=.12, roll=0, fly=0, wing=(0, 0), flap=(0, 0), bend=(0, 0), rise=(0, 0), sweep=0, look=(0, 0), lid=.10, low=0, brow=-.25, beak=0, head=(0, 0, 0), squash=0, step=0, dist=0, fan=0, wind=0, tear=0, ph=0, grow=1, hunch=0, scarf=1, tuck=0, blinks=True, sad=0):
    """pitch: 0 upright, 1.35 flat in the air (fly=1). wing, flap, bend: left and right (his right first). head: turn, nod, tilt, always against the world, whatever the body does. hunch: makes himself small."""
    r = c['root']; s = c['scale'] * grow; r.location = pos; r.rotation_euler = (0, roll, yaw); r.scale = (s * (1 + .1 * squash), s * (1 + .1 * squash), s * (1 - .16 * squash)); b = c['body']; q = dist * 5 / s
    b.location = (0, 0, .56 + abs(math.sin(q)) * .05 * step - .07 * hunch + math.sin(t * 2 + ph) * .006); b.rotation_euler = (pitch + .14 * hunch, math.sin(q) * .07 * step, 0); P = b.rotation_euler[0]
    for i, (g, f) in enumerate(c['legs']): a = math.sin(q + i * math.pi); g.rotation_euler = (-P * (1 - fly) + .7 * a * step - .9 * tuck, 0, 0); g.location.z = -.18 + max(0, math.cos(q + i * math.pi)) * .05 * step + .07 * hunch; f.rotation_euler = (.9 * fly, 0, 0)
    for i, o in enumerate(c['tail']): x = (i - 3) / 3; a = x * lerp(.16, .75, fan); lay(o, (x * .10, .27 - abs(x) * .02 + .008 * (i % 2), -.28), (math.sin(a), lerp(.42, .05, fly), -math.cos(a)), (0, 1, .3), .2, lerp(.50, .62, fan))
    h = c['head']; h.location = (0, -.05 - .05 * hunch, .80 - .08 * hunch); h.rotation_euler = (-P * .97 + head[1] + math.sin(t * 1.6 + ph) * .015, head[2], head[0]); close = max(lid, blink(t, ph) if blinks else 0)
    for i, e in enumerate(c['eyes']): sd = -1 if i == 0 else 1; set_eye(e, sd, look, close, low, brow - 0 * sad); e['b'].rotation_euler = (0, sd * brow * .55, 0) if not sad else (0, sd * .5 * sad, 0); e['b'].location = (-sd * .01, -.062, .128 + .018 * max(0, brow) + .012 * sad - .03 * max(0, close - .2))
    c['jaw'].rotation_euler = (beak * .55, 0, 0)
    for i, w in enumerate(c['wings']): pose_wing(w, wing[i], flap[i], bend[i], sweep, rise[i])
    if c['scarf']:
        c['scarf'].scale = (scarf,) * 3
        for i, o in enumerate(c['fl']): u = i / 8; w_ = math.sin(t * 9 - u * 5) * .10 * u * (.2 + wind); hang = V((.06 + .02 * u, .22 + .03 * u, .64 - .40 * u)); blow = V((.05 + w_, .26 + .55 * u, .66 + .10 * u + w_)) if fly < .5 else V((.05 + w_, .24 + .12 * math.sin(u * 3), .62 - .62 * u)); p = hang.lerp(blow, clamp(wind)); o.location = p; k = scarf * (1 + .25 * u); o.scale = (.08 * k, .055 * k, .06 * k)
    for i, o in enumerate(c['tears']): sd = -1 if i == 0 else 1; u = (t * .8 + i * .5) % 1; o.location = (sd * .19, -.33, .0 - u * .35); k = .032 * (1 - .4 * u) * tear; o.scale = (k, k, k * 1.4)

def make_eaglet(name='et', main=(196, 164, 128), light=(250, 238, 216), sc=(52, 120, 224)):
    m = mats(); c = {'scale': 1}; G = M(name + 'g', main, .95, sss=.25, sheen=1); W = M(name + 'w', light, .95, sss=.3, sheen=1); BK = M(name + 'b', (255, 186, 40), .35, sss=.2); BK2 = M(name + 'b2', (244, 156, 30), .4, sss=.2); CL = M(name + 'c', (60, 50, 52), .4); BR = M(name + 'br', (112, 82, 62), .8); rnd = random.Random(3)
    r = c['root'] = empty(); b = c['body'] = empty((0, 0, 0), r); ball((0, .02, .36), (.31, .30, .29), G, b, seg=48); ball((0, -.09, .33), (.24, .22, .23), W, b, seg=36); c['down'] = []
    down(name + 'h1', b, (0, .02, .36), (.31, .30, .29), tuple(int(x * .97) for x in main), 62000, .052, lambda d: ~((d[:, 1] < -.62) & (np.hypot(d[:, 0], d[:, 2] + .1) < .70)) & (d[:, 2] < .85)); down(name + 'h2', b, (0, -.09, .33), (.24, .22, .23), light, 26000, .040, lambda d: d[:, 1] < -.1, seed=2)
    h = c['head'] = empty((0, -.03, .60), b); ball((0, 0, .14), (.30, .285, .275), W, h, seg=56); down(name + 'h3', h, (0, 0, .14), (.30, .285, .275), light, 62000, .040, lambda d: ~((d[:, 1] < -.45) & (np.abs(np.abs(d[:, 0]) - .45) < .42) & (np.abs(d[:, 2] - .1) < .45)) & ~((d[:, 1] < -.75) & (d[:, 2] < .2)), seed=3); [lay(blade(W, h), (x, .02, .40), (x * 3, .5, 1), (0, -1, .3), .07, L, .06) for x, L in ((-.04, .13), (.0, .18), (.045, .14))]
    c['eyes'] = [eye(h, (s * .138, -.200, .175), .118, W, s * .30, BR) for s in (-1, 1)]
    for q in c['eyes']: q['b'].scale = (.055, .025, .02)
    j = empty((0, -.075, .115), h); c['jaw'] = hook(j, BK, BK2, .74); [ball((s * .21, -.195, .06), (.05, .03, .035), m['BLUSH'], h, seg=16) for s in (-1, 1)]
    c['wings'] = []
    for s in (-1, 1): w = empty((s * .27, .02, .47), b); ball((s * .02, .02, -.10), (.055, .13, .15), G, w, seg=24); [lay(blade(BR if i % 2 else G, w), (s * .05, -.05 + .05 * i, -.10), (s * .12, .25 + .12 * i, -1), (s, 0, 0), .10, .17) for i in range(4)]; c['wings'].append(w)
    [lay(blade(BR if i % 2 else G, b), (.06 * (i - 1), .27, .24), (.25 * (i - 1), 1, -.25), (0, .2, 1), .12, .2) for i in range(3)]
    c['legs'] = []
    for s in (-1, 1): g = empty((s * .13, .02, .13), r); cyl((0, 0, -.055), .028, .12, BK, g, v=14); f = empty((0, 0, -.13), g); foot(f, BK, CL, .9); c['legs'].append(g)
    S = M(name + 's', sc, .9, sheen=1); c['scarf'] = scarf(b, .575, .225, .052, S, -.02); ball((.12, -.215, -.09), (.05, .04, .11), S, c['scarf'], rot=(.2, .25, 0)); ball((.10, -.225, -.01), .05, S, c['scarf']); return c
def pose_eaglet(c, t, pos=(0, 0, 0), yaw=0, pitch=0, roll=0, look=(0, 0), lid=.04, low=0, brow=0, beak=0, wing=(0, 0), head=(0, 0, 0), squash=0, step=0, dist=0, ph=0, grow=1, scarf=1, blinks=True, sad=0, legs=1):
    r = c['root']; s = c['scale'] * grow; q = dist * 13 / max(s, .01); r.location = pos; r.rotation_euler = (pitch, roll, yaw); r.scale = (s * (1 + .13 * squash), s * (1 + .13 * squash), s * (1 - .18 * squash)); b = c['body']; b.location = (0, 0, abs(math.sin(q)) * .045 * step); b.rotation_euler = (0, math.sin(q) * .09 * step, 0); b.scale = (1, 1, 1 + .012 * math.sin(t * 3 + ph))
    for i, g in enumerate(c['legs']): a = q + i * math.pi; g.rotation_euler = (math.sin(a) * .7 * step, 0, 0); g.location.z = .13 + max(0, math.cos(a)) * .05 * step; g.scale = (legs,) * 3
    c['head'].rotation_euler = (head[1], head[2], head[0]); close = max(lid, blink(t, ph + 1.7) if blinks else 0)
    for i, e in enumerate(c['eyes']): sd = -1 if i == 0 else 1; set_eye(e, sd, look, close, low, brow); e['b'].location = (0, -.045, .125 + .02 * max(0, brow) - .02 * close); e['b'].rotation_euler = (0, sd * .6 * sad, 0) if sad else e['b'].rotation_euler
    c['jaw'].rotation_euler = (beak * .6, 0, 0)
    for i, w in enumerate(c['wings']): sd = -1 if i == 0 else 1; w.rotation_euler = (0, -sd * (.05 + 1.5 * wing[i]), 0)
    c['scarf'].scale = (scarf,) * 3
