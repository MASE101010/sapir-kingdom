"""What every macro explainer shares: times from <id>.film.json, materials, meshes, light, camera, the render loop. from kit import *  (the id is read from story<id>.py)"""
import bpy, sys, os, json, math
import numpy as np
from mathutils import Vector, Matrix, Euler
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
arg = lambda n, d: A[A.index('--' + n) + 1] if '--' + n in A else d
ID = ''.join(ch for ch in os.path.basename(sys.argv[0]) if ch.isdigit()); HERE = os.path.dirname(os.path.abspath(__file__)); OUT = arg('out', 'frames'); PCT = int(arg('pct', 100)); SAMPLES = int(arg('samples', 24)); FPS = 24
V_ = json.load(open(HERE + '/%s.film.json' % ID)); LN = V_['lines']; END = V_['duration'] + .8; L = [l['start'] for l in LN]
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
# ---------------------------------------------------------------- light, camera, world
def area(loc, at, e, size, c):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = e; l.size = size; l.color = c; o = bpy.data.objects.new('a', l); COL.objects.link(o); o.location = loc; o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
def sky(*SKY):
    w = bpy.data.worlds.new('w'); SC.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; lp = nt.nodes.new('ShaderNodeLightPath'); b2 = nt.nodes.new('ShaderNodeBackground'); mx = nt.nodes.new('ShaderNodeMixShader'); bg.inputs[0].default_value = (.8, .9, 1, 1); bg.inputs[1].default_value = .55
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); rp = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Window'], sp.inputs[0]); nt.links.new(sp.outputs[1], rp.inputs[0]); rp.color_ramp.elements[0].color = (*lin(SKY[0]), 1); rp.color_ramp.elements[1].color = (*lin(SKY[1]), 1); nt.links.new(rp.outputs[0], b2.inputs[0]); nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); nt.links.new(bg.outputs[0], mx.inputs[1]); nt.links.new(b2.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], nt.nodes['World Output'].inputs[0])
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
S = SC; S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = SAMPLES; S.cycles.use_denoising = True; S.cycles.max_bounces = 5; S.cycles.diffuse_bounces = 3; S.cycles.glossy_bounces = 2; S.cycles.transmission_bounces = 4; S.cycles.transparent_max_bounces = 12; S.render.use_persistent_data = False
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 1080, 1920, PCT; S.render.fps = FPS; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - High Contrast'; S.view_settings.exposure = .22; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 95
def run(SCN):
    def pose(t): max((s for s in SCN if s[0] <= t + 1e-6), key=lambda s: s[0])[1](t)
    os.makedirs(OUT, exist_ok=True); N_ = int(END * FPS); fr = range(N_)
    if arg('chunk', ''): a, b = map(int, arg('chunk', '').split('/')); fr = range(a * N_ // b, (a + 1) * N_ // b)
    if arg('list', ''): fr = [int(float(x) * FPS) if '.' in x else int(x) for x in arg('list', '').split(',')]
    print('scenes', [(round(a, 2), f.__name__) for a, f in SCN])
    for f in fr: pose(f / FPS); S.render.filepath = os.path.abspath(os.path.join(OUT, 'f%05d' % f)); bpy.ops.render.render(write_still=True)
    print('done')
