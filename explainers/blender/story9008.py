"""9008, the deaf frog: the film in Blender (Cycles), every frame a function of the time (same flags as story9005.py).
Times come from explainers/dubs/9008.voice.json."""
import bpy, sys, math, random, json, os
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rig, fast
from rig import M, ball, cone, cyl, box, torus, empty, tube, add, mats
from crab import hide, smooth
from donkey import eye, set_eye
from frog import make_frog, pose_frog, make_critter, pose_critter
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
arg = lambda k, d: A[A.index('--' + k) + 1] if '--' + k in A else d
OUT = arg('out', 'out/b9008'); SAMPLES = int(arg('samples', 32)); PCT = int(arg('pct', 75)); FPS = 24
VOICE = json.load(open(os.path.join(HERE, '..', 'dubs', '9008.voice.json'))); L = [l['start'] for l in VOICE['lines']]; E = [l['end'] for l in VOICE['lines']]; END = VOICE['duration'] + .8
def W(i, word, dt=0, end=False):
    for w in VOICE['lines'][i]['words']:
        if word in w.get('d', w['w']): return w['e' if end else 's'] + dt
    raise SystemExit('no word %s in line %d' % (word, i))
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; random.seed(4)
clamp = lambda x, a=0, b=1: max(a, min(b, x)); lerp = lambda a, b, k: a + (b - a) * k
seg = lambda t, a, b: clamp((t - a) / (b - a)) if b != a else float(t >= a)
ease = lambda k: k * k * (3 - 2 * k); eout = lambda k: 1 - (1 - k) ** 3; ein = lambda k: k * k
pulse = lambda t, a, b, f=.2: seg(t, a, a + f) * (1 - seg(t, b - f, b))
V = Vector; COL = {}
for n in ('back', 'day', 'sunset', 'chars'):
    c = bpy.data.collections.new(n); S.collection.children.link(c); COL[n] = c
def use(n): rig.CUR[0] = COL[n]
def area(loc, energy, size, color, target):
    bpy.ops.object.light_add(type='AREA', location=loc); l = bpy.context.object; l.data.energy = energy; l.data.size = size; l.data.color = color; l.rotation_euler = (V(target) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); return add(l)
def sun(rot, energy, color, angle=.06):
    bpy.ops.object.light_add(type='SUN'); l = bpy.context.object; l.data.energy = energy; l.data.color = color; l.data.angle = angle; l.rotation_euler = [math.radians(a) for a in rot]; return add(l)
mats(); GRASS = M('grass', (110, 190, 74), .95, sheen=.3); SOIL2 = M('soil2', (118, 74, 46), .97); STN = [M('st%d' % i, c, .85) for i, c in enumerate(((172, 158, 142), (150, 138, 126), (190, 176, 156), (160, 152, 146)))]; MORT = M('mort', (98, 88, 80), .95); MOSS = M('moss', (112, 164, 66), .95, sheen=.6)
WOOD = M('wood', (150, 100, 62), .8); WOOD2 = M('wood2', (190, 134, 82), .75); LEAF = M('leafg', (74, 160, 70), .85, sheen=.4); LEAF2 = M('leafg2', (112, 190, 82), .85, sheen=.4); PINE = M('pine', (48, 128, 84), .85, sheen=.4); PINE2 = M('pine2', (66, 150, 98), .85, sheen=.4); HILL = M('hill', (126, 196, 96), .95); HILL2 = M('hill2', (152, 210, 120), .95); PATH = M('path', (222, 184, 126), .95); WHT = M('wht', (250, 246, 238), .7); DARK = M('dark', (58, 48, 56), .9); FLAG = M('flag', (255, 196, 48), .7, sheen=.4); CAPR = M('capr', (226, 66, 58), .5, sss=.2)
CLOUD = M('cloud', (255, 255, 255), .9, emit=.5); SUNM = M('sunm', (255, 236, 170), .5, emit=7); FLO = [M('fl%d' % i, c, .7) for i, c in enumerate(((255, 214, 64), (255, 122, 150), (250, 250, 255)))]; BAD = M('bad', (214, 34, 52), .4, sss=.2, emit=.12); BADW = M('badw', (255, 255, 255), .5, emit=.3); GREY = M('greyb', (170, 172, 184), .6); LOVE = M('love', (255, 96, 148), .35, sss=.3, emit=.25); GOLD = M('gold', (255, 200, 60), .25, metal=.4, emit=.25); MEG = M('meg', (250, 150, 40), .45)
def noise_bump(m, scale, strength):
    nt = m.node_tree; b = nt.nodes['Principled BSDF']; n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 4; bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = strength; nt.links.new(n.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
for m_, s_, k_ in ((GRASS, 16, .35), (PATH, 12, .2), *((x, 9, .25) for x in STN)): noise_bump(m_, s_, k_)

# ------------------------------------------------------------------ the tower and the forest
TH = 13.0
def TR(z): return lerp(1.34, .98, clamp(z / TH))
use('back'); cyl((0, 0, -.05), 80, .1, GRASS, v=96); cone((0, 0, TH / 2), 1.24, TH, MORT, r2=.88, v=48)
rows = 27; hh = TH / rows
for j in range(rows):
    z = hh * (j + .5); n = 15; rm = TR(z) - .1
    for i in range(n):
        a = math.tau * (i + (.5 if j % 2 else 0)) / n; box((math.cos(a) * rm, math.sin(a) * rm, z), (.24 * random.uniform(.9, 1.12), math.tau / n * rm * .95, hh * .94), STN[random.randrange(4)], rot=(0, 0, a), bevel=.16)
        if random.random() < .06: ball((math.cos(a) * (rm + .1), math.sin(a) * (rm + .1), z + hh * .4), (.16, .16, .07), MOSS, seg=16)
cyl((0, 0, TH + .1), 1.28, .2, WOOD2, v=40); torus((0, 0, TH + .1), 1.27, .07, WOOD)
for i in range(9): a = math.tau * i / 9 - math.pi / 2; box((math.cos(a) * 1.13, math.sin(a) * 1.13, TH + .36), (.22, .42, .34), STN[i % 4], rot=(0, 0, a), bevel=.12)
cyl((0, .55, TH + 1.3), .045, 2.4, WOOD, v=12); ball((0, .55, TH + 2.55), .09, GOLD, seg=20); FL = [box((0, 0, 0), (.13, .03, .5), FLAG, bevel=.01) for _ in range(8)]
for z, a in ((3.4, -1.35), (6.9, -1.8), (10.2, -1.3)):
    r = TR(z); w = empty((math.cos(a) * r, math.sin(a) * r, z)); w.rotation_euler = (0, 0, a + math.pi / 2); box((0, 0, 0), (.42, .16, .6), DARK, w, bevel=.02); cyl((0, 0, .3), .21, .16, DARK, w, rot=(math.pi / 2, 0, 0)); box((0, -.07, -.36), (.62, .22, .1), WOOD2, w); [box((s * .26, -.05, 0), (.09, .16, .66), WOOD2, w) for s in (-1, 1)]
def vine(a0, z0, z1, turns):
    P = [(math.cos(a0 + turns * k / 14) * (TR(lerp(z0, z1, k / 14)) + .05), math.sin(a0 + turns * k / 14) * (TR(lerp(z0, z1, k / 14)) + .05), lerp(z0, z1, k / 14)) for k in range(15)]; tube(P, .035, WOOD)
    for k, p in enumerate(P): [ball((p[0] * 1.03 + sx * math.sin(a0 + turns * k / 14) * .1, p[1] * 1.03 - sx * math.cos(a0 + turns * k / 14) * .1, p[2] + dz), (.13, .045, .085), LEAF if (k + q) % 2 else LEAF2, rot=(random.uniform(-.4, .4), sx * random.uniform(.3, .9), a0 + turns * k / 14 + math.pi / 2), seg=14) for q, dz, sx in ((0, 0, 1), (1, .13, -1), (0, .27, 1), (1, .4, -1))]
vine(-2.3, 0, 7.5, 1.5); vine(-.9, 0, 4.6, -.9); vine(-2.0, 6.5, 12.6, 1.1)
def tuft(x, y): e = empty((x, y, 0)); [cone((math.cos(a) * .05, math.sin(a) * .05, .1), .03, .24, LEAF2, e, rot=(math.sin(a) * .35, math.cos(a) * .35, 0), v=6) for a in (0, 2.1, 4.2)]
def flower(x, y, m): cyl((x, y, .14), .015, .28, LEAF, v=8); [ball((x + math.cos(a) * .06, y - .02, .3 + math.sin(a) * .06), (.045, .025, .045), m, seg=10) for a in [k * math.tau / 5 for k in range(5)]]; ball((x, y - .04, .3), .035, FLO[0] if m != FLO[0] else FLO[1], seg=10)
for i in range(80):
    x, y = random.uniform(-8, 8), random.uniform(-6, 9)
    if math.hypot(x, y) > 2.2 and not (abs(x) < 1.3 and y < 0): tuft(x, y) if i % 3 else flower(x, y, FLO[i % 3 if i % 2 else 1])
for x, y, s in ((-2.0, 1.6, 1), (4.6, .8, 1.3), (-5, -1.5, 1.1), (2.0, 2.4, .8)): cyl((x, y, .16 * s), .07 * s, .32 * s, WHT, v=16); ball((x, y, .33 * s), (.21 * s, .21 * s, .15 * s), CAPR, seg=28); [ball((x + dx * s, y - .15 * s, (.4 + dz) * s), .035 * s, WHT, seg=10) for dx, dz in ((-.08, 0), (.06, .02))]
def tree(x, y, s, k):
    if k % 3 == 0: cyl((x, y, .6 * s), .2 * s, 1.4 * s, WOOD); [cone((x, y, (1.7 + .95 * j) * s), (1.35 - .3 * j) * s, 1.6 * s, PINE if (j + k) % 2 else PINE2) for j in range(3)]
    else: cyl((x, y, .9 * s), .22 * s, 1.9 * s, WOOD); [ball((x + dx * s, y + dy * s, (2.5 + dz) * s), r * s, (LEAF if q % 2 else LEAF2), seg=28) for q, (dx, dy, dz, r) in enumerate(((0, 0, .3, 1.0), (-.7, 0, -.1, .7), (.7, -.1, -.05, .75), (.1, -.4, .8, .7)))]
for k, (x, y, s) in enumerate(((-5.4, 5.5, 1.3), (5.6, 6, 1.5), (-9, 8, 1.7), (9.5, 9, 1.6), (-3.2, 11, 1.6), (3.0, 12, 1.8), (-7, 14, 2.1), (7.4, 15, 2.2), (0, 17, 2.0), (-13, 13, 2.2), (13.5, 14, 2.3), (-4, 21, 2.4), (4.5, 23, 2.6), (-11, 23, 2.6), (11, 24, 2.6), (-18, 20, 2.6), (19, 21, 2.7), (0, 30, 3.0), (-8, 32, 3), (9, 33, 3), (-17, 32, 3), (18, 33, 3.1), (-7.6, 1.5, 1.4), (7.8, 1.8, 1.5))): tree(x, y, s, k)
for x, y, r, m_ in ((-26, 78, 30, HILL), (24, 84, 34, HILL2), (62, 80, 28, HILL), (-66, 84, 32, HILL2)): ball((x, y, -r * .55), r, m_, seg=48)
use('day'); ball((26, 150, 58), 6, SUNM); sun((48, 6, 28), 4.0, (1, .93, .8)); sun((62, 0, -36), .8, (.8, .9, 1))
for x, z, s in ((-30, 30, 1.3), (22, 37, 1.4), (50, 26, 1.1), (-62, 42, 1.4), (4, 62, 1.5), (-38, 72, 1.3), (40, 80, 1.3)):
    for dx, dz, r in ((-4, 0, 3), (0, 1.4, 4.2), (4.4, .2, 3.2), (7.4, -.6, 2)): ball((x + dx * s, 150, z + dz * s), (r * s * 1.25, r * s * .8, r * s * .8), CLOUD, seg=24)
use('sunset'); ball((7, 150, 38), 11, M('sun2', (255, 206, 124), .5, emit=6)); sun((66, 0, 158), 1.7, (1, .68, .44)); sun((55, 0, -30), .9, (1, .8, .68))
for x, z, s in ((-30, 40, 1.3), (36, 58, 1.4), (-24, 72, 1.2)):
    for dx, dz, r in ((-4, 0, 3), (0, 1.2, 4), (4.4, .2, 3)): ball((x + dx * s, 150, z + dz * s), (r * s * 1.5, r * s * .7, r * s * .6), M('cl%d%d' % (x, dx), (255, 184, 156), .9, emit=.35), seg=24)
W_ = bpy.data.worlds.new('w'); S.world = W_; W_.use_nodes = True; BG = W_.node_tree.nodes['Background']
nt = W_.node_tree; tc = nt.nodes.new('ShaderNodeTexCoord'); sx = nt.nodes.new('ShaderNodeSeparateXYZ'); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -.02; mr.inputs['From Max'].default_value = .5; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
nt.links.new(tc.outputs['Generated'], sx.inputs[0]); nt.links.new(sx.outputs['Z'], mr.inputs['Value']); nt.links.new(mr.outputs[0], mx.inputs['Factor']); CI = [k for k in mx.inputs if k.type == 'RGBA']; nt.links.new([k for k in mx.outputs if k.type == 'RGBA'][0], BG.inputs['Color'])

use('chars'); KEY = area((0, 0, 0), 560, 5, (1, .96, .9), (3, 6, -3.2)); FILL = area((0, 0, 0), 260, 4, (1, .94, .88), (-3, 6, -1))
HERO = make_frog('hero', (140, 222, 62), (242, 248, 182), (70, 156, 44), .68, (240, 62, 58)); FA = make_frog('fa', (46, 160, 134), (204, 240, 208), (22, 104, 92), .98); FB = make_frog('fb', (92, 150, 70), (226, 232, 170), (52, 98, 44), 1.06); FC = make_frog('fc', (70, 148, 196), (212, 236, 244), (34, 92, 140), .9)
RAB, OWL, MOU, FOX, HED = [make_critter(*a) for a in (('rabbit', (236, 226, 220), (255, 250, 244), (214, 196, 190), 1.12), ('owl', (150, 104, 70), (242, 214, 172), (104, 68, 46), 1.2), ('mouse', (160, 164, 184), (230, 230, 238), (120, 124, 146), .95), ('fox', (238, 124, 48), (255, 240, 222), (72, 48, 48), 1.2), ('hedgehog', (214, 170, 124), (246, 220, 186), (104, 74, 58), 1.05))]
CROWD = [RAB, OWL, MOU, FOX, HED]; ALL = dict(hero=HERO, fa=FA, fb=FB, fc=FC, rab=RAB, owl=OWL, mou=MOU, fox=FOX, hed=HED)
def make_shout():                                                  # a mean word: a red burr with an X
    e = empty(); ball((0, 0, 0), .3, BAD, e, seg=28)
    for i in range(20):
        a = i * 2.39996; z = 1 - (i + .5) / 20 * 2; r = math.sqrt(1 - z * z); n = V((r * math.cos(a), r * math.sin(a), z))
        if n.y > -.75: o = cone(n * .34, .085, .22, BAD, e, v=10); o.rotation_euler = n.to_track_quat('Z', 'Y').to_euler()
    [box((0, -.29, 0), (.075, .07, .36), BADW, e, rot=(0, r, 0), bevel=.02) for r in (.785, -.785)]; return e
SH = [make_shout() for _ in range(14)]
def heart_y(x, z):                                                 # the front of a real heart (Taubin's surface, y towards us is negative)
    f = lambda y: (x * x + 2.25 * y * y + z * z - 1) ** 3 - x * x * z ** 3 - .1125 * y * y * z ** 3
    if f(0) > 0: return 0
    lo, hi = 0, 1.2
    for _ in range(40): m = (lo + hi) / 2; lo, hi = (m, hi) if f(m) < 0 else (lo, m)
    return -lo
def heart_mesh(mat, n=72, m=44):
    vs, fs = [], []
    for i in range(m + 1):
        ph = math.pi * i / m
        for j in range(n):
            th = math.tau * j / n; d = V((math.sin(ph) * math.cos(th), math.sin(ph) * math.sin(th) * .8, math.cos(ph))).normalized(); lo, hi = 0, 1.6
            f = lambda r: (r * r * (d.x ** 2 + 2.25 * d.y ** 2 + d.z ** 2) - 1) ** 3 - r ** 5 * (d.x ** 2 * d.z ** 3 + .1125 * d.y ** 2 * d.z ** 3)
            for _ in range(24): q = (lo + hi) / 2; lo, hi = (q, hi) if f(q) < 0 else (lo, q)
            vs.append(d * lo)
    for i in range(m):
        for j in range(n): a = i * n + j; b = i * n + (j + 1) % n; fs.append((a, a + n, b + n, b))
    me = bpy.data.meshes.new('heart'); me.from_pydata(vs, [], fs); me.materials.append(mat); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.update(); return me
LOVEME = heart_mesh(LOVE, 40, 26)
def make_love(mat): e = empty(); o = bpy.data.objects.new('lv', LOVEME); o.scale = (.27, .27, .27); add(o, e); return e
LV = [make_love(LOVE) for _ in range(12)]; GRB = empty(); ball((0, 0, 0), .3, GREY, GRB, seg=28)
PUFF = [ball((0, 0, 0), 1, BAD, seg=12) for _ in range(16)]; DUSTM = M('dust', (232, 222, 190), 1); DUSTM.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .3; DUST = [ball((0, 0, 0), 1, DUSTM, seg=16) for _ in range(12)]; LEAVES = [ball((0, 0, 0), 1, (LEAF, LEAF2, FLAG)[i % 3], seg=12) for i in range(18)]
MG = empty(); cone((0, -.34, 0), .1, .62, MEG, MG, rot=(math.pi / 2, 0, 0), r2=.3); torus((0, -.65, 0), .3, .035, WHT, MG, rot=(math.pi / 2, 0, 0)); cyl((0, .02, 0), .11, .12, WHT, MG, rot=(math.pi / 2, 0, 0))
# the heart with a door (line 15)
HZ = 100.0; HEART = empty((0, 0, HZ)); PINK = M('bigheart', (255, 124, 160), .4, sss=.35); PINKN = PINK.node_tree.nodes['Principled BSDF']; PINKN.inputs['Emission Color'].default_value = (1, .3, .45, 1)
HS = 1.5; ho = bpy.data.objects.new('bigheart', heart_mesh(PINK, 120, 80)); ho.scale = (HS * 1.04, HS * .8, HS); add(ho, HEART); hy = lambda x, z: heart_y(x / HS / 1.04, z / HS) * HS * .8
HE = [eye(HEART, (s * .44, hy(.44, .72) + .07, .72), .23, PINK, s * .16, M('hb', (190, 60, 100), .8)) for s in (-1, 1)]; [ball((s * .86, hy(.86, .42) + .02, .42), (.14, .06, .08), mats()['BLUSH'], HEART, rot=(0, 0, s * .5), seg=24) for s in (-1, 1)]
DY = hy(0, -.3); GLOW = M('glow', (255, 226, 140), .5, emit=2.2); box((0, DY + .02, -.42), (.74, .24, .84), WOOD, HEART, bevel=.05); cyl((0, DY + .024, -.02), .368, .24, WOOD, HEART, rot=(math.pi / 2, 0, 0)); box((0, DY - .06, -.44), (.58, .1, .72), GLOW, HEART, bevel=.02); cyl((0, DY - .056, -.08), .288, .1, GLOW, HEART, rot=(math.pi / 2, 0, 0)); DOOR = empty((-.29, DY - .13, -.44), HEART); box((.29, 0, 0), (.58, .07, .72), WOOD2, DOOR, bevel=.02); cyl((.29, .004, .36), .288, .068, WOOD2, DOOR, rot=(math.pi / 2, 0, 0)); ball((.47, -.06, -.02), .045, GOLD, DOOR, seg=16); [box((.29, -.04, z), (.5, .03, .07), WOOD, DOOR, bevel=.01) for z in (-.22, .22)]
bpy.ops.object.camera_add(); CAM = bpy.context.object; S.camera = CAM; CAM.data.sensor_fit = 'VERTICAL'; CAM.data.dof.use_dof = True

# ------------------------------------------------------------------ the film
def look_cam(p, c, lens=48, fstop=4.5, focus=None, up='Y'):
    p, c = V(p), V(c); CAM.location = p; CAM.rotation_euler = (c - p).to_track_quat('-Z', up).to_euler(); CAM.data.lens = lens; CAM.data.shift_y = -.045; CAM.data.dof.focus_distance = ((V(focus) if focus else c) - p).length; CAM.data.dof.aperture_fstop = fstop; KEY.location = c + V((-3, -6, 3.2)); FILL.location = c + V((3, -6, 1))
def rig_cam(t, t0, keys, shake=0, fstop=4.5):
    v = list(keys[0][2])
    for k0, dur, tgt in keys[1:]: q = ease(seg(t, k0, k0 + dur)); v = [lerp(x, y, q) for x, y in zip(v, tgt)]
    cx, cy, cz, w, az, el = v; w *= 1 - .035 * (1 - math.exp(-(t - t0) / 4)); d = w * 48 / 13.5; c = V((cx, cy, cz)); p = c + V((math.sin(az) * math.cos(el) * d, -math.cos(az) * math.cos(el) * d, math.sin(el) * d)) + V((math.sin(t * .5) * .03, 0, math.sin(t * .4) * .02)) + V((math.sin(t * 60) * shake, 0, math.cos(t * 47) * shake)); look_cam(p, c, 48, fstop)
SKY = {'day': ((.22, .62, 1), (.02, .2, .85), .95), 'sunset': ((1, .40, .13), (.42, .17, .62), 1.15), 'dream': ((1, .62, .5), (.95, .42, .62), 1.1)}
def light(mode):
    for n in ('day', 'sunset'): COL[n].hide_render = n != ('day' if mode == 'dream' else mode)
    a, b, s = SKY[mode]; CI[0].default_value = (*a, 1); CI[1].default_value = (*b, 1); BG.inputs['Strength'].default_value = s; warm = mode != 'day'; KEY.data.color = (1, .82, .66) if warm else (1, .96, .9); KEY.data.energy = 820 if mode == 'sunset' else 560
def talk(t, a, b): return pulse(t, a, b, .12) * (.35 + .65 * (.5 - .5 * math.cos(t * 13))) if b > a else 0
def path(t, keys):
    v = keys[0][1]
    for a, x, d in keys[1:]: v = lerp(v, x, ease(seg(t, a, a + d)))
    return v
def bump(t, T, a=.05, b=.35): return pulse(t, T - .03, T + b, a) if t > T - .04 else 0
def puff(t, T, pos, n0=0, n=8, r=.8, dur=.45):
    u = (t - T) / dur
    if 0 <= u < 1:
        for i in range(n): o = PUFF[(n0 + i) % len(PUFF)]; a = i * math.tau / n; o.location = V(pos) + V((math.cos(a) * r * eout(u), -.15, math.sin(a) * r * eout(u) - .4 * u * u)); o.scale = (.09 * (1 - u),) * 3
def dust(t, T, pos, r=1.0, dur=.8, n0=0, n=6):
    u = (t - T) / dur
    if 0 <= u < 1:
        for i in range(n): o = DUST[(n0 + i) % len(DUST)]; a = i * math.tau / n + .3; o.location = (pos[0] + math.cos(a) * r * (.35 + eout(u)), pos[1] + math.sin(a) * r * .5 * (.35 + eout(u)) - .2, pos[2] + .1 + .3 * u); o.scale = ((.17 + .05 * (i % 3)) * r * math.sin(math.pi * min(1, .25 + .75 * u)),) * 3
def fly(t, o, T, dur, a, b, arc=.5, size=1.0, spin=.35, keep=False):      # a word on its way; returns True when it has arrived
    k = (t - T) / dur
    if k < 0: return False
    if k >= 1 and not keep: return True
    k = min(1, k); p = V(a).lerp(V(b), k); p.z += arc * math.sin(math.pi * k); o.location = p; o.scale = (size * eout(min(1, k * 4)),) * 3; o.rotation_euler = (0, spin * math.sin(t * 7 + T), 0); return False
wrap = lambda a: (a + math.pi) % math.tau - math.pi
def wall(th, z, off=0): r = TR(z) + off; return (r * math.cos(th), r * math.sin(th), z)
def climb(c, t, th, z, turn=.62, slide=0, sway=0, up=0, **k):            # she hugs the wall: hands and feet hold a stone, then move to the next one
    s = c['scale']; L_ = .46 * s; yaw = math.atan2(-math.cos(th), math.sin(th)); pts = []
    for i, (dz, da, ph) in enumerate(((1.08, -.34, 0), (1.08, .34, .5), (.12, -.36, .5), (.12, .36, 0))):
        u = z / L_ + ph; n = math.floor(u); hz = (n + ease(clamp((u - n - .45) / .55)) - ph) * L_ if not slide else z + (.2 * s if i < 2 else 0) * slide
        zz = hz + dz * s; pts.append(wall(th + da * s / TR(zz) * (1 if math.cos(yaw - 0) < 5 else 1) * (-1), zz, .05))
    ht = clamp(wrap(-yaw), -1.75, 1.75) * turn; h = k.pop('head', (0, 0, 0)); p = wall(th, z, .4 * s + .06 * sway); pose_frog(c, t, p, yaw=yaw, roll=.06 * math.sin(t * 5) * sway, head=(ht + h[0], h[1], h[2]), hands=pts[:2], feet=pts[2:], grip=(math.cos(th), math.sin(th), 0), **k)
def flag(t, wind=.4):
    for i, o in enumerate(FL): o.location = (.12 + .125 * i, .55 + .07 * math.sin(t * 5 - i * .7) * (i / 5), TH + 2.15 - .02 * i * (1 - wind) - .008 * i * i * (1 - wind)); o.rotation_euler = (0, 0, .35 * math.cos(t * 5 - i * .7) * (i / 7)); o.scale = (.135, .03, .52 - .035 * i)
SPOT = {'rab': (-2.35, -1.0, .75), 'owl': (-3.35, .35, .8), 'mou': (-1.75, -2.35, .95), 'fox': (2.45, -.95, -.75), 'hed': (3.35, .4, -.85)}      # where each one stands, and which way it faces
def crowd(t, mouth=0, come=1, no=0, up=.9, brow=-.5, arms=1, who=None, wow=0, sad=0, hop=0, dx=1.0):
    for i, (n, (x, y, yw)) in enumerate(SPOT.items()):
        if who and n not in who: continue
        c = ALL[n]; k = ease(clamp(come * 1.5 - i * .1)); sd = 1 if x > 0 else -1; ph = i * 1.7; beat = .5 + .5 * math.sin(t * 9 + ph); m = mouth(i) if callable(mouth) else mouth * (.45 + .55 * beat); hp = abs(math.sin(t * 8 + ph)) * .28 * (1 - k if come < 1 else 0) + hop * .16 * abs(math.sin(t * 6.5 + ph))
        hs = (('l', -.52, -.36, .95 + .28 * beat * arms), ('l', .52, -.36, .95 + .28 * (1 - beat) * arms)) if arms else (None, None)
        if wow: hs = (('l', -.24, -.5, .92), ('l', .24, -.5, .92)) if i % 2 == 0 else (None, None)
        pose_critter(c, t, (x * dx + sd * 3.2 * (1 - k), y, 0), yaw=yw * (1 if k > .98 else 1 - (1 - k) * .4), look=(-sd * .15 * up, up), head=(.42 * math.sin(t * 9 + ph) * no, -.34 * up, 0), mouth=m, brow=brow, sad=sad, lid=.08 if wow else .14, hands=hs, hop=hp, ph=ph)
def mouth_of(n): x, y, yw = SPOT[n]; s = ALL[n]['scale']; return V((x + math.sin(yw) * .5 * s, y - math.cos(yw) * .5 * s, 1.0 * s))
R_, L_S = -.42, math.pi + .42                                             # the two sides of the tower where a climber's face is seen
def s_go(t):             # 0. the frogs set out; the tower is very tall
    light('day'); g = W(0, 'המגדל'); flag(t)
    for i, (c, x0, x1, y) in enumerate(((HERO, -1.7, .25, -3.1), (FA, -.6, 1.35, -2.5), (FB, -2.6, -.75, -2.35), (FC, -3.4, -1.65, -2.9))):
        d = clamp((t + .5) / 2.9); x = lerp(x0, x1, eout(d)); hp = abs(math.sin(t * 6.2 + i * .9)) * .32 * (1 - ease(seg(t, 1.9, 2.4))); u = ease(seg(t, g - .35, g + .25)); pose_frog(c, t, (x, y, hp), yaw=lerp(.75, .25, u) - .25 * i * u, look=(.1, .1 + .8 * u), mouth=.55 * (1 - u) * (.6 + .4 * math.sin(t * 8 + i)) + .5 * u, head=(0, -.4 * u, 0), squash=-.5 * (hp > .15), brow=.3 * u, ph=i, hands=(('l', -.55, -.3, .8 + .3 * hp), ('l', .55, -.3, .8 + .3 * hp)) if u < .5 else (None, None))
    rig_cam(t, -1, [(0, 0, (-.4, -2.6, 1.15, 4.9, .06, .05)), (g - .15, 2.0, (0, 0, 7.5, 10.0, .02, -.03))])
def s_crowd(t):          # 1. all the animals come to see; and not one of them believes
    light('day'); a = W(1, 'ואף'); n = pulse(t, a + .1, E[1] + .3, .25); crowd(t, come=clamp((t - L[1] + .55) / 1.7), no=n, brow=lerp(.3, -.35, ease(seg(t, a, a + .4))), arms=0, up=.8 * (1 - .6 * n)); z = .15 + .42 * (t - L[1])
    climb(HERO, t, -1.95, z + .1); climb(FA, t, R_, z + .5); climb(FB, t, L_S, z + .35); climb(FC, t, -1.1, z)
    rig_cam(t, L[1], [(0, 0, (0, -.2, 2.5, 7.6, 0, .05)), (a - .2, 1.3, (-1.75, -1, 1.55, 4.3, -.1, .04))])
def shouts(t, L_, a, b, size=1):                                          # [(time, who, where to)]
    for i, (T, n, to) in enumerate(L_):
        o = SH[i % len(SH)]
        if 0 <= t - T < 1.05: fly(t, o, T, 1.05, mouth_of(n), to, .3, size)
def s_shout(t):          # 2. no chance, too high, you will fall
    light('day'); w1, w2, w3 = L[2], W(2, 'זה'), W(2, 'אתן'); m = max(pulse(t, w1 - .05, W(2, 'הן'), .1), pulse(t, W(2, 'צעקו'), W(2, 'צעקו') + .4, .1) * .5, pulse(t, w2, w2 + 1.15, .1), pulse(t, w3, E[2] + .1, .1)); crowd(t, mouth=m, brow=-.8, hop=m); z = 3.0 + .2 * (t - L[2])
    for c, th, dz, ph in ((HERO, -1.75, .9, 0), (FA, R_, .55, 1), (FB, L_S, .25, 2), (FC, -1.15, -.35, 3)): climb(c, t, th, z + dz, look=(0, -.55 if c is not HERO else .5), brow=.75 if c is not HERO else 0, sad=.7 if c is not HERO else 0, ph=ph)
    shouts(t, [(w1, 'rab', (-2.2, -1.2, 4.6)), (w1 + .35, 'fox', (2.3, -1.1, 4.4)), (w2 + .05, 'owl', (-2.5, -.9, 3.7)), (w2 + .5, 'hed', (2.6, -.9, 5.2)), (w3, 'mou', (-1.4, -1.9, 5.0)), (w3 + .2, 'fox', (2.0, -1.2, 3.6)), (w3 + .45, 'rab', (-2.2, -1.2, 4.0))], 0, 0, 1.15)
    rig_cam(t, L[2], [(0, 0, (0, -.6, 2.7, 7.3, .05, .02)), (L[2] + .2, 3.8, (0, -.5, 3.0, 6.9, -.06, -.02))], shake=.012 * m)
def fall_off(c, t, th, z0, T, stop, v=0.35, **k):                         # hit at T, thinks at stop, slides down
    z = z0 + v * min(t, T) - v * T; sl = max(0, t - stop); s_ = ease(seg(t, stop, stop + .25)); z -= 1.9 * sl * sl + .25 * sl; d = bump(t, T, .05, .4); low = ease(seg(t, T, T + .5)); climb(c, t, th, max(.15, z), look=(.1, lerp(.5, -.5, low)), brow=.2 + .7 * low, sad=low, lid=.1 + .25 * low * (1 - s_), mouth=.7 * d + .5 * s_, squash=.7 * d, slide=s_, head=(0, .12 * low - .3 * d, .15 * low), **k); return z
def s_first(t):          # 3. one frog hears it, stops, and goes down
    light('day'); T = W(3, 'שמעה') + .05; st = W(3, 'וירדה') - .05; z = fall_off(FA, t, R_, 6.1, T, st); p = V(wall(R_, 6.1 + 1.05, .4)) + V((-.35, -.5, 0)); fly(t, SH[0], T - .8, .8, (-1.4, -2.6, 3.6), p, .25, 1.1); puff(t, T, p); climb(HERO, t, L_S - .1, 6.7 + .36 * (t - L[3]), look=(.1, .6)); 
    rig_cam(t, L[3], [(0, 0, (.35, 0, 6.35, 4.3, .04, .02)), (L[3] + .1, 1.8, (.75, 0, 6.75, 3.2, -.05, .02)), (st, .9, (.6, 0, 5.8, 4.3, -.02, .06))], shake=.02 * bump(t, T))
def s_more(t):           # 4. and another, and another
    light('day'); a = W(4, 'עוד'); b = W(4, 'ועוד') + .1; ta, tb = a - .1, b + .05
    fall_off(FB, t, L_S, 8.3, ta, ta + .4, ph=2); fall_off(FC, t, R_, 8.5, tb, tb + .35, ph=3); pa = V(wall(L_S, 9.3, .5)) + V((.2, -.6, 0)); pb = V(wall(R_, 9.3, .5)) + V((-.2, -.6, 0)); fly(t, SH[0], ta - .6, .6, (-.6, -3, 5.8), pa, .2, 1.1); puff(t, ta, pa); fly(t, SH[1], tb - .7, .7, (.6, -3, 5.8), pb, .2, 1.1); puff(t, tb, pb, 8); climb(HERO, t, -1.57, 8.9 + .45 * (t - L[4]), turn=.35, look=(.1, .7))
    rig_cam(t, L[4], [(0, 0, (0, 0, 8.6, 5.0, .03, .03)), (L[4] + .4, 2.2, (0, 0, 9.0, 4.8, -.03, .0))], shake=.02 * max(bump(t, ta), bump(t, tb)))
def losers(t, m=0, y=0): 
    for i, (c, x, yy, yw) in enumerate(((FA, .75, -2.5, -.5), (FB, 3.6, -2.0, -.8), (FC, -3.35, -2.3, .75))): pose_frog(c, t, (x, yy + y, .12 * abs(math.sin(t * 7 + i)) * m), yaw=yw, look=(0, .9), head=(0, -.38, 0), mouth=m * (.5 + .5 * math.sin(t * 9 + i * 2)), brow=-.5 * m, hands=(('l', -.55, -.35, .95 + .2 * math.sin(t * 9 + i)), ('l', .55, -.35, .95 - .2 * math.sin(t * 9 + i))) if m > .05 else (None, None), ph=i)
def meg(t, c, n, on=1, aim=-.35):
    x, y, yw = SPOT[n]; s = c['scale']; f = V((math.sin(yw), -math.cos(yw), 0)); p = V((x, y, 0)) + f * (.62 * s) + V((0, 0, 1.08 * s)); MG.location = p; MG.rotation_euler = (aim, 0, yw); MG.scale = (on * 1.1,) * 3; return p
def s_loud(t):           # 5. the crowd shouts louder
    light('day'); a = W(5, 'צעק'); m = .3 + .7 * ease(seg(t, a - .1, a + .5)); crowd(t, mouth=m, brow=-.9, hop=m); losers(t, m * .8)
    shouts(t, [(a - .1 + .27 * i, n, (x, -1.6, z)) for i, (n, x, z) in enumerate((('fox', 2.1, 5.2), ('rab', -2.2, 5.0), ('hed', 2.9, 4.2), ('owl', -2.9, 4.4), ('mou', -1.0, 5.4), ('fox', 1.5, 4.6)))], 0, 0, 1.35)
    rig_cam(t, L[5], [(0, 0, (0, -.8, 2.5, 7.6, -.04, .03)), (a, 1.6, (0, -.8, 2.35, 6.9, .03, .0))], shake=.02 * m)
def s_meg(t):            # 5b. give up! nobody will make it! (now with a megaphone)
    light('day'); a = W(5, 'תוותרו'); b = W(5, 'אף'); m = max(pulse(t, a - .1, a + .75, .1), pulse(t, b, E[5] + .1, .1)); crowd(t, mouth=max(.15, m), brow=-1, hop=.5 * m, who=('rab', 'owl')); p = meg(t, RAB, 'rab'); x, y, yw = SPOT['rab']; pose_critter(RAB, t, (x, y, 0), yaw=yw, look=(.1, .7), head=(0, -.28, .05 * math.sin(t * 20) * m), mouth=.5 * m, brow=-1, lid=.3, hands=(tuple(p + V((-.1, .05, -.12))), tuple(p + V((.18, .05, -.12)))), squash=-.5 * m, hop=.1 * m * abs(math.sin(t * 9)))
    f = V((math.sin(yw), -math.cos(yw), .4))
    for i in range(9): T = a - .05 + .26 * i; fly(t, SH[i], T, .95, p + f * .7, p + f * 2.6 + V((.5 * math.sin(i * 2.1), .3, 1.6 + .7 * math.cos(i * 1.7))), .2, .75 + .1 * (i % 4)) if T < E[5] else None
    rig_cam(t, a, [(0, 0, (-1.75, -1.2, 1.75, 4.7, .28, .02)), (a, 2.4, (-1.75, -1.2, 1.7, 3.9, .18, .02))], shake=.03 * m)
def s_last(t):           # 6. only one is left, the smallest
    light('day'); a = W(6, 'הכי'); z = 9.6 + .22 * (t - L[6]); climb(HERO, t, R_, z, look=(.25, .35), mouth=.25 * pulse(t, a + .3, E[6] + .5), brow=.1, head=(0, -.05, .06 * math.sin(t * 2))); flag(t); losers(t, .4); crowd(t, mouth=.5)
    zz = z + .75; rig_cam(t, L[6], [(0, 0, (0, 0, 7.2, 9.6, .0, .03)), (W(6, 'רק') - .1, 1.7, (.8, 0, zz - .1, 4.2, .02, .0)), (a - .1, 1.3, (1.3, -.2, zz + .02, 2.3, -.06, .0))])
def leaves(t, c, sp=5.5):
    for i, o in enumerate(LEAVES): u = (t * (.55 + .05 * (i % 5)) + i * .137) % 1; o.location = (c[0] - 3.4 + 6.8 * u, c[1] - 1.0 + 1.6 * ((i * 7) % 5) / 4 - .6, c[2] - 1.7 + 3.4 * ((i * 5) % 9) / 8 + .3 * math.sin(t * 6 + i)); o.rotation_euler = (t * 7 + i, t * 5 + i, i); o.scale = (.11, .06, .02)
def s_wind(t):           # 7. the wind, the shaking legs; and she goes on
    light('day'); a = W(7, 'נשבה') - .3; r = W(7, 'הרגליים'); g = W(7, 'המשיכה') - .05; w = ease(seg(t, L[7] - .1, a + .2)) * (1 - .35 * ease(seg(t, g, g + 1))); sh = pulse(t, r - .1, g + .1, .3); z = 10.2 + .5 * ease(seg(t, g, E[7] + .5)) * 1.6; flag(t, 1)
    climb(HERO, t, R_, z, sway=w, wind=w, shake=sh, look=(.2, .3 - .7 * sh), brow=.9 * sh - .5 * seg(t, g, g + .3), sad=.6 * sh, lid=.1 + .3 * w * (1 - sh), low=.3 * sh, mouth=.35 * sh * (.6 + .4 * math.sin(t * 22)), head=(0, .1 * sh, .22 * w + .05 * math.sin(t * 16) * w), squash=.25 * sh)
    for i, (a1, a2, el, pw) in enumerate(HERO['limb'][2:]): pw.location = pw.location + V((math.sin(t * 41 + i * 2) * .03 * sh, 0, 0))
    leaves(t, (.8, 0, z + .5)) if w > .05 else None; rig_cam(t, L[7], [(0, 0, (1.0, 0, 10.75, 3.3, .02, .02)), (r - .1, .9, (1.1, 0, 10.65, 2.7, -.08, .03)), (g, 1.2, (.95, 0, 11.35, 3.3, .02, .0))], shake=.012 * w)
def s_fast(t):           # 8. the louder they shout, the faster she climbs
    light('day'); a = W(8, 'היא') - .05; u = max(0, t - a); z = 5.4 + .5 * (t - L[8]) + 1.35 * u * min(1, u); k = ease(seg(t, a, a + .4)); climb(HERO, t, R_, z, look=(.15, .6 - .3 * k), mouth=.55 * k, brow=-.1 + .3 * k, head=(0, -.1, .08 * math.sin(t * 14) * k), wind=.35 * k)
    for i in range(12):
        T = L[8] - .3 + .3 * i; x = (-.9, 2.5, -.1, 2.35, .2, -.6)[i % 6]; zz = 5.4 + .5 * (T - L[8]) + 1.35 * max(0, T + .4 - a) ** 2 * (T + .4 < a + 1) + (1.35 * (T + .4 - a) if T + .4 >= a + 1 else 0); fly(t, SH[i], T, .8, (x * .6, -2.6, zz - 2.2), (x, -1.0 + .5 * (i % 2), zz + 3.6), 0, 1.0)
    zz = z + .75; rig_cam(t, L[8], [(0, 0, (.75, 0, 0, 3.6, .02, -.02)), (a, 1.2, (.75, 0, 0, 3.9, -.05, -.06))]); CAM.location.z += zz; KEY.location.z += zz; FILL.location.z += zz
TOPP = (0, -1.12, TH + .53)
def s_top(t):            # 9. she reaches the top
    light('day'); a = W(9, 'הגיעה') - .25; b = W(9, 'הגיעה') + .08; c = W(9, 'המגדל'); k = seg(t, b, b + .6); flag(t, .8); up = ease(seg(t, c - .05, c + .3)); z = path(t, [(0, TH - 1.75, .1), (L[9], TH - 1.1, 1.1), (a, TH - .72, .3)])
    if t < b: climb(HERO, t, -1.25, z, turn=.5, look=(.1, .7), mouth=.2)
    else: p0 = V(wall(-1.25, TH - .72, .4 * .68)); p = p0.lerp(V(TOPP), ease(k)); p.z = lerp(TH - .72, TOPP[2], eout(k)) + .55 * math.sin(math.pi * k); pose_frog(HERO, t, p, yaw=lerp(math.atan2(-math.cos(-1.25), math.sin(-1.25)) + math.tau, math.tau, ease(k)) if False else lerp(-2.8, .0, ease(k)), look=(0, .15), mouth=.85 * up, brow=.4, wind=.6, hands=(('l', -.62 * up - .2, -.2, .8 + .85 * up), ('l', .62 * up + .2, -.2, .8 + .85 * up)), squash=.6 * bump(t, b + .6) - .5 * bump(t, c + .1, .1, .4), head=(0, -.12 * up, .08 * math.sin(t * 7) * up))
    dust(t, b + .6, TOPP, .6); rig_cam(t, L[9], [(0, 0, (.1, -.3, TH - .1, 3.6, .05, .04)), (c - .1, .8, (0, -.6, TH + 1.0, 4.0, -.04, -.02))])
def s_hush(t):           # 9b. and the whole forest goes quiet
    light('day'); h = W(9, 'השתתק'); q = ease(seg(t, h - .3, h + .1)); crowd(t, mouth=lambda i: lerp(.55 + .35 * math.sin(t * 9 + i * 2) * (1 - q), .62 if i % 2 == 0 else .4, q) if t < h + .9 else .5, brow=lerp(-.8, 1, q), wow=q > .5, arms=1 - q, sad=0); losers(t, (1 - q) * .8); f = ein(seg(t, h - .1, h + .35)); p = meg(t, RAB, 'rab'); MG.location = p.lerp(V((p.x + .15, p.y - .35, .3)), f); MG.rotation_euler = (lerp(-.35, .1, f), 0, SPOT['rab'][2] + .8 * f)
    rig_cam(t, W(9, 'וכל'), [(0, 0, (0, -1, 2.4, 7.6, .02, .05)), (W(9, 'וכל'), 1.9, (0, -1, 2.1, 6.8, -.02, .05))])
HP = (0, -3.2, 0)
RING = {'rab': (-1.35, -2.3, .55), 'owl': (-2.25, -1.4, .55), 'mou': (-1.95, -3.25, 1.0), 'fox': (1.6, -1.75, -.5), 'hed': (2.45, -2.5, -.8)}; RF = ((FA, 1.35, -3.15, -.95), (FB, -.55, -1.9, .15), (FC, .6, -1.95, -.2))
def ring(t, come=1, mouth=0, brow=.4, wow=0, look_y=-.3, ask=0, sad=0):
    for i, (n, (x, y, yw)) in enumerate(RING.items()): k = ease(clamp(come * 1.4 - .08 * i)); sd = 1 if x > 0 else -1; hop = .3 * abs(math.sin(t * 8.5 + i)) * (1 - k); pose_critter(ALL[n], t, (x + sd * 3.0 * (1 - k), y + .4 * (1 - k), hop), yaw=yw, look=(-sd * .25, look_y), brow=brow, sad=sad, mouth=mouth if i % 2 == 0 else mouth * .6, hands=(('l', -.24, -.5, .92), ('l', .24, -.5, .92)) if wow > .5 and i % 2 == 0 else (None, None), head=(0, .08, .1 * sd * wow), ph=i)
    for i, (c, x, y, yw) in enumerate(RF): k = ease(clamp(come * 1.4 - .1 * i)); sd = 1 if x > 0 else -1; pose_frog(c, t, (x + sd * 2.6 * (1 - k), y, .3 * abs(math.sin(t * 8 + i * 2)) * (1 - k)), yaw=yw, look=(-.2 * sd, -.3), mouth=max(ask if i == 0 else 0, mouth * .8), brow=brow, sad=sad, hands=(('l', -.5, -.45, .75), ('l', .5, -.45, .75)) if ask > .02 and i == 0 else (('l', -.2, -.42, .8), None) if wow > .5 else (None, None), step=1 - k, dist=k * 2, ph=i)
def s_down(t):           # 10. she comes down; they all run to her: how did you do it?
    light('day'); r = W(10, 'כולן') - .3; a = W(10, 'איך'); k = seg(t, L[10] - .5, W(10, 'ירדה') + .1); p = V((0, -1.75, 2.4)).lerp(V(HP), k); p.z = lerp(2.4, 0, k) + .6 * math.sin(math.pi * k); d = bump(t, W(10, 'ירדה') + .1, .05, .35); ask = talk(t, a, E[10]); ring(t, come=clamp((t - r) / 1.15), ask=ask, brow=.6)
    pose_frog(HERO, t, p, yaw=.12 * math.sin(t * 1.3), look=(.35 * ease(seg(t, a - .1, a + .2)), .05), squash=.9 * d - .3 * (0 < k < 1), mouth=.35 * (1 - ease(seg(t, a, a + .3))), brow=.3, hands=(('l', -.6, -.2, 1.0), ('l', .6, -.2, 1.0)) if k < 1 else (None, None), head=(.22 * ease(seg(t, a - .1, a + .2)), 0, .1 * ease(seg(t, a, a + .3)))); dust(t, W(10, 'ירדה') + .1, HP, .7)
    rig_cam(t, L[10], [(0, 0, (0, -2.6, 1.35, 5.8, .04, .06)), (a - .3, 1.1, (.25, -3, .95, 3.9, -.04, .05))])
def s_point(t):          # 11. she does not answer: she smiles, and points at her ears
    light('day'); sm = W(11, 'חייכה') - .05; pt = W(11, 'והצביעה') - .05; u = ease(seg(t, pt, pt + .5)); s_ = ease(seg(t, sm, sm + .35)); tap = .035 * math.sin(t * 9) * u; ring(t, brow=.5); ear = .76
    pose_frog(HERO, t, HP, yaw=0, look=(0, .08), lid=.08 + .22 * s_ * (1 - u), low=.35 * s_, mouth=.42 * s_ * (1 - u), brow=.35, head=(.42 * math.sin((t - pt) * 3.2) * u, -.04, .14 * math.sin((t - sm) * 2.2) * s_ + .1 * (1 - s_)), hands=((('l', -.655 + tap, -.06, .97), ('l', .655 - tap, -.06, .97)) if t > pt - .02 else (None, None)), aim=(.44, .04, 1.04) if t > pt - .02 else None)
    rig_cam(t, L[11], [(0, 0, (0, -3.2, .92, 2.7, .02, .03)), (L[11], 2.6, (0, -3.2, .86, 2.1, -.03, .02))])
def s_get(t):            # 12. and then they understand
    light('day'); a = W(12, 'הבינו') - .25; w = ease(seg(t, a, a + .3)); ring(t, wow=w, brow=lerp(.3, 1, w), mouth=.6 * w, look_y=-.25); rig_cam(t, L[12], [(0, 0, (.1, -2.3, 1.2, 4.6, .05, .05)), (a - .2, .8, (.35, -2.3, 1.2, 3.7, 0, .04))])
def s_deaf(t):           # 12b. she cannot hear: the mean word fades at her ear
    light('day'); a = W(12, 'היא') - .1; k = seg(t, a - .15, a + .75); g = ease(seg(t, a + .45, a + .8)); pose_frog(HERO, t, HP, yaw=-.35, look=(.0, .1), mouth=0, low=.35, lid=.14, brow=.3, head=(0, 0, .06 * math.sin(t * 3)), tear=0); p = V((2.1, -4.0, 1.3)).lerp(V((.62, -3.62, .98)), eout(k))
    for o, q in ((SH[0], 1 - g), (GRB, g * (1 - ease(seg(t, a + 1.0, a + 1.3))))): o.location = p; o.scale = (.72 * q if q > .02 else 0,) * 3; o.rotation_euler = (0, .25 * math.sin(t * 9) * (1 - g), 0)
    rig_cam(t, a, [(0, 0, (.2, -3.2, .92, 2.3, .18, .02)), (a, 1.6, (.22, -3.3, .9, 1.95, .28, .02))])
def s_eyes(t):           # 13. through her eyes: they were cheering for her
    b = W(13, 'והייתה') - .1; c = W(13, 'מעודדות') - .2; k = ease(seg(t, b, b + .5)); light('dream' if t >= b else 'day'); z = 7.4 + .22 * (t - L[13]); climb(HERO, t, -1.15, z, turn=.0, look=(.0, -.75), mouth=.4 * k, brow=.3, head=(1.3, .45, 0), low=.3 * k)
    for i, (n, x, y) in enumerate((('rab', -1.0, -3.7), ('owl', .3, -3.2), ('mou', 1.15, -4.5), ('fox', 1.65, -3.3), ('hed', -.2, -4.6))): j = .3 * abs(math.sin(t * 6.5 + i * 1.3)); pose_critter(ALL[n], t, (x, y, j * (.4 + .6 * k)), yaw=.1 * (i - 2), look=(0, .9), head=(0, -.6, .15 * math.sin(t * 5 + i) * k), mouth=.5 + .4 * math.sin(t * 9 + i), brow=lerp(-.6, .5, k), hands=(('l', -.62, -.2, 1.15 + .3 * math.sin(t * 8 + i)), ('l', .62, -.2, 1.15 - .3 * math.sin(t * 8 + i))), low=.3 * k, ph=i)
    for i in range(10): T = c - .3 + .24 * i; fly(t, LV[i], T, 1.9, (-1.0 + (i * .83) % 2.6, -3.9 + .4 * (i % 3), 1.9), (-1.7 + (i * 1.21) % 3.9, -3.9, 6.6), 0, 1.0, .3) if t >= b else None
    if t < b:
        for i in range(8): T = L[13] - .6 + .35 * i; fly(t, SH[i], T, 1.5, (-1.0 + (i * .83) % 2.6, -3.9, 1.8), (-1.6 + (i * 1.21) % 3.9, -3.9, 6.4), 0, .7)
    q = ease(seg(t, L[13], E[13])); look_cam((lerp(.7, .45, q), lerp(-6.0, -6.3, q), z + lerp(3.4, 2.6, q)), (.35, -4.35, 1), 34, 9)
    for o in SH + LV: o.rotation_euler = (-1.33, 0, .25 * math.sin(t * 6 + o.location.x * 3))
    KEY.location = V((-2, -7, z + 1)); FILL.location = V((3, -8, 5))
def s_you(t):            # 14. they will shout at you too
    light('sunset'); m = pulse(t, L[14] - .1, E[14] + .2, .12)
    for i, (n, x, y) in enumerate((('rab', -.75, -4.2), ('fox', .8, -4.1), ('owl', 0, -3.0), ('mou', -1.75, -3.4), ('hed', 1.8, -3.3))): pose_critter(ALL[n], t, (x, y, .1 * abs(math.sin(t * 8 + i)) * m), yaw=-.16 * x, look=(0, .05), brow=-1, lid=.22, mouth=m * (.6 + .4 * math.sin(t * 10 + i * 2)), hands=(('l', -.56, -.4, .95 + .2 * math.sin(t * 9 + i)), ('l', .56, -.4, .95 - .2 * math.sin(t * 9 + i))), ph=i)
    for i in range(9): T = L[14] - .15 + .24 * i; x0 = (-.75, .8, 0, -1.75, 1.8)[i % 5]; fly(t, SH[i], T, 1.0, (x0, -4.8, 1.25), (x0 * .9 + (.55 if i % 2 else -.55), -13.5, 2.5 + .35 * (i % 3)), .35, .72)
    rig_cam(t, L[14], [(0, 0, (0, -4, 1.0, 4.6, .03, .02)), (L[14], 2.0, (0, -4, 1.0, 4.1, -.03, .01))], shake=.025 * m, fstop=8)
def s_heart(t):          # 15. not every voice should come in
    light('sunset'); a, b, c = L[15] + .1, W(15, 'קול') - .1, W(15, 'צריך') + .1; ent = W(15, 'להיכנס') + .1; en2 = W(15, 'ללב') + .05; hits = (a + .1, b, c); d = max(bump(t, x, .04, .3) for x in hits); op = pulse(t, ent - .1, en2 + .1, .22) if t < en2 + .4 else 0; sl = 1 - ease(seg(t, a - .5, a - .25)); glow = ease(seg(t, en2, en2 + .3)); HEART.scale = (1 + .05 * d + .06 * glow * (1 + math.sin(t * 9)), 1, 1 - .05 * d + .06 * glow * (1 + math.sin(t * 9))); HEART.location = (0, 0, HZ + .05 * math.sin(t * 2)); HEART.rotation_euler = (0, .05 * math.sin(t * 24) * d, 0)
    DOOR.rotation_euler = (0, 0, -1.75 * max(op, sl * .6)); PINKN.inputs['Emission Strength'].default_value = .35 * glow
    for i, e in enumerate(HE): set_eye(e, -1 if i == 0 else 1, (lerp(-.5 if t < b - .2 else .5 if t < c - .2 else -.2, .55, ease(seg(t, c + .2, c + .5))) * (1 - glow), lerp(.0, -.3, op)), max(.12 + .2 * (1 - op) * (t < ent - .1) * (1 - d), .1 * glow), .45 * glow, (-.8 if t < ent - .2 else .3 * (1 - glow)))
    for i, (T, x, zz) in enumerate(((hits[0], -2.6, 1.0), (hits[1], 2.6, .9), (hits[2], -2.4, -1.2))):
        hit = V(((-.1, .12, -.05)[i], DY - .42, HZ - .35 + .12 * i)); k = (t - (T - .55)) / .55; o = SH[i]
        if 0 <= k < 1: o.location = V((x, -1.9, HZ + zz)).lerp(hit, k * k); o.scale = (.85,) * 3; o.rotation_euler = (0, 6 * k * (1 if x < 0 else -1), 0)
        elif 1 <= k: u = t - T; s_ = 1 if x < 0 else -1; o.location = hit + V((-s_ * 1.9 * u, -1.3 * u, 1.9 * u - 4.4 * u * u)); o.scale = (.85 * (1 - ease(seg(u, .7, 1.0))),) * 3; o.rotation_euler = (0, -8 * u * s_, 0)
        puff(t, T, hit, 5 * i, 5, .6, .35)
    k = ease(seg(t, ent - .55, en2 - .02)); o = LV[0]; o.location = V((1.7, -1.9, HZ + .8)).lerp(V((0, DY - .1, HZ - .36)), k) + V((0, 0, .25 * math.sin(math.pi * k))); o.scale = ((1.05 - .5 * ease(seg(k, .7, 1))) * (t > ent - .6) * (t < en2 + .06),) * 3; o.rotation_euler = (0, .2 * math.sin(t * 6), 0)
    rig_cam(t, L[15], [(0, 0, (0, 0, HZ - .35, 4.9, .05, .02)), (ent - .3, 1.0, (0, 0, HZ - .3, 4.1, -.03, .0))], shake=.02 * d)
def s_choose(t):         # 16. choose who to listen to, and keep climbing
    light('sunset'); n = W(16, 'למי'); y = W(16, 'להקשיב'); g = W(16, 'ותמשיכו') - .05; u = max(0, t - g); z = 8.6 + .95 * u * min(1, u * 1.4); k = ease(seg(t, y - .15, y + .25)); climb(HERO, t, R_, z, look=(lerp(-.5, .6, k), .2 + .3 * seg(t, g, g + .4)), mouth=.5 * k, brow=lerp(-.2, .4, k), low=.3 * k, head=(lerp(.25, -.1, k), 0, .1 * math.sin(t * 5) * k), wind=.35)
    p = V((-.35, -1.6, 9.65)); fly(t, SH[0], L[16] - .5, .9, (-2.2, -2.6, 8.2), p, .2, .95, keep=True); q = 1 - ease(seg(t, y - .1, y + .2)); SH[0].scale = tuple(x * q for x in SH[0].scale); puff(t, y + .05, p, 0, 10, .7); fl = ease(seg(t, n - .1, y + .1)); LV[0].location = V((2.9, -1.4, 8.3)).lerp(V((1.95, -.9, z + 1.0 + .07 * math.sin(t * 4))), fl); LV[0].scale = (1.15 * min(1, fl * 3),) * 3; LV[0].rotation_euler = (0, .15 * math.sin(t * 4), 0)
    rig_cam(t, L[16], [(0, 0, (.75, 0, 0, 3.4, .03, .01)), (g, 1.4, (.75, 0, 0, 3.8, -.04, -.04))]); zz = z + .72; CAM.location.z += zz; KEY.location.z += zz; FILL.location.z += zz
def s_end(t):            # 17. at the top, in the sunset
    light('sunset'); flag(t, .9); a = L[17]; w = math.sin(t * 8); pose_frog(HERO, t, TOPP, yaw=.0, look=(0, .05), mouth=.5 + .1 * math.sin(t * 7), brow=.35, low=.3, head=(0, 0, .1 * math.sin(t * 2.4)), wind=.7, hands=(None, ('l', .72, -.12, 1.35 + .16 * w)))
    rig_cam(t, a, [(0, 0, (0, -1, TH + .85, 4.6, .06, .03)), (a - .1, 2.2, (0, -1, TH + .95, 3.3, -.04, .02))])
CUTS = [0, L[1], L[2], L[3], L[4], L[5], W(5, 'תוותרו'), L[6], L[7], L[8], L[9], W(9, 'וכל'), L[10], L[11], L[12], W(12, 'היא'), L[13], L[14], L[15], L[16], L[17]]; SCN = [s_go, s_crowd, s_shout, s_first, s_more, s_loud, s_meg, s_last, s_wind, s_fast, s_top, s_hush, s_down, s_point, s_get, s_deaf, s_eyes, s_you, s_heart, s_choose, s_end]
CUTS = [round((c - .12 if c else c) * FPS) / FPS for c in CUTS]; FADE = 0          # straight cuts: Michael does not want fades between scenes (24.12)
def scene_at(t): return max(i for i, c in enumerate(CUTS) if c <= t + 1e-6)
def pose(t, scene=None):
    run = SCN[scene_at(t) if scene is None else scene]; smooth(run, t, .12, 5)
    for o in SH + LV + PUFF + DUST + LEAVES + [GRB, MG]: o.scale = (0, 0, 0)
    HEART.scale = (0, 0, 0); [hide(c) for c in ALL.values()]; run(t)

S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = SAMPLES; S.cycles.use_denoising = True; S.cycles.max_bounces = 4; S.cycles.diffuse_bounces = 2; S.cycles.glossy_bounces = 2; S.cycles.transmission_bounces = 2; S.render.use_persistent_data = True
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 1080, 1920, PCT; S.render.fps = FPS
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - High Contrast'; S.view_settings.exposure = -.22; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 95
os.makedirs(OUT, exist_ok=True)
if __name__ == '__main__':
    NF = int(END * FPS); frames = range(0, NF)
    if arg('chunk', ''): ci, cn = [int(x) for x in arg('chunk', '').split('/')]; frames = range(ci * NF // cn, (ci + 1) * NF // cn)
    if arg('list', ''): frames = [int(float(x) * FPS) if 's' in arg('unit', '') else int(x) for x in arg('list', '').split(',')]
    print('frames', len(frames), 'of', NF); jobs = []
    for f in frames:
        t = f / FPS; i = scene_at(t); jobs.append((f, i, 'f'))
        for n in range(1, len(CUTS)):
            c = round(CUTS[n] * FPS)
            if c - FADE <= f < c + FADE: jobs.append((f, n if i < n else n - 1, 'x'))
    if '--probe' in A:
        import numpy as np
        prev = None; pi = None
        for f in frames:
            t = f / FPS; i = scene_at(t); pose(t, i); bpy.context.view_layer.update(); cur = {'cam': np.array(CAM.matrix_world.translation)}
            for nme, c in ALL.items():
                if c['root'].scale[0] > .01:
                    cur[nme] = np.array(c['root'].matrix_world.translation); cur[nme + '_eye'] = np.array(c['eyes'][0]['ec'].matrix_world.translation)
                    for k, q in enumerate(c.get('limb') or c['arms']): cur['%s_%d' % (nme, k)] = np.array(q[3].matrix_world.translation)
            if prev is not None and pi == i:
                for k in cur:
                    if k in prev:
                        m = np.linalg.norm(cur[k] - prev[k])
                        if m > .2: print('MOVE %6.2f %-12s %.2f m %s' % (t, k, m, SCN[i].__name__))
            prev, pi = cur, i
        sys.exit()
    if '--main' in A: jobs = [j for j in jobs if j[2] == 'f']
    for f, i, kind in jobs:
        pose(f / FPS, i); S.render.filepath = os.path.abspath(os.path.join(OUT, '%s%05d' % (kind, f))); bpy.ops.render.render(write_still=True)
    print('done')
