"""9013, the pupil who ate first: the film in Blender (Cycles). The engine of story9012.py with new people (people9013.py), new places (places9013.py), real arms (arm.py) and light in the eyes. Flags after --: --list, --chunk, --frames, --pct, --samples, --every, --out"""
import os, sys, json, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from people9013 import *
from arm import *
from scipy.optimize import least_squares
AG = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
arg = lambda k, d: AG[AG.index('--' + k) + 1] if '--' + k in AG else d
OUT = arg('out', 'out/b9013'); SAMPLES = int(arg('samples', 32)); PCT = int(arg('pct', 75)); FPS = 24; EVERY = int(arg('every', 1))
VO = json.load(open(HERE + '/9013.film.json')); LN = VO['lines']; L = [l['start'] for l in LN]; E_ = [l['end'] for l in LN]; END = VO['duration'] + .8
def Wd(i, w, dt=0, n=0): k = [x for x in LN[i]['words'] if w in x['d']]; return k[n]['s'] + dt
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
clamp = lambda x, a=0., b=1.: max(a, min(b, x)); mix = lambda a, b, k: a + (b - a) * k
k_ = lambda t, a, b: float(S01((t - a) / (b - a)))
pulse = lambda t, a, b, f=.15: k_(t, a, a + f) * (1 - k_(t, b - f, b))
# ------------------------------------------------------------------ the sets: everything built once, shown by name
SETS = {}; CUR = [None]
def put(o): SETS.setdefault(CUR[0], []).append(o); return o
def soft(size, at, m, bev=.02, rot=(0, 0, 0), seg=4):
    bpy.ops.mesh.primitive_cube_add(size=1, location=at, rotation=rot); o = bpy.context.object; o.scale = size; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bev > .0005: d = o.modifiers.new('b', 'BEVEL'); d.width = bev; d.segments = seg
    o.data.materials.append(m); [p.__setattr__('use_smooth', True) for p in o.data.polygons]; return put(o)
def lathe(prof, at, m, n=64):
    r, z = np.array(prof, float).T; u = np.linspace(0, 1, 60); d = np.r_[0, np.cumsum(np.hypot(np.diff(r), np.diff(z)))]; r, z = np.interp(u * d[-1], d, r), np.interp(u * d[-1], d, z); a = np.linspace(0, math.tau, n, endpoint=False); v = np.stack([r[:, None] * np.cos(a), r[:, None] * np.sin(a), np.broadcast_to(z[:, None], (60, n))], -1).reshape(-1, 3) + A(*at); i, j = np.meshgrid(np.arange(59), np.arange(n), indexing='ij'); return put(mk('lathe', v, np.stack([i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j], -1).reshape(-1, 4), m))
def pipe(P, r, mt, **k): v, q = tube(np.array(P, float), r, r, **k); return put(mk("pipe", v, q, mt))
def planks(name, a, b, rough=.42):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']; tc = nt.nodes.new('ShaderNodeTexCoord'); br = nt.nodes.new('ShaderNodeTexBrick'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, math.pi / 2); br.inputs['Scale'].default_value = 1; br.inputs['Brick Width'].default_value = 1.3; br.inputs['Row Height'].default_value = .14; br.inputs['Mortar Size'].default_value = .002; br.inputs['Color1'].default_value = (*lin(a), 1); br.inputs['Color2'].default_value = (*lin(b), 1); br.inputs['Mortar'].default_value = (*(lin(a) * .3), 1); nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], br.inputs['Vector'])
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 5; n.inputs['Detail'].default_value = 8; m2 = nt.nodes.new('ShaderNodeMapping'); m2.inputs['Scale'].default_value = (9, .7, 1); nt.links.new(tc.outputs['Object'], m2.inputs[0]); nt.links.new(m2.outputs[0], n.inputs['Vector']); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = .45; nt.links.new(br.outputs[0], mx.inputs[6]); nt.links.new(n.outputs['Color'], mx.inputs[7]); nt.links.new(mx.outputs[2], p.inputs['Base Color']); p.inputs['Roughness'].default_value = rough; return m
def glow(name, c, e): m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); g = nt.nodes.new('ShaderNodeEmission'); g.inputs[0].default_value = (*lin(c), 1); g.inputs[1].default_value = e; nt.links.new(g.outputs[0], o.inputs[0]); return m
def lamp(loc, at, e, sz, c): l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.size = sz; l.color = c; o = bpy.data.objects.new('l', l); S.collection.objects.link(o); o.location = loc; o.rotation_euler = (V(at) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); return put(o)
W0 = bpy.data.worlds.new('w'); S.world = W0; W0.use_nodes = True; W_ = W0.node_tree.nodes['Background']; W_.inputs[0].default_value = (.5, .58, .66, 1); W_.inputs[1].default_value = .5
def show(*n):
    for k, os_ in SETS.items(): [setattr(o, 'hide_render', k not in n) for o in os_]
# ------------------------------------------------------------------ actors
exec(open(HERE + '/places9013.py').read())
CAST = {}
def actor(n):
    if n not in CAST: P = Person(W13[n], 'calm'); P.mats(); P.key = None; P.rel = grip(P.v); CAST[n] = P
    return CAST[n]
def blend(a, b, k):
    o = {}
    for n in {**a, **b}:
        x, y = a.get(n, (0, 0, 0)), b.get(n, (0, 0, 0))
        if np.ndim(x) == 2 or np.ndim(y) == 2: f = lambda q: Matrix(np.array(q).tolist()).to_quaternion() if np.ndim(q) == 2 else Euler([math.radians(z) for z in q]).to_quaternion(); o[n] = np.array(f(x).slerp(f(y), k).to_matrix())
        else: o[n] = tuple(mix(p, q, k) for p, q in zip(x, y))
    return o
def plus(a, **b): o = dict(a); [o.__setitem__(n.replace('_', '.'), tuple(p + q for p, q in zip(o.get(n.replace('_', '.'), (0, 0, 0)), x))) for n, x in b.items()]; return o
def mixf(*fs):                                                            # faces: (face, weight) added up
    o = {}
    for f, w in fs:
        for n, x in (EX[f] if isinstance(f, str) else f).items(): o[n] = o.get(n, 0) + x * w
    o['x/eye-*-closure'] = min(1.16, o.get('x/eye-*-closure', 0))
    if o['x/eye-*-closure'] > .25: o['x/eye-*-opened-up'] = o.get('x/eye-*-opened-up', 0) * (1 - min(1, o['x/eye-*-closure']))
    return {n: x for n, x in o.items() if abs(x) > 1e-3}
def blink(t, seed=0): u = (t + seed * 1.37) % 3.1; return ({'x/eye-*-closure': 1.16}, pulse(u, 1.0, 1.24, .09))
def talk(t, *ij):                                                        # the mouth follows the words (i, first word, last word)
    a = b = 0
    for i, p, q in ij:
        for w in LN[i]['words'][p:q]:
            n = max(1, round((w['e'] - w['s']) / .19)); u = (t - w['s'] + .02) / (w['e'] - w['s'] + .04)
            if 0 < u < 1: v = math.sin(math.pi * ((u * n) % 1)) ** .8; r = (sum(map(ord, w['d'])) + int(u * n) * 7) % 5; a = max(a, v * (.34 + .10 * r)); b = max(b, v * (r % 2))
    return ({'x/mouth-open': .58, 'x/mouth-upward-retraction': .34}, a), ({'x/mouth-pursing': .45, 'x/mouth-protusion': .3}, a * b)
def pinch(v, side, gap=.0155):
    """finger turns that bring the tips of the thumb and the first finger together (gap: between the bones, the flesh fills it), the others half open. returns (turns, the point between the tips, in the hand at rest)"""
    sg = 1 if side == 'L' else -1; ax = V((joint(v, f'finger5-1.{side}') - joint(v, f'finger2-1.{side}')).tolist()).normalized() * sg; G = {k: q for k, q in grip(v, (26, 34, 20), 5, 20).items() if k.endswith('.' + side) and k[6] in '345'}; tp = lambda M, k: (M[BN[f'finger{k}-3.{side}']] @ np.r_[joint(v, f'finger{k}-3.{side}', 'tail'), 1])[:3]
    def T(x): e = lambda q: np.array(Matrix.Rotation(math.radians(q), 3, ax)); return {**G, f'finger2-1.{side}': e(x[0]), f'finger2-2.{side}': e(x[1]), f'finger2-3.{side}': e(x[2]), f'finger1-1.{side}': tuple(x[3:6]), f'finger1-2.{side}': tuple(x[6:9])}
    def f(x): M = pose(v, T(x)); a, b = tp(M, 2), tp(M, 1); d = a - b; return np.r_[(np.linalg.norm(d) - gap) * 400, (x - x0) * A(.02, .02, .03, .02, .02, .02, .03, .03, .03)]
    x0 = np.array([38, 36, 18, 0, 0, 0, 0, 0, 0], float); q = least_squares(f, x0, diff_step=.02, x_scale=10., max_nfev=200).x; M = pose(v, T(q)); a, b = tp(M, 2), tp(M, 1); print('pinch gap mm', round(float(np.linalg.norm(a - b)) * 1000, 1), np.round(q)); return T(q), (a + b) / 2
SHOT = [0]; FR = [0]
def act(n, t, fn, look=(0, 0), face='calm', bare=False, draw=True):
    """fn(time) -> (turns, root). plays the clothes from the first frame of the shot up to t"""
    P = actor(n); P.bare = bare; f = FR[0]; sh = SHOT[0]; f0 = math.ceil(CUTS[sh] * FPS); M = lambda u: np.array(Matrix(fn(u)[1]).to_4x4()) @ pose(P.v, fn(u)[0])
    if P.key != (sh, f):
        if not (P.key and P.key[0] == sh and P.key[1] < f):
            for g in P.G:
                g[5].x = None
                if len(g) > 7: del g[7:]
            T, R = fn(f0 / FPS); P.settle(T, Matrix(R), n=46); P.key = (sh, f0)
        for q in range(P.key[1] + 1, f + 1): P.cloth(M(q / FPS))
        P.key = (sh, f)
    P.M = M(t); P.set_face(face if isinstance(face, dict) else EX[face])
    if draw: P.draw(look, barefoot=bare)
    return P
CAM = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); S.collection.objects.link(CAM); S.camera = CAM; CAM.data.sensor_fit = 'VERTICAL'; CAM.data.sensor_height = 24; CAM.data.clip_start = .03; CAM.data.dof.use_dof = True
def cam(p, at, lens=40, f=5.6, focus=None, hand=1.):                      # a held camera: it breathes, it is never nailed to the floor
    u = FR[0] / FPS + SHOT[0] * 7.3; d = (V(at) - V(p)).length * .0045 * hand; w = lambda a, b: math.sin(u * a + b) * .6 + math.sin(u * a * 2.3 + b * 2) * .4; p = V(p) + V((w(1.3, 0), w(1.0, 2), w(1.1, 4))) * d; at = V(at) + V((w(1.7, 1), 0, w(1.5, 3))) * d; CAM.location = p; CAM.rotation_euler = (at - p).to_track_quat('-Z', 'Y').to_euler(); CAM.data.lens = lens; CAM.data.dof.focus_distance = ((V(focus) if focus is not None else at) - p).length; CAM.data.dof.aperture_fstop = f
def go(t, a, b, p0, p1): k = k_(t, a, b); return tuple(mix(x, y, k) for x, y in zip(p0, p1))
br = lambda t: math.sin(t * 1.9)
def alive(T, t, s=0, a=1.): return plus(T, spine02=(-.7 * br(t + s) * a, 0, .5 * math.sin(t * .8 + s)), **{'clavicle_L': (0, .8 * br(t + s) * a, 0), 'clavicle_R': (0, -.8 * br(t + s) * a, 0)}, head=(.8 * math.sin(t * 1.1 + s), .8 * math.sin(t * .7 + s), 1.2 * math.sin(t * .9 + 2 + s)))
headof = lambda P: (lambda h: V((P.M[BN['head']] @ np.r_[h, 1])[:3]))(P.H0.c if hasattr(P, 'H0') else P.ey[0][0])
exec(open(HERE + '/shots9013.py').read())
S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = SAMPLES; S.cycles.use_denoising = True; S.cycles.max_bounces = 6; S.cycles.diffuse_bounces = 3; S.cycles.glossy_bounces = 2; S.cycles.transmission_bounces = 2; S.cycles.transparent_max_bounces = 12
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 1080, 1920, PCT; S.render.fps = FPS; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - High Contrast'; S.view_settings.exposure = .25; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 95
STILL = set(bpy.data.objects); NM0 = [set(bpy.data.meshes), set(bpy.data.hair_curves)]
def frame_at(f):
    for o in [o for o in bpy.data.objects if o not in STILL]: bpy.data.objects.remove(o)
    for c, k in zip((bpy.data.meshes, bpy.data.hair_curves), NM0): [c.remove(m) for m in [m for m in c if m not in k and not m.users]]
    t = f / FPS; i = max(j for j, c in enumerate(CUTS[:-1]) if c <= t + 1e-6); SHOT[0] = i; FR[0] = f; eyes.GL.clear(); SCENES[i][1](t); bpy.context.view_layer.update(); eyes.glints()
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); NF = int(END * FPS); fr = range(0, NF, EVERY)
    if arg('chunk', ''): a, b = map(int, arg('chunk', '').split('/')); fr = [f for f in range(a * NF // b, (a + 1) * NF // b) if f % EVERY == 0]
    if arg('frames', ''): fr = [f for r in arg('frames', '').split(',') for f in range(int(r.split('-')[0]), int(r.split('-')[1]) + 1)]; fr = fr[a * len(fr) // b:(a + 1) * len(fr) // b] if arg('chunk', '') else fr
    if arg('list', ''): fr = [int(float(x) * FPS) if '.' in x else int(x) for x in arg('list', '').split(',')]
    print('frames', len(fr), 'of', NF, [round(c, 2) for c in CUTS])
    for f in fr:
        t0 = time.time(); frame_at(f); t1 = time.time(); S.render.filepath = os.path.abspath(os.path.join(OUT, 'f%05d' % (f // EVERY if EVERY > 1 else f))); bpy.ops.render.render(write_still=True); print('FR', f, SCENES[SHOT[0]][1].__name__, round(t1 - t0, 1), round(time.time() - t1, 1), flush=True)
    print('done')
