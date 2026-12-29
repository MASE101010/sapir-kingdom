"""9010, the monkey who saved the fish: the film in Blender (Cycles), every frame a function of the time (same flags as story9009.py). Times come from explainers/dubs/9010.voice.json."""
import bpy, sys, math, random, json, os
import numpy as np
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rig, fast
from rig import M, ball, cone, cyl, box, torus, empty, tube, add, mats
from crab import hide
from eagle import blade, lay, down
import drape
from monkey import make_monkey, pose_monkey, make_fish, pose_fish, make_turtle, pose_turtle, spline, rope
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
arg = lambda k, d: A[A.index('--' + k) + 1] if '--' + k in A else d
OUT = arg('out', 'out/b9010'); SAMPLES = int(arg('samples', 32)); PCT = int(arg('pct', 75)); FPS = 24
VOICE = json.load(open(os.path.join(HERE, '..', 'dubs', '9010.voice.json'))); L = [l['start'] for l in VOICE['lines']]; E = [l['end'] for l in VOICE['lines']]; END = VOICE['duration'] + 1.0
def W(i, word, dt=0, end=False, n=0):
    k = [w for w in VOICE['lines'][i]['words'] if word in w.get('d', w['w'])]
    if len(k) <= n: raise SystemExit('no word %s in line %d' % (word, i))
    return k[n]['e' if end else 's'] + dt
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; random.seed(10)
clamp = lambda x, a=0, b=1: max(a, min(b, x)); lerp = lambda a, b, k: a + (b - a) * k
seg = lambda t, a, b: clamp((t - a) / (b - a)) if b != a else float(t >= a)
ease = lambda k: k * k * (3 - 2 * k); eout = lambda k: 1 - (1 - k) ** 3
pulse = lambda t, a, b, f=.2: seg(t, a, a + f) * (1 - seg(t, b - f, b))
V = Vector; COL = {}; PLACES = ('river', 'branch', 'bank', 'under'); MODES = ('storm', 'soft', 'sunny', 'deep')
for n in PLACES + MODES + ('sea', 'chars'): c = bpy.data.collections.new(n); S.collection.children.link(c); COL[n] = c
def use(n): rig.CUR[0] = COL[n]
def area(loc, energy, size, color, target):
    bpy.ops.object.light_add(type='AREA', location=loc); l = bpy.context.object; l.data.energy = energy; l.data.size = size; l.data.color = color; l.rotation_euler = (V(target) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); return add(l)
def sun(rot, energy, color, angle=.05):
    bpy.ops.object.light_add(type='SUN'); l = bpy.context.object; l.data.energy = energy; l.data.color = color; l.data.angle = angle; l.rotation_euler = [math.radians(a) for a in rot]; return add(l)
def noise_bump(m_, scale, strength, stretch=(1, 1, 1), dist=.02):
    nt = m_.node_tree; b = nt.nodes['Principled BSDF']; tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch; n = nt.nodes.new('ShaderNodeTexNoise'); n.noise_dimensions = '4D'; n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 4; bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = strength; bp.inputs['Distance'].default_value = dist
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs[0], n.inputs['Vector']); nt.links.new(n.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal']); return n
m = mats(); BARK = M('bark', (116, 82, 58), .92); BARK2 = M('bark2', (92, 66, 50), .92); MOSS = M('moss', (104, 156, 62), .95, sheen=.4); GROUND = M('ground', (92, 142, 60), .95); MUD = M('mud', (128, 96, 66), .8); STONE = M('stone', (142, 146, 150), .85); LEAFB = M('leafb', (84, 170, 72), .55, sss=.3); LEAFD = M('leafd', (58, 132, 66), .6, sss=.3); VINE = M('vine', (76, 128, 62), .8); FOAM = M('foam', (240, 250, 252), .5, sss=.2); PETAL = [M('pt%d' % i, c, .6, sss=.3) for i, c in enumerate(((255, 120, 150), (255, 214, 90), (180, 130, 240)))]
SAND = M('sand', (150, 178, 150), .95); CLOUD = M('cloud', (255, 255, 255), .95, emit=.35); BUB = M('bub', (255, 255, 255), .9, emit=.55); BUBW = M('bubw', (120, 196, 232), .5, emit=.35)
for m_, s_, k_, z_ in ((BARK, 9, 1, (1, 1, .16)), (BARK2, 9, 1, (1, 1, .16)), (GROUND, 9, .4, (1, 1, 1)), (MUD, 7, .4, (1, 1, 1)), (STONE, 4, .4, (1, 1, 1)), (SAND, 7, .3, (1, 1, 1))): noise_bump(m_, s_, k_, z_, .07 if m_ in (BARK, BARK2) else .03)

# ------------------------------------------------------------------ the water: one sheet, bent every frame, white where it is steep
use('sea')
GX = np.concatenate([np.linspace(-60, -7.2, 34), np.linspace(-7, 7, 150), np.linspace(7.2, 60, 34)]); GY = np.concatenate([np.linspace(-9, 9, 190), 9 + np.linspace(.12, 1, 46) ** 1.8 * 80]); NX, NY = len(GX), len(GY); XX, YY = np.meshgrid(GX, GY, indexing='ij')
WM = bpy.data.materials.new('water'); WM.use_nodes = True; nt = WM.node_tree; b_ = nt.nodes['Principled BSDF']; at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'foam'; mxw = nt.nodes.new('ShaderNodeMix'); mxw.data_type = 'RGBA'; WC = [k for k in mxw.inputs if k.type == 'RGBA']; WC[1].default_value = (*rig.lin((236, 248, 250)), 1); nt.links.new(at.outputs['Fac'], mxw.inputs['Factor']); nt.links.new([k for k in mxw.outputs if k.type == 'RGBA'][0], b_.inputs['Base Color']); b_.inputs['Roughness'].default_value = .16; b_.inputs['Subsurface Weight'].default_value = .15; b_.inputs['Subsurface Radius'].default_value = (.1, .3, .3); WN = noise_bump(WM, 2.2, .35)
me = bpy.data.meshes.new('water'); me.from_pydata(np.stack([XX, YY, XX * 0], -1).reshape(-1, 3).tolist(), [], [(i * NY + j, (i + 1) * NY + j, (i + 1) * NY + j + 1, i * NY + j + 1) for i in range(NX - 1) for j in range(NY - 1)]); [setattr(p, 'use_smooth', True) for p in me.polygons]; me.materials.append(WM); me.attributes.new('foam', 'FLOAT', 'POINT'); SEAO = bpy.data.objects.new('water', me); S.collection.objects.link(SEAO); add(SEAO)
SURGE = [None]; RINGS = []
def wz(x, y, t, A):                                                  # the height of the water at a place; A: how wild it is (0 calm, 1 storm)
    z = A * (.17 * np.sin(x * .9 + y * .45 - t * 2.6) + .12 * np.sin(-x * .6 + y * 1.3 - t * 3.1 + 1) + .07 * np.sin(x * 2.3 + y * 1.1 - t * 4.3 + 2) + .045 * np.sin(-x * 3.4 + y * 2.6 - t * 5.2)) + (1 - A) * (.018 * np.sin(x * 1.6 + y * 1.1 - t * 1.5) + .012 * np.sin(-x * 2.3 + y * 1.7 - t * 1.9))
    if SURGE[0]: y0, H = SURGE[0]; z = z + H * np.exp(-((y - y0 + .5 * np.sin(x * .7)) / (1.0 + .9 * (y > y0))) ** 2) * (1 + .16 * np.sin(x * 2.1 + t * 5))
    for T, cx, cy, k in RINGS:
        if T < t < T + 4: r = np.sqrt((x - cx) ** 2 + (y - cy) ** 2); u = t - T; z = z + k * .10 * np.exp(-u * .9) * np.exp(-((r - u * 1.25) / .30) ** 2) * np.cos((r - u * 1.25) * 11)
    return z
FOAMK = [1.0]
def sea(t, A, x0=0, color=((52, 122, 128))):
    SEAO.location = (x0, 0, 0); z = wz(XX + x0, YY, t, A); co = np.stack([XX, YY, z], -1).astype(np.float32); SEAO.data.vertices.foreach_set('co', co.ravel()); gx = np.gradient(z, axis=0) / np.gradient(XX, axis=0); gy = np.gradient(z, axis=1) / np.gradient(YY, axis=1); st = np.hypot(gx, gy); X_ = XX + x0; n_ = .5 + .25 * np.sin(X_ * 5.1 + np.sin(YY * 4 + t) * 1.7 - t * 2) + .25 * np.sin(YY * 7.3 + np.sin(X_ * 3.3 - t) * 2.1); f = np.clip((st - .34) * 2.6, 0, 1) * n_ * A + np.clip((z - .33) * 2.4, 0, 1) * (.35 + .65 * n_)
    SEAO.data.attributes['foam'].data.foreach_set('value', np.clip(f * FOAMK[0], 0, .95).astype(np.float32).ravel()); SEAO.data.update(); WN.inputs['W'].default_value = t * .55; WC[0].default_value = (*rig.lin(color), 1)

# ------------------------------------------------------------------ plants
from bpy import data as D_
def crown_mesh(seed, col, n=9000):                                   # the top of a tree: lumps under a coat of thick short leaves; shared by many trees
    e = []; g = random.Random(seed); lumps = [(0, 0, 0, 1.0)] + [(g.uniform(-.8, .8), g.uniform(-.7, .7), g.uniform(-.25, .6), g.uniform(.5, .75)) for _ in range(5)]
    for i, (x, y, z, r) in enumerate(lumps): e.append(((x, y, z), (r, r, r * .82), down('cr%d_%d' % (seed, i), None, (x, y, z), (r, r, r * .82), col, int(n * r * r * .8), .17, lambda d: d[:, 2] > -2, r=.026, seed=seed * 10 + i)))
    return e
use('river'); CROWN = [crown_mesh(k, c) for k, c in enumerate(((62, 138, 62), (88, 162, 66), (48, 116, 72)))]
for cr in CROWN:
    for _, _, h in cr: h.location = (0, 0, -500)
def crown(x, y, z, s, k): 
    e = empty((x, y, z)); e.scale = (s,) * 3; e.rotation_euler = (0, 0, random.uniform(0, 6))
    for p, r, h in CROWN[k % 3]: ball(p, r, LEAFD if k % 3 != 1 else MOSS, e, seg=20); o = bpy.data.objects.new('cr', h.data); S.collection.objects.link(o); add(o, e)
def trunk(x, y, h, r, mat, z=-1.5, lean=0, n=9): zs = [0, .5, 1.1, 2.0] + [2.0 + (h - 2.0) * k / (n - 4) for k in range(1, n - 3)]; return spline([(x + lean * q, y, z + q) for q in zs], [r * f for f in (1.95, 1.55, 1.18, 1.0)] + [r * lerp(.97, .70, k / (n - 4)) for k in range(1, n - 3)], mat)
def tree(x, y, h, r, k=0, z=-1.5, lean=0): trunk(x, y, h, r, BARK if k % 2 else BARK2, z, lean); crown(x + lean * h, y, z + h + r * 1.5, r * (4.2 if y < 8 else 3.6), k)
def leafy(p, n, spread, size=.34, mat=None):                         # a bunch of single leaves
    for i in range(n): d = V((random.uniform(-1, 1), random.uniform(-1, .6), random.uniform(-.5, .8))).normalized(); lay(blade(mat or (LEAFB if i % 2 else LEAFD), None), V(p) + d * random.uniform(.05, spread), d + V((0, 0, -.35)), V((d.x * .2, -.5, 1)), size * .46, size * random.uniform(.8, 1.3), .04)
def ferns(x, y, z, s=1): [lay(blade(LEAFB if i % 2 else MOSS, None), (x, y, z), (math.cos(i * 2.4) * .8, math.sin(i * 2.4) * .7 - .15, .9), (0, 0, 1), .13 * s, random.uniform(.5, .8) * s, .04) for i in range(9)]
def grass(name, pts, L=.10, col=(120, 178, 70), r=.006):
    g = np.random.default_rng(4); P0 = np.array(pts, np.float32); n = len(P0); d = g.normal(0, .35, (n, 3)); d[:, 2] = 1; l = L * g.uniform(.6, 1.4, (n, 1)); P = np.stack([P0 + d * l * u + np.stack([d[:, 0], d[:, 1], -.4 * np.ones(n)], 1) * l * u * u * .8 for u in (0, .4, .7, 1)], 1); cu = bpy.data.hair_curves.new(name); cu.add_curves([4] * n); cu.attributes['position'].data.foreach_set('vector', P.astype(np.float32).ravel()); a = cu.attributes.get('radius') or cu.attributes.new('radius', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.tile(np.array([1, .85, .55, .1], np.float32) * r, n)); o = bpy.data.objects.new(name, cu); S.collection.objects.link(o); cu.materials.append(M(name + 'm', col, .7, sss=.2)); return add(o)

# ------------------------------------------------------------------ the river (x around 0): a big tree with a branch over the water, and the drowned forest
BX, BY, BZ = -2.5, 1.0, 2.50; brz = lambda x: BZ + .10 * math.sin((x - BX) * .9) - .02 * (x - BX)         # the branch he sits on
trunk(BX - .25, BY + .15, 14, .62, BARK, -1.2, 0, 10)
use('branch'); BRANCH = spline([(x, BY + .04 * math.sin(x * 2), brz(x) - .13) for x in [BX - .3 + i * .5 for i in range(11)]], [.21 - .011 * i for i in range(11)], BARK); leafy((2.5, BY, brz(2.4)), 26, .7); leafy((1.9, BY + .3, brz(1.9) + .1), 14, .45); leafy((-1.9, BY + .45, 2.8), 10, .4)
[ball((x, BY - .02, brz(x) - .035), (.17, .15, .06), MOSS, seg=16) for x in (-1.7, -.9, 1.1)]
use('river'); tube([(BX, BY + .3, 6.3), (-1, BY + .4, 6.7), (1.6, BY + .8, 6.6)], .2, BARK); leafy((1.7, BY + .6, 6.7), 30, .9, .42); leafy((-.4, BY + .5, 7.0), 26, .9, .42); leafy((.6, BY + .6, 6.2), 22, .8, .40); crown(BX + .3, BY + 1.6, 9.4, 2.7, 1)
for x, y, l in ((1.9, 1.5, 2.6), (2.6, 2.2, 3.4), (-1.3, 1.9, 3.0), (3.4, 3.4, 3.2)): tube([(x, y, 7), (x + .1, y, 7 - l * .5), (x - .05, y, 7 - l)], .025, VINE); [lay(blade(LEAFB, None), (x, y, 7 - l * k / 6), (random.uniform(-1, 1), -.5, -.4), (0, -1, .5), .10, .2, .04) for k in range(2, 7)]
for i, (x, y, h, r, le) in enumerate(((-5.2, 5.5, 13, .55, .02), (4.6, 4.6, 14, .6, -.03), (1.2, 9, 15, .7, .02), (-2.4, 11, 14, .6, 0), (7.5, 10, 15, .7, 0), (-8.8, 11, 15, .7, .03), (4.6, 15, 15, .7, .02), (-5.6, 17, 16, .8, 0), (10.8, 18, 16, .8, 0), (0, 21, 16, .8, .02), (-12, 21, 17, .9, 0), (6.6, 25, 17, .9, 0), (15, 27, 17, 1, 0), (-7, 29, 18, 1, 0), (1.5, 34, 19, 1, 0), (-16, 33, 19, 1, 0), (11, 38, 20, 1.1, 0), (-10, 44, 21, 1.2, 0), (4, 48, 21, 1.2, 0), (20, 46, 21, 1.2, 0))): tree(x, y, h * .62 if y > 8 else h * .8, r, i, lean=le)
for x in range(-60, 61, 9): crown(x + random.uniform(-2, 2), 62 + random.uniform(-4, 4), random.uniform(2, 6), random.uniform(6, 8), x)
MISTS = []
def mist(y, x0, col, k, z0=-2, h=16, em=1.0):                      # a veil of air between the trees: things far away get lighter
    mt = bpy.data.materials.new('mist'); mt.use_nodes = True; nt = mt.node_tree; nt.nodes.clear(); ou = nt.nodes.new('ShaderNodeOutputMaterial'); mxs = nt.nodes.new('ShaderNodeMixShader'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*rig.lin(col), 1); e.inputs['Strength'].default_value = em; MISTS.append((e, col)); tc = nt.nodes.new('ShaderNodeTexCoord'); sx = nt.nodes.new('ShaderNodeSeparateXYZ'); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0; mr.inputs['From Max'].default_value = 1; mr.inputs['To Min'].default_value = k; mr.inputs['To Max'].default_value = k * .55
    nt.links.new(tc.outputs['Generated'], sx.inputs[0]); nt.links.new(sx.outputs['Y'], mr.inputs['Value']); nt.links.new(mr.outputs[0], mxs.inputs[0]); nt.links.new(tr.outputs[0], mxs.inputs[1]); nt.links.new(e.outputs[0], mxs.inputs[2]); nt.links.new(mxs.outputs[0], ou.inputs[0])
    me = bpy.data.meshes.new('mist'); me.from_pydata([(-70, 0, 0), (70, 0, 0), (70, h, 0), (-70, h, 0)], [], [(0, 1, 2, 3)]); me.materials.append(mt); o = bpy.data.objects.new('mist', me); S.collection.objects.link(o); o.location = (x0, y, z0); o.rotation_euler = (math.pi / 2, 0, 0); o.visible_diffuse = o.visible_glossy = o.visible_shadow = False; return add(o)
MST = (132, 178, 186); [mist(y, 0, MST, k) for y, k in ((3.6, .10), (7.2, .20), (10.2, .24), (13.5, .28), (19, .34), (24, .4), (32, .5), (42, .6), (56, .9))]
LOG = empty(); lg = cyl((0, 0, 0), .24, 2.5, BARK, LOG, rot=(0, math.pi / 2, 0), v=24); [cyl((s * 1.25, 0, 0), .20, .02, M('cut%d' % s, (222, 180, 122), .8), LOG, rot=(0, math.pi / 2, 0), v=24) for s in (-1, 1)]; cyl((.6, .05, .28), .06, .3, BARK, LOG, rot=(0, .4, 0), v=12); lay(blade(LEAFB, LOG), (.66, .05, .42), (.4, 0, 1), (0, -1, 0), .14, .3, .04)
JUNK = [(lay(o, (0, 0, 0), (0, 1, 0), (0, 0, 1), .2, .42, .04), o)[1] for o in [blade(LEAFB if i % 2 else LEAFD, None) for i in range(26)]]; JP = [(random.uniform(-5, 5), random.uniform(-4, 6), random.uniform(0, 6)) for _ in JUNK]
def junk(t, A, x0=0, v=1.2):
    for i, (o, (x, y, a)) in enumerate(zip(JUNK, JP)): x_ = (x + t * v + 5) % 10 - 5 + x0; z = float(wz(x_, y, t, A)); s = .20 + .05 * (i % 4); q = a + t * .5 * (1 if i % 2 else -1); lay(o, (x_, y, z + .03), (math.cos(q), math.sin(q), .15 * math.sin(t * 3 + i)), (0, 0, 1), s, s * 2.1, .04)
use('chars'); DROPS = [ball((0, 0, 0), 1, FOAM, seg=10) for _ in range(240)]; RAINM = M('rainm', (205, 224, 250), .2, emit=.45); RAIN = [(cyl((0, 0, 0), 0.0042, .55, RAINM, v=5), random.uniform(-1, 1), random.uniform(-1, 1), random.random(), random.uniform(.8, 1.2)) for _ in range(150)]

# ------------------------------------------------------------------ the bank (x around 60): grass that goes down into the water on the right
use('bank'); KX = 60.0; sm = lambda v: ease(clamp(v))
def gz(x, y): x -= KX; e = 1.0 + .22 * math.sin(y * .9) + .10 * math.sin(y * 2.3); return lerp(.46 + .05 * math.sin(x * 1.3) * math.cos(y * .9) + .07 * max(0, y - 2) * .8, -.75, sm((x - e) / .85)) if y > -3.4 else -.75
bankz = lambda x, y: gz(x, y) if y > -2.05 else lerp(-.75, gz(x, -2.04), sm((y + 2.95 + .10 * math.sin(x * 2.1)) / .9))
bv = []; NB, MB = 110, 80; bv = [(KX - 14 + 17 * i / NB, -4.4 + 24 * (j / MB) ** 1.5, 0) for i in range(NB + 1) for j in range(MB + 1)]; bv = [(x, y, bankz(x, y)) for x, y, _ in bv]
me = bpy.data.meshes.new('bank'); me.from_pydata(bv, [], [(i * (MB + 1) + j, (i + 1) * (MB + 1) + j, (i + 1) * (MB + 1) + j + 1, i * (MB + 1) + j + 1) for i in range(NB) for j in range(MB)]); me.materials.append(GROUND); [setattr(p, 'use_smooth', True) for p in me.polygons]
nt = GROUND.node_tree; ge = nt.nodes.new('ShaderNodeNewGeometry'); sx_ = nt.nodes.new('ShaderNodeSeparateXYZ'); mr_ = nt.nodes.new('ShaderNodeMapRange'); mr_.inputs['From Min'].default_value = .16; mr_.inputs['From Max'].default_value = .40; mm_ = nt.nodes.new('ShaderNodeMix'); mm_.data_type = 'RGBA'; q_ = [k for k in mm_.inputs if k.type == 'RGBA']; q_[0].default_value = (*rig.lin((112, 84, 58)), 1); q_[1].default_value = (*rig.lin((84, 134, 54)), 1); nt.links.new(ge.outputs['Position'], sx_.inputs[0]); nt.links.new(sx_.outputs['Z'], mr_.inputs['Value']); nt.links.new(mr_.outputs[0], mm_.inputs['Factor']); nt.links.new([k for k in mm_.outputs if k.type == 'RGBA'][0], nt.nodes['Principled BSDF'].inputs['Base Color'])
o = bpy.data.objects.new('bank', me); S.collection.objects.link(o); add(o)
gp = []; gr = random.Random(5)
while len(gp) < 66000:
    x, y = KX + gr.uniform(-5.5, 1.9), -2.9 + 9.4 * gr.random() ** 1.5; z = bankz(x, y)
    if z > .20 + .16 * gr.random(): gp.append((x, y, z - .01))
grass('gr', gp)
def bedless(x, y): return (x - KX - .15) ** 2 + (y + .75) ** 2 > 1.1
for i in range(26):
    x, y = KX + gr.uniform(-4.8, .9), gr.uniform(-1.9, 5)
    if y > 1.2 or x < KX - 2.6 or (y < -1.6 and i % 2):
        z = gz(x, y); cyl((x, y, z + .12), .010, .24, VINE, v=6); [ball((x + math.cos(a) * .05, y - .02, z + .25 + math.sin(a) * .05), (.036, .02, .036), PETAL[i % 3], seg=10) for a in [k * math.tau / 5 for k in range(5)]]; ball((x, y - .035, z + .25), .026, PETAL[(i + 1) % 3], seg=8)
for x, y, s in ((-3.6, 1.6, 1.1), (-4.4, .2, 1.3), (-1.6, 3.2, 1.2), (.4, 3.0, .9), (-5.0, 3.0, 1.5), (-2.8, 4.2, 1.4)): ferns(KX + x, y, gz(KX + x, y), s)
for x, y, r in ((1.35, .7, .30), (1.55, 1.5, .42), (-3.0, 2.2, .55), (1.2, -1.75, .20)): ball((KX + x, y, gz(KX + x, y) + r * .2), (r * 1.25, r, r * .75), STONE, seg=24)
ball((KX - 2.75, 1.25, .75), (.95, .6, .62), LEAFD, seg=24); down('bush', None, (KX - 2.75, 1.25, .75), (.95, .6, .62), (78, 150, 62), 5200, .24, lambda d: d[:, 2] > -.6, r=.022, seed=77)
for i, (x, y, h, r) in enumerate(((-4.6, 5.0, 12, .6), (-1.2, 7.0, 13, .65), (2.9, 9.5, 14, .7), (-7.6, 8.5, 13, .7), (5.6, 13, 14, .8), (.8, 14, 14, .8), (-4, 15, 15, .8), (9.5, 20, 16, .9), (3.4, 22, 16, .9), (-9.5, 19, 16, .9), (-2.4, 25, 17, 1))): tree(KX + x, y, h * .62, r, i, z=-.4)
for x in range(-54, 55, 9): crown(KX + x + random.uniform(-2, 2), 52 + random.uniform(-4, 4), random.uniform(2, 6), random.uniform(6, 8), x)
[mist(y, KX, (176, 212, 204), k) for y, k in ((6.2, .10), (8.5, .16), (11.5, .22), (17.5, .30), (21, .36), (28, .5), (46, .85))]
BED = (KX + .12, -.75); bz = gz(*BED); BEDL = [blade(LEAFB, None) for _ in range(5)]; [lay(o, (BED[0] - .62 + .06 * i, BED[1] + .16 * (i - 2), bz + .07 + .012 * i), (1, .10 * (i - 2), .02), (0, -.05, 1), .52, 1.35, .05) for i, o in enumerate(BEDL)]; PILLOW = ball((BED[0] - .42, BED[1], bz + .13), (.15, .24, .075), MOSS, seg=24)
NU_, NV_ = 56, 34; LP_, LF_, LUV_ = drape.leaf_grid(1.25, .64, NU_, NV_); use('chars'); BLANK = add(drape.cloth_mesh('blank', LP_, LF_, LUV_, drape.leaf_mat('blank')), None)       # the leaf blanket: cloth, simulated by cloth9010.py
CF_ = os.path.join(HERE, '9010.cloth.npz'); CLOTH = dict(np.load(CF_)) if os.path.exists(CF_) else None
def apart(t):             # how far the fish must stay from the monkey so that they touch and never enter each other (worked out by cloth9010.py)
    if CLOTH is None or 'apart' not in CLOTH: return V((0, 0, 0))
    A_ = CLOTH['apart']; q = clamp(t * FPS, 0, len(A_) - 1); i = int(q); return V([float(v) for v in A_[i] + (A_[min(i + 1, len(A_) - 1)] - A_[i]) * (q - i)])
def blanket(t=None):
    if CLOTH is None: return
    X = CLOTH['X']; q = 0 if t is None else clamp(t * FPS - float(CLOTH['f0']), 0, len(X) - 1); i = int(q); P = CLOTH['heap'] if t is None else X[i] + (X[min(i + 1, len(X) - 1)] - X[i]) * (q - i); BLANK.data.vertices.foreach_set('co', P.astype(np.float32).ravel()); BLANK.data.update(); BLANK.scale = (1, 1, 1)

# ------------------------------------------------------------------ under the water (x around 200)
use('under'); UX = 200.0; bpy.ops.mesh.primitive_grid_add(size=1, x_subdivisions=60, y_subdivisions=60, location=(UX, 14, -2.0)); g = bpy.context.object; g.scale = (60, 44, 1); g.data.materials.append(SAND); add(g)
for v in g.data.vertices: v.co.z = .14 * math.sin(v.co.x * 46) * math.cos(v.co.y * 31) + .5 * max(0, abs(v.co.x) - .12) * 3
WEED = []
for i in range(30):
    x, y = random.uniform(-4.6, 4.6), random.uniform(1.4, 9); h = random.uniform(1.0, 2.6)
    if abs(x) > .9 + .15 * y or y > 5: WEED.append((spline([(UX + x, y, -2 + h * k / 5) for k in range(6)], [.07, .075, .07, .055, .035, .01], (LEAFB, LEAFD, M('wd%d' % (i % 3), ((236, 120, 140), (150, 110, 210), (90, 190, 150))[i % 3], .5, sss=.3))[i % 3]), x, y, h))
for x, y, r in ((-2.3, 2.2, .7), (2.6, 3.2, .9), (-3.6, 5, 1.3), (1.2, 6.5, .8), (4.4, 6, 1.6)): ball((UX + x, y, -2 + r * .3), (r * 1.2, r, r * .8), STONE, seg=28)
RAYM = bpy.data.materials.new('ray'); RAYM.use_nodes = True; nt = RAYM.node_tree; nt.nodes.clear(); ou = nt.nodes.new('ShaderNodeOutputMaterial'); mxs = nt.nodes.new('ShaderNodeMixShader'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (.75, 1, .95, 1); em.inputs['Strength'].default_value = 1.1; mxs.inputs[0].default_value = .035; nt.links.new(tr.outputs[0], mxs.inputs[1]); nt.links.new(em.outputs[0], mxs.inputs[2]); nt.links.new(mxs.outputs[0], ou.inputs[0])
RAYS = [cone((UX + x, 4 + i * .7, 1.6), .75 + .2 * (i % 3), 9, RAYM, r2=.16, rot=(0, -.32 + .02 * i, 0), v=20) for i, x in enumerate((-3.2, -1.5, .1, 1.6, 3.4, 5))]
[mist(y, UX, c, k, -3, 14) for y, c, k in ((3.4, (30, 150, 168), .22), (5.6, (26, 146, 170), .34), (8.2, (24, 140, 172), .5), (12, (20, 128, 168), .8), (18, (18, 118, 164), 1))]
use('chars'); BB = [ball((0, 0, 0), 1, BUB, seg=14) for _ in range(34)]

# ------------------------------------------------------------------ light
def puff(x, y, z, s, m_): [ball((x + dx * s, y, z + dz * s), (r * s * 1.25, r * s * .8, r * s * .8), m_, seg=24) for dx, dz, r in ((-4, 0, 3), (0, 1.4, 4.2), (4.4, .2, 3.2), (7.4, -.6, 2))]
use('storm'); DARKC = M('darkc', (120, 136, 156), .95, emit=.10); STL = [sun((40, 0, 30), 1.7, (.80, .90, 1), .3), sun((62, 0, -140), 1.1, (.70, .84, 1), .2), area((-3, -7, 5), 420, 5, (1, .95, .88), (0, 1, 2.6)), area((3, -6, 1.5), 130, 4, (.75, .9, 1), (0, 1, 1)), area((0, 4, 9), 900, 9, (.72, .90, 1), (0, 12, 2)), area((-6, 10, 8), 900, 9, (.72, .92, .95), (0, 18, 2))]; FLASH = sun((38, 0, 150), 0, (.86, .92, 1)); FLASH2 = sun((50, 0, -30), 0, (.86, .92, 1)); [puff(x, 120, z, s, DARKC) for x, z, s in ((-40, 62, 2), (0, 70, 2.2), (40, 60, 2))]
BOLT = empty((0, 0, 0)); BM = M('boltm', (236, 242, 255), .5, emit=22)
for pts, r in ((((0, 0, 40), (-3, 0, 30), (1, 0, 24), (-2.4, 0, 13), (.6, 0, 6), (-1, 0, -6)), .42), (((1, 0, 24), (5, 0, 17), (4.2, 0, 11), (7.6, 0, 3)), .24), (((-2.4, 0, 13), (-6, 0, 8), (-5.4, 0, 2)), .2)): [cyl(((a[0] + b[0]) / 2, 0, (a[2] + b[2]) / 2), r, (V(a) - V(b)).length + r, BM, BOLT, rot=(0, math.atan2(b[0] - a[0], b[2] - a[2]), 0), v=8) for a, b in zip(pts, pts[1:])]
use('soft'); SFL = [sun((48, 0, 26), 2.6, (1, .95, .86), .16), sun((58, 0, -150), 1.2, (.8, .92, 1), .1), area((KX - 3, -7, 5), 300, 5, (1, .95, .88), (KX, 0, 1)), area((-3, -7, 5), 300, 5, (1, .95, .88), (0, 1, 2.6)), area((0, 4, 9), 900, 9, (.9, 1, .9), (0, 12, 2)), area((KX, 4, 8), 700, 9, (1, 1, .9), (KX, 12, 2))]; [puff(KX + x, 110, z, s, CLOUD) for x, z, s in ((-34, 54, 1.7), (12, 62, 1.8), (46, 50, 1.5))]
use('sunny'); SNL = [sun((48, 0, 32), 4.6, (1, .92, .76), .05), sun((60, 0, -150), 1.6, (1, .9, .7), .1), area((KX - 3, -7, 5), 260, 5, (1, .95, .88), (KX, 0, 1)), area((KX, 4, 8), 1100, 9, (1, .98, .8), (KX, 12, 2))]; [puff(KX + x, 110, z, s, CLOUD) for x, z, s in ((-30, 56, 1.4), (26, 64, 1.5), (52, 48, 1.2))]
use('deep'); DPL = [sun((18, 14, 0), 2.3, (.80, 1, .96), .12), area((UX - 2, -6, 2.5), 210, 4, (.95, 1, .95), (UX, 0, 0)), area((UX + 3, 3, 3), 160, 4, (.6, 1, .95), (UX, 0, 0))]
W_ = bpy.data.worlds.new('w'); S.world = W_; W_.use_nodes = True; BG = W_.node_tree.nodes['Background']
nt = W_.node_tree; tc = nt.nodes.new('ShaderNodeTexCoord'); sx = nt.nodes.new('ShaderNodeSeparateXYZ'); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -.02; mr.inputs['From Max'].default_value = .5; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
nt.links.new(tc.outputs['Generated'], sx.inputs[0]); nt.links.new(sx.outputs['Z'], mr.inputs['Value']); nt.links.new(mr.outputs[0], mx.inputs['Factor']); CI = [k for k in mx.inputs if k.type == 'RGBA']; nt.links.new([k for k in mx.outputs if k.type == 'RGBA'][0], BG.inputs['Color'])

# ------------------------------------------------------------------ who is in it
use('chars'); MK = make_monkey(); FS = make_fish(); TU = make_turtle(); ALL = [MK, FS, TU]; FT = make_fish('ft')          # FT: the drowning fish he imagines
THINK = empty((0, 0, 0)); [ball((x, .1, z), (r, r * .28, r), BUB, THINK, seg=28) for x, z, r in ((0, 0, .62), (-.52, .06, .42), (.52, .04, .44), (-.26, .40, .42), (.28, .42, .42), (-.28, -.36, .42), (.30, -.36, .40), (.62, -.22, .28), (-.62, -.2, .28))]; ball((0, -.08, -.02), (.62, .10, .52), BUBW, THINK, seg=36); DOTS = [ball((0, 0, 0), (.13 - .035 * i, .05, .12 - .035 * i), BUB, THINK, seg=20) for i in range(3)]; LIFE = torus((0, 0, 0), .20, .06, M('life', (240, 60, 60), .4), THINK, rot=(math.pi / 2, 0, 0)); LIFW = [ball((0, 0, 0), (.075, .075, .075), M('lifw', (255, 255, 255), .4), THINK, seg=16) for _ in range(4)]
HAM = empty(); cyl((0, 0, -.16), .022, .42, M('hh', (206, 150, 88), .6), HAM); cyl((0, 0, .06), .062, .22, M('hm', (150, 160, 178), .35, metal=.6), HAM, rot=(0, math.pi / 2, 0)); PLAST = [box((0, 0, 0), (.34, .11, .018), M('pl', (252, 214, 170), .8), bevel=.02) for _ in range(2)]; PLASW = [box((0, 0, 0), (.11, .11, .022), M('plw', (255, 244, 230), .8), bevel=.01) for _ in range(2)]
TALKB = [ball((0, 0, 0), 1, BUB, seg=20) for _ in range(9)]
bpy.ops.object.camera_add(); CAM = bpy.context.object; S.camera = CAM; CAM.data.sensor_fit = 'VERTICAL'; CAM.data.dof.use_dof = True; CAM.data.clip_end = 2000

# ------------------------------------------------------------------ the film
def rig_cam(t, t0, keys, shake=0, fstop=4.5, lens=48, sh=-.045):
    v = list(keys[0][2])
    for k0, dur, tgt in keys[1:]: q = ease(seg(t, k0, k0 + dur)); v = [lerp(x, y, q) for x, y in zip(v, tgt)]
    cx, cy, cz, w, az, el = v; w *= 1 - .035 * (1 - math.exp(-(t - t0) / 4)); d = w * lens / 13.5; c = V((cx, cy, cz))
    p = c + V((math.sin(az) * math.cos(el) * d, -math.cos(az) * math.cos(el) * d, math.sin(el) * d)) + V((math.sin(t * .5) * .03, 0, math.sin(t * .4) * .02)) + V((math.sin(t * 60) * shake, 0, math.cos(t * 47) * shake))
    CAM.location = p; CAM.rotation_euler = (c - p).to_track_quat('-Z', 'Y').to_euler(); CAM.data.lens = lens; CAM.data.shift_y = sh; CAM.data.dof.focus_distance = (c - p).length; CAM.data.dof.aperture_fstop = fstop
SKY = {'storm': ((.34, .46, .56), (.10, .17, .30), .95), 'soft': ((.62, .80, .95), (.20, .44, .84), .95), 'sunny': ((.62, .84, 1), (.10, .36, .90), 1.0), 'deep': ((.06, .50, .56), (.10, .72, .74), .9)}
def light(mode, *places):
    for n in MODES: COL[n].hide_render = n != mode
    for n in PLACES: COL[n].hide_render = n not in places and not (n == 'branch' and 'river' in places and not SURGE[0])
    for e_, c_ in MISTS:
        sn = mode == 'sunny'; e_.inputs['Color'].default_value = (*rig.lin((224, 240, 178) if sn else c_), 1); e_.inputs['Strength'].default_value = 1.25 if sn else 1.0
    [setattr(o, 'hide_render', mode == 'sunny') for o in BEDL + [PILLOW]]
    COL['sea'].hide_render = 'under' in places; a, b, s = SKY[mode]; CI[0].default_value = (*a, 1); CI[1].default_value = (*b, 1); BG.inputs['Strength'].default_value = s
def flash(t, times, at=(0, 60, 10), k=1):
    f = max([max(1 - (t - T) / .10, .75 * (1 - abs(t - T - .20) / .10)) if -.001 <= t - T < .30 else 0 for T in times] + [0]); f = clamp(f); FLASH.data.energy = 4 * f * k; FLASH2.data.energy = 1.2 * f * k; BG.inputs['Strength'].default_value = SKY['storm'][2] * (1 + 1.2 * f); on = any(0 <= t - T < .26 for T in times); BOLT.scale = (1, 1, 1) if on else (0, 0, 0); BOLT.location = at
def rain(t, c, w=4, h=8, slant=.30):
    for o, x, y, q, v in RAIN: z = ((q - t * 1.9 * v) % 1); o.scale = (1, 1, 1); o.location = (c[0] + x * w - slant * (z - .5) * h, c[1] + y * 3, c[2] + (z - .5) * h); o.rotation_euler = (0, -math.atan(slant), 0)
def talk(t, a, b): return pulse(t, a, b, .10) * (.30 + .70 * (.5 - .5 * math.cos(t * 13.5))) if b > a else 0
def say(t, i, j=None): return max(talk(t, w['s'] - .03, w['e'] + .05) for w in VOICE['lines'][i]['words'][slice(*(j or (0, None)))])
def splash(t, T, pos, n0=0, n=26, sp=1.0, up=1.0, dur=.9, size=1):    # a crown of water: many small drops, thrown up and out
    u = (t - T) / dur; n0, n = int(n0 * 2.6), int(n * 2.6)
    if 0 <= u < 1:
        for i in range(n): o = DROPS[(n0 + i) % len(DROPS)]; a = i * 2.39996; v = sp * (.35 + .65 * ((i * 7) % 11) / 11); q = .10 * sp + v * u; o.location = (pos[0] + math.cos(a) * q, pos[1] + math.sin(a) * q * .8, pos[2] + up * (1.3 + 1.3 * ((i * 5) % 13) / 13) * u - 3.0 * u * u); s = (.010 + .008 * (i % 5)) * size * (1 - .55 * u); o.scale = (s, s, s * (1.9 - u))
def bub(t, src, n0=0, n=10, rate=.8, rise=1.6, size=1, spread=.12):
    for i in range(n): o = BB[(n0 + i) % len(BB)]; u = (t * rate + i * .618) % 1; o.location = (src[0] + math.sin(i * 2.4 + t * 3) * spread * (.4 + u), src[1] + math.cos(i * 1.7) * spread, src[2] + rise * u); s = (.016 + .016 * (i % 3)) * size * min(1, 5 * u); o.scale = (s, s, s)
def blade_at(o, p, d, n, w, l): lay(o, p, d, n, w, l, .05)
bump = lambda t, T, b=.35: pulse(t, T - .03, T + b, .05) if t > T - .04 else 0
SEATF = lambda t, k=0: (('l', -.15, -.36, -.20 + .05 * math.sin(t * 3 + k)), ('l', .15, -.36, -.20 + .05 * math.sin(t * 3 + 1 + k)))
def tail_round(x, up=.0): return [(x + .10 * math.sin(k * .9), BY + .24 * math.cos(k * 1.25 + 1.2), brz(x) - .13 + .24 * math.sin(k * 1.25 + 1.2)) for k in range(6)]
def hold(p, yaw, half=.12): return [tuple(V(p) + V((math.cos(yaw), math.sin(yaw), 0)) * s * half) for s in (-1, 1)]

def s_flood(t):          # 0. the flood comes through the forest, and somebody is riding it on a log
    y0 = lerp(9.5, -1.6, seg(t, -.8, 2.9) ** .9); SURGE[0] = (y0, 1.15); light('storm', 'river'); sea(t, 1.15, 0, (70, 118, 112)); junk(t, 1.1, 0, 2.0); x = .35 + .45 * math.sin(t * 1.5); y = y0 - .55; z = float(wz(x, y, t, 1.15)); rl = .20 * math.sin(t * 4.2); LOG.scale = (1, 1, 1); LOG.location = (x, y, z + .05); LOG.rotation_euler = (.05, rl, .16 * math.sin(t * 2.3))
    pose_monkey(MK, t, (x, y, z + .26), yaw=.10 * math.sin(t * 2), roll=rl * -.6 + .10 * math.sin(t * 5), pitch=.10, look=(.3 * math.sin(t * 3), 0), lid=0, brow=.9, mouth=.85 + .15 * math.sin(t * 17), hands=(('l', -.62, -.12, 1.10 + .16 * math.sin(t * 11)), ('l', .62, -.12, 1.10 - .16 * math.sin(t * 11))), head=(.08 * math.sin(t * 4), -.08, .10 * math.sin(t * 5)), feet=(('l', -.26, -.02, .06), ('l', .26, -.02, .06)), blinks=False)
    for k in range(3): u = ((t * 1.25 + k / 3) % 1); splash(t, t - u * .8, (x - 1.1 + 1.1 * k + .3 * math.sin(k * 9 + int(t * 1.25 + k / 3) * 3.1), y - .1, z), 30 * k, 28, 1.5, 1.05, .8, 1.5)
    rain(t, (0, y - 1.5, z + 1.6), 4.5, 8.5, .35); flash(t, (.18, 2.2), (-9, 70, 6)); rig_cam(t, 0, [(0, 0, (x * .6, y, z + .95, 4.6, -.14, .10)), (0, 3.4, (x * .6, y, z + 1.0, 3.5, .10, .12))], shake=.012, fstop=8)
def s_climb(t):          # 1. he runs away to the top of the tree
    light('storm', 'river'); sea(t, 1, 0, (60, 114, 112)); junk(t, 1); a = L[1] - .15; b = W(1, 'והסתכל') - .05; k = (t - a) / (b - a); q = (t - a) * 10.5; z = lerp(.9, 5.4, k ** .9) + .05 * abs(math.sin(q)); tx, ty = BX - .25, BY + .15; rr = lerp(.60, .50, k); r = .20 + rr; X = tx + r + .16; hz = lambda s: z + .72 + .26 * math.sin(q) * s
    pose_monkey(MK, t, (X, ty - .30, z), yaw=-math.pi / 2 + .42, pitch=-.10, look=(-.55, .35), lid=0, brow=.8, mouth=.45 + .2 * math.sin(t * 9), head=(.62, -.25, 0), hands=((tx + rr * .80, ty - .42, hz(1) + .15), (tx + rr * .98, ty + .02, hz(-1) + .15)), feet=((tx + rr * .84, ty - .44, z + .12 - .16 * math.sin(q)), (tx + rr * 1.0, ty - .05, z + .12 + .16 * math.sin(q))), palms=((-.4, .2, 1), (-.4, .2, 1)), blinks=False)
    rain(t, (-1, -1.0, z + 1), 4.2, 8.5, .35); flash(t, (a + .75,), (10, 70, 8)); rig_cam(t, a, [(0, 0, (tx + .75, ty - .3, z + .75, 4.2, .30, -.02)), (a, 2.6, (tx + .75, ty - .3, z + .75, 3.6, .12, .16))], shake=.010, fstop=7)
def on_branch(t, x, **k): d = dict(sit=1, feet=SEATF(t), tail=tail_round(x + .32)); d.update(k); pose_monkey(MK, t, (x, BY - .10, brz(x) + .03 + .02 * math.sin(t * 2.4)), **d)
def s_down(t):           # 1b. and looks down
    light('storm', 'river'); sea(t, 1, 0, (60, 114, 112)); junk(t, 1); a = W(1, 'והסתכל') - .05; u = ease(seg(t, a + .1, a + .6)); x = -.35; on_branch(t, x, yaw=.10, pitch=.10 + .22 * u, look=(0, .1 - 1.0 * u), lid=.02, brow=.6 + .3 * u, mouth=.22 * u, head=(.05, .10 + .22 * u, .05), hands=((x - .42, BY - .16, brz(x) + .10), (x + .42, BY - .16, brz(x) + .10)), palms=((0, -1, -.2), (0, -1, -.2)))
    rain(t, (0, -1.0, 3.2), 3.8, 8, .30); rig_cam(t, a, [(0, 0, (x, BY, 3.22, 2.7, -.12, -.10)), (a, 1.3, (x, BY - .1, 3.10, 2.35, .06, -.16))], fstop=5)
def fish_wave(t, x, y, h=0): return float(wz(x, y, t, 1)) + h
def s_fish(t):           # 2. a fish, playing in the waves
    light('storm', 'river'); sea(t, 1, 0, (54, 118, 122)); junk(t, 1); a = L[2] - .15; T1 = W(2, 'דג') - .30; P = 1.30; u = (t - T1) / P; n = math.floor(u); f = u - n; s_ = 1 if n % 2 == 0 else -1
    if u < 0: x, y, z, pt, yw = -1.3, .2, -1.2, 0, 1.57
    else: x = s_ * lerp(-1.15, 1.15, f); y = -.05; air = math.sin(math.pi * clamp((f - .08) / .74)); z = lerp(-.40, 1.62, air) if f > .08 else -.7; pt = lerp(1.0, -1.05, clamp((f - .05) / .8)); yw = 1.45 * s_
    pose_fish(FS, t, (x, y, z), yaw=yw, pitch=-pt, look=(-.6 * s_, .1), brow=.35, mouth=.55, pec=1, speed=15, amp=.15, roll=.5 * math.sin(f * 6.28) * (u > 0), lid=0, grow=1.45)
    for k in range(-1, 5):
        if u > -1 and k >= 0: T = T1 + k * P; q = 1 if k % 2 == 0 else -1; splash(t, T + .10 * P, (-1.05 * q, -.05, 0), 30 * (k % 3), 24, 1.0, 1.0, .8, 1.3); splash(t, T + .80 * P, (.98 * q, -.05, 0), 30 * ((k + 1) % 3), 26, 1.2, 1.1, .8, 1.4)
    rain(t, (0, -1.5, 1.8), 3.8, 7, .30); rig_cam(t, a, [(0, 0, (0, 0, .70, 4.6, -.10, .42)), (T1 - .1, 1.0, (0, 0, .85, 4.0, -.04, .16)), (W(2, 'בתוך') - .1, 1.2, (0, 0, .85, 3.8, .10, .12))], fstop=7)
def s_poor(t):           # 3. poor thing, he thinks: it is drowning
    light('storm', 'river'); sea(t, 1, 0, (60, 114, 112)); a = L[3] - .15; d = W(3, 'הוא') - .15; x = -.75; th = ease(seg(t, d - .75, d - .3)); on_branch(t, x, yaw=.22, pitch=.08, look=(lerp(.1, .75, th), lerp(-.75, .55, th)), lid=.02, brow=.7, sad=1, mouth=.35 * say(t, 3), head=(.05 - .34 * th, .10 - .16 * th, .12), hands=(('l', -.27, -.34, .66), ('l', .27, -.34, .66)), palms=((.12, .0, 1), (-.12, .0, 1)))
    c = V((.66, BY - .35, 4.18 + .04 * math.sin(t * 2))); THINK.location = c; THINK.scale = (1.02 * th * (1 + .10 * math.sin(6 * th)),) * 3
    for i, o in enumerate(DOTS): o.location = (-.66 - .20 * i, -.02, -.62 - .19 * i)
    dr = (t - d); sk = .10 * math.sin(t * 3.2) - .10 * seg(t, d, d + 1.6); LIFE.location = (.02, -.22, .06 + sk); LIFE.rotation_euler = (math.pi / 2, .3 * math.sin(t * 2.4), 0); [setattr(o, 'location', (.02 + .20 * math.cos(q + .3 * math.sin(t * 2.4)), -.235, .06 + sk + .20 * math.sin(q + .3 * math.sin(t * 2.4)))) for o, q in zip(LIFW, (.0, 1.57, 3.14, 4.71))]
    if th > .02: pose_fish(FT, t, tuple(c + V((.02, -.36, .10 + sk)) * 1.0), yaw=.35, pitch=-1.15, grow=.50 * th, sad=1, brow=.8, mouth=.9, speed=16, amp=.10, pec=1, lid=0, look=(0, .3))
    for i in range(6): o = BB[i]; u = (t * .9 + i * .17) % 1; o.location = (c.x + .30 * math.sin(i * 2.1), c.y - .20, c.z - .30 + .65 * u); s = .028 * th * math.sin(math.pi * u); o.scale = (s, s, s)
    rain(t, (0, .9, 3.4), 3.6, 7, .30); rig_cam(t, a, [(0, 0, (x + .05, BY, 3.25, 2.3, -.08, -.02)), (d - .85, .8, (.02, BY, 3.55, 3.75, -.02, -.02))], fstop=9)
def s_brave(t):          # 4. he risks his life
    light('storm', 'river'); sea(t, 1.1, 0, (56, 108, 108)); junk(t, 1.1); a = L[4] - .15; b = W(4, 'הוא') + 0; k = seg(t, a, b + .1); x = lerp(-1.75, 1.0, k); q = (t - a); wob = .16 * math.sin(t * 7.5); BRANCH.rotation_euler = (0, 0, 0)
    pose_monkey(MK, t, (x, BY - .04, brz(x) + .03), yaw=1.12, roll=wob, pitch=.06, look=(-.45, -.35), lid=0, brow=-.5, mouth=.55, head=(-.55, .0, -wob * .8), hands=(('l', -.66, .02, .95 + .22 * math.sin(t * 8)), ('l', .66, .02, .95 - .22 * math.sin(t * 8))), step=1, dist=x * 1.0, blinks=False)
    rain(t, (0, -.5, 3.0), 4.2, 8.5, .55); flash(t, (W(4, 'החיים') - .05,), (4, 60, 4), 1.1); rig_cam(t, a, [(0, 0, (x * .5 - .5, BY, 3.0, 4.6, -.22, -.13)), (a, 1.8, (x * .6, BY, 3.0, 3.9, .04, -.12))], shake=.012, fstop=8)
HX = .55
def s_hang(t):           # 4b. he hangs from the branch by his tail, and catches it
    light('storm', 'river'); sea(t, 1.0, 0, (56, 112, 114)); junk(t, 1); a = W(4, 'נתלה') - .20; g = W(4, 'ותפס') + .16; dn = ease(seg(t, a, a + .55)); lf = ease(seg(t, g + .12, g + .8)); sw = .20 * math.sin((t - a) * 4.4) * (1 - .6 * lf) * math.exp(-.5 * (t - a)); oz = brz(HX) - .02 - .25 * dn + .22 * lf; o_ = V((HX + .9 * sw * .5, BY - .28, oz))
    u = seg(t, g - .55, g); fx = lerp(HX + 1.0, HX, u); fz = lerp(-.5, .80, math.sin(u * 1.57)) if t < g else lerp(.80, 1.22, lf); fp = V((fx + (o_.x - HX) * (t >= g), BY - .62, fz)) + apart(t); th = math.sin((t - g) * 26) * pulse(t, g, E[4] + .6, .1); hs = hold(fp, 0, .13) if t > g - .10 else None
    r_ = seg(t, a + .3, g - .1); reach = [(fp.x - .30, BY - .62, 1.05 - .18 * r_), (fp.x + .30, BY - .62, 1.05 - .18 * r_)]; HH = hs or reach
    pose_monkey(MK, t, tuple(o_), yaw=math.pi, pitch=math.pi + .10, roll=sw, look=(0, .75), lid=0, brow=.6, mouth=.55 + .3 * bump(t, g), head=(0, -.45, 0), hands=(HH[1], HH[0]), feet=(('l', -.20, -.22, .20), ('l', .20, -.22, .20)), palms=((0, -.2, -1), (0, -.2, -1)), tail=tail_round(HX, 0), blinks=False)
    pose_fish(FS, t, tuple(fp), yaw=lerp(-1.4, -1.2, seg(t, g - .1, g + .2)) + .25 * th, pitch=lerp(-1.1, -.25, seg(t, g - .2, g + .1)), roll=.25 * th, curl=.7 * th, look=(0, .2), brow=.95, mouth=.9, lid=0, amp=.08, speed=18, grow=.95, blinks=False); splash(t, g - .42, (HX + .75, BY - .62, .0), 0, 26, 1.0, 1.0, .8, 1.3); splash(t, g + .02, (HX, BY - .62, .45), 30, 40, 1.4, 1.1, .9, 1.5)
    rain(t, (0, -.8, 2.0), 3.8, 7.5, .40); rig_cam(t, a, [(0, 0, (HX, BY - .3, 1.95, 4.0, -.16, .0)), (a + .2, 1.1, (HX, BY - .4, 1.40, 3.2, .05, .02))], shake=.02 * bump(t, g, .5), fstop=8)
def s_flap(t):           # 5. the fish jumps and thrashes in his hands
    light('soft', 'river'); sea(t, .55, 0, (50, 122, 126)); a = L[5] - .15; x = -.15; j = W(5, 'קפץ'); h = W(5, 'והשתולל'); hop = math.sin(math.pi * seg(t, j - .05, j + .55)); th = math.sin(t * 25); al = pulse(t, a, E[5] + .5, .15); fpos = lambda q: V((x + .05 + .20 * math.sin(q * 5.1), BY - .62, 3.02 + .55 * math.sin(math.pi * seg(q, j - .05, j + .55)) + .08 * math.sin(q * 9))) + apart(q); fp = fpos(t); yw = -1.45 + .55 * math.sin(t * 6.3); slap = max(0, math.sin(t * 12.6)) * seg(t, h, h + .2)
    pose_fish(FS, t, tuple(fp), yaw=yw, pitch=-.35 + .5 * math.sin(t * 8), roll=.5 * math.sin(t * 7), curl=.95 * th * al, brow=.95, mouth=.55 + .45 * abs(math.sin(t * 9)), lid=0, look=(0, .2), amp=.05, speed=20, grow=.95, blinks=False); hh = hold(fp + V((0, 0, -.17 - .22 * hop)), 0, .17 + .10 * hop)
    on_branch(t, x, yaw=.05 + .12 * math.sin(t * 5), roll=.12 * math.sin(t * 6.3), look=(.5 * math.sin(t * 5.1), .45 * hop - .2), lid=.10 + .75 * (slap > .55), brow=.9, mouth=.45 + .3 * abs(math.sin(t * 7)), head=(.20 * math.sin(t * 6), -.20 * slap - .15 * hop, .16 * math.sin(t * 7)), hands=hh, palms=((.3, -.6, .7), (-.3, -.6, .7)), blinks=False)
    for k in range(6): T = a + .1 + k * .36; splash(t, T, tuple(fpos(T) + V((0, .02, -.06))), 14 * k % 80, 12, 1.1, .8, .55, .8)
    rig_cam(t, a, [(0, 0, (x, BY - .2, 3.25, 2.75, .10, -.03)), (a, 2.0, (x, BY - .2, 3.22, 2.35, -.06, -.02))], shake=.006, fstop=5)
def s_happy(t):          # 6. look how happy it is
    light('soft', 'river'); sea(t, .45, 0, (50, 122, 126)); a = L[6] - .15; x = -.15; fp = V((x + .50, BY - .36, 3.26 + .02 * math.sin(t * 6))) + apart(t); sq = .5 + .5 * math.sin(t * 7); tw = math.sin(t * 21) * (.45 + .55 * pulse(t, W(6, 'שמח'), W(6, 'שמח') + .6))
    pose_fish(FS, t, tuple(fp), yaw=-.42 + .08 * tw, pitch=.06, roll=.10 * math.sin(t * 9), curl=.30 * tw, brow=1, sad=.4, mouth=.25 + .75 * abs(math.sin(t * 5.2)), lid=0, look=(.1, .25 + .3 * math.sin(t * 3)), amp=.05, speed=16, grow=.95, blinks=False); hh = [tuple(fp + V((-.14, -.20, -.24))), tuple(fp + V((.16, .02, -.12)))]
    on_branch(t, x, yaw=.02, roll=.05 * math.sin(t * 3.4), look=(0, .05), lid=.12, low=.45, brow=.45, mouth=.30 + .55 * say(t, 6), head=(-.05, 0, .22 + .03 * math.sin(t * 5)), hands=hh, palms=((1, -.2, .3), (-.3, -1, .3)))
    rig_cam(t, a, [(0, 0, (x + .20, BY - .2, 3.20, 2.3, .06, -.02)), (a, 2.2, (x + .22, BY - .3, 3.22, 1.95, .16, -.01))], fstop=4.5)
def s_still(t):          # 7. and then the fish stops moving
    light('soft', 'river'); sea(t, .35, 0, (50, 122, 126)); a = L[7] - .15; st = W(7, 'הפסיק'); q = ease(seg(t, st - .1, st + .7)); x = -.15; fp = V((x + .02, BY - .66, 2.98 - .03 * q)) + apart(t); tw = math.sin(t * 17) * (1 - q) * .5
    pose_fish(FS, t, tuple(fp), yaw=-1.45, pitch=.05 + .10 * q, roll=.35 + .45 * q, curl=.4 * tw + .22 * q, swim=1 - q, brow=.5, sad=.9, mouth=.55 * (1 - q) + .20, lid=lerp(.12, .66, q), low=.2 * q, look=(0, -.1), limp=q, pec=1 - q, grow=.95, blinks=False); hh = [tuple(fp + V((-.20, -.03, -.17))), tuple(fp + V((.20, -.03, -.17)))]
    on_branch(t, x, yaw=.05, pitch=.10, look=(0, -.65), lid=.10, brow=.55, sad=.25 * q, mouth=.10 * q, head=(.05, .20, .30 * q), hands=hh, palms=((.4, -1, .1), (-.4, -1, .1)))
    rig_cam(t, a, [(0, 0, (x, BY - .4, 3.18, 2.1, .06, .04)), (a, 2.2, (x, BY - .45, 3.12, 1.75, -.04, .08))], fstop=5)
BX_, BY_ = BED
def fish_bed(t, cover=True, **k):
    d = dict(yaw=-1.40, pitch=-.03, roll=.22, curl=.10, swim=0, limp=.7, lid=.62, low=.15, sad=.8, mouth=.22, pec=0, grow=.95, blinks=False, look=(0, 0), flat=ease(seg(t, CUTS[10] + .25, CUTS[10] + .60))); d.update(k); pose_fish(FS, t, (BX_ + .0, BY_, bz + .30), **d)
    if cover: blanket(t)
PAT_ = (BX_ + .20, BY_ + .13, bz + .50)        # where his hand rests on the covered fish
GX = (BX_ - .02, BX_ + .34)
def grips(t):            # where his hands hold the far edge of the leaf, while he lays it over the fish
    a = CUTS[10]; k = ease(seg(t, a + .15, a + 1.0)); return [(x, BY_ + .44 + .03 * k, bz + lerp(.66, .20, k)) for x in GX]
def s_sleep(t):          # 8. it must be tired, he thinks; at last it rests
    light('soft', 'bank'); sea(t, .10, KX, (46, 128, 134)); a = CUTS[10]; s2 = W(8, 'סוף') - .1; sh = ease(seg(t, s2 + .05, s2 + .4)); fish_bed(t); mx_, my_ = BX_ + .10, BY_ + .86; hz_ = gz(mx_, my_)
    g = grips(t); q = ease(seg(t, a + 1.02, a + 1.40)); pat = .055 * abs(math.sin((t - a - 1.4) * 5)) * (t > a + 1.4) * (1 - sh); mixp = lambda u, v, k: tuple(lerp(i, j, k) for i, j in zip(u, v))
    hr = mixp((g[1][0], g[1][1] + .05, g[1][2] + .02), PAT_, q); hr = (hr[0], hr[1], hr[2] + pat + .16 * math.sin(math.pi * q)); rest = (mx_ - .30, my_ - .42, hz_ + .42); hl = mixp((g[0][0], g[0][1] + .05, g[0][2] + .02), rest, q); fing = V((mx_ - .03, my_ - .52, hz_ + .60)); hl = mixp(hl, fing, sh)
    pose_monkey(MK, t, (mx_, my_, hz_), sit=1, yaw=-.05, pitch=.04 + .06 * q, look=(-.1 * (1 - sh), lerp(-.75, .05, sh)), lid=.20 + .15 * sh, low=.35, brow=.45, mouth=.05 + .25 * say(t, 8, (0, 3)) * (1 - sh), head=(-.05, lerp(.12 + .10 * q, .02, sh), .12 * q), hands=(hl, hr), point=(1 if sh > .2 else 0, 0), palms=((0, 0, 1) if sh > .2 else (0, -1, -.2), (0, -1, -.25)))
    rig_cam(t, a, [(0, 0, (BX_ + .02, BY_ + .2, bz + .70, 2.75, .12, .16)), (a, 3.4, (BX_, BY_ + .2, bz + .74, 2.25, -.06, .10))], fstop=4.5)
def s_turtle(t):         # 9. an old turtle sees it all, and shouts
    light('soft', 'bank'); sea(t, .08, KX, (46, 128, 134)); a = L[9] - .15; see = W(9, 'ראה') - .1; q = W(9, 'וצעק') - .1; sh = W(9, 'מהר') - .1; w = ease(seg(t, a, see)); u = ease(seg(t, q, q + .4)); x = lerp(KX - 2.95, KX - 2.15, w) + .30 * u; y = -.25 - .25 * u; bk = say(t, 9, (5, None)); j = bump(t, see + .05, .3)
    pose_turtle(TU, t, (x, y, gz(x, y) + .16 * j), yaw=lerp(.95, .62, u), look=(-.25, -.05), lid=lerp(.34, 0, ease(seg(t, see, see + .2))), low=.1 * (1 - u), brow=.2 + .8 * ease(seg(t, see, see + .2)), mouth=max(.35 * pulse(t, see, q), .95 * bk), neck=(0, .10 + .16 * u, .05 + .16 * u + .04 * bk), head=(.05, -.10 * u, .05 * math.sin(t * 9) * bk), step=1 - w if t < see else .0, dist=x, paws=(0, .75 * u + .15 * math.sin(t * 11) * u))
    fish_bed(t, 1); mx_, my_ = BX_ + .25, BY_ + .72; tn = ease(seg(t, sh - .1, sh + .25)); pose_monkey(MK, t, (mx_, my_, gz(mx_, my_)), sit=1, yaw=-.45 * tn, look=(.6 * tn, lerp(-.6, .05, tn)), lid=lerp(.25, .02, tn), brow=.3 + .5 * tn, mouth=.12 * tn, head=(.35 * tn, .15 * (1 - tn), .05), squash=-.4 * bump(t, sh, .3), hands=(None, PAT_), palms=(None, (0, -1, -.25)))
    rig_cam(t, a, [(0, 0, (KX - 2.0, .1, .98, 2.45, .06, .10)), (q - .1, .7, (KX - 1.02, -.1, .98, 3.45, -.04, .10))], fstop=9)
def s_what(t):           # 10. to the water? but that is where I saved it from
    light('soft', 'bank'); sea(t, .08, KX, (46, 128, 134)); a = L[10] - .15; b = W(10, 'אבל') - .1; p = ease(seg(t, b, b + .3)); bk = say(t, 10); mx_, my_ = BX_ + .25, BY_ + .72; fish_bed(t, 1); wv = .10 * math.sin(t * 10) * p
    pose_monkey(MK, t, (mx_, my_, gz(mx_, my_)), sit=1, yaw=lerp(-.35, .02, p), look=(lerp(.5, -.15, p), .05), lid=.02, brow=lerp(.95, -.35, p), mouth=.9 * bk, head=(lerp(.25, -.08, p), -.05, .14 * math.sin(t * 3)), hands=(('l', -.42, -.36, .46 + .06 * math.sin(t * 9)), ('l', lerp(.40, .80, p), lerp(-.36, -.20, p), lerp(.46, .60, p) + wv)), point=(0, p), palms=((-.4, -.8, .4), (lerp(.4, 1, p), -.5 * (1 - p), .3 * (1 - p)))); pose_turtle(TU, t, (KX - 1.75, -.45, gz(KX - 1.75, -.45)), yaw=.75, look=(-.3, .1), brow=.7, neck=(0, .1, .1), lid=.05)
    rig_cam(t, a, [(0, 0, (mx_ + .02, my_ - .1, bz + 1.0, 2.5, -.10, .03)), (b, .8, (mx_ + .22, my_ - .1, bz + .92, 2.7, .06, .05))], fstop=6)
EDGE = KX + 1.75; OFF_ = (1.44, 1.51, 1.53, 1.34, 1.27)      # how far behind the fish the turtle walks, so that his head touches it and never enters it
def s_push(t):           # 11. the turtle pushes it back into the river
    light('soft', 'bank'); T = W(11, 'לנהר') + .12; RINGS[:] = [(T, EDGE + .25, -.75, 1.6)]; sea(t, .08, KX, (46, 128, 134)); a = L[11] - .15; p0 = W(11, 'דחף') - .08; k = seg(t, p0, T - .18) ** 1.3; fly = seg(t, T - .24, T); x = lerp(BX_ + .05, KX + 1.18, k); x = lerp(x, EDGE + .25, fly); z = max(gz(min(x, KX + 1.2), -.75), .30) + .27 + .30 * math.sin(math.pi * fly) * (fly > 0) - .75 * fly ** 2
    if t < T + .1: pose_fish(FS, t, (x, -.75, z), yaw=-1.52, pitch=-.04 + .6 * fly, roll=.22 * (1 - fly), curl=.14, swim=0, limp=.9, lid=.74, low=.15, sad=.8, mouth=.18, pec=0, grow=.95, blinks=False)
    off = float(np.interp(t - p0, (0, .2, .9, 1.12, 1.4), OFF_)); tx = lerp(BX_ + .05, KX + 1.18, k) - off if t > p0 else lerp(KX - 1.75, BX_ + .05 - OFF_[0], seg(t, a, p0)); blanket()
    pose_turtle(TU, t, (tx, -.72, gz(tx, -.72)), yaw=1.50, pitch=.03 * math.sin(t * 20) * (k > 0) * (k < 1), look=(-.1, .05), brow=-.7, lid=.12 + .25 * (0 < k < 1), sad=0, neck=(0, .06, -.16), step=1 if t < T - .1 else 0, dist=tx * 1.6, head=(0, .10, 0))
    mx_, my_ = BX_ + .1, BY_ + 1.05; sh = ease(seg(t, p0, p0 + .3)); pose_monkey(MK, t, (mx_, my_, gz(mx_, my_)), yaw=.35 * k + .1, look=(-.5 * k, -.4), lid=0, brow=1, mouth=.75 * sh, hands=(('l', -.24, -.34, 1.06), ('l', .24, -.34, 1.06)), palms=((.2, .1, 1), (-.2, .1, 1)), head=(-.35 * k, .10, 0), squash=-.5 * bump(t, p0, .3)); splash(t, T, (EDGE + .25, -.75, 0), 0, 60, 1.5, 1.15, 1.0, 1.7)
    rig_cam(t, a, [(0, 0, (KX - .30, -.5, .88, 3.2, -.10, .13)), (p0, 1.1, (KX + .95, -.5, .75, 3.4, .10, .15))], shake=.012 * bump(t, T, .4), fstop=9)
def s_quiet(t):          # 11b. one moment of silence
    light('soft', 'bank'); T = W(11, 'לנהר') + .12; RINGS[:] = [(T, EDGE + .35, -.9, 1.2), (T + 1.1, EDGE + .35, -.9, .8), (T + 2.2, EDGE + .35, -.9, .5)]; sea(t, .03, KX, (44, 122, 130)); a = W(11, 'רגע') - .1; k = ease(seg(t, a, a + 2.4)); x1, x2 = KX + .68, KX - .32
    pose_monkey(MK, t, (x1, .15, gz(x1, .15)), sit=1, yaw=.55, pitch=.22, look=(-.10, -.75), lid=.02, brow=.8, sad=.8, mouth=0, head=(-.15, .18, .04), hands=(('l', -.10, -.40, .46), ('l', .10, -.40, .46)), fist=(.8, .8), palms=((.3, 0, 1), (-.3, 0, 1)), blinks=True); pose_turtle(TU, t, (x2 + .30, -1.15, gz(x2 + .30, -1.15)), yaw=.95, look=(-.10, -.55), lid=.12, brow=.7, sad=.8, neck=(0, .12, -.06), head=(-.05, .20, 0))
    rig_cam(t, a, [(0, 0, (KX + 1.0, -.4, .70, 3.3, .42, .20)), (a, 2.6, (KX + .95, -.4, .74, 2.8, .34, .16))], fstop=9)
def weeds(t):
    for i, (o, x, y, h) in enumerate(WEED): rope(o, [(UX + x + .22 * (k / 5) ** 1.5 * h * .5 * math.sin(t * 1.3 + x - k * .5), y, -2 + h * k / 5) for k in range(6)])
def s_alive(t):          # 12. and then the tail moves, and the fish swims away
    light('deep', 'under'); weeds(t); a = L[12] - 1.05; z_ = W(12, 'זז') - .06; g = W(12, 'שחה') - .12; tw = math.sin((t - z_) * 24) * (pulse(t, z_, z_ + .28, .06) + .9 * pulse(t, z_ + .42, z_ + .75, .06)); wk = ease(seg(t, z_ + .1, z_ + .7)); sink = lerp(.85, -.10, ease(seg(t, a, z_ + .2))); u = seg(t, g, E[12] + .55)
    if u <= 0: p = V((UX + .05 * math.sin(t * 1.4), 0, sink)); yw, pt, rl = -.95, lerp(.30, 0, wk), lerp(.9, 0, wk)
    else: ag = u * 5.2; r_ = .85 * u ** .35; p = V((UX + .05 + r_ * math.sin(ag) * 1.0, .0 + .9 * (1 - math.cos(ag)) * .8, sink + .55 * u + .2 * math.sin(ag))); v = V((math.cos(ag), .8 * math.sin(ag), 0)); yw = math.atan2(v.x, -v.y) if u > .06 else lerp(-.95, .9, u / .06); rl = -.35; pt = -.15; yw = lerp(-.95, yw, ease(clamp(u * 7))); rl *= clamp(u * 6)
    pose_fish(FS, t, tuple(p), yaw=yw, pitch=pt, roll=rl, curl=.42 * tw + .14 * (1 - wk), swim=wk, amp=.13 + .05 * (u > 0), speed=11 if u > 0 else 6, limp=1 - wk, lid=lerp(.80, .02, wk), low=.2 * (1 - wk) + .25 * wk * (u > 0), sad=.6 * (1 - wk), brow=.3 + .4 * wk, mouth=.25 + .4 * wk, pec=wk, look=(0, .05), grow=1.0, blinks=False)
    bub(t, (p.x, p.y - .1, p.z + .1), 0, 12 if wk > .2 else 5, .6, 1.5, 1.1 + .6 * wk, .10 + .1 * wk); bub(t, (UX - 1.2, 2.2, -1.8), 14, 9, .22, 4, 1.3, .2); rig_cam(t, a, [(0, 0, (UX, 0, sink * .6 + .15, 2.5, -.12, .04)), (a, z_ - a, (UX, 0, sink * .8 + .1, 1.9, .04, .02)), (g, .8, (UX + .1, .3, .25, 3.4, .0, .04))], fstop=6)
def pair(t, my=.05, ty=-1.05): return (KX + .55, my), (KX - .55, ty)
def s_sorry(t):          # 13. I only wanted to help
    light('sunny', 'bank'); RINGS[:] = []; sea(t, .05, KX, (44, 142, 152)); a = L[13] - .15; x, y = KX + .45, -.35; bk = say(t, 13, (0, 3)); pose_monkey(MK, t, (x, y, gz(x, y)), sit=1, yaw=.12, pitch=.14, look=(-.05, -.45 + .55 * pulse(t, W(13, 'לעזור') - .1, E[13], .2)), lid=.08, low=.15, brow=.8, sad=1, mouth=.45 * bk, head=(.05, .14, .06), hands=(('l', -.10, -.42, .46), ('l', .10, -.42, .46)), fist=(.5, .5), palms=((.8, -.4, -.1), (-.8, -.4, -.1)), tear=.75)
    rig_cam(t, a, [(0, 0, (x, y, bz + .72, 2.3, .08, .05)), (a, 2.2, (x, y, bz + .74, 1.95, -.05, .04))], fstop=4)
def s_know(t):           # 14. I know, says the turtle; but you did not ask it what it needs
    light('sunny', 'bank'); sea(t, .05, KX, (44, 142, 152)); a = L[14] - .15; b = W(14, 'אבל') - .1; q = W(14, 'מה') - .1; x, y = KX + .62, -.10; tx, ty = KX - .78, -.55; bk = max(say(t, 14, (0, 2)), say(t, 14, (4, None))); g = ease(seg(t, b, b + .3)); ah = ease(seg(t, q + .2, q + .7))
    pose_turtle(TU, t, (tx, ty, gz(tx, ty)), yaw=.62, look=(-.35, .15), lid=.20, low=.2, brow=.45, mouth=.8 * bk, neck=(0, .06, .16), head=(-.12, -.06 + .10 * pulse(t, L[14], L[14] + .5) * math.sin(t * 12), .04 * math.sin(t * 4)), paws=(0, .70 * g + .12 * math.sin(t * 8) * g)); pose_monkey(MK, t, (x, y, gz(x, y)), sit=1, yaw=-.50, pitch=.05, look=(.35, lerp(-.25, .1, g)), lid=.12 - .1 * ah, brow=.6 + .3 * ah, sad=.8 * (1 - ah), mouth=.25 * ah, head=(.25, .08 * (1 - ah), .05), hands=(('l', -.10, -.42, .46), ('l', lerp(.10, .16, ah), -.42, lerp(.46, .60, ah))), palms=((.8, -.4, -.1), (-.6, 0, .5 + ah)))
    rig_cam(t, a, [(0, 0, (KX - .02, -.4, bz + .64, 3.1, .06, .07)), (b - .1, 1.0, (KX - .06, -.4, bz + .64, 2.8, -.06, .06))], fstop=8)
def s_us(t):             # 15. we do that too: we give advice, we fix, we save
    light('sunny', 'bank'); sea(t, .05, KX, (44, 142, 152)); a = L[15] - .15; ad = W(15, 'נותנים') - .12; fx = W(15, 'מתקנים') - .12; sv = W(15, 'מצילים') - .12; x, y = KX + .40, -.25; tx, ty = KX - .75, -.45
    if t < ad:
        n = max(0, t - a); pose_monkey(MK, t, (x, y, gz(x, y)), yaw=-.10, look=(0, .05), lid=.15, brow=.35, sad=.2, mouth=0, head=(.0, .05 + .09 * math.sin(n * 9), .08), hands=(None, ('l', .13, -.30, .74)), palms=(None, (-1, 0, .2)), low=.2); pose_turtle(TU, t, (tx - .1, ty, gz(tx, ty)), yaw=.25, look=(-.1, .05), lid=.2, brow=.3, head=(0, .05 + .08 * math.sin(n * 9 + 1), 0), neck=(0, .02, .10)); rig_cam(t, a, [(0, 0, (KX - .1, -.3, bz + .74, 3.0, .05, .05)), (a, 1.6, (KX - .1, -.3, bz + .74, 2.75, -.03, .05))], fstop=8)
    elif t < fx:                                                    # advice: he talks and talks, the turtle has heard enough
        n = t - ad; pose_monkey(MK, t, (x, y, gz(x, y)), yaw=-.65, look=(.2, -.1), lid=.25, brow=-.4, mouth=.35 + .6 * abs(math.sin(t * 12)), head=(.15, -.10, .06 * math.sin(t * 8)), hands=(('l', -.42, -.34, 1.12 + .10 * math.sin(t * 14)), ('l', .30, -.05, .50)), point=(1, 0), fist=(0, .9), palms=((0, -.2, 1), (-1, 0, 0))); pose_turtle(TU, t, (tx, ty, gz(tx, ty)), yaw=.30, look=(.1, .0), lid=.52, brow=-.1, sad=.5, head=(.0, .05, .10), neck=(0, 0, .02))
        for i, o in enumerate(TALKB): u = (n * 1.5 + i / 9) % 1; o.location = (KX - .05 - .55 * u, -.55, bz + 1.45 + .55 * u + .10 * math.sin(i * 2.4)); s = (.05 + .035 * (i % 3)) * math.sin(math.pi * u) ** .5; o.scale = (s * 1.4, s * .5, s)
        rig_cam(t, ad, [(0, 0, (KX - .15, -.4, bz + .84, 2.9, -.10, .04)), (ad, 1.0, (KX - .15, -.4, bz + .86, 2.7, -.05, .04))], fstop=8)
    elif t < sv:                                                    # fixing: a hammer and plasters for a shell that was fine
        n = t - fx; hit = abs(math.sin(n * 9.5)); top = V((tx + .30, ty + .12, gz(tx, ty) + .92)); pose_turtle(TU, t, (tx + .30, ty, gz(tx, ty)), yaw=.30, look=(.2, .55), lid=.0, brow=.95, mouth=.6, squash=.9 * (hit < .25), neck=(0, .03, .02), head=(0, -.15, .10 * (hit < .3)))
        hp = V((top.x + .36, top.y - .02, top.z + .16 + .42 * hit)); pose_monkey(MK, t, (x + .40, y + .42, gz(x + .4, y + .42)), yaw=-.80, pitch=.12, look=(.25, -.55), lid=.18, low=.2, brow=-.3, mouth=.10, head=(.10, .20, .12), hands=(tuple(hp), ('l', .40, -.30, .60)), fist=(1, 0), palms=((-1, 0, .3), None)); HAM.scale = (1, 1, 1); HAM.location = hp + V((-.02, -.08, .0)); HAM.rotation_euler = (0, -1.25 + .75 * hit, 0); HAM.scale = (1.1,) * 3
        for i, (o, w_) in enumerate(zip(PLAST, PLASW)): c = V((tx + .30 - .20 + .02 * i, ty - .42, gz(tx, ty) + .60)); o.scale = (.36, .12, .018); w_.scale = (.12, .12, .022); r_ = (1.02, 0, .30); o.location = c; o.rotation_euler = (1.0, (.75 if i else -.75), .30); w_.location = c + V((0, -.004 * i - .004, .002)); w_.rotation_euler = o.rotation_euler
        rig_cam(t, fx, [(0, 0, (KX - .15, -.2, bz + .74, 3.0, .10, .10)), (fx, 1.0, (KX - .12, -.2, bz + .76, 2.75, .05, .09))], shake=.008 * (hit < .2), fstop=8)
    else:                                                           # saving: he runs with the turtle over his head; nobody asked
        n = t - sv; X = lerp(KX - 1.0, KX + .55, seg(t, sv, E[15] + .15)); q = n * 11; zz = gz(X, -.3) + .02; pose_monkey(MK, t, (X, -.3, zz), yaw=.85, look=(0, .0), lid=.10, brow=-.35, mouth=.85, head=(-.45, 0, 0), hands=(('l', -.30, .0, 1.62), ('l', .30, .0, 1.62)), palms=((0, 0, 1), (0, 0, 1)), step=1.2, dist=n * 1.9, roll=.05 * math.sin(q)); bz2 = zz + 1.60 + .05 * abs(math.sin(q)); pose_turtle(TU, t, (X, -.3, bz2), yaw=.85 - .30, roll=.08 * math.sin(q), look=(0, -.1), lid=0, brow=1, mouth=.9, neck=(0, .05, .06), step=1, dist=n * 4.2, head=(-.2, 0, .1 * math.sin(t * 9))); TU['root'].scale = tuple(v * .86 for v in TU['root'].scale)
        rig_cam(t, sv, [(0, 0, (lerp(KX - .3, X, .5), -.3, bz + 1.10, 3.7, -.05, .03)), (sv, 1.0, (lerp(KX - .1, X, .5), -.3, bz + 1.12, 3.5, .05, .03))], shake=.008, fstop=9)
def s_good(t):           # 16. but what is good for us can choke somebody else: the fish at home, the monkey holding his breath
    light('deep', 'under'); weeds(t); a = L[16] - .15; b = W(16, 'יכול') - .30; bad = ease(seg(t, b, b + .5)); sway = math.sin(t * 2.2); fz = .20 + .06 * math.sin(t * 2.6); pose_fish(FS, t, (UX - .62 + .05 * math.sin(t * 1.7), -.35, fz), yaw=.60 - .10 * bad, pitch=.0, roll=.06 * sway, look=(-.45 * bad, .05), lid=.10, low=.35, brow=.4 + .4 * bad, mouth=.30 + .25 * math.sin(t * 6), speed=8, amp=.10, pec=1, grow=1.0)
    r_ = .05 * math.sin(t * 13) * bad; pose_monkey(MK, t, (UX + .55 + r_ * .3, .15, -.78 + .05 * math.sin(t * 2)), yaw=-.18, roll=.07 * sway, look=(.35 * (1 - bad), .1 * (1 - bad) + .35 * bad), lid=.12 * (1 - bad), brow=.3 + .7 * bad, sad=.7 * bad, mouth=.0, puff=lerp(.75, 1.25, bad) + .05 * math.sin(t * 15), head=(.10 * (1 - bad), 0, .05 * sway), hands=(('l', lerp(-.55, -.23, bad), -.36, lerp(.80, 1.02, bad)), ('l', lerp(.55, .23, bad), -.36, lerp(.80, 1.02, bad))), palms=((-.3 + .5 * bad, -.3, 1), (.3 - .5 * bad, -.3, 1)), feet=(('l', -.20, -.12 + .16 * math.sin(t * 7), .02), ('l', .20, -.12 - .16 * math.sin(t * 7), .02)), blinks=False)
    bub(t, (UX + .55, -.35, .28), 0, 4 + int(12 * bad), .75, 1.7, 1.1 + .6 * bad, .10); bub(t, (UX - 2.0, 2.2, -1.8), 18, 9, .22, 4, 1.3, .2); rig_cam(t, a, [(0, 0, (UX - .10, 0, .22, 3.2, -.08, .03)), (b, .9, (UX + .12, 0, .26, 2.75, .06, .02))], fstop=8)
def s_ask(t):            # 17. so before you help, ask one question: what do you need?
    light('sunny', 'bank'); T0 = W(17, 'לפני') - .10; RINGS[:] = [(T0, EDGE + .30, -.95, .8), (T0 + 2.0, EDGE + .30, -.95, .5)]; sea(t, .06, KX, (44, 142, 152)); a = L[17] - .15; q = W(17, 'מה') - .1; up = ease(seg(t, T0, T0 + .5)); ak = say(t, 17, (6, None)); ti = ease(seg(t, q - .1, q + .3)); an = ease(seg(t, E[17] + .0, E[17] + .3)); x, y = KX + .58, -.55
    fxp = V((EDGE + .22, -.98, lerp(-.8, .12, up) + .03 * math.sin(t * 2.4))); pose_fish(FS, t, tuple(fxp), yaw=-.62, pitch=-.95, roll=.10 * math.sin(t * 1.9), look=(.2, .25), brow=.4 + .4 * an, lid=.06, low=.2 + .3 * an, mouth=.25 + .55 * an * abs(math.sin(t * 9)), speed=6, amp=.06, pec=1, grow=1.0); splash(t, T0 + .12, (fxp.x, fxp.y, .05), 0, 26, .9, .8, .8, 1.1)
    pose_monkey(MK, t, (x, y, gz(x, y)), sit=1, yaw=.62, pitch=.26, look=(-.15, -.35), lid=.08, low=.25, brow=.6, mouth=.10 + .75 * ak, head=(-.10, .10, .26 * ti), hands=(('l', -.34, -.34, .20), ('l', lerp(.30, .26, ti), -.46, lerp(.24, .66, ti))), palms=((0, -1, -.2), (.1, -1, .15))); tx, ty = KX - 1.05, -.05; pose_turtle(TU, t, (tx, ty, gz(tx, ty)), yaw=.72, look=(-.2, .05), lid=.28, low=.3, brow=.3, head=(-.05, .06 * math.sin(t * 5) * ti, 0), neck=(0, .02, .12))
    rig_cam(t, a, [(0, 0, (KX + .55, -.5, bz + .62, 3.8, .14, .12)), (a, 3.4, (KX + 1.0, -.6, bz + .50, 3.0, .24, .12))], fstop=9)
def s_end(t):            # 18. follow for more stories
    light('sunny', 'bank'); a = L[18] - .15; J = [a + .15 + 1.05 * k for k in range(3)]; RINGS[:] = [(T + .72, EDGE + .1, -1.0, 1.0) for T in J]; sea(t, .06, KX, (44, 142, 152)); w = math.sin(t * 9); x, y = KX + .42, -.30; pose_monkey(MK, t, (x, y, gz(x, y) + .05 * abs(math.sin(t * 5))), yaw=.05, look=(0, .05), lid=.08, low=.4, brow=.5, mouth=.65 + .15 * w, head=(.04, -.03, .10 * math.sin(t * 3)), hands=(('l', -.30, -.18, .50), ('l', .62 + .10 * w, -.16, 1.30)), palms=((.4, -1, 0), (.25 * w, 0, 1)), fist=(.6, 0))
    tx, ty = KX - .72, -.65; pose_turtle(TU, t, (tx, ty, gz(tx, ty)), yaw=.22, look=(-.1, .1), lid=.18, low=.4, brow=.5, mouth=.35, neck=(0, .03, .14), head=(0, -.05, .06 * math.sin(t * 4)), paws=(.55 + .30 * math.sin(t * 9 + 1), 0))
    k = max([j for j in range(3) if t >= J[j]] + [0]); u = (t - J[k]) / .75; X = lerp(EDGE - .30, EDGE + .05, clamp(u))
    if 0 <= u <= 1: pose_fish(FS, t, (X, -1.0, -.45 + 1.45 * math.sin(math.pi * u)), yaw=.75, pitch=-lerp(1.1, -1.1, u), roll=.4 * math.sin(u * 6), look=(0, .1), brow=.5, low=.35, lid=.04, mouth=.7, speed=16, pec=1, grow=.95)
    for j, T in enumerate(J): splash(t, T + .06, (EDGE - .28, -1.0, 0), 45 * (j % 2), 20, .8, .8, .7, 1.1); splash(t, T + .70, (EDGE + .05, -1.0, 0), 45 * (j % 2) + 20, 24, 1.0, .9, .7, 1.2)
    rig_cam(t, a, [(0, 0, (KX + .48, -.45, bz + .74, 4.2, .10, .07)), (a, 1.8, (KX + .48, -.45, bz + .74, 3.8, .02, .07))], fstop=11)
CUTS = [0, L[1], W(1, 'והסתכל') + .10, L[2], L[3], L[4], W(4, 'נתלה') - .05, L[5], L[6], L[7], L[8], L[9], L[10], L[11], W(11, 'רגע') + .05, L[12] - .90, L[13], L[14], L[15], L[16], L[17], L[18]]
SCN = [s_flood, s_climb, s_down, s_fish, s_poor, s_brave, s_hang, s_flap, s_happy, s_still, s_sleep, s_turtle, s_what, s_push, s_quiet, s_alive, s_sorry, s_know, s_us, s_good, s_ask, s_end]
CUTS = [round((c - .15 if c else c) * FPS) / FPS for c in CUTS]          # straight cuts, no fades
def scene_at(t): return max(i for i, c in enumerate(CUTS) if c <= t + 1e-6)
HIDE = DROPS + BB + TALKB + PLAST + PLASW + [BLANK, LOG, THINK, HAM, BOLT] + [r[0] for r in RAIN]
def pose(t, scene=None):
    for o in HIDE: o.scale = (0, 0, 0)
    FLASH.data.energy = FLASH2.data.energy = 0; SURGE[0] = None; RINGS[:] = []; hide(MK); hide(FS); hide(TU); hide(FT); SCN[scene_at(t) if scene is None else scene](t)

S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = SAMPLES; S.cycles.use_denoising = True; S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = .05; S.cycles.adaptive_min_samples = 8; S.cycles.max_bounces = 4; S.cycles.diffuse_bounces = 2; S.cycles.glossy_bounces = 2; S.cycles.transmission_bounces = 2; S.render.use_persistent_data = True
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 1080, 1920, PCT; S.render.fps = FPS
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - High Contrast'; S.view_settings.exposure = -.22; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 95
os.makedirs(OUT, exist_ok=True)
if __name__ == '__main__':
    NF = int(END * FPS); frames = range(0, NF)
    if arg('chunk', ''): ci, cn = [int(x) for x in arg('chunk', '').split('/')]; frames = range(ci * NF // cn, (ci + 1) * NF // cn)
    if arg('list', ''): frames = [int(float(x) * FPS) if 's' in arg('unit', '') else int(x) for x in arg('list', '').split(',')]
    print('frames', len(frames), 'of', NF, [round(c, 2) for c in CUTS])
    for f in frames: pose(f / FPS); S.render.filepath = os.path.abspath(os.path.join(OUT, 'f%05d' % f)); bpy.ops.render.render(write_still=True)
    print('done')
