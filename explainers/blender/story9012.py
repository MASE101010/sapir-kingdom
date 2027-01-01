"""9012, the snake that stretched: the film in Blender (Cycles) with the people of cast.py. Times come from 9012.film.json (an estimate until the dub exists, then the real voice).
The clothes are simulated while the film runs: a frame asks for the frame before it, so every shot is played from its first frame (same flags as story9011.py)."""
import os, sys, json, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cast import *
from scipy.optimize import least_squares
AG = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
arg = lambda k, d: AG[AG.index('--' + k) + 1] if '--' + k in AG else d
OUT = arg('out', 'out/b9012'); SAMPLES = int(arg('samples', 32)); PCT = int(arg('pct', 75)); FPS = 24; EVERY = int(arg('every', 1))
VO = json.load(open(HERE + '/9012.film.json')); LN = VO['lines']; L = [l['start'] for l in LN]; E_ = [l['end'] for l in LN]; END = VO['duration'] + .8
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
wood = mat('wood', (128, 82, 50), .45); cream = mat('cream', (238, 230, 214), .8); wh = mat('wh', (240, 240, 236), .5); brass = mat('brass', (200, 160, 84), .3, metal=.9); leaf = mat('leaf', (70, 122, 74), .55, sss=.1); clay = mat('clay', (196, 112, 78), .8); dk = mat('dk', (48, 52, 60), .5); steel = mat('steel', (196, 204, 210), .28, metal=.9); china = mat('china', (244, 244, 240), .18, coat=.5); meat = mat('meat', (190, 104, 62), .42, coat=.35, sss=.2); bone = mat('bone', (240, 230, 210), .5, sss=.2)
def plant(x, y, h=.9, n=13, seed=1):
    lathe([(0, 0), (.13, 0), (.17, .26), (.175, .28), (.155, .28), (.15, .24), (0, .24)], (x, y, 0), clay); r = np.random.default_rng(seed)
    for i in range(n):
        a = i * 2.4; l = h * r.uniform(.6, 1); t = np.linspace(0, 1, 18); P = np.stack([x + np.cos(a) * l * .55 * t ** 1.5, y + np.sin(a) * l * .55 * t ** 1.5, .24 + l * (t - .42 * t ** 2.6)], 1); w = .050 * np.sin(np.pi * np.clip(t * .97 + .03, 0, 1)) ** .7 + .003; sd = A(-math.sin(a), math.cos(a), 0); v = np.stack([P - sd * w[:, None], P + A(0, 0, -.012) * (w / .05)[:, None], P + sd * w[:, None]], 1).reshape(-1, 3); q = [(3 * j + c, 3 * j + c + 1, 3 * j + c + 4, 3 * j + c + 3) for j in range(17) for c in (0, 1)]; o = put(mk('leaf', v, q, leaf)); d = o.modifiers.new('t', 'SOLIDIFY'); d.thickness = .0015
def frame(x, y, z, w, h, c, art=None): soft((w, .025, h), (x, y, z), wood, .006); soft((w - .05, .028, h - .05), (x, y - .002, z), cream, .002); soft((w - .16, .030, h - .16), (x, y - .003, z), c, .002)
def drum(at, rot, sc=1.):
    a = np.linspace(0, math.pi, 30); o = lathe([(0, -.050)] + [(.036 * math.sin(q) * (1 - .25 * math.cos(q)), -.050 * math.cos(q)) for q in a[1:-1]] + [(.011, .050), (.008, .095), (.014, .100), (.014, .112), (0, .116)], (0, 0, 0), meat); o.data.materials.append(bone); [p.__setattr__('material_index', 1) for p in o.data.polygons if p.center.z > .056]; o.matrix_world = Matrix.Translation(at) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Scale(sc, 4); return o
from mathutils import Euler
def dish(x, y, rot=.5): a = lathe([(0, .006), (.085, .006), (.15, .022), (.152, .026), (.085, .012), (0, .012)], (x, y, .028), china); b = drum((x, y, .028 + .047), (math.pi / 2 * .96, 0, rot), 1.25); return [a, b]
# the living room
CUR[0] = 'living'
soft((9, 9, .1), (0, 0, -.05), planks('floorA', (176, 124, 82), (158, 106, 68)), 0); soft((9, .1, 3.4), (0, 2.0, 1.65), mat('wallA', (228, 190, 150), .95), 0); soft((9, .03, .14), (0, 1.94, .07), wh, .008)
RUGM = mat('rugA', (74, 128, 130), 1, sheen=.5, bump=()); o = lathe([(0, .022), (1.18, .022), (1.20, .012), (1.20, 0)], (0, -.25, 0), RUGM, 96); o = lathe([(1.02, .0225), (1.02, .0245), (1.08, .0245), (1.08, .0225)], (0, -.25, 0), cream, 96)
soft((1.25, .42, .62), (-1.15, 1.70, .31), wood, .02); [soft((.56, .02, .50), (x, 1.485, .32), mat('draw', (150, 98, 60), .45), .01) for x in (-1.45, -.85)]; [lathe([(0, 0), (.014, 0), (.018, .012), (0, .02)], (x, 1.47, .36), brass) for x in (-1.22, -1.08)]
lathe([(0, 0), (.09, 0), (.095, .01), (.02, .03), (.014, .26), (0, .26)], (-1.5, 1.66, .62), brass); lathe([(.10, .24), (.15, .24), (.10, .46), (.098, .46), (.148, .245)], (-1.5, 1.66, .62), mat('shade', (246, 226, 184), .8, sss=.4)); [soft((.05 + .012 * (i % 3), .17, .22 + .03 * (i % 2)), (-.95 + i * .065, 1.68, .735 + .015 * (i % 2)), mat('bk%d' % i, c, .7), .006) for i, c in enumerate(((180, 72, 60), (232, 180, 70), (60, 112, 130), (214, 206, 190), (96, 76, 110)))]
plant(1.25, 1.45, 1.25, 15, 3); frame(.15, 1.94, 1.75, .74, .92, mat('artA', (84, 140, 138), .8)); frame(-1.05, 1.94, 1.62, .50, .62, mat('artB', (222, 136, 92), .8))
lamp((-2.2, -2.4, 2.7), (0, 0, .5), 150, 1.3, (1, .92, .80)); lamp((2.6, -1.4, 1.8), (0, 0, .6), 24, 1.8, (.78, .88, 1)); lamp((1.2, 1.5, 2.9), (0, -.2, .8), 50, .8, (1, .86, .70))
DISH = [dish(x, y, r) for x, y, r in ((.20, -.88, .6), (-.36, -.92, 2.4), (.72, -.56, 4.0), (-.74, -.64, 1.2), (.02, -1.12, .1), (.98, -.18, 5.1), (-.98, -.26, 3.0))]
# the bedroom
CUR[0] = 'bed'
sheet = mat('sheet', (214, 224, 234), .9, sheen=.3); pil = mat('pil', (248, 246, 240), .9, sheen=.3); MT = .55
soft((8, 8, .1), (0, 0, -.05), planks('floorB', (150, 104, 70), (134, 90, 58)), 0); soft((8, .1, 3.4), (0, 1.42, 1.6), mat('wallB', (116, 146, 164), .95), 0); soft((2.8, 1.7, .03), (0, -1.5, .012), mat('rugB', (206, 112, 78), 1, sheen=.6), .012)
soft((1.72, 2.16, .24), (0, .18, .20), wood, .03); soft((1.62, 2.08, .26), (0, .16, .42), sheet, .07); soft((1.78, .09, 1.05), (0, 1.30, .60), wood, .045)
for x in (-.38, .42):
    i, j = np.meshgrid(np.linspace(-1, 1, 61), np.linspace(-1, 1, 45), indexing='ij'); h = ((1 - np.abs(i) ** 2.6) * (1 - np.abs(j) ** 2.6)).clip(0) ** .45; dent = np.exp(-((i * .36 + x + .33) ** 2 + (j * .24) ** 2) / .013) * (x < 0); wr = .004 * np.sin(i * 9 + j * 5) * np.sin(j * 11 - i * 3) * (1 - h * .6)
    q = lambda sg: np.stack([x + i * .36 * (1 - .06 * j * j), .93 + j * .25 * (1 - .05 * i * i), .60 + sg * (.078 * h + wr * np.minimum(1, h * 3)) - (.045 * dent if sg > 0 else 0)], -1).reshape(-1, 3); a_, b_ = np.meshgrid(np.arange(60), np.arange(44), indexing='ij'); f_ = np.stack([a_ * 45 + b_, (a_ + 1) * 45 + b_, (a_ + 1) * 45 + b_ + 1, a_ * 45 + b_ + 1], -1).reshape(-1, 4)
    for sg in (1, -1): put(mk('pil', q(sg), f_ if sg > 0 else f_[:, ::-1], pil))
soft((.46, .40, .50), (-1.20, 1.12, .25), wood, .015); lathe([(0, 0), (.07, 0), (.075, .01), (.015, .03), (.011, .22), (0, .22)], (-1.20, 1.14, .50), brass); lathe([(.075, .19), (.125, .19), (.08, .37), (.078, .37), (.123, .195)], (-1.20, 1.14, .50), glow('shadeB', (255, 196, 120), 2.2)); frame(.0, 1.37, 1.72, 1.0, .58, mat('artC', (226, 168, 110), .8))
BL = dict(key=lamp((-2.4, -.8, 2.6), (0, .2, .6), 95, .9, (1, .90, .76)), cool=lamp((2.6, -1.6, 2.2), (0, .3, .6), 28, 1.6, (.74, .86, 1)), top=lamp((.6, 1.2, 2.9), (0, .3, .6), 30, .8, (1, .95, .9)), bedl=lamp((-1.20, 1.00, .95), (-.3, .3, .6), 5, .15, (1, .66, .34)))
def bedlight(n):                                                         # 0 day, 1 night
    for o, d, g, c0, c1 in ((BL['key'], 95, 30, (1, .90, .76), (.46, .62, 1)), (BL['cool'], 28, 40, (.74, .86, 1), (.40, .58, 1)), (BL['top'], 30, 18, (1, .95, .9), (.5, .66, 1)), (BL['bedl'], 1, 14, (1, .66, .34), (1, .62, .30))): o.data.energy = mix(d, g, n); o.data.color = tuple(mix(a, b, n) for a, b in zip(c0, c1))
    W_.inputs[0].default_value = tuple(mix(a, b, n) for a, b in zip((.42, .52, .62, 1), (.10, .16, .34, 1))); W_.inputs[1].default_value = mix(.45, .62, n)
CUR[0] = 'ruler'; RUL = glow('rul', (255, 168, 10), 1.5); RY0, RY1 = -.90, 1.03; RX = .035; RBAR = soft((.012, 1, .004), (RX, 0, MT + .012), RUL, .001); TICK = [soft((.075 if i % 5 == 0 else .042, .007, .004), (RX, RY0 + (RY1 - RY0) * i / 20, MT + .013), RUL, .001) for i in range(21)]; RENDS = [soft((.52, .010, .004), (RX - .05, y, MT + .014), RUL, .001) for y in (RY0, RY1)]
CUR[0] = 'door'; soft((.10, 1.02, 2.16), (2.35, -.35, 1.08), wood, .02); soft((.11, .86, 2.02), (2.335, -.35, 1.03), mat('doorm', (212, 196, 172), .5), .02)
# the clinic
CUR[0] = 'clinic'
soft((9, 9, .1), (0, 0, -.05), mat('floorC', (196, 206, 208), .35), 0); soft((9, .1, 3.4), (0, 1.7, 1.65), mat('wallC', (122, 172, 170), .9), 0); soft((9, .025, .9), (0, 1.645, .45), mat('wallC2', (236, 238, 232), .5), .004); soft((9, .05, .05), (0, 1.64, .92), mat('rail', (92, 152, 146), .5), .01)
TZ = .90; soft((1.56, .66, .035), (0, -.06, TZ - .0175), steel, .014); [soft((.05, .05, TZ - .03), (x, y, (TZ - .03) / 2), steel, .01) for x in (-.66, .66) for y in (-.30, .18)]; soft((1.50, .60, .012), (0, -.06, TZ + .002), mat('pad', (96, 150, 168), .55), .006); TZ += .009
soft((1.0, .34, .05), (1.05, 1.5, 1.52), wh, .01); [lathe([(0, 0), (.045, 0), (.045, .12), (.035, .14), (.035, .16), (0, .16)], (.72 + i * .15, 1.48, 1.545), mat('jar%d' % i, c, .25, coat=.5)) for i, c in enumerate(((230, 150, 90), (96, 160, 190), (236, 232, 224), (200, 96, 92)))]
frame(-.95, 1.64, 1.72, .62, .84, mat('artD', (246, 244, 236), .7)); PAW = mat('paw', (86, 150, 146), .7); [put(mk('paw', *(lambda a: (np.r_[[[-.95 + x, 1.617, 1.72 + z]], np.stack([-.95 + x + r1 * np.cos(a), 0 * a + 1.617, 1.72 + z + r2 * np.sin(a)], 1)].astype(F), np.array([(0, 1 + i, 1 + (i + 1) % 32, 1 + (i + 1) % 32) for i in range(32)])[:, :3]))(np.linspace(0, math.tau, 32, endpoint=False)), PAW)) for x, z, r1, r2 in ((0, -.07, .085, .07), (-.10, .05, .030, .042), (-.035, .10, .032, .045), (.035, .10, .032, .045), (.10, .05, .030, .042))]
lamp((-2.3, -1.9, 2.7), (0, .1, 1.2), 125, .9, (1, .93, .82)); lamp((2.6, -1.5, 1.9), (0, .2, 1.2), 20, 1.6, (.62, .80, 1)); lamp((1.3, 1.3, 2.7), (0, .2, 1.3), 62, .7, (.80, .92, 1)); lamp((-1.4, 1.2, 2.4), (-.3, .2, 1.4), 30, .6, (1, .86, .70))
CUR[0] = 'xray'; XB = glow('xb', (26, 54, 96), 1.0); XL = glow('xl', (206, 232, 255), 1.7); XM = glow('xm', (255, 168, 10), 1.5); soft((.9, .05, 1.16), (0, 1.60, 1.62), dk, .015); soft((.82, .052, 1.08), (0, 1.597, 1.62), XB, .004)
def xp(s): return A(.26 * math.sin(s * 5.1 + .5) * (1 - .25 * s), 1.566, 1.20 + .86 * s)
xs = np.linspace(0, 1, 120); XP = np.array([xp(s) for s in xs]); XT = nrm(np.gradient(XP, axis=0)); XN = np.cross(XT, A(0, 1, 0)); XW = np.interp(xs, (0, .12, .35, .62, .86, .93, .97, 1), (.008, .03, .085, .085, .035, .036, .030, .008)); pipe(XP, .0045, XL); [pipe(np.stack([P + n * sg * w * t - T * .030 * t * t for t in np.linspace(0, 1, 8)]), .0019, XL, m=6) for P, T, n, w in zip(XP[6:108:2], XT[6:108:2], XN[6:108:2], XW[6:108:2]) for sg in (1, -1)]; [pipe(XP + XN * (sg * XW * 1.10)[:, None], .0016, XL, m=6) for sg in (1, -1)]
CUR[0] = 'xman'; c_ = xp(.49); tx = nrm(xp(.50) - xp(.48)); nx = np.cross(tx, A(0, 1, 0)); X_ = lambda a, b: c_ + tx * a * 1.35 + nx * b * 1.35 + A(0, -.006, 0); lathe_ = lambda a, b, r: put(mk('xh', *(lambda q: (np.r_[[X_(a, b)], np.array([X_(a + r * math.cos(z), b + r * math.sin(z)) for z in q])].astype(F), np.array([(0, 1 + i, 1 + (i + 1) % 32) for i in range(32)])))(np.linspace(0, math.tau, 32, endpoint=False)), XM)); lathe_(.108, 0, .034); pipe([X_(.07, 0), X_(-.02, 0)], .017, XM); [pipe([X_(.06, 0), X_(.0, sg * .045)], .009, XM) for sg in (1, -1)]; [pipe([X_(-.02, 0), X_(-.12, sg * .024)], .011, XM) for sg in (1, -1)]
W0 = bpy.data.worlds.new('w'); S.world = W0; W0.use_nodes = True; W_ = W0.node_tree.nodes['Background']; W_.inputs[0].default_value = (.5, .58, .66, 1); W_.inputs[1].default_value = .5
def show(*n):
    for k, os_ in SETS.items(): [setattr(o, 'hide_render', k not in n) for o in os_]
# ------------------------------------------------------------------ actors
BEDMAN = dict(MAN, pants=(104, 112, 128), girths=(62, 48, 42), worn=None); BEDMAN.pop('worn')
CAST = {}
def actor(n):
    if n not in CAST: P = Person(dict(man=MAN, bedman=BEDMAN, vet=VET)[n], 'calm'); P.mats(); P.key = None; P.rel = grip(P.v); CAST[n] = P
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
def reach(P, base, side, target, palm=None, root=Matrix(), w=.02, near=False, lead=None, start=None):
    """two bones and a wrist find the target (a world point for the middle of the palm); palm: where the inside of the hand looks"""
    R = np.array(root.to_4x4().inverted()); g = R[:3, :3] @ A(*target) + R[:3, 3]; pd = None if palm is None else nrm(R[:3, :3] @ A(*palm)); nm = ['upperarm01.' + side, 'lowerarm01.' + side, 'wrist.' + side]; x0 = np.array([base.get(n, (0, 0, 0)) for n in nm], float).ravel(); v = P.v; a, b_, c = (joint(v, f'finger{k}-1.{side}') for k in (2, 3, 5)); wr = joint(v, 'wrist.' + side); n0 = nrm(np.cross(b_ - wr, c - a)) * (-1 if side == 'L' else 1); mid = wr * .45 + b_ * .55; hb = BN['wrist.' + side]; mid = mid if lead is None else lead; x0 = x0 if start is None else np.array(start, float)
    el = joint(v, 'lowerarm01.' + side); cy = float(joint(v, 'spine03')[1]); sz = float(joint(v, 'upperarm01.' + side)[2]); ub, lb = BN['upperarm02.' + side], BN['lowerarm01.' + side]; sg = 1 if side == 'L' else -1
    def body(Q):                                                          # the elbow stays beside the body and not behind it, the forearm never goes through the belly
        e = Q[ub][:3, :3] @ el + Q[ub][:3, 3]; o = [max(0, .25 - sg * e[0]) * 30, max(0, e[1] - cy - .05) * 30, max(0, e[2] - sz + .12) * 9]
        for u in (.25, .5, .75, 1): q = Q[lb][:3, :3] @ (el * (1 - u) + wr * u) + Q[lb][:3, 3]; o.append(max(0, 1 - math.hypot(q[0] / .24, (q[1] - cy) / .20)) * 14 * (q[2] < 1.45))
        return o
    def f(x): Q = pose(v, {**base, **{n: tuple(x[3 * i:3 * i + 3]) for i, n in enumerate(nm)}}); M = Q[hb]; p = M[:3, :3] @ mid + M[:3, 3]; r = [(p - g) * 40, (x - x0) * w * np.repeat((.6, .6, 1.6), 3), np.array(body(Q))]; return np.concatenate(r + ([(M[:3, :3] @ n0 - pd) * 1.6] if pd is not None else []))
    q = None
    for st in (x0, x0 + A(-60, 0, 0, -60, 0, 0, 0, 0, 0), x0 + A(-30, 20 if side == 'L' else -20, 0, -90, 0, 0, 0, 0, 0))[:1 if near else 3]:                                        # from three starting arms, damped steps of whole degrees
        x, lam = np.array(st, float), 1.; r = f(x); e = r @ r
        for _ in range(60):
            J = np.stack([(f(x + d) - r) / .5 for d in np.eye(9) * .5], 1); dx = np.clip(np.linalg.solve(J.T @ J + lam * .05 * np.eye(9), -J.T @ r), -12, 12); r2 = f(x + dx); e2 = r2 @ r2
            if e2 < e: done = e - e2 < 1e-5; x, r, e, lam = x + dx, r2, e2, lam * .4
            else: done = lam > 1e5; lam *= 5
            if done: break
        if q is None or e < best: q, best = x, e
    Q = pose(v, {**base, **{n: tuple(q[3 * i:3 * i + 3]) for i, n in enumerate(nm)}}); print('reach', side, 'body', round(sum(body(Q)), 2), 'left', round(float(np.linalg.norm(f(q)[:3]) / 40 * 100), 1), 'cm', np.round(q)); return {**base, **{n: tuple(q[3 * i:3 * i + 3]) for i, n in enumerate(nm)}}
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
SN = Python_(r=.052); SN.mats()
def snake(path, tongue=0., r=.052, **k):
    SN.r = r; SN.draw(path, **k); c, t, n, b = SN.head
    if tongue > .02:
        q = np.linspace(0, 1, 14); l = .085 * tongue; base = c - t * .006 - n * .004; w = np.sin(q * 5) * .006 * tongue; st = base + t * (q * l)[:, None] + n * (-.016 * q ** 2 + w)[:, None] * tongue; v, f = tube(st, .0022, .0014, m=8); mk('tongue', v, f, TONG)
        for sg in (1, -1): e = st[-1] + t * (q * .026 * tongue)[:, None] + b * (sg * .011 * q ** 1.3)[:, None] - n * (.006 * q)[:, None]; v, f = tube(e, .0013 * (1 - .7 * q), .0010 * (1 - .7 * q), m=6); mk('tongue', v, f, TONG)
TONG = mat('tong', (150, 34, 48), .3, coat=.4)
def flick(t, *T): return max([math.sin(math.pi * clamp((t - a) / .42)) * (.8 + .2 * math.cos((t - a) * 50)) for a in T if 0 < t - a < .42] + [0])
def coil(c, R=.34, turns=2.3, r=.055, base=-1.2, face=-1.2, rise=.62, out=.02, pitch=0., n=90, tip=0.):
    """the coil lies still (base); only the neck moves: where it looks (face), how high, how far out, pitch of the head, tip: head tilted to the side"""
    t = np.linspace(0, 1, n); an = base + math.pi - math.tau * turns * (1 - t); rad = R * (1 - .42 * t); z = r * (1.0 + 1.55 * np.maximum(0, t - 1 / turns * .9) * turns * .9); P = np.stack([c[0] + rad * np.cos(an), c[1] + rad * np.sin(an), c[2] + z], 1); e = P[-1]; fx, fy = math.cos(face), math.sin(face); q = np.linspace(0, 1, 26)[1:]; tan = nrm(P[-1] - P[-3]); D = A(c[0] + fx * out, c[1] + fy * out, c[2] + rise); B = e + tan * .22; C = A(c[0] - fx * .10 + fx * out * .4, c[1] - fy * .10 + fy * out * .4, c[2] + rise * .75); up = [(1 - u) ** 3 * e + 3 * (1 - u) ** 2 * u * B + 3 * (1 - u) * u * u * C + u ** 3 * D for u in q]; cp, sp = math.cos(pitch), math.sin(pitch); hd = [D + A(fx, fy, 0) * (x * cp + y * sp) + A(0, 0, 1) * (y * cp - x * sp) for x, y in ((.05, .055), (.12, .072), (.20, .068), (.29, .055))]; return np.concatenate([P, up, hd])
# the way to the bed: one track, the body always runs where the head has been
TR = np.array([(1.9, -2.6, .05), (1.5, -2.15, .05), (1.05, -2.05, .05), (.72, -1.75, .05), (.60, -1.35, .06), (.50, -1.06, .22), (.47, -.965, .46), (.44, -.90, .60), (.40, -.74, .605), (.30, -.50, .60), (.16, -.30, .60), (.14, -.08, .60), (.30, .12, .60), (.36, .30, .60), (.26, .50, .60), (.22, .64, .605), (.28, .76, .68), (.34, .90, .715), (.36, 1.02, .715)])
def spl(P, n=600):
    P = np.array(P, float)
    for _ in range(4): P = np.concatenate([P[:1], np.stack([.75 * P[:-1] + .25 * P[1:], .25 * P[:-1] + .75 * P[1:]], 1).reshape(-1, 3), P[-1:]])
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = np.linspace(0, d[-1], n); return np.stack([np.interp(u, d, P[:, i]) for i in range(3)], 1), d[-1]
TRK, TLEN = spl(TR)
def on_track(head, ln=2.05, n=110, wob=0.): u = np.linspace(max(0, head - ln), head, n); return np.stack([np.interp(u, np.linspace(0, TLEN, len(TRK)), TRK[:, i]) for i in range(3)], 1)
def beside(wave=0., x0=.22, y1=1.00, ln=1.98, t=0., n=110):               # lying next to him: waves that are pulled straight, always the same length
    s = np.linspace(0, 1, n); am = .15 * wave; shape = lambda yl: np.stack([x0 + am * np.sin(s * 11 + .6) * (1 - .55 * S01((s - .72) / .2)) + .05 * (s - .5), y1 - yl * (1 - s), 0 * s], 1); a, b = .8, 2.2
    for _ in range(18): m = (a + b) / 2; l = np.linalg.norm(np.diff(shape(m), axis=0), axis=1).sum(); a, b = (m, b) if l < ln else (a, m)
    P = shape(a); P[:, 2] = np.interp(P[:, 1], (-1.05, .58, .72, .84, 1.1), (MT + .045, MT + .048, MT + .120, MT + .160, MT + .165)); return P
CAM = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); S.collection.objects.link(CAM); S.camera = CAM; CAM.data.sensor_fit = 'VERTICAL'; CAM.data.sensor_height = 24; CAM.data.clip_start = .03; CAM.data.dof.use_dof = True
def cam(p, at, lens=40, f=5.6, focus=None, hand=1.):                      # a held camera: it breathes, it is never nailed to the floor
    u = FR[0] / FPS + SHOT[0] * 7.3; d = (V(at) - V(p)).length * .0045 * hand; w = lambda a, b: math.sin(u * a + b) * .6 + math.sin(u * a * 2.3 + b * 2) * .4; p = V(p) + V((w(1.3, 0), w(1.0, 2), w(1.1, 4))) * d; at = V(at) + V((w(1.7, 1), 0, w(1.5, 3))) * d; CAM.location = p; CAM.rotation_euler = (at - p).to_track_quat('-Z', 'Y').to_euler(); CAM.data.lens = lens; CAM.data.dof.focus_distance = ((V(focus) if focus is not None else at) - p).length; CAM.data.dof.aperture_fstop = f
def go(t, a, b, p0, p1): k = k_(t, a, b); return tuple(mix(x, y, k) for x, y in zip(p0, p1))
br = lambda t: math.sin(t * 1.9)
def alive(T, t, s=0, a=1.): return plus(T, spine02=(-.7 * br(t + s) * a, 0, .5 * math.sin(t * .8 + s)), **{'clavicle_L': (0, .8 * br(t + s) * a, 0), 'clavicle_R': (0, -.8 * br(t + s) * a, 0)}, head=(.8 * math.sin(t * 1.1 + s), .8 * math.sin(t * .7 + s), 1.2 * math.sin(t * .9 + 2 + s)))
headof = lambda P: (lambda h: V((P.M[BN['head']] @ np.r_[h, 1])[:3]))(P.H0.c if hasattr(P, 'H0') else P.ey[0][0])
exec(open(HERE + '/shots9012.py').read())
S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = SAMPLES; S.cycles.use_denoising = True; S.cycles.max_bounces = 6; S.cycles.diffuse_bounces = 3; S.cycles.glossy_bounces = 2; S.cycles.transmission_bounces = 2; S.cycles.transparent_max_bounces = 12
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 1080, 1920, PCT; S.render.fps = FPS; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - High Contrast'; S.view_settings.exposure = .25; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 95
STILL = set(bpy.data.objects); NM0 = [set(bpy.data.meshes), set(bpy.data.hair_curves)]
def frame_at(f):
    for o in [o for o in bpy.data.objects if o not in STILL]: bpy.data.objects.remove(o)
    for c, k in zip((bpy.data.meshes, bpy.data.hair_curves), NM0): [c.remove(m) for m in [m for m in c if m not in k and not m.users]]
    t = f / FPS; i = max(j for j, c in enumerate(CUTS[:-1]) if c <= t + 1e-6); SHOT[0] = i; FR[0] = f; SCENES[i][1](t)
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); NF = int(END * FPS); fr = range(0, NF, EVERY)
    if arg('chunk', ''): a, b = map(int, arg('chunk', '').split('/')); fr = [f for f in range(a * NF // b, (a + 1) * NF // b) if f % EVERY == 0]
    if arg('frames', ''): fr = [f for r in arg('frames', '').split(',') for f in range(int(r.split('-')[0]), int(r.split('-')[1]) + 1)]; fr = fr[a * len(fr) // b:(a + 1) * len(fr) // b] if arg('chunk', '') else fr
    if arg('list', ''): fr = [int(float(x) * FPS) if '.' in x else int(x) for x in arg('list', '').split(',')]
    print('frames', len(fr), 'of', NF, [round(c, 2) for c in CUTS])
    for f in fr:
        t0 = time.time(); frame_at(f); t1 = time.time(); S.render.filepath = os.path.abspath(os.path.join(OUT, 'f%05d' % (f // EVERY if EVERY > 1 else f))); bpy.ops.render.render(write_still=True); print('FR', f, SCENES[SHOT[0]][1].__name__, round(t1 - t0, 1), round(time.time() - t1, 1), flush=True)
    print('done')
