"""9101: why can you erase a pencil but not a pen. Two worlds: a real sheet on a desk, and the inside of the sheet, where paper is a heap of
fibres. Times come from 9101.film.json (the dub's words). Straight cuts only.  python3 explainers/blender/story9101.py -- --list 10,200 --out out/x --pct 40 --samples 8"""
import bpy, sys, os, json, math
import numpy as np
from mathutils import Vector, Matrix, Euler
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
arg = lambda n, d: A[A.index('--' + n) + 1] if '--' + n in A else d
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = arg('out', 'frames'); PCT = int(arg('pct', 100)); SAMPLES = int(arg('samples', 24)); FPS = 24
V_ = json.load(open(HERE + '/9101.film.json')); LN = V_['lines']; END = V_['duration'] + .8; L = [l['start'] for l in LN]
strip = lambda s: ''.join(c for c in s if not '\u0591' <= c <= '\u05c7')
def Wd(i, w, dt=0): return next(x['s'] for x in LN[i]['words'] if w in strip(x['w'])) + dt
rng = np.random.default_rng(7); arr = lambda *a: np.array(a, float)
clamp = lambda x, a=0., b=1.: min(max(x, a), b)
def S01(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def k(t, a, b): return float(S01((t - a) / (b - a)))
mix = lambda a, b, q: a + (b - a) * q
lin = lambda c: (np.array(c, float) / 255) ** 2.2
bpy.ops.wm.read_factory_settings(use_empty=True); SC = bpy.context.scene; COL = SC.collection
# ---------------------------------------------------------------- materials
def mat(name, color=None, rough=.5, sss=0, metal=0, coat=0, bump=0, scale=60, sheen=0, trans=0, emit=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; I = b.inputs
    if color is None:
        a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'Col'; nt.links.new(a.outputs['Color'], I['Base Color'])
        if sss: pass
        if emit: g = nt.nodes.new('ShaderNodeAttribute'); g.attribute_name = 'Glow'; nt.links.new(g.outputs['Color'], I['Emission Color']); I['Emission Strength'].default_value = 1
    else: I['Base Color'].default_value = (*lin(color), 1)
    I['Roughness'].default_value = rough; I['Metallic'].default_value = metal; I['Coat Weight'].default_value = coat; I['Coat Roughness'].default_value = .12; I['Sheen Weight'].default_value = sheen; I['Transmission Weight'].default_value = trans
    if sss: I['Subsurface Weight'].default_value = sss; I['Subsurface Radius'].default_value = (1, .7, .5); I['Subsurface Scale'].default_value = .05
    if bump: n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 5; q = nt.nodes.new('ShaderNodeBump'); q.inputs['Strength'].default_value = bump; q.inputs['Distance'].default_value = .02; tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], n.inputs['Vector']); nt.links.new(n.outputs['Fac'], q.inputs['Height']); nt.links.new(q.outputs['Normal'], I['Normal'])
    return m
def mask_mat(name, color, rough=.45, grain=0):
    """ink on the sheet: seen where x (object) lies inside [x0, x1], with a fade; grain breaks it up like graphite; heat glows around hx"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; K = nt.links; b = N['Principled BSDF']; b.inputs['Roughness'].default_value = rough; o = N['Material Output']
    tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); K.new(tc.outputs['Object'], sx.inputs[0]); X = sx.outputs[0]
    def math_(op, a, c):
        n = N.new('ShaderNodeMath'); n.operation = op
        for i, v in enumerate((a, c)):
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: K.new(v, n.inputs[i])
        return n
    lo = math_('GREATER_THAN', X, -99.); hi = math_('LESS_THAN', X, 99.); al = math_('MULTIPLY', lo.outputs[0], hi.outputs[0]); fade = math_('MULTIPLY', al.outputs[0], 1.); last = fade.outputs[0]
    if grain:
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 34; n.inputs['Detail'].default_value = 4; K.new(tc.outputs['Object'], n.inputs['Vector']); g = math_('GREATER_THAN', n.outputs['Fac'], grain); last = math_('MULTIPLY', last, g.outputs[0]).outputs[0]
    d = math_('SUBTRACT', X, 0.); ab = N.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; K.new(d.outputs[0], ab.inputs[0]); rr = math_('DIVIDE', ab.outputs[0], .55); inv = math_('SUBTRACT', 1., rr.outputs[0]); inv.use_clamp = True; heat = math_('MULTIPLY', inv.outputs[0], 0.)
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; K.new(heat.outputs[0], mx.inputs['Factor']); mx.inputs[6].default_value = (*lin(color), 1); mx.inputs[7].default_value = (*lin((255, 120, 30)), 1); K.new(mx.outputs[2], b.inputs['Base Color']); b.inputs['Emission Color'].default_value = (*lin((255, 96, 20)), 1); K.new(heat.outputs[0], b.inputs['Emission Strength'])
    tr = N.new('ShaderNodeBsdfTransparent'); ms = N.new('ShaderNodeMixShader'); K.new(last, ms.inputs[0]); K.new(tr.outputs[0], ms.inputs[1]); K.new(b.outputs[0], ms.inputs[2]); K.new(ms.outputs[0], o.inputs['Surface'])
    m['_'] = 1; CTRL[name] = dict(lo=lo.inputs[1], hi=hi.inputs[1], fade=fade.inputs[1], hx=d.inputs[1], heat=heat.inputs[1]); return m
CTRL = {}
def ctl(name, **q):
    for a, v in q.items(): CTRL[name][a].default_value = v
# ---------------------------------------------------------------- meshes
GROUP = {}
def reg(o, g, parent=None):
    COL.objects.link(o); GROUP.setdefault(g, []).append(o); o.parent = parent; return o
def empty(g, parent=None): return reg(bpy.data.objects.new('e', None), g, parent)
def mesh(name, v, f, m, g, col=None, parent=None, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, p)) for p in v], [], [tuple(map(int, q)) for q in f]); me.materials.append(m)
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    if col is not None: a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[col, np.ones(len(v))].astype(np.float32).ravel())
    me.update(); return reg(bpy.data.objects.new(name, me), g, parent)
def lathe(name, zs, rf, cf, m, g, parent, n=72, cap=True):
    """a body along +z: rf(theta, z) -> radius, cf(theta, z, r) -> colour"""
    th = np.arange(n) * math.tau / n; v = []; c = []
    for z in zs: r = rf(th, z) * np.ones(n); v += list(np.stack([r * np.cos(th), r * np.sin(th), np.full(n, z)], 1)); c += list(np.broadcast_to(cf(th, z, r), (n, 3)))
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(zs) - 1) for j in range(n)]
    if cap: f += [tuple(range(n))[::-1], tuple((len(zs) - 1) * n + j for j in range(n))]
    return mesh(name, v, f, m, g, np.array(c), parent)
def rbox(name, size, r, m, g, parent, cf, n=22, shear=0, rough=0):
    """a rounded box centred on 0, coloured by cf(points)"""
    h = np.array(size) / 2; V = []; F = []
    for ax in range(3):
        for s in (-1, 1):
            u = np.linspace(-1, 1, n); a, b = np.meshgrid(u, u, indexing='ij'); p = np.zeros((n * n, 3)); p[:, ax] = s; p[:, (ax + 1) % 3] = a.ravel(); p[:, (ax + 2) % 3] = b.ravel(); o = len(V) * n * n
            idx = np.arange(n * n).reshape(n, n) + o; q = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4); F.append(q if s > 0 else q[:, ::-1]); V.append(p)
    p = np.concatenate(V); p = np.sign(p) * (1 - (1 - np.abs(p)) ** 1.0) * h; c = np.clip(p, -(h - r), h - r); d = p - c; l = np.linalg.norm(d, axis=1)[:, None]; q = c + np.where(l > 1e-6, d / np.maximum(l, 1e-6) * r, 0)
    if rough: q = q + rough * np.stack([np.sin(q[:, 1] * 23 + q[:, 2] * 31), np.sin(q[:, 0] * 27 + 1), np.sin(q[:, 0] * 19 + q[:, 1] * 29)], 1)
    col = cf(q); q[:, 0] += shear * q[:, 2]; return mesh(name, q, np.concatenate(F), m, g, col, parent)
def tubes(name, paths, r, m, g, parent=None, col=None, n=12):
    V, F, C = [], [], []; o = 0
    for pi, P in enumerate(paths):
        P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; u = np.cross(T[0], (0, 0, 1) if abs(T[0][2]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); rr = np.broadcast_to(r(np.linspace(0, 1, len(P))) if callable(r) else r, len(P))
        for i, p in enumerate(P):
            u = u - T[i] * (u @ T[i]); u /= np.linalg.norm(u); w = np.cross(T[i], u); a = np.arange(n) * math.tau / n; V += list(p + rr[i] * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w))
        for i in range(len(P) - 1): F += [(o + i * n + j, o + i * n + (j + 1) % n, o + (i + 1) * n + (j + 1) % n, o + (i + 1) * n + j) for j in range(n)]
        F += [tuple(o + j for j in range(n))[::-1], tuple(o + (len(P) - 1) * n + j for j in range(n))]; o += len(P) * n
    return mesh(name, V, F, m, g, None if col is None else np.broadcast_to(col, (len(V), 3)), parent)
def ribbon(name, P, w, m, g, parent=None, z=.004):
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.stack([-T[:, 1], T[:, 0]], 1); a = P + N * w / 2; b = P - N * w / 2; n = len(P)
    v = np.r_[np.c_[a, z + np.arange(n) * 1e-5], np.c_[b, z + np.arange(n) * 1e-5]]; return mesh(name, v, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], m, g, None, parent)
FONT = bpy.data.fonts.load(HERE + '/fonts/GveretLevin.ttf')
def text(s, size, m, g, parent, loc):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = s[::-1]; cu.font = FONT; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.resolution_u = 10; o = bpy.data.objects.new('t', cu); COL.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    me.materials.clear(); me.materials.append(m); q = reg(bpy.data.objects.new('text', me), g, parent); q.location = loc; xs = [v.co.x for v in me.vertices]; q['x0'], q['x1'] = min(xs), max(xs); return q
# ---------------------------------------------------------------- the tools (tip at the origin, body along +z)
VC = mat('paint', rough=.32, coat=.5); WOODM = mat('matte', rough=.62, bump=.25, scale=30); RUB = mat('rubber', rough=.72, sss=.15, bump=.3, scale=26); STEEL = mat('steel', (210, 214, 222), .18, metal=1); BRASS = mat('brass', (250, 206, 120), .34, metal=1); GRITTY = mat('gritty', rough=.95, bump=1., scale=38)
def pencil(g, s=1.):
    e = empty(g); hexr = lambda th: .5 / np.cos((th + math.pi / 6) % (math.pi / 3) - math.pi / 6); cone = lambda z: .05 + (.36 * z)
    def cf(th, z, r):
        body = (hexr(th) <= cone(z) + 1e-6)[:, None]; wood = lin((236, 196, 142)) * (1 + .12 * np.sin(th * 9 + z * 3))[:, None]; lead = lin((46, 47, 54)); c = np.where(body, lin((236, 84, 66)), wood if z > .46 else lead)
        return c
    lathe('pencil', np.r_[0, .02, np.linspace(.05, .44, 6), .47, np.linspace(.5, 1.75, 150), 2.5, 7.0], lambda th, z: np.minimum(cone(z), hexr(th)) * (.55 if z == 0 else 1), cf, WOODM, g, e, 300)
    lathe('band', [7.0, 7.02, 7.55, 7.57], lambda th, z: .53 + .02 * (7.01 < z < 7.56), lambda th, z, r: lin((232, 184, 70)), VC, g, e); e.scale = (s,) * 3; return e
def pen(g, s=1., body=(248, 246, 240), accent=(30, 84, 214), rubber=False):
    e = empty(g); b = lathe('ball', [0, .01, .03, .06, .1, .16], lambda th, z: math.sqrt(max(1e-4, .1 ** 2 - (z - .1) ** 2)), lambda th, z, r: lin((210, 214, 222)), STEEL, g, e, 32)
    lathe('nib', np.r_[.13, np.linspace(.15, 1.0, 8), 1.02, 1.12], lambda th, z: .115 + .235 * clamp((z - .13) / .87) ** .8, lambda th, z, r: lin((226, 178, 92)), BRASS, g, e)
    def rf(th, z): return (.36 + .12 * float(S01((z - 1.1) / .5))) * (1 + (.03 * math.sin(z * 26) if 1.6 < z < 3 else 0))
    lathe('barrel', np.r_[1.1, 1.13, np.linspace(1.2, 3.1, 70), 3.2, 6.6, 6.75, 6.8], lambda th, z: rf(th, z) * (1 if z < 6.7 else .9), lambda th, z, r: lin(accent if z < 3.12 or z > 6.55 else body), VC, g, e)
    if rubber: lathe('rubber', 6.8 + np.r_[0, .02, .3, np.linspace(.32, .62, 8)], lambda th, z: .34 * math.sqrt(max(.0004, 1 - (max(0, z - 7.1) / .33) ** 2)), lambda th, z, r: lin((236, 232, 250)), RUB, g, e)
    e.scale = (s,) * 3; return e
def eraser(g, s=1.):
    e = empty(g); rbox('block', (2.5, 1.25, .9), .16, RUB, g, e, lambda p: np.broadcast_to(lin((250, 248, 244)), p.shape), rough=.004)
    def cf(p): return np.where((np.abs(p[:, 0] - .1) < .13)[:, None], lin((255, 214, 90)), np.where((p[:, 0] < .1)[:, None], lin((38, 110, 130)), lin((236, 96, 78))))
    q = rbox('sleeve', (1.5, 1.30, .95), .15, VC, g, e, cf, n=40); q.location = (-.46, 0, 0); e.scale = (s,) * 3; return e
def duo(g, s=1.):
    """the old two colour eraser: a soft red half and a gritty blue half"""
    e = empty(g); red = rbox('red', (1.5, 1.2, .62), .13, RUB, g, e, lambda p: np.broadcast_to(lin((226, 92, 78)), p.shape), rough=.004); red.location = (-.746, 0, 0)
    blue = rbox('blue', (1.5, 1.2, .62), .13, GRITTY, g, e, lambda p: lin((66, 108, 190)) * rng.uniform(.72, 1.25, len(p))[:, None], n=60, rough=.003); blue.location = (.746, 0, 0); e.scale = (s,) * 3; return e
# ---------------------------------------------------------------- the inside of the paper
NF, KP = 15500, 10; Z0 = 1.6; FY = -1.6
def build_fibres():
    c = np.stack([rng.uniform(-3.5, 3.5, NF), rng.uniform(-1.75, 3.2, NF), rng.uniform(-Z0, 0, NF)], 1); th = rng.uniform(0, math.pi, NF); LL = rng.uniform(.6, 1.5, NF); s = np.linspace(-.5, .5, KP)
    d = np.stack([np.cos(th), np.sin(th), rng.normal(0, .06, NF)], 1); n = np.stack([-np.sin(th), np.cos(th), 0 * th], 1); ph = rng.uniform(0, 6.28, (NF, 2)); am = rng.uniform(.02, .085, (NF, 2))
    P = c[:, None] + d[:, None] * (s[None, :, None] * LL[:, None, None]) + n[:, None] * (am[:, :1] * np.sin(s[None] * 6.5 + ph[:, :1]))[..., None]; P[..., 2] += am[:, 1:] * .6 * np.sin(s[None] * 5 + ph[:, 1:])
    P[..., 1] = np.maximum(P[..., 1], FY + rng.normal(0, .035, (NF, 1)) + .02 * np.sin(s * 9)[None]); top = rng.normal(0, .03, (NF, 1)); P[..., 2] = np.clip(P[..., 2], -Z0 - top, top)
    loose = rng.random(NF) < .05; P[loose, :, 2] += np.where(c[loose, 2] > -.12, 1, 0)[:, None] * rng.uniform(.04, .2, loose.sum())[:, None] * np.maximum(0, s * 2)[None] ** 2
    return P.astype(np.float32), rng.uniform(.018, .034, NF) * (1 + .0 * th)
FP, FR = build_fibres(); FR = np.repeat(FR[:, None], KP, 1); FR *= np.array([.12, .72, .95, 1, 1, 1, 1, .95, .72, .12]); TONE = rng.uniform(.80, 1.05, (NF, 1, 1)) * lin((255, 240, 214)); TONE = np.broadcast_to(TONE, (NF, KP, 3)).copy(); FN = rng.uniform(-1, 1, (NF, 1)) + .35 * rng.uniform(-1, 1, (NF, KP))
FIBM = mat('fibre', rough=.62, sheen=.15, emit=True)
def hair(name, P, R, C, g, m=None, parent=None):
    n, kp = P.shape[:2]; c = bpy.data.hair_curves.new(name); c.add_curves([kp] * n); c.points.foreach_set('position', P.astype(np.float32).ravel()); c.attributes.new('radius', 'FLOAT', 'POINT').data.foreach_set('value', np.broadcast_to(R, (n, kp)).astype(np.float32).ravel())
    for a, v in (('Col', C), ('Glow', np.zeros((n, kp, 3)))): c.attributes.new(a, 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.concatenate([np.broadcast_to(v, (n, kp, 3)), np.ones((n, kp, 1))], -1).astype(np.float32).ravel())
    c.materials.append(m or FIBM); return reg(bpy.data.objects.new(name, c), g, parent)
def hset(o, P=None, R=None, C=None, G=None):
    d = o.data
    if P is not None: d.points.foreach_set('position', P.astype(np.float32).ravel())
    if R is not None: d.attributes['radius'].data.foreach_set('value', np.asarray(R, np.float32).ravel())
    for a, v in (('Col', C), ('Glow', G)):
        if v is not None: d.attributes[a].data.foreach_set('color', np.concatenate([v, np.ones(v.shape[:2] + (1,))], -1).astype(np.float32).ravel())
    d.update_tag()
SLAB = hair('slab', FP, FR, TONE, 'FIB'); SC.cycles_curves.shape = 'THICK'; SC.cycles_curves.subdivisions = 2
STATE = {'slab': None}
def slab(key, R=None, C=None, G=None):
    if STATE['slab'] == key: return
    hset(SLAB, None, FR if R is None else R, TONE if C is None else C, np.zeros((NF, KP, 3)) if G is None else G); STATE['slab'] = key
BLUE, PURPLE = lin((24, 66, 214)), lin((128, 52, 190))
def ink(cx, half, cy, wide, depth, colour, edge=.09):
    """how much ink sits in every fibre point: a trough under the stroke (|x-cx| < half), wide on top, soaked down to depth, uneven along the fibres"""
    x = np.maximum(np.abs(FP[..., 0] - cx) - half, 0); y = FP[..., 1] - cy; z = np.minimum(FP[..., 2], 0); d = np.sqrt((x / wide) ** 2 + (y / (wide * 1.25)) ** 2 + (z / max(depth, 1e-3)) ** 2) + .17 * FN; a = S01((1 - d) / edge + .5)[..., None]; return a, TONE * (1 - a) + colour * (.75 + .25 * TONE / TONE.max()) * a
# graphite flakes: one mesh, six sided plates
NFL = 330; FLX = np.sort(rng.uniform(-1.15, 1.05, NFL)); FLY = rng.normal(0, .12, NFL) - .75; FLZ = rng.uniform(.03, .10, NFL); FLS = rng.uniform(.035, .085, NFL); FLR = rng.uniform(0, 6.28, (NFL, 3)) * (.09, .09, 1); FLD = rng.uniform(0, 1, NFL)
hexa = np.array([[math.cos(i * math.pi / 3), math.sin(i * math.pi / 3), z] for z in (.12, -.12) for i in range(6)]) * (1, .8, 1); FF = [tuple(range(6)), tuple(range(11, 5, -1))] + [(i, 6 + i, 6 + (i + 1) % 6, (i + 1) % 6) for i in range(6)]
def rots(R):
    cx, cy, cz, sx, sy, sz = *np.cos(R).T, *np.sin(R).T; return np.stack([np.stack([cy * cz, sx * sy * cz - cx * sz, cx * sy * cz + sx * sz], -1), np.stack([cy * sz, sx * sy * sz + cx * cz, cx * sy * sz - sx * cz], -1), np.stack([-sy, sx * cy, cx * cy], -1)], 1)
def flake_verts(P, R, S): return (np.einsum('nij,kj->nki', rots(R), hexa) * S[:, None, None] + P[:, None]).reshape(-1, 3)
GRAPH = mat('graphite', (40, 41, 50), .3, metal=.55); FLK = mesh('flakes', flake_verts(np.stack([FLX, FLY, FLZ], 1), FLR, FLS), [tuple(12 * n + i for i in f) for n in range(NFL) for f in FF], GRAPH, 'FLK', smooth=False)
def flakes(P, R, S): FLK.data.vertices.foreach_set('co', flake_verts(P, R, S).astype(np.float32).ravel()); FLK.data.update()
FREST = np.stack([FLX, FLY, FLZ], 1)
# loose bits torn from the paper
NB = 420; BIT0 = np.stack([rng.uniform(-.4, .4, NB), rng.uniform(-.4, .4, NB), rng.uniform(-.05, .05, NB)], 1); BV = np.stack([rng.normal(0, 1.5, NB), rng.normal(-.4, 1.3, NB), rng.uniform(1.4, 3.6, NB)], 1); BT = rng.uniform(0, 1, NB); BA = rng.uniform(0, 6.28, (NB, 2)); bs = np.linspace(-.5, .5, 5); BITS = hair('bits', np.zeros((NB, 5, 3)), .017, np.broadcast_to(lin((250, 242, 226)), (NB, 5, 3)), 'BITS')
# spaghetti round a fork
FORKM = mat('fork', (222, 226, 234), .16, metal=1); FORK = empty('FORK')
tines = [[(x, .10 * math.sin(s * 2.4) , .0 + s * 1.5) for s in np.linspace(0, 1, 14)] for x in (-.27, -.09, .09, .27)]; tubes('tines', tines, lambda s: .022 + .022 * np.minimum(1, s * 4), FORKM, 'FORK', FORK)
lathe('neck', np.r_[1.45, 1.5, np.linspace(1.6, 2.4, 14), 3.2, 6], lambda th, z: np.sqrt((np.cos(th) * (.34 - .24 * float(S01((z - 1.55) / .8)) + .05 * max(0, z - 3.2) / 3)) ** 2 + (np.sin(th) * .07) ** 2), lambda th, z, r: lin((222, 226, 234)), FORKM, 'FORK', FORK, 40)
NS, KS = 120, 64; sq = np.linspace(0, 1, KS); nz, nr, na, nd = rng.uniform(.12, .95, NS), rng.uniform(.30, .52, NS), rng.uniform(0, 6.28, NS), rng.uniform(1.6, 3.4, NS)
def nest(q):
    a = na[:, None] + sq[None] * nd[:, None] * 6.28 * q; r = nr[:, None] * (.75 + .5 * np.sin(math.pi * np.clip(nz, 0, 1))[:, None]) * (.55 + .45 * q) * (1 + .06 * np.sin(sq * 21 + na[:, None])); z = nz[:, None] * (.35 + .65 * q) + .07 * np.sin(sq * 9 + na[:, None] * 3) - .06; P = np.stack([r * np.cos(a), r * np.sin(a) * .85, z], -1)
    tail = (np.arange(NS) % 5 == 0); w = np.clip((sq - .72) / .28, 0, 1) ** 1.6; P[tail, :, 2] -= w[None] * rng_t[tail][:, None]; return P
rng_t = rng.uniform(.5, 1.5, NS); NEST = hair('nest', nest(1.), .030, np.broadcast_to(lin((252, 232, 186)), (NS, KS, 3)), 'FORK', parent=FORK)
# ---------------------------------------------------------------- the sheet on the desk
PAPER = mat('sheet', (255, 249, 235), .82, bump=.35, scale=90); DESK = mat('desk', (54, 132, 138), .55); g = 'PAGE'
SHEET = empty(g); q = rbox('sheet', (5.4, 7.4, .05), .024, PAPER, g, SHEET, lambda p: np.ones(p.shape)); q.location = (0, 0, -.026)
for i in range(9): r_ = ribbon('rule%d' % i, [(-2.6, 2.9 - i * .75), (0, 2.9 - i * .75), (2.6, 2.9 - i * .75)], .014, mat('rule%d' % i, (176, 208, 226), .8), g, SHEET, .001)
dk = mesh('desk', [(-40, -30, -.06), (40, -30, -.06), (40, 40, -.06), (-40, 40, -.06)], [(0, 1, 2, 3)], DESK, 'DESK')
def scrib(x0, x1, y, a, n=17, seed=1):
    r = np.random.default_rng(seed); s = np.linspace(0, 1, 1500); tri = 2 * np.abs((s * n) % 1 - .5) * 2 - 1; tri = np.convolve(np.pad(tri, 13, 'edge'), np.ones(27) / 27, 'valid'); return np.stack([mix(x0, x1, s) + .10 * tri, y + a * tri * (1 + .15 * np.sin(s * 31 + seed)) + .05 * np.sin(s * 7)], 1)
ribbon('lead', scrib(-1.35, .75, 1.05, .40), .10, mask_mat('LEAD', (62, 63, 72), .4, grain=.43), 'MARK', SHEET); ribbon('inkline', scrib(-1.35, .75, -.55, .40, seed=4), .085, mask_mat('INK', (24, 62, 206), .3), 'MARK', SHEET)
SECRET = text('הסוד שלי', 1.35, mask_mat('SECRET', (118, 44, 190), .35), 'SECRET', SHEET, (0, .35, .008)); FOLLOW = text('תעקבו', 1.7, mask_mat('FOLLOW', (62, 63, 72), .45, grain=.40), 'FOLLOW', SHEET, (0, .35, .008))
cr = rng.uniform(0, 1, (70, 6)); oct_ = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]]); cs_ = np.linspace(-.5, .5, 6)
CRB = hair('crumbs', np.zeros((70, 6, 3)), .02, lin((196, 190, 190)) * (.75 + .4 * cr[:, 5])[:, None, None] * np.ones((70, 6, 3)), 'CRB')
def crumbs(x):
    c = np.stack([mix(-1.45, 1.05, cr[:, 0]), 1.05 + (cr[:, 1] - .5) * 1.7, np.full(70, .03)], 1); a = cr[:, 3] * 6.28 + cs_[:, None] * (cr[:, 4] * 5 - 2.5); l = (.08 + .16 * cr[:, 2]); P = c[:, None] + np.stack([np.cos(a.T) * cs_[None], np.sin(a.T) * cs_[None], 0 * a.T], -1) * l[:, None, None]; hset(CRB, P, np.where(c[:, 0] < x, .014 + .014 * cr[:, 4], 0)[:, None] * np.array([.4, 1, 1.1, 1.1, 1, .4]))
PC, PN, ER, DU, EP = pencil('PC'), pen('PN'), eraser('ER'), duo('DU'), pen('EP', body=(150, 92, 216), accent=(104, 48, 178), rubber=True)
# ---------------------------------------------------------------- the freezer
ICE = mat('ice', (206, 236, 250), .5, sss=.4, bump=.6, scale=7); FROST = mat('frost', (244, 251, 255), .85, sss=.4, bump=.8, scale=16); CUBE = mat('cube', (214, 240, 252), .08, trans=.85); g = 'FRZ'
for pts in ([(-2.5, 2.2, -.6), (2.5, 2.2, -.6), (2.5, 2.2, 5.1), (-2.5, 2.2, 5.1)], [(-2.5, -4, -.6), (2.5, -4, -.6), (2.5, 2.2, -.6), (-2.5, 2.2, -.6)], [(-2.5, 2.2, -.6), (-2.5, 2.2, 5.1), (-2.5, -4, 5.1), (-2.5, -4, -.6)], [(2.5, 2.2, -.6), (2.5, -4, -.6), (2.5, -4, 5.1), (2.5, 2.2, 5.1)], [(-2.5, 2.2, 5.1), (2.5, 2.2, 5.1), (2.5, -4, 5.1), (-2.5, -4, 5.1)]): mesh('wall', pts, [(0, 1, 2, 3)], ICE, g)
for i in range(40):
    e_ = i % 4; x = (-2.5, 2.5, rng.uniform(-2.6, 2.6), rng.uniform(-2.6, 2.6))[e_]; y = 2.2; z = (rng.uniform(-.6, 5), rng.uniform(-.6, 5), -.6, 5.1)[e_]; s = rng.uniform(.35, .95); me = lathe('mound', np.linspace(-1, 1, 14), lambda th, zz: math.sqrt(max(1e-4, 1 - zz * zz)) * (1 + .10 * np.sin(th * 5 + zz * 6)), lambda th, zz, r: lin((244, 251, 255)), FROST, g, None, 28); me.location = (x, y, z); me.scale = (s, s * .8, s * .55)
for i in range(13): x = -2.4 + i * .4; h = rng.uniform(.3, .95); ic = lathe('icicle', np.linspace(0, 1, 8), lambda th, z: .16 * (1 - z) ** .8 + .004, lambda th, z, r: lin((226, 244, 252)), CUBE, g, None, 16); ic.rotation_euler = (math.pi, 0, 0); ic.location = (x, rng.uniform(-1.4, .8), 5.12); ic.scale = (1, 1, h * 1.3)
for x, y, z, a in ((-1.55, -.9, -.18, .3), (-.75, -1.3, -.2, 1.0), (1.45, -1.0, -.18, .7), (-1.25, -1.0, .58, .8)): c = rbox('icecube', (.8, .8, .8), .12, CUBE, g, None, lambda p: np.ones(p.shape)); c.location = (x, y, z); c.rotation_euler = (.0, .0, a)
PP = empty(g); pb = rbox('pop', (.95, .42, 1.7), .2, VC, g, PP, lambda p: np.where((p[:, 2] > .15)[:, None], lin((255, 92, 110)), np.where((p[:, 2] > -.4)[:, None], lin((255, 190, 70)), lin((80, 200, 170)))), n=40); ps = rbox('stick', (.22, .08, .9), .035, WOODM, g, PP, lambda p: np.broadcast_to(lin((232, 196, 146)), p.shape)); ps.location = (0, 0, -1.2); PP.location = (1.72, .5, .92); PP.rotation_euler = (-.12, .16, -.25); PP.scale = (.85,) * 3
NSN = 170; SNP = rng.uniform(0, 1, (NSN, 4)); SNOW = hair('snow', np.zeros((NSN, 4, 3)), .02, np.ones((NSN, 4, 3)), g)
def snow(t): p = np.stack([-2.4 + 4.8 * SNP[:, 0] + .25 * np.sin(t * 1.4 + SNP[:, 3] * 6), -3.4 + 4.6 * SNP[:, 1], -.5 + (SNP[:, 2] * 5.6 - t * (.5 + .5 * SNP[:, 3])) % 5.6], 1); r = .012 + .022 * SNP[:, 3]; hset(SNOW, p[:, None] + np.array([-.6, -.2, .2, .6])[None, :, None] * r[:, None, None] * (1, 0, 0), r[:, None] * np.array([.6, 1, 1, .6]))
# the light that shines through the hole
SUNM = bpy.data.materials.new('glow'); SUNM.use_nodes = True; SUNM.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (1, .50, .10, 1); SUNM.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 5.; HL = lathe('disc', [0, .01], lambda th, z: 1.6, lambda th, z, r: lin((255, 200, 90)), SUNM, 'HOLE', None); HL.location = (0, -.2, -2.7); HL.visible_camera = False
# ---------------------------------------------------------------- light, camera, world
def area(loc, at, e, size, c):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = e; l.size = size; l.color = c; o = bpy.data.objects.new('a', l); COL.objects.link(o); o.location = loc; o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
area((-4.5, -5, 7), (0, 0, 0), 620, 3.2, (1, .95, .87)); area((5.5, -4, 4.5), (0, 0, 0), 190, 4, (.82, .92, 1)); FL = area((0, -4.6, 4.7), (0, 1.2, 1.4), 210, 2.6, (.93, .97, 1)); GROUP['FRZ'].append(FL); FL2 = area((0, -8.5, 1.8), (0, 1, 1.6), 150, 3, (1, .97, .93)); GROUP['FRZ'].append(FL2); RIM = area((2, 6.5, 4), (0, 0, 0), 420, 3, (1, .86, .7))
w = bpy.data.worlds.new('w'); SC.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; lp = nt.nodes.new('ShaderNodeLightPath'); b2 = nt.nodes.new('ShaderNodeBackground'); mx = nt.nodes.new('ShaderNodeMixShader'); bg.inputs[0].default_value = (.8, .9, 1, 1); bg.inputs[1].default_value = .55
tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); rp = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Window'], sp.inputs[0]); nt.links.new(sp.outputs[1], rp.inputs[0]); rp.color_ramp.elements[0].color = (*lin((16, 78, 92)), 1); rp.color_ramp.elements[1].color = (*lin((70, 176, 172)), 1); nt.links.new(rp.outputs[0], b2.inputs[0]); nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); nt.links.new(bg.outputs[0], mx.inputs[1]); nt.links.new(b2.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], nt.nodes['World Output'].inputs[0])
cam = bpy.data.cameras.new('c'); CAM = bpy.data.objects.new('c', cam); COL.objects.link(CAM); SC.camera = CAM; cam.sensor_fit = 'VERTICAL'; cam.clip_start = .02
def shot(pos, look, fov=40, f=9., roll=0):
    p, l = Vector(pos), Vector(look); CAM.location = p; e = (l - p).to_track_quat('-Z', 'Y').to_euler(); CAM.rotation_euler = e; cam.angle = math.radians(fov); cam.dof.use_dof = f > 0; cam.dof.focus_distance = (l - p).length; cam.dof.aperture_fstop = f
def glide(t, keys):
    """keys (t, pos, look, fov): a smooth path through them"""
    if t <= keys[0][0]: q = keys[0]; return shot(*q[1:3], q[3])
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]: u = k(t, a[0], b[0]); return shot(mix(arr(*a[1]), arr(*b[1]), u), mix(arr(*a[2]), arr(*b[2]), u), mix(a[3], b[3], u))
    q = keys[-1]; shot(*q[1:3], q[3])
def show(*gs):
    for n, os_ in GROUP.items():
        for o in os_: o.hide_render = n not in gs
def put(e, tip, rot=(0, 0, 0), s=None):
    e.location = tuple(map(float, tip)); e.rotation_euler = Euler(rot, 'XYZ')
    if s is not None: e.scale = (s,) * 3
def down(e, end, rot, s, length=7.42):
    """the rubber end of the pen at a point: the pen stands on its head"""
    M_ = Euler(rot, 'XYZ').to_matrix().to_4x4() @ Matrix.Rotation(math.pi, 4, 'X'); e.rotation_euler = M_.to_euler(); e.scale = (s,) * 3; e.location = Vector(end) + (Euler(rot, 'XYZ').to_matrix() @ Vector((0, 0, length * s)))
def sheet(loc=(0, 0, 0), rot=(0, 0, 0), s=1.): SHEET.location = loc; SHEET.rotation_euler = rot; SHEET.scale = (s,) * 3
FULL = dict(lo=-99., hi=99., fade=1., heat=0.)
rub = lambda t, f=2.6: math.sin(t * math.tau * f)
# ---------------------------------------------------------------- the scenes
def s_hook(t):
    show('PAGE', 'DESK', 'MARK', 'ER', 'PC', 'PN', 'CRB'); sheet(); ctl('LEAD', **FULL); ctl('INK', **FULL); no = Wd(0, 'אבל')
    e = clamp(t / (no - .1)); x = mix(-1.5, .45, e ** .9); ctl('LEAD', lo=x + .35 if x < .4 else 9.); crumbs(x - .3)
    if t < no: put(ER, (x, 1.05 + .28 * rub(t, 3.2), .30), (0, .10, .5 + .05 * rub(t, 3.2)), .62)
    else: u = k(t, no, no + .35); xx = mix(.45, -.35, u) + .5 * u * math.sin((t - no - .3) * 9) * (t > no + .3); put(ER, (xx, mix(1.05, -.55, u), .30 + .7 * math.sin(math.pi * u)), (0, .10, .5 + .08 * math.sin(t * 30) * u), .62)
    put(PC, (1.02, 1.28, .02), (-.62, .30, 0), .40); put(PN, (1.0, -.38, .02), (-.42, .62, 0), .36); glide(t, [(0, (0, -5.3, 8.6), (.1, .55, .1), 38), (2.95, (.1, -4.7, 7.7), (.1, .4, .1), 38)])
CUT1 = L[1] - .12; DIVE = Wd(1, 'לתוך') + .05
def s_dive(t):
    show('PAGE', 'DESK', 'MARK', 'PN', 'PC'); sheet(); ctl('LEAD', **{**FULL, 'lo': 90.}); ctl('INK', **FULL); put(PC, (1.02, 1.28, .02), (-.62, .30, 0), .40); put(PN, (1.0, -.38, .02), (-.42, .62, 0), .36); u = clamp((t - CUT1) / (DIVE - CUT1)) ** 2.4; glide(u, [(0, (.1, -4.7, 7.7), (.1, .4, .1), 38), (1, (-.1, -.85, .32), (-.1, -.5, 0), 46)])
def s_land(t):
    show('FIB'); slab('clean'); u = 1 - (1 - clamp((t - DIVE) / (L[2] - .1 - DIVE))) ** 3; a = arr(0, -.3, 3.4), arr(0, .35, 0); b = arr(-.5, -4.7, 1.75), arr(0, -.3, -.42); shot(mix(a[0], b[0], u), mix(a[1], b[1], u), mix(52, 40, u))
FORKT = Wd(2, 'כמו') - .05
def s_heap(t): show('FIB'); slab('clean'); glide(t, [(L[2] - .1, (-.5, -4.7, 1.75), (0, -.3, -.42), 40), (FORKT, (.95, -2.55, .42), (.0, -.75, -.22), 42)])
def s_fork(t):
    show('FIB', 'FORK'); slab('clean'); sp_ = Wd(2, 'ספגטי'); q = k(t, FORKT + .1, sp_ + .05); a = k(t, FORKT, FORKT + .25); up = k(t, sp_ - .05, sp_ + .55); hset(NEST, nest(max(q, .02)), np.full((NS, KS), .030 * min(1, q * 4))); z = mix(1.5, -.18, a) + up * 1.05
    put(FORK, (0, -.5, z), (-.18 + .10 * up, .10, .2)); FORK.rotation_euler = (Euler((-.22 + .12 * up, .12, 0)).to_matrix() @ Matrix.Rotation(q * 9.5 + .5, 3, 'Z')).to_euler(); glide(t, [(FORKT, (.2, -5.0, 2.3), (0, -.4, .35), 40), (sp_ + .6, (0, -4.9, 2.0), (0, -.45, .95), 40)])
def drop(t, tip_x):
    """flakes that have been laid down so far, falling from the lead and settling"""
    age = np.clip((tip_x - FLX) / .9, 0, 1); lay = tip_x >= FLX; z = FLZ + .16 * (1 - S01(age * 3)) + .05 * np.abs(np.sin(age * 9)) * (1 - np.clip(age * 2.2, 0, 1)); P = np.stack([FLX, FLY, z], 1); flakes(P, FLR + (1 - S01(age * 2.4))[:, None] * (1.2, .8, 2), FLS * lay)
CLOSE = Wd(3, 'הוא') - .05
def s_draw(t):
    show('FIB', 'PC', 'FLK'); slab('clean'); a, b = L[3] + .15, CLOSE - .15; x = mix(-1.15, 1.25, S01((t - a) / (b - a))); d = 1 - k(t, L[3] - .15, a); drop(t, x); put(PC, (x, -.75, .05 + 1.5 * d + .02 * math.sin(t * 40)), (.30, .42, 0), 1.0); glide(t, [(L[3] - .2, (-.5, -5.6, 2.1), (-.1, -.6, .55), 40), (CLOSE, (.2, -5.0, 1.8), (.25, -.6, .45), 40)])
def s_flakes(t):
    show('FIB', 'FLK'); slab('clean'); h = Wd(3, 'יושבים'); j = np.clip((t - h + .1 - FLD * .25) / .32, 0, 1); P = FREST.copy(); P[:, 2] += .16 * np.sin(math.pi * j) * (.5 + FLD); flakes(P, FLR + np.sin(math.pi * j)[:, None] * (.5, .4, 0), FLS); glide(t, [(CLOSE, (-1.2, -2.6, .75), (-.35, -.75, -.02), 36), (L[4], (.75, -2.35, .55), (.15, -.75, .0), 36)])
STICK = Wd(4, 'הפירורים') - .05; stick_loc = np.stack([rng.uniform(.36, 1.16, NFL), rng.uniform(-.52, .52, NFL), np.full(NFL, -.47)], 1)
def s_erase(t):
    show('FIB', 'FLK', 'ER'); slab('clean'); a, b = L[4] + .1, STICK; u = S01((t - a) / (b - a)); x = mix(-2.3, .55, u); d = 1 - k(t, L[4] - .2, a); z = .47 + 1.4 * d
    put(ER, (x, -.75, z + .015 * rub(t, 7)), (0, .03 * rub(t, 7), 0), 1.0); hit = (x + 1.12 > FLX) & (d < .05); P = FREST.copy(); P[:, 2] += 0; P[hit, 0] = np.minimum(x + stick_loc[hit, 0], 9); P[hit, 2] = .02; flakes(P, FLR, FLS * ~hit); glide(t, [(L[4] - .2, (-.3, -6.6, 2.5), (-.1, -.7, .4), 40), (STICK, (.2, -6.3, 2.2), (.3, -.7, .4), 40)])
def s_stuck(t):
    show('FIB', 'FLK', 'ER'); slab('clean'); u = k(t, STICK, STICK + .75); c = k(t, Wd(4, 'והדף') - .1, Wd(4, 'והדף') + .5); R = Euler((mix(0, -1.02, u), .06 * math.sin(t * 2), mix(0, -.22, u)), 'XYZ'); p = arr(mix(.55, -.35, u), mix(-.75, -.45, u), mix(.47, 1.55, u) + .06 * math.sin(t * 3) + c * .35); ER.location = p; ER.rotation_euler = R; ER.scale = (1,) * 3; Rm = np.array(R.to_matrix()); P = stick_loc @ Rm.T + p; rr = np.tile(np.array(R), (NFL, 1)) + FLR * (1, 1, 0); flakes(P, rr, FLS * 1.15); glide(t, [(STICK, (.2, -6.3, 2.2), (.25, -.6, .75), 40), (L[5] - .3, (.1, -5.4, 1.9), (.12, -.6, .95), 40)])
PNY = -1.42
def s_pen(t):
    show('FIB', 'PN'); a = L[5]; b = Wd(5, 'נוזלי'); x = mix(-.75, .55, S01((t - a - .15) / (b + .35 - a - .15))); d = 1 - k(t, a - .3, a + .1); h = max(0, x + .75) / 2; on = 1 if t > a + .1 else 0; f = round(t * FPS); al, C = ink(-.75 + h, h, PNY, .25 * on + 1e-3, .26, BLUE); slab(('pen', f), C=C); put(PN, (x, PNY, .0 + 1.6 * d), (.26, .40, 0), 1.0); glide(t, [(a - .3, (-.3, -5.9, 1.9), (-.1, -1.3, .45), 40), (SOAK, (.25, -5.5, 1.5), (.05, -1.3, .3), 40)])
SOAK = Wd(5, 'הוא') - .1
def s_soak(t):
    show('FIB', 'PN'); u = S01((t - SOAK - .1) / 1.5) ** .8; f = round(t * FPS); al, C = ink(-.1, .65 * (1 - .15 * u), PNY, .25 + .16 * u, .26 + 1.12 * u, BLUE); slab(('soak', f), C=C); put(PN, (.55, PNY, .0), (.26, .40, 0), 1.0); glide(t, [(SOAK, (.1, -5.3, .75), (0, -1.4, -.25), 40), (DYE, (-.15, -4.7, -.15), (-.05, -1.5, -.62), 40)])
DYE = Wd(5, 'וצובע') - .05
def s_dye(t): show('FIB'); al, C = ink(-.1, .55, PNY, .41, 1.38, BLUE); slab('dyed', C=C); glide(t, [(DYE, (-1.0, -3.9, -.1), (-.3, -1.5, -.5), 36), (L[6] - .2, (.7, -3.5, -.45), (.05, -1.5, -.75), 34)])
def s_duo(t):
    show('FIB', 'DU'); al, C = ink(0, .8, -.2, .34, .5, BLUE); slab('stroke', C=C); a = L[6] - .2; u = k(t, a, a + .5); b = k(t, Wd(6, 'הכחול') - .25, Wd(6, 'הכחול') + .3); bob = .05 * math.sin(t * 3.2)
    put(DU, (mix(0, -.30, b), -.5, mix(3.4, 1.05, u) + bob), (.34, mix(.10, .16, b), mix(2.6, .20, u) - .42 * b), mix(.80, .95, b)); glide(t, [(a, (0, -6.0, 2.4), (0, -.5, .75), 40), (L[7] - .2, (.2, -5.4, 2.2), (.05, -.5, .85), 40)])
HOLE = Wd(7, 'עד') - .05; cr_n = .10 * FN
def crater(q):
    """the paper scraped away: a rough bowl that goes all the way through at q=1"""
    r = np.hypot(FP[..., 0] / 1.15, FP[..., 1] + .2) + cr_n; depth = 1.9 * q; rim = .78 * min(1, .35 + q); prof = depth * np.clip(1 - (np.maximum(r - .42 * q, 0) / rim) ** 2, 0, 1); return (FP[..., 2] > -prof + .0) & (r < rim + .42 * q) & (prof > .03)
def s_scrape(t):
    show('FIB', 'DU', 'BITS', 'HOLE'); a = L[7] - .2; q = clamp((t - a - .1) / (HOLE - a)) ** 1.25 * .62; f = round(t * FPS); al, C = ink(0, .8, -.2, .34, .5, BLUE); hole = crater(q); C = np.where(hole[..., None], TONE, C); slab(('scr', f), R=np.where(hole, 0, FR), C=C)
    x = .45 * rub(t, 2.7); put(DU, (x - .25, -.25, .86 - 1.25 * q), (0, .98, .15 + .06 * rub(t, 2.7)), .95); bits(t, a); sh = .012 * math.sin(t * 71); glide(t, [(a, (.3, -5.2, 3.0), (0, -.3, .45), 40), (HOLE, (0, -4.0, 4.0), (0, -.25, .05), 40)]); CAM.location.x += sh
def bits(t, a, stop=99):
    per = .75; n = np.floor((t - a) / per + BT); q = ((t - a) / per + BT) % 1; born = (a + (n - BT) * per); on = (born > a) & (born < stop); s = q * per; p = BIT0 + (0, -.2, .05) + BV * s[:, None] + np.stack([0 * s, 0 * s, -4.6 * s * s], 1); an = BA + s[:, None] * 5; d = np.stack([np.cos(an[:, 0]) * np.cos(an[:, 1]), np.sin(an[:, 0]) * np.cos(an[:, 1]), np.sin(an[:, 1])], 1); P = p[:, None] + d[:, None] * bs[None, :, None] * .24 + np.stack([0 * bs, .03 * np.cos(bs * 5), 0 * bs], -1)[None]; hset(BITS, P, np.where(on, .017, 0)[:, None] * np.ones((NB, 5)))
def s_hole(t):
    show('FIB', 'DU', 'BITS', 'HOLE'); al, C = ink(0, .8, -.2, .34, .5, BLUE); q = .62 + .38 * k(t, HOLE, HOLE + .35); hole = crater(q); f = 'hole' if q == 1 else ('h', round(t * FPS)); slab(f, R=np.where(hole, 0, FR), C=C); u = k(t, HOLE, HOLE + .55); put(DU, (mix(-.25, -3.4, u), mix(-.25, .5, u), mix(.2, 2.4, u)), (0, mix(.98, .4, u), .3), .95); bits(t, L[7] - .2, HOLE + .15); glide(t, [(HOLE, (0, -4.0, 4.0), (0, -.25, .05), 40), (L[8] - .25, (0, -1.75, 4.1), (0, -.22, -.5), 40)])
P8 = L[8] - .25
def s_write(t):
    show('PAGE', 'DESK', 'SECRET', 'EP'); sheet(); a, b = P8 + .1, L[8] + 1.15; u = clamp((t - a) / (b - a)); x0, x1 = SECRET['x0'], SECRET['x1']; x = mix(x1 + .1, x0 - .1, u); ctl('SECRET', **{**FULL, 'lo': x}); up = k(t, b, b + .25); put(EP, (x, .35 + .22 * math.sin(u * 46) * (1 - up), .02 + .6 * up), (-.55, .32, 0), .40); glide(t, [(P8, (.1, -4.9, 7.4), (.1, .7, .1), 38), (L[9] - .15, (0, -4.6, 7.0), (.05, .75, .1), 38)])
RUBT = Wd(9, 'החיכוך') - .1; MAC = Wd(9, 'את') - .05
def s_rub(t):
    show('PAGE', 'DESK', 'SECRET', 'EP'); sheet(); x0, x1 = SECRET['x0'], SECRET['x1']; f = k(t, L[9] - .15, L[9] + .75)
    if t < RUBT - .25: ctl('SECRET', **FULL); a = mix(0, 1, f); EP.scale = (.40,) * 3; c = arr(.6, 1.0, 1.7 + .25 * math.sin(f * math.pi)); R = Euler((mix(-.4, -.15, f), 0, 0)).to_matrix() @ Matrix.Rotation(math.pi * a + .45 * (1 - a) - .5 * a, 3, 'Y'); EP.rotation_euler = R.to_euler(); EP.location = Vector(c) - R @ Vector((0, 0, 3.7 * .40))
    else: d = 1 - k(t, RUBT - .25, RUBT); x = 0.35 + .62 * rub(t, 2.3) * (1 - d); down(EP, (x, .3 + .12 * rub(t, 1.15), .02 + .9 * d), (-.50, .34, 0), .40); ctl('SECRET', **FULL); ctl('SECRET', hx=x, heat=1.7 * k(t, RUBT + .1, RUBT + .8))
    glide(t, [(L[9] - .15, (0, -4.6, 7.0), (.05, .75, .1), 38), (MAC, (.05, -3.9, 5.9), (.05, .65, .15), 38)])
CLR = Wd(9, 'והוא') - .02
def s_heat(t):
    show('FIB'); al, C = ink(0, .75, -.75, .36, .5, PURPLE); h = k(t, MAC - .1, CLR); c = k(t, CLR + .05, CLR + 1.05); front = S01((c * 3.6 - (FP[..., 0] + 1.5)) / .5)[..., None]; al2 = al * (1 - front); C = TONE * (1 - al2) + PURPLE * .95 * al2; edge = np.exp(-((c * 3.6 - (FP[..., 0] + 1.5) - .2) / .22) ** 2)[..., None] * (c > 0) * (c < 1); G = al * (h * (.45 + .25 * np.sin(t * 9 + FP[..., :1] * 5)) * (1 - front) + 1.2 * edge) * lin((255, 120, 30)); slab(('heat', round(t * FPS)), C=C, G=G); glide(t, [(MAC, (-.7, -3.6, 1.5), (-.1, -.75, -.1), 38), (L[10] - .3, (.6, -3.3, 1.25), (.1, -.75, -.1), 38)])
P10 = L[10] - .3; BACK = Wd(10, 'והכתב') - .05
def s_freeze(t):
    show('FRZ', 'PAGE', 'SECRET'); u = k(t, Wd(10, 'שימו') - .15, Wd(10, 'במקפיא') + .1); pk = k(t, P10 + .15, P10 + .7); sheet((mix(3.6 - 1.55 * pk, -.12, u), mix(-1.2, .9, u), 1.50 + .12 * math.sin(u * math.pi)), (1.42, mix(-.25, .03, u), mix(-.5, 0, u)), .56); b = k(t, BACK, BACK + .95); x0, x1 = SECRET['x0'], SECRET['x1']; ctl('SECRET', **{**FULL, 'lo': mix(x1 + .1, x0 - .1, b)}); snow(t); glide(t, [(P10, (.3, -8.0, 2.9), (0, 0, 1.75), 40), (BACK, (.1, -7.4, 2.5), (-.05, .2, 1.7), 40), (L[11] - .25, (-.05, -4.4, 2.0), (-.12, .5, 1.66), 40)])
P11 = L[11] - .25
def s_end(t):
    show('PAGE', 'DESK', 'FOLLOW', 'PC', 'ER', 'PN'); sheet(); a, b = P11 + .1, L[11] + .95; u = clamp((t - a) / (b - a)); x0, x1 = FOLLOW['x0'], FOLLOW['x1']; x = mix(x1 + .1, x0 - .1, u); ctl('FOLLOW', **{**FULL, 'lo': x}); up = k(t, b, b + .35); put(PC, (mix(x, -1.45, up), .35 + .26 * math.sin(u * 40) * (1 - up) + 1.35 * up, .02 + .20 * up + .3 * math.sin(math.pi * up)), (-.55 * (1 - up), mix(.32, 1.571, up), .05 * up), .40); put(ER, (.95, -.85, .24), (0, 0, .4), .5); put(PN, (-1.55, 2.55, .20), (0, 1.571, -.08), .40); glide(t, [(P11, (.1, -4.9, 7.5), (.05, .75, 0), 38), (END, (0, -4.5, 6.9), (0, .8, 0), 38)])
SCN = [(0, s_hook), (CUT1, s_dive), (DIVE, s_land), (L[2] - .1, s_heap), (FORKT, s_fork), (L[3] - .2, s_draw), (CLOSE, s_flakes), (L[4] - .2, s_erase), (STICK, s_stuck), (L[5] - .3, s_pen), (SOAK, s_soak), (DYE, s_dye), (L[6] - .2, s_duo), (L[7] - .2, s_scrape), (HOLE, s_hole), (P8, s_write), (L[9] - .15, s_rub), (MAC, s_heat), (P10, s_freeze), (P11, s_end)]
def pose(t): max((s for s in SCN if s[0] <= t + 1e-6), key=lambda s: s[0])[1](t)
S = SC; S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = SAMPLES; S.cycles.use_denoising = True; S.cycles.max_bounces = 5; S.cycles.diffuse_bounces = 3; S.cycles.glossy_bounces = 2; S.cycles.transmission_bounces = 4; S.cycles.transparent_max_bounces = 12; S.render.use_persistent_data = False
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 1080, 1920, PCT; S.render.fps = FPS; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - High Contrast'; S.view_settings.exposure = .22; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 95
os.makedirs(OUT, exist_ok=True)
if __name__ == '__main__':
    N_ = int(END * FPS); fr = range(N_)
    if arg('chunk', ''): a, b = map(int, arg('chunk', '').split('/')); fr = range(a * N_ // b, (a + 1) * N_ // b)
    if arg('list', ''): fr = [int(float(x) * FPS) if '.' in x else int(x) for x in arg('list', '').split(',')]
    print('built'); print('scenes', [(round(a, 2), f.__name__) for a, f in SCN])
    for f in fr: pose(f / FPS); S.render.filepath = os.path.abspath(os.path.join(OUT, 'f%05d' % f)); bpy.ops.render.render(write_still=True)
    print('done')
