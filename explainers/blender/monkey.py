"""The monkey, the fish and the old turtle of 9010 (front is -y). The monkey stands about 1.7 tall, feet on z=0: fur of real hairs, long arms whose hands go to any point in the
world, and a tail that is a curve and can hold a branch. The fish is one skin that bends as it swims (centre at its own middle, 1 long). The turtle walks on four legs."""
import math, random
import numpy as np
import bpy
from mathutils import Vector as V, Matrix, Euler
import rig
from rig import M, ball, cone, cyl, box, empty, tube, torus, dome, mats, add
from crab import stick, hide
from donkey import eye, set_eye, blink
from eagle import down, clamp, lerp, ease
def spline(points, radii, mat, parent=None):                         # a soft rope whose points can be moved every frame
    cu = bpy.data.curves.new('rope', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 1; cu.bevel_resolution = 6; cu.use_fill_caps = True; sp = cu.splines.new('NURBS'); sp.points.add(len(points) - 1); sp.use_endpoint_u = True; sp.order_u = 4; sp.resolution_u = 6
    for q, p, r in zip(sp.points, points, radii): q.co = (*p, 1); q.radius = r
    o = bpy.data.objects.new('rope', cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(mat); return add(o, parent)
def rope(o, points):
    for q, p in zip(o.data.splines[0].points, points): q.co = (*p, 1)
def paw(mat, parent, r, foot=False):                                 # fingers along -y, palm down; the thumb on the side given by s in the caller's scale
    h = empty((0, 0, 0), parent); ball((0, -.02, 0), (r, r * 1.25, r * .62), mat, h, seg=28); fg = []
    for a in (-.42, -.14, .14, .42):
        e = empty((math.sin(a) * r * .95, -math.cos(a) * r * 1.0, 0), h); L = r * (.62 if foot else .8); ball((math.sin(a) * L * .45, -L * .5, 0), (r * .28, L * .72, r * .28), mat, e, seg=16); e2 = empty((math.sin(a) * L * .9, -L * 1.0, 0), e); ball((0, -L * .38, 0), (r * .26, L * .56, r * .26), mat, e2, seg=16); fg.append((e, e2))
    th = empty((r * .8, -r * .1, 0), h); ball((r * .22, -r * .35, 0), (r * .3, r * .62, r * .3), mat, th, rot=(0, 0, .55), seg=16); return h, fg, th

def rod(r, mat, parent, hair=None, seed=1):                          # an open tube one long, for a limb (the joints close it); with fur if asked
    n = 24; vs = [(math.cos(k / n * math.tau) * r, math.sin(k / n * math.tau) * r, z) for z in (-.5, .5) for k in range(n)]; me = bpy.data.meshes.new('rod'); me.from_pydata(vs, [], [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]); [setattr(p, 'use_smooth', True) for p in me.polygons]; me.materials.append(mat); o = bpy.data.objects.new('rod', me); bpy.context.scene.collection.objects.link(o); add(o, parent)
    if hair:
        g = np.random.default_rng(seed); N = 5200; a = g.uniform(0, math.tau, N); z = g.uniform(-.5, .5, N); d = np.stack([np.cos(a), np.sin(a), 0 * a], 1); P0 = d * r * .98; P0[:, 2] = z; l = .034 * g.uniform(.6, 1.3, N)[:, None]; dr = d * .7 + np.array((0, 0, 1.9)) + g.normal(0, .25, (N, 3)); P = np.stack([P0 + d * l * u * .7 + dr * l * u * u for u in (0, .33, .66, 1)], 1)
        cu = bpy.data.hair_curves.new('rf'); cu.add_curves([4] * N); cu.attributes['position'].data.foreach_set('vector', P.astype(np.float32).ravel()); at = cu.attributes.get('radius') or cu.attributes.new('radius', 'FLOAT', 'POINT'); at.data.foreach_set('value', np.tile(np.array([1, .9, .6, .15], np.float32) * .0017, N)); h = bpy.data.objects.new('rf', cu); bpy.context.scene.collection.objects.link(h); cu.materials.append(hair); add(h, o)
    return o
def brows(e, y, z): b = e['b']; b.location = (0, b.location.y * y, b.location.z * z)
# ------------------------------------------------------------------ the monkey
def make_monkey(name='mk', main=(150, 90, 50), dark=(104, 60, 36), skin=(244, 188, 138), hair=(186, 116, 66), sc=(250, 196, 40)):
    m = mats(); c = {'scale': 1}; F = M(name + 'f', main, .92, sss=.1, sheen=.6); K = M(name + 'k', skin, .6, sss=.35); K2 = M(name + 'k2', (238, 178, 138), .6, sss=.35); D = M(name + 'd', dark, .9, sheen=.4); N = M(name + 'n', (120, 66, 52), .5); r = c['root'] = empty(); b = c['body'] = empty((0, 0, 0), r)
    ball((0, .01, .60), (.265, .235, .31), F, b, seg=48); ball((0, -.055, .57), (.205, .20, .25), K, b, seg=40); down(name + 'h1', b, (0, .01, .60), (.265, .235, .31), hair, 52000, .060, lambda d: ~((d[:, 1] < -.52) & (np.abs(d[:, 0]) < .70) & (d[:, 2] < .72)))
    h = c['head'] = empty((0, -.03, .90), b); ball((0, .02, .27), (.365, .335, .335), F, h, seg=56)
    [ball((s * .135, -.175, .33), (.185, .165, .185), K, h, seg=40) for s in (-1, 1)]; ball((0, -.20, .17), (.255, .185, .165), K, h, seg=44); ball((0, -.295, .125), (.195, .135, .115), K, h, seg=40)
    down(name + 'h2', h, (0, .02, .27), (.365, .335, .335), hair, 76000, .058, lambda d: ~((d[:, 1] < -.22) & ((np.hypot((np.abs(d[:, 0]) - .36) / .56, (d[:, 2] - .16) / .56) < 1) | (np.hypot(d[:, 0] / .74, (d[:, 2] + .34) / .52) < 1))), seed=2)
    down(name + 'h3', h, (0, -.05, .55), (.07, .07, .06), hair, 2600, .13, lambda d: d[:, 2] > .1, seed=3)
    c['ears'] = []
    for s in (-1, 1): e = empty((s * .345, .03, .29), h); ball((s * .10, 0, .02), (.150, .055, .155), F, e, seg=32); ball((s * .105, -.035, .02), (.105, .035, .11), K2, e, seg=28); c['ears'].append(e); ball((s * .215, -.285, .175), (.052, .03, .036), m['BLUSH'], h, seg=16); ball((s * .032, -.428, .182), (.017, .014, .012), N, h, seg=12)
    ball((0, -.405, .205), (.062, .03, .03), K2, h, seg=20); c['eyes'] = [eye(h, (s * .128, -.262, .345), .112, K, s * .16, D) for s in (-1, 1)]
    c['smile'] = tube([(-.125, -.375, .115), (-.07, -.422, .075), (0, -.434, .062), (.07, -.422, .075), (.125, -.375, .115)], .0105, N, h); j = c['jaw'] = empty((0, -.365, .085), h); ball((0, 0, 0), (.115, .07, .075), m['MOUTH'], j, seg=32); ball((0, -.03, -.035), (.075, .045, .03), m['TONGUE'], j, seg=20); ball((0, -.045, .052), (.07, .025, .018), m['WHITE'], j, seg=20)
    S = M(name + 's', sc, .9, sheen=1); torus((0, -.01, .895), .185, .05, S, b, scale=(1.08, 1, 1)); ball((.10, -.19, .86), .048, S, b, seg=20); [ball((.10 + .045 * k, -.20, .77 - .015 * k), (.04, .026, .095), S, b, rot=(.12, .25 * k, 0), seg=20) for k in (0, 1)]; c['tears'] = [ball((0, 0, 0), .04, m['TEAR'], h, seg=14) for _ in (0, 1)]
    HR = M(name + 'hr', hair, .9, sheen=.4); c['limb'] = [(rod(.066, F, r, HR), rod(.058, F, r, HR, 2), ball((0, 0, 0), .068, F, r, seg=18), *paw(K, r, .072)) for _ in (0, 1)] + [(rod(.088, F, r, HR, 3), rod(.068, F, r, HR, 4), ball((0, 0, 0), .088, F, r, seg=20), *paw(K, r, .088, True)) for _ in (0, 1)]
    for i, l in enumerate(c['limb']):
        q_ = .070 if i < 2 else .090; e = empty((0, 0, 0), r); l[2].parent = e; dn = down(name + 'j%d' % i, e, (0, 0, 0), (q_,) * 3, hair, 2600, .036, lambda d: d[:, 2] > -2, seed=7 + i); c['limb'][i] = (l[0], l[1], e, *l[3:])
    c['puff'] = [ball((s * .175, -.30, .13), .1, K, h, seg=28) for s in (-1, 1)]
    c['cuff'] = [ball((0, 0, 0), (.0575 if i < 2 else .0675), F, r, seg=18) for i in range(4)]          # closes the end of the sleeve of fur at the wrist
    for i, l in enumerate(c['limb']): l[3].scale = ((-1 if i % 2 else 1), 1, 1)
    c['tail'] = spline([(0, .2 + .1 * i, .4) for i in range(12)], [.052 - .0018 * i for i in range(11)] + [.012], F, r); return c
def pose_monkey(c, t, pos=(0, 0, 0), yaw=0, pitch=0, roll=0, look=(0, 0), lid=.06, low=0, brow=0, mouth=0, sad=0, head=(0, 0, 0), hands=(None, None), feet=(None, None), fist=(0, 0), point=(0, 0), sit=0, squash=0, step=0, dist=0, tear=0, ph=0, blinks=True, hang=0, tail=None, grow=1, palms=(None, None), puff=0):
    """hands, feet: a point in the world, ('l', x, y, z) in his own space, or None. sit: legs forward, seat on z=0. fist 0..1 closes a hand, point keeps one finger out. palms: world direction the fingers point to.
    hang: the body's origin is where the tail holds; tail: a list of world points for the end of the tail (it goes from the back through them)."""
    r = c['root']; s = c['scale'] * grow; r.location = pos; r.rotation_euler = (pitch, roll, yaw); r.scale = (s * (1 + .10 * squash), s * (1 + .10 * squash), s * (1 - .16 * squash)); mw = Matrix.LocRotScale(V(pos), Euler((pitch, roll, yaw)), V(r.scale)); inv = mw.inverted(); b = c['body']; q = dist * 6 / s
    b.location = (0, 0, -.31 * sit + math.sin(t * 2.2 + ph) * .008 + abs(math.sin(q)) * .05 * step); b.rotation_euler = (0, math.sin(q) * .07 * step, 0); c['head'].rotation_euler = (head[1], head[2], head[0]); close = max(lid, blink(t, ph) if blinks else 0)
    for i, e in enumerate(c['eyes']): sd = -1 if i == 0 else 1; set_eye(e, sd, look, close, low, brow); e['b'].rotation_euler = (0, sd * (brow * .35 + .55 * sad), 0); brows(e, .45, .97)
    for i, e in enumerate(c['ears']): sd = -1 if i == 0 else 1; e.rotation_euler = (0, sd * (.35 * sad) + .03 * math.sin(t * 3 + i), -sd * .25)
    mo = max(0, mouth); c['jaw'].scale = (.6 + .4 * min(1, mo * 1.5), 1, .16 + .95 * mo) if mo > .06 else (0, 0, 0); c['jaw'].location = (0, -.362, .092 - .035 * mo); c['smile'].scale = (0, 0, 0) if mo > .06 else (1, 1, 1 - 1.8 * sad); c['smile'].location = (0, 0, .155 * sad)
    for i, o in enumerate(c['tears']): u = (t * .8 + i * .5) % 1; k = (1 - u * .4) * tear; o.location = ((-1 if i == 0 else 1) * (.15 + .05 * u), -.375, .24 - u * .2); o.scale = (.026 * k, .02 * k, .036 * k)
    for i, o in enumerate(c['puff']): o.scale = (.115 * puff, .105 * puff, .10 * puff)
    bl = V(b.location)
    for i, (a1, a2, el, pw, fg, th) in enumerate(c['limb']):
        sd = -1 if i % 2 == 0 else 1; arm = i < 2; so = (V((sd * .225, -.02, .77)) if arm else V((sd * .13, .0, .40))) + bl; g = hands[i] if arm else feet[i - 2]; p = q + (0 if sd > 0 else math.pi); free = g is None
        if free: g = V((sd * (.36 + .01 * math.sin(t * 2 + i)), -.08 - .16 * sit + .16 * math.sin(p) * step, .36 - .24 * sit)) if arm else V((sd * (.16 + .09 * sit), -.05 - .40 * sit - .17 * math.cos(p) * step, .06 + max(0, math.sin(p)) * .15 * step))
        else: g = V(g[1:]) if g[0] == 'l' else inv @ V(g)
        d = g - so; L = d.length; mx = .64 if arm else .44; big = .98 if arm else .66
        if L > big: g = so + d * (big / L); d = g - so; L = big
        mx = max(mx, L)
        bend = math.sqrt(max(0, (mx / 2) ** 2 - (L / 2) ** 2)); w = V((sd * .75, .25, -.75)) if arm else V((sd * .35, -1, .55)); w = (w - d * (w.dot(d) / max(d.length_squared, 1e-6))).normalized(); mid = so + (g - so) / 2 + w * bend; stick(a1, so, mid); stick(a2, mid, g); el.location = mid; pw.location = g; c['cuff'][i].location = g + (mid - g).normalized() * .046; pw.rotation_mode = 'QUATERNION'
        if arm:
            f = (inv.to_3x3() @ V(palms[i])).normalized() if palms[i] else (g - mid).normalized(); pw.rotation_quaternion = (-f).to_track_quat('Y', 'Z'); k = fist[i]; po = point[i]
            for n_, (e, e2) in enumerate(fg): kk = 0 if po and n_ == (1 if i == 0 else 2) else max(k, po); e.rotation_euler = (1.25 * kk + .12, 0, 0); e2.rotation_euler = (1.45 * kk + .15, 0, 0)
            th.rotation_euler = (0, .5 * max(k, po), .7 * max(k, po))
        else: pw.rotation_quaternion = Euler((-.75 * sit if free else 0, 0, sd * .25)).to_quaternion(); [(setattr(e, 'rotation_euler', (.05, 0, 0)), setattr(e2, 'rotation_euler', (.1, 0, 0))) for e, e2 in fg]
    base = V((0, .19, .37)) + bl
    if tail: T = [inv @ V(p) for p in tail]; k = 12 - len(T); pts = [base + V((0, .10, .02)) * (i / max(1, k - 1)) + (T[0] - base) * ease(i / k) * (i / k) for i in range(k)] + T
    else: pts = []; [pts.append(V((base.x + (.10 + .16 * u) * math.sin(t * 1.9 + ph - u * 2.6) * u, base.y + .62 * math.sin(min(u * 2.2, 1.57)) - .22 * max(0, u - .55) * 2 * math.sin(u * 3), max(.05 - pos[2] * 0, base.z - .16 * math.sin(u * 3.14) + 1.05 * max(0, u - .30) ** 1.2 + .03 * math.sin(t * 1.9))))) for u in [i / 11 for i in range(12)]]
    rope(c['tail'], pts)

# ------------------------------------------------------------------ the fish: one skin, bent every frame
def fin(mat, parent, n=8, m_=6):
    vs = [(0, 0, 0)] * ((n + 1) * (m_ + 1)); fs = [(i * (m_ + 1) + j, (i + 1) * (m_ + 1) + j, (i + 1) * (m_ + 1) + j + 1, i * (m_ + 1) + j + 1) for i in range(n) for j in range(m_)]; me = bpy.data.meshes.new('fin'); me.from_pydata(vs, [], fs); me.materials.append(mat); [setattr(p, 'use_smooth', True) for p in me.polygons]
    o = bpy.data.objects.new('fin', me); bpy.context.scene.collection.objects.link(o); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = .012; md.offset = 0; o['n'] = n; o['m'] = m_; return add(o, parent)
def set_fin(o, f): n, m_ = o['n'], o['m']; co = np.array([f(i / n, j / m_) for i in range(n + 1) for j in range(m_ + 1)], np.float32); o.data.vertices.foreach_set('co', co.ravel()); o.data.update()
def make_fish(name='fs', main=(255, 134, 34), light=(255, 226, 150), fincol=(255, 92, 60), scale=1):
    m = mats(); c = {'scale': scale}; G = bpy.data.materials.new(name); G.use_nodes = True; nt = G.node_tree; b_ = nt.nodes['Principled BSDF']; a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'Col'; nt.links.new(a.outputs['Color'], b_.inputs['Base Color']); b_.inputs['Roughness'].default_value = .26; b_.inputs['Subsurface Weight'].default_value = .2; b_.inputs['Subsurface Radius'].default_value = (.25, .12, .08); b_.inputs['Subsurface Scale'].default_value = .1; c['mat'] = b_
    FN = M(name + 'fin', fincol, .4, sss=.4); LD = M(name + 'lid', main, .4, sss=.3); r = c['root'] = empty(); n, k = 48, 40; c['n'], c['k'] = n, k; prof = []
    for i in range(k + 1): u = i / k; H = .235 * math.sin(math.pi * min(1, (u * .93 + .035)) ** .62) ** .85; W_ = .165 * math.sin(math.pi * min(1, (u * .95 + .03)) ** .58) ** .9; H = max(H, .062 if u > .5 else 0); W_ = max(W_, .022 if u > .5 else 0); prof.append((u, W_ if 0 < i < k else .004, H if 0 < i < k else .02 if i == 0 else .05))
    c['prof'] = prof; vs = []; fs = []; col = []
    for u, w, h in prof:
        for j in range(n):
            q = j / n * math.tau; x, z = math.cos(q), math.sin(q); vs.append((x * w, (u - .45), z * h - (.02 if z < 0 else 0) * (1 - u))); s_ = .90 + .10 * math.cos(u * 74 + (j % 2) * 3.14) if .28 < u < .88 and z > -.55 else 1; kk = clamp((z + .62) * 2.6); cc = [lerp(l_, d_, kk) * s_ for l_, d_ in zip(rig.lin(light), rig.lin(main))]
            if z > .72: cc = [v * .72 for v in cc]
            col.append((*cc, 1))
    for i in range(k):
        for j in range(n): fs.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.array(col, np.float32).ravel()); me.materials.append(G); [setattr(p, 'use_smooth', True) for p in me.polygons]; o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); c['skin'] = add(o, r); c['V'] = np.array(vs, np.float32)
    c['tail'] = fin(FN, r, 10, 12); c['dors'] = fin(FN, r, 12, 5); c['anal'] = fin(FN, r, 6, 4); c['pec'] = [fin(FN, r, 6, 6) for _ in (0, 1)]
    h = c['head'] = empty((0, -.27, .035), r); c['eyes'] = [eye(empty((0, 0, 0), h), (s * .098, -.02, .055), .078, LD, s * .85, M(name + 'br', (150, 62, 20), .7)) for s in (-1, 1)]
    for s in (-1, 1): ball((s * .115, .015, -.045), (.012, .035, .024), m['BLUSH'], h, seg=14)
    LP = M(name + 'lip', (255, 120, 90), .4, sss=.4); c['lip'] = torus((0, -.178, -.028), .040, .017, LP, h, rot=(math.pi / 2, 0, 0)); c['mo'] = ball((0, -.176, -.028), (.036, .016, .036), m['MOUTH'], h, seg=20); return c
def pose_fish(c, t, pos=(0, 0, 0), yaw=0, pitch=0, roll=0, swim=1, amp=.11, speed=9, curl=0, look=(0, 0), lid=.04, low=0, brow=0, sad=0, mouth=.35, pec=.5, limp=0, squash=0, grow=1, blinks=True, ph=0, pale=0, flat=0):
    """swim: 0..1 how much the wave runs through it; curl: the whole body bent to one side (thrashing). limp: fins hang down."""
    r = c['root']; s = c['scale'] * grow; r.location = pos; r.rotation_mode = 'XYZ'; r.rotation_euler = (pitch, roll, yaw); r.scale = (s * (1 + .1 * squash), s * (1 - .06 * squash), s * (1 + .1 * squash)); f = lambda y: (amp * swim * math.sin(t * speed + ph - (y + .45) * 4.2) * (.10 + max(0, y + .45) ** 1.5 * 1.15), 0)[0] + curl * ((y + .1) ** 2 * .95 - .02) * (1 if y > -.1 else .55)
    P = c['V'].copy(); n = c['n']; ys = [p[0] - .45 for p in c['prof']]; X = np.array([f(y) for y in ys], np.float32); D = np.array([(f(y + .01) - f(y - .01)) / .02 for y in ys], np.float32); X, D = np.repeat(X, n), np.repeat(D, n); co = np.cos(np.arctan(D)); si = np.sin(np.arctan(D)); x0 = P[:, 0].copy(); P[:, 0] = X + x0 * co; P[:, 1] -= x0 * si; c['skin'].data.vertices.foreach_set('co', P.ravel()); c['skin'].data.update()
    hd = c['head']; y0 = -.27; a = math.atan((f(y0 + .01) - f(y0 - .01)) / .02); hd.location = (f(y0), y0, .035); hd.rotation_euler = (0, 0, -a); close = max(lid, blink(t, ph) if blinks else 0)
    for i, e in enumerate(c['eyes']): sd = -1 if i == 0 else 1; set_eye(e, sd, look, close, low, brow); e['b'].rotation_euler = (0, sd * (brow * .4 + .55 * sad), 0); brows(e, .55, .92)
    k = .55 + .75 * mouth; c['lip'].scale = (k, k * (.75 + .45 * mouth), 1); c['mo'].scale = (.036 * k, .016, .036 * k * (.75 + .45 * mouth)); sg = lambda i: -1 if i == 0 else 1
    def tail(u, v): y = .50 + u * (.30 - .10 * (1 - abs(2 * v - 1)) * u * 1.4); w = (v - .5) * 2; return (f(.50 + u * .24) + .05 * u * math.sin(t * speed + ph - 3.6 - u * 1.4 + w) * swim, y, w * (.050 + .24 * u ** .8) - .10 * limp * u)
    def dors(u, v): y = -.16 + u * .50; return (f(y) + .02 * v * math.sin(t * 5 + u * 6) * (1 - flat) + .10 * limp * v * (1 - flat), y + .10 * v, lerp(.18, .10, u) * (1 - .15 * u) - .03 * flat + v * .15 * math.sin(math.pi * min(1, .12 + u * .80)) ** .7 * (1 - .55 * limp) * (1 - flat))
    def anal(u, v): y = .10 + u * .24; return (f(y) + .02 * v * math.sin(t * 5 + u * 5), y + .09 * v, -lerp(.19, .09, u) - v * .10 * math.sin(math.pi * (.15 + u * .75)))
    set_fin(c['tail'], tail); set_fin(c['dors'], dors); set_fin(c['anal'], anal)
    for i, o in enumerate(c['pec']):
        sd = sg(i); fl = (.5 + .5 * math.sin(t * 7 + ph + i * .4)) * pec
        set_fin(o, lambda u, v: (f(-.1) + sd * (.135 + u * (.20 * math.cos(1.1 - 1.2 * fl) * (1 - limp) + .03)), -.13 + u * .10 + (v - .5) * (.05 + .16 * u) , -.075 - u * .17 * math.sin(1.1 - 1.2 * fl) - .10 * limp * u + (v - .5) * -.07))

# ------------------------------------------------------------------ the old turtle
def make_turtle(name='tu', scale=1):
    m = mats(); c = {'scale': scale}; G = M(name + 'g', (132, 172, 92), .7, sss=.2); G2 = M(name + 'g2', (190, 212, 136), .7, sss=.25); D = M(name + 'd', (98, 136, 70), .75); SH = M(name + 'sh', (122, 84, 50), .55); SP = M(name + 'sp', (170, 122, 70), .5); RIM = M(name + 'r', (206, 168, 104), .6); WHT = M(name + 'w', (246, 244, 238), .9, sheen=.8); GL = M(name + 'gl', (206, 160, 60), .3, metal=.8)
    r = c['root'] = empty(); b = c['body'] = empty((0, 0, 0), r); bx = c['shell'] = empty((0, .06, .34), b); d = dome(1, SH, bx); d.scale = (.60, .70, .50); ball((0, 0, .0), (.56, .66, .13), G2, bx, seg=40); torus((0, 0, .02), 1, .085, RIM, bx, scale=(.585, .685, .8))
    for ring, (th, nn, sz) in enumerate(((0, 1, .27), (.58, 6, .235), (1.10, 11, .19))):                      # the plates: raised, each with its own ridge
        for i in range(nn):
            a = i / nn * math.tau + ring * .26; n = V((math.sin(th) * math.sin(a), -math.sin(th) * math.cos(a), math.cos(th))); p = V((n.x * .60, n.y * .70, n.z * .50)); nr = V((n.x / .60, n.y / .70, n.z / .50)); o = cyl(p * 1.0, sz * .60, .05, SP, bx, v=6); o.rotation_euler = nr.to_track_quat('Z', 'Y').to_euler(); md = o.modifiers.new('b', 'BEVEL'); md.width = .022; md.segments = 3; o = cyl(p * 1.035, sz * .36, .045, RIM if (i + ring) % 3 == 0 else SP, bx, v=6); o.rotation_euler = nr.to_track_quat('Z', 'Y').to_euler(); md = o.modifiers.new('b', 'BEVEL'); md.width = .018; md.segments = 3
    c['neck'] = spline([(0, -.45 - .05 * i, .38 + .05 * i) for i in range(6)], [.135, .13, .12, .115, .115, .12], G, b)
    h = c['head'] = empty((0, -.80, .66), b); ball((0, 0, .08), (.215, .235, .195), G, h, seg=48); ball((0, -.135, .02), (.165, .15, .115), G, h, seg=40); ball((0, -.11, -.03), (.155, .15, .08), G2, h, seg=36); [ball((s * .032, -.281, .055), (.010, .008, .009), D, h, seg=8) for s in (-1, 1)]
    c['eyes'] = [eye(h, (s * .112, -.125, .165), .084, G, s * .30, WHT) for s in (-1, 1)]; [setattr(e['b'], 'scale', (.085, .035, .030)) for e in c['eyes']]; [torus((s * .125, -.225, .155), .094, .009, GL, h, rot=(math.pi / 2, 0, s * .28)) for s in (-1, 1)]; tube([(-.045, -.243, .165), (0, -.256, .18), (.045, -.243, .165)], .008, GL, h); [tube([(s * .215, -.195, .16), (s * .245, -.08, .16), (s * .225, .05, .13)], .007, GL, h) for s in (-1, 1)]
    down(name + 'b', h, (0, -.13, -.075), (.115, .11, .05), (246, 244, 238), 15000, .085, lambda d: (d[:, 2] < .1) & (d[:, 1] < .5), r=.0024, seed=5); c['smile'] = tube([(-.10, -.243, .015), (-.05, -.283, -.012), (.05, -.283, -.012), (.10, -.243, .015)], .008, D, h); j = c['jaw'] = empty((0, -.235, -.012), h); ball((0, 0, 0), (.082, .055, .05), m['MOUTH'], j, seg=24); ball((0, -.02, -.022), (.05, .034, .018), m['TONGUE'], j, seg=16)
    c['legs'] = []
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)): g = empty((sx * .40, .04 + sy * .40, .30), b); ball((sx * .05, 0, -.13), (.115, .135, .19), G, g, seg=28); ball((sx * .06, -.03, -.27), (.12, .15, .055), G, g, seg=24); [ball((sx * .06 + (k - 1) * .07, -.165, -.285), (.026, .03, .02), RIM, g, seg=10) for k in range(3)]; c['legs'].append(g)
    cone((0, .74, .26), .07, .22, G, b, rot=(-math.pi / 2, 0, 0), v=20); c['pat'] = []; return c
def pose_turtle(c, t, pos=(0, 0, 0), yaw=0, pitch=0, roll=0, look=(0, 0), lid=.22, low=.1, brow=0, mouth=0, sad=0, neck=(0, 0, 0), head=(0, 0, 0), step=0, dist=0, squash=0, paws=(0, 0), ph=0, tuck=0):
    """neck: how far the head goes (x, forward, up). paws: lift of the front legs (0..1, forward). tuck: the head goes into the shell."""
    r = c['root']; s = c['scale']; r.location = pos; r.rotation_euler = (pitch, roll, yaw); r.scale = (s * (1 + .08 * squash), s * (1 + .08 * squash), s * (1 - .12 * squash)); q = dist * 7 / s; b = c['body']; b.location = (0, 0, math.sin(t * 1.7 + ph) * .008 + abs(math.sin(q)) * .035 * step); b.rotation_euler = (0, math.sin(q) * .05 * step, math.sin(q) * .04 * step)
    hp = V((neck[0], lerp(-.80 - neck[1], -.36, tuck), lerp(.66 + neck[2], .36, tuck))); c['head'].location = hp; c['head'].rotation_euler = (head[1], head[2], head[0]); st = V((0, -.40, .40)); e_ = hp + V((0, .10, .0)); rope(c['neck'], [st + (e_ - st) * u + V((0, -.03, -.09)) * math.sin(math.pi * u) for u in [i / 5 for i in range(6)]]); close = max(lid, blink(t, ph))
    for i, e in enumerate(c['eyes']): sd = -1 if i == 0 else 1; set_eye(e, sd, look, close, low, brow); e['b'].rotation_euler = (0, sd * (brow * .4 + .5 * sad), 0); brows(e, .75, .92)
    c['jaw'].scale = (.7 + .3 * min(1, mouth * 1.5), 1, .14 + 1.0 * mouth) if mouth > .06 else (0, 0, 0); c['jaw'].location = (0, -.232, -.005 - .028 * mouth); c['smile'].scale = (0, 0, 0) if mouth > .06 else (1, 1, 1 - 1.7 * sad); c['smile'].location = (0, 0, .01 * sad)
    for i, g in enumerate(c['legs']): p = q + (0 if i in (0, 3) else math.pi); lf = paws[i] if i < 2 else 0; g.rotation_euler = (math.sin(p) * .50 * step - 1.15 * lf, 0, 0); g.location.z = .30 + max(0, math.cos(p)) * .05 * step + .12 * lf
