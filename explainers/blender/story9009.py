"""9009, the eagle among the hens: the film in Blender (Cycles), every frame a function of the time (same flags as story9005.py).
Times come from explainers/dubs/9009.voice.json."""
import bpy, sys, math, random, json, os
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rig, fast
from rig import M, ball, cone, cyl, box, torus, empty, tube, add, mats, make_hen, pose_hen
from crab import hide
from eagle import make_eagle, pose_eagle, make_eaglet, pose_eaglet, blade, lay
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
arg = lambda k, d: A[A.index('--' + k) + 1] if '--' + k in A else d
OUT = arg('out', 'out/b9009'); SAMPLES = int(arg('samples', 32)); PCT = int(arg('pct', 75)); FPS = 24
VOICE = json.load(open(os.path.join(HERE, '..', 'dubs', '9009.voice.json'))); L = [l['start'] for l in VOICE['lines']]; E = [l['end'] for l in VOICE['lines']]; END = VOICE['duration'] + 1.0
def W(i, word, dt=0, end=False, n=0):
    k = [w for w in VOICE['lines'][i]['words'] if word in w.get('d', w['w'])]
    if len(k) <= n: raise SystemExit('no word %s in line %d' % (word, i))
    return k[n]['e' if end else 's'] + dt
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; random.seed(9)
clamp = lambda x, a=0, b=1: max(a, min(b, x)); lerp = lambda a, b, k: a + (b - a) * k
seg = lambda t, a, b: clamp((t - a) / (b - a)) if b != a else float(t >= a)
ease = lambda k: k * k * (3 - 2 * k); eout = lambda k: 1 - (1 - k) ** 3; ein = lambda k: k * k
pulse = lambda t, a, b, f=.2: seg(t, a, a + f) * (1 - seg(t, b - f, b))
def path(t, keys):
    v = keys[0][1]
    for a, x, d in keys[1:]: v = lerp(v, x, ease(seg(t, a, a + d)))
    return v
V = Vector; COL = {}
for n in ('farm', 'fence', 'coopin', 'slope', 'sea', 'peak', 'day', 'sunset', 'night', 'moon', 'dawn', 'chars'):
    c = bpy.data.collections.new(n); S.collection.children.link(c); COL[n] = c
def use(n): rig.CUR[0] = COL[n]
def area(loc, energy, size, color, target):
    bpy.ops.object.light_add(type='AREA', location=loc); l = bpy.context.object; l.data.energy = energy; l.data.size = size; l.data.color = color; l.rotation_euler = (V(target) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); return add(l)
def sun(rot, energy, color, angle=.05):
    bpy.ops.object.light_add(type='SUN'); l = bpy.context.object; l.data.energy = energy; l.data.color = color; l.data.angle = angle; l.rotation_euler = [math.radians(a) for a in rot]; return add(l)
m = mats(); GRASS = M('grass', (112, 188, 78), .95, sheen=.3); GRASS2 = M('grass2', (150, 208, 100), .95); FIELD = M('field', (232, 200, 96), .95); FIELD2 = M('field2', (84, 160, 78), .95); YARD = M('yard', (206, 164, 108), .97); WOOD = M('wood', (176, 112, 62), .75); WOOD2 = M('wood2', (146, 90, 50), .8); WOOD3 = M('wood3', (198, 136, 82), .75); ROOFM = M('roofm', (196, 62, 52), .7); STRAW = M('straw', (238, 198, 98), .95); STRAW2 = M('straw2', (222, 176, 78), .95); WHT = M('wht', (250, 246, 238), .7)
ROCK = M('rock', (138, 140, 164), .9); ROCK2 = M('rock2', (110, 112, 140), .9); SNOW = M('snow', (248, 250, 255), .7, sss=.3); LEAF = M('leafg', (74, 160, 70), .85, sheen=.4); LEAF2 = M('leafg2', (112, 190, 82), .85, sheen=.4); TREE = M('tree', (44, 122, 62), .9); TREE2 = M('tree2', (66, 148, 70), .9); CLOUD = M('cloud', (255, 255, 255), .95, emit=.35); SUNM = M('sunm', (255, 236, 170), .5, emit=7); FLO = [M('fl%d' % i, c, .7) for i, c in enumerate(((255, 214, 64), (255, 122, 150), (250, 250, 255)))]; SEED = M('seed', (240, 196, 80), .8); EGGM = M('eggm', (244, 206, 152), .45, sss=.25); SPOT = M('spot', (150, 98, 62), .6); EGGW = M('eggw', (255, 252, 246), .45, sss=.25); EGGIN = M('eggin', (255, 246, 228), .7); STAR = M('star', (255, 255, 255), .5, emit=6); MOON = M('moonm', (255, 246, 216), .5, emit=4); DARKW = M('darkw', (92, 56, 36), .85)
def noise_bump(m_, scale, strength):
    nt = m_.node_tree; b = nt.nodes['Principled BSDF']; n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 4; bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = strength; nt.links.new(n.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
for m_, s_, k_ in ((GRASS, 14, .35), (YARD, 7, .35), (ROCK, 3, .5), (ROCK2, 3, .5), (STRAW, 20, .4)): noise_bump(m_, s_, k_)

# ------------------------------------------------------------------ the farm: a coop with an open front, a yard, a fence, hills, and the mountain
def tuft(x, y, z=0, k=1): e = empty((x, y, z)); [cone((math.cos(a) * .05, math.sin(a) * .05, .1), .03, .24, LEAF2, e, rot=(math.sin(a) * .35, math.cos(a) * .35, 0), v=6) for a in (0, 2.1, 4.2)]; e.scale = (k,) * 3
def flower(x, y, m_, z=0): cyl((x, y, z + .14), .015, .28, LEAF, v=8); [ball((x + math.cos(a) * .06, y - .02, z + .3 + math.sin(a) * .06), (.045, .025, .045), m_, seg=10) for a in [k * math.tau / 5 for k in range(5)]]; ball((x, y - .04, z + .3), .035, FLO[0] if m_ != FLO[0] else FLO[1], seg=10)
def tree(x, y, s, z=0): cyl((x, y, z + .9 * s), .22 * s, 1.9 * s, WOOD2); [ball((x + dx * s, y + dy * s, z + (2.5 + dz) * s), r * s, TREE if k % 2 else TREE2, seg=24) for k, (dx, dy, dz, r) in enumerate(((0, 0, .3, 1.0), (-.7, 0, -.1, .7), (.7, -.1, -.05, .75), (.1, -.4, .8, .7)))]
def mountain(cx, cy, z0, R, H, seed=1, n=70):                       # a real ridge: a height field with folds, snow on the upper part
    from mathutils import noise
    vs, fs, mi = [], [], []
    for i in range(n + 1):
        for j in range(n + 1):
            x, y = (i / n * 2 - 1), (j / n * 2 - 1); r = math.hypot(x, y); a = math.atan2(y, x); q = noise.fractal(V((x * 2.6 + seed * 7, y * 2.6, seed)), .8, 2.1, 5); rid = abs(noise.noise(V((math.cos(a) * 2.2 + seed, math.sin(a) * 2.2, r * 1.3)))) ; z = max(0, 1 - r) ** 1.25 * (1 + .30 * q) - .26 * rid * max(0, 1 - r) * min(1, r * 4); vs.append((cx + x * R, cy + y * R, z0 + z * H))
    for i in range(n):
        for j in range(n): a = i * (n + 1) + j; fs.append((a, a + n + 1, a + n + 2, a + 1)); h = sum(vs[k][2] for k in fs[-1]) / 4 - z0; q = noise.noise(V((i * .23, j * .23, seed))); mi.append(2 if h > H * (.60 + .16 * q) else 1 if q > .12 else 0)
    me = bpy.data.meshes.new('mt'); me.from_pydata(vs, [], fs); me.update(); [me.materials.append(x) for x in (ROCK, ROCK2, SNOW)]
    for p, k in zip(me.polygons, mi): p.material_index = k
    o = bpy.data.objects.new('mt', me); S.collection.objects.link(o); return add(o)
use('farm'); bpy.ops.mesh.primitive_plane_add(size=900); g = bpy.context.object; g.data.materials.append(GRASS); add(g); mountain(-13, 78, -1, 44, 46); mountain(66, 112, -1, 40, 28, 3)
for x, y, r, m_ in ((-46, 62, 24, GRASS2), (16, 66, 25, GRASS2), (52, 60, 22, GRASS), (-16, 48, 17, GRASS)): ball((x, y, -r * .72), r, m_, seg=48)
cyl((0, -1.6, .004), 6.6, .02, YARD, v=64, scale=(1, .62, 1))
for x, y, w, h, m_, r in ((15, 14, 12, 9, FIELD, .1), (-17, 12, 11, 9, FIELD2, -.1), (16, -14, 12, 10, FIELD2, 0), (-16, -12, 12, 9, FIELD, .1), (3, 24, 14, 8, FIELD, 0), (-30, 4, 10, 16, GRASS2, .1), (31, 2, 10, 18, FIELD, -.1), (0, -22, 14, 8, GRASS2, .05)): box((x, y, .012), (w, h, .02), m_, rot=(0, 0, r), bevel=0)
tube([(5.2, -2, 0), (9, -4, 0), (13, -3, 0), (22, 4, 0), (40, 8, 0)], .8, YARD).scale = (1, 1, .03)
for x, y, s in ((5.6, 6, 1.2), (-6.4, 7.5, 1.3), (9.5, 12, 1.5), (-11, 14, 1.4), (13, 22, 1.8), (-20, 20, 1.6), (24, 14, 1.5), (-24, -6, 1.4), (22, -6, 1.5), (9, -17, 1.4), (-9, -18, 1.5)): tree(x, y, s)
for i in range(70):
    x, y = random.uniform(-11, 11), random.uniform(-7, 12)
    if not (abs(x) < 3.4 and -.6 < y < 4.4) and math.hypot(x / 6.4, (y + 1.6) / 4) > 1: tuft(x, y) if i % 3 else flower(x, y, FLO[i % 3 if i % 2 else 1])
use('fence'); FY, FZ = -3.35, .92                                                 # the front fence; he sits on its upper rail
for x in [-6 + i * 1.5 for i in range(9)]: box((x, FY, .55), (.15, .13, 1.1), WHT, bevel=.03)
for z in (.45, .85): box((0, FY - .07, z), (12.4, .07, .13), WHT, bevel=.02)
use('farm')
for s in (-1, 1):
    for y in (-2.0, -.6, .8, 2.2, 3.6): box((s * 6.2, y, .55), (.13, .15, 1.1), WHT, bevel=.03)
    for z in (.45, .85): box((s * 6.2, .15, z), (.07, 7.2, .13), WHT, bevel=.02)
use('coopin'); CW, CD = 2.75, 3.3; box((0, 1.75, .07), (2 * CW + .3, CD + .3, .16), WOOD2, bevel=.03)
for i in range(13): x = -CW + (i + .5) * 2 * CW / 13; box((x, CD + .1, 1.55), (2 * CW / 13 - .02, .12, 2.9), (WOOD, WOOD3, WOOD2)[(i * 5) % 3], bevel=.02)
for s in (-1, 1):
    for i in range(7): y = .25 + (i + .5) * 3.0 / 7; box((s * CW, y, 1.35), (.12, 3.0 / 7 - .02, 2.5), (WOOD, WOOD3, WOOD2)[(i * 4 + (s > 0)) % 3], bevel=.02)
    box((s * CW, .16, 1.4), (.2, .2, 2.7), DARKW, bevel=.03)
box((0, 3.18, 1.0), (4.9, .1, .1), DARKW, bevel=.02); [cyl((x, 2.85, z), .05, 2.2, DARKW, rot=(0, math.pi / 2, 0), v=16) for x, z in ((-1.55, 1.45), (1.6, 1.95))]
for i in range(260): x, y = random.uniform(-CW + .2, CW - .2), random.uniform(.1, 3.2); cyl((x, y, .165 + random.uniform(0, .03)), .012, random.uniform(.25, .5), STRAW if i % 2 else STRAW2, rot=(math.pi / 2 + random.uniform(-.12, .12), 0, random.uniform(0, 3.1)), v=5)
NE = V((.75, 1.55, .15)); torus((NE.x, NE.y, .27), .66, .17, STRAW, scale=(1, 1, .9)); cyl((NE.x, NE.y, .2), .62, .12, STRAW2, v=40)
for i in range(60): a = i * 2.4; r = .66 + random.uniform(-.13, .13); cyl((NE.x + math.cos(a) * r, NE.y + math.sin(a) * r, .33 + random.uniform(-.1, .1)), .012, .42, STRAW if i % 2 else STRAW2, rot=(math.pi / 2 + random.uniform(-.4, .4), 0, a + random.uniform(-.4, .4)), v=5)
ROOF = empty((0, 1.7, 2.62)); SLA = .50; slab = 3.55
for s in (-1, 1):
    for i in range(7): u = (i + .5) / 7 * slab; box((s * u * math.cos(SLA), 0, 1.52 - u * math.sin(SLA) + .03 * (i % 2)), (slab / 7 + .05, 4.5, .1), (ROOFM, M('roofm2', (174, 50, 44), .75))[i % 2], ROOF, rot=(0, s * SLA, 0), bevel=.02)
    box((s * slab / 2 * math.cos(SLA), -2.2, 1.46 - slab / 2 * math.sin(SLA)), (slab, .12, .2), WHT, ROOF, rot=(0, s * SLA, 0), bevel=.02)
box((0, -.0, 1.6), (.3, 4.6, .14), WHT, ROOF, bevel=.03); [box((x, -1.98, .06 + (2.6 - abs(x)) * .27), (.42, .08, .10 + (2.6 - abs(x)) * .53), WOOD if i % 2 else WOOD3, ROOF, bevel=.015) for i, x in enumerate([-2.3 + .46 * k for k in range(11)])]; box((0, -2.06, .05), (5.7, .12, .2), DARKW, ROOF, bevel=.03)
torus((0, -2.07, .78), .3, .05, WHT, ROOF, rot=(math.pi / 2, 0, 0)); cyl((0, -2.05, .78), .3, .04, M('hole', (40, 26, 24), 1), ROOF, rot=(math.pi / 2, 0, 0), v=32)

# ------------------------------------------------------------------ the slope the egg rolls down (x around 200)
use('slope'); SX, SA = 200.0, math.radians(27); sl = lambda x: -(x - SX) * math.tan(SA)
box((SX, 28, -3 / math.cos(SA)), (160, 80, 6), GRASS, rot=(0, SA, 0), bevel=0); mountain(SX + 14, 120, -62, 90, 92, 2); mountain(SX + 75, 150, -62, 70, 66, 4)
for i in range(46):
    x, y = SX + random.uniform(-9, 10), random.uniform(-1.6, 9)
    if abs(y) > .7: (tuft(x, y, sl(x)) if i % 3 else flower(x, y, FLO[i % 3 if i % 2 else 2], sl(x)))
for x, y, r in ((-4.6, 1.8, .7), (-1.2, 2.6, .5), (3.2, 2.0, .6), (5.8, 3.0, .9), (1.2, -1.5, .25), (-6.5, 2.6, 1.2)): ball((SX + x, y, sl(SX + x) + r * .25), (r * 1.2, r, r * .85), ROCK, seg=20)

# ------------------------------------------------------------------ above the clouds (x around 400), and the peak (x around 600)
use('sea'); CX = 400.0
SEAM = M('seam', (244, 247, 255), .95, emit=.05)
for i in range(900):                                                # a sea of clouds: heaps of small round puffs
    y = -7 + 105 * random.random() ** 1.7; x = random.uniform(-7 - max(0, y) * .42, 7 + max(0, y) * .42); r = random.uniform(.45, 1.15) * (1 + max(0, y) * .035); hp = math.sin(x * .55 + 1.3) * math.cos(y * .42) * .55; ball((CX + x, y, hp - .75 + random.uniform(-.25, .2) * r), (r * 1.15, r * 1.0, r * .82), SEAM, seg=32 if y < 12 else 16)
for x, y, s in ((-9, 40, 1.2), (13, 52, 1.6)): [ball((CX + x + dx * s, y, dz * s), (r * s * 1.2, r * s, r * s), SEAM, seg=24) for dx, dz, r in ((-3, 0, 2.6), (0, 1.8, 3.4), (3.4, .2, 2.8))]
use('peak'); PX = 600.0; mountain(PX, 1.5, -13.2, 15, 14.6, 5, 90); torus((PX, 0, .92), .85, .2, WOOD2); TWG = [M('twg%d' % k, c, .85) for k, c in enumerate(((122, 82, 48), (158, 112, 68), (92, 60, 36), (184, 140, 92)))]
for i in range(260):                                                # a nest of real twigs, woven round and round
    a = i * 2.39996; f_ = random.uniform(-.9, 3.6); q = random.uniform(.17, .25); r = .85 + math.cos(f_) * q; cyl((PX + math.cos(a) * r, math.sin(a) * r, .92 + math.sin(f_) * q), random.uniform(.013, .026), random.uniform(.5, .95), TWG[i % 4], rot=(math.pi / 2 + random.uniform(-.28, .28), 0, a + random.uniform(-.38, .38)), v=6)
cyl((PX, 0, .84), .82, .16, WOOD2, v=40)
for i in range(120): y = random.uniform(14, 90); x = random.uniform(-8 - y * .6, 8 + y * .6); r = random.uniform(1.6, 3.2) * (1 + y * .02); ball((PX + x, y, -7 - r * .4), (r * 1.6, r * 1.2, r * .7), CLOUD, seg=18)

# ------------------------------------------------------------------ light: day, sunset, a storm at night, the moon above the clouds, dawn
def puff(x, y, z, s, m_, flat=1): [ball((x + dx * s, y, z + dz * s), (r * s * 1.25, r * s * .8, r * s * .8 * flat), m_, seg=24) for dx, dz, r in ((-4, 0, 3), (0, 1.4, 4.2), (4.4, .2, 3.2), (7.4, -.6, 2))]
use('day'); SD = (46, 6, 28); DL = [sun(SD, 4.3, (1, .94, .82)), sun((60, 0, -38), .9, (.8, .9, 1)), area((0, -5, 4.2), 260, 5, (1, .95, .88), (0, 1.4, .8)), area((-4, -14, 48), 9000, 12, (1, .96, .9), (0, 2, 60))]
[puff(x, 150, z, s, CLOUD) for x, z, s in ((-34, 62, 1.5), (30, 50, 1.6), (62, 66, 1.2), (4, 78, 1.1))]; [puff(SX + x, 120, z, s, CLOUD) for x, z, s in ((-10, 52, 1.2), (24, 36, 1.3))]
KZ = 60.0                                                          # the piece of sky the great eagle flies in
[puff(x, y, KZ + z, s, CLOUD, .8) for x, y, z, s in ((-9, 14, 14, .8), (8, 22, 24, 1.1), (11, 4, 10, .5), (-10, 2, 22, .8), (2, 34, 34, 1.5), (-20, 30, 30, 1.4), (22, 26, 36, 1.4))]
use('sunset'); SUNS = ball((16, 150, 30), 9, M('sun2', (255, 206, 124), .5, emit=6)); PNK = M('pnk', (255, 176, 150), .95, emit=.35); SL = [sun((66, 0, 158), 1.6, (1, .66, .42)), sun((52, 0, -28), 1.8, (1, .78, .62)), area((-3, -9, 4), 420, 6, (1, .84, .72), (0, -1, 1))]
[puff(x, 150, z, s, PNK) for x, z, s in ((-52, 36, 1.2), (50, 60, 1.3))]
CE = empty((-8, 150, 74)); CEK = 1.75                                 # a cloud in the shape of what he dreams of
for x, z, r in [(s * (1.2 + 1.35 * i), .55 * math.sin(i * .62) * 2.2 - .10 * i * i * .5, 1.05 - .115 * i) for s in (-1, 1) for i in range(7)] + [(0, .1, 1.35), (0, 1.35, .85), (0, -1.1, 1.0), (.3, -2.1, .8), (-.4, -2.2, .8), (.75, 1.35, .35)]: ball((x, 0, z), (r * 1.05, r * .5, r * .82), PNK, CE, seg=22)
CE.scale = (CEK,) * 3
SKYZ_ = 40.0
use('night'); NL = [area((-5, -9, SKYZ_ + 5), 2600, 5, (.80, .88, 1), (0, 0, SKYZ_ + .5)), area((5.5, 4, SKYZ_ + 5), 2600, 4, (.55, .72, 1), (0, 0, SKYZ_ + .6)), area((3, -8, SKYZ_ - 3), 700, 4, (1, .80, .62), (0, 0, SKYZ_ + .5)), area((-6, -8, 9), 1150, 6, (.55, .68, 1), (0, 1, 1.5)), area((5, -7, 3), 380, 6, (.5, .6, 1), (0, 1, 1)), area((0, .5, 3.4), 0, 2, (1, .8, .5), (0, 1.5, 0))]; FLASH = sun((38, 0, 150), 0, (.86, .92, 1)); FLASH2 = sun((50, 0, -20), 0, (.86, .92, 1)); NCL = M('ncl', (96, 106, 160), .95, emit=.16); [puff(x, 140, z, s, NCL) for x, z, s in ((-46, 34, 1.7), (-14, 58, 1.8), (26, 44, 1.9), (58, 64, 1.7), (-60, 74, 1.6), (4, 88, 1.8), (44, 92, 1.6), (-30, 96, 1.7))]
BOLT = empty((0, 0, 0)); BM = M('boltm', (236, 242, 255), .5, emit=22)
for pts, r in ((((0, 0, 40), (-3, 0, 30), (1, 0, 24), (-2.4, 0, 13), (.6, 0, 6), (-1, 0, -6)), .42), (((1, 0, 24), (5, 0, 17), (4.2, 0, 11), (7.6, 0, 3)), .24), (((-2.4, 0, 13), (-6, 0, 8), (-5.4, 0, 2)), .2)): [cyl(((a[0] + b[0]) / 2, 0, (a[2] + b[2]) / 2), r, (V(a) - V(b)).length + r, BM, BOLT, rot=(0, math.atan2(b[0] - a[0], b[2] - a[2]), 0), v=8) for a, b in zip(pts, pts[1:])]
RAINM = M('rainm', (190, 214, 255), .2, emit=.5); RAIN = [(cyl((0, 0, 0), .0075, .55, RAINM, v=5), random.uniform(-1, 1), random.uniform(-1, 1), random.random(), random.uniform(.8, 1.2)) for _ in range(150)]
use('moon'); ball((CX + 9, 140, 34), 13, MOON, seg=48); [ball((CX + random.uniform(-95, 95), 150, random.uniform(12, 130)), random.uniform(.14, .42), STAR, seg=6) for _ in range(150)]; ML = [sun((64, 0, 168), 3.4, (.78, .86, 1)), sun((50, 0, -35), 1.6, (.62, .74, 1)), area((CX - 4, -6, 6), 420, 5, (1, .92, .86), (CX, 0, 3))]
use('dawn'); DWN = M('dwn', (255, 214, 190), .95, emit=.35); ball((14, 190, 62), 13, M('sun3', (255, 232, 170), .5, emit=8)); ball((PX + 14, 150, 24), 11, M('sun4', (255, 232, 170), .5, emit=8)); AL = [sun((58, 0, 205), 2.2, (1, .80, .58)), sun((50, 0, 24), 3.0, (1, .88, .74)), area((0, -6, 5), 300, 5, (1, .92, .86), (0, 1, .8)), area((PX - 3, -7, 5), 520, 5, (1, .92, .86), (PX, 0, 2))]
[puff(x, 150, z, s, DWN) for x, z, s in ((-58, 50, 1.3), (30, 58, 1.5), (64, 40, 1.2), (PX - 36, 46, 1.4), (PX + 48, 56, 1.3))]
W_ = bpy.data.worlds.new('w'); S.world = W_; W_.use_nodes = True; BG = W_.node_tree.nodes['Background']
nt = W_.node_tree; tc = nt.nodes.new('ShaderNodeTexCoord'); sx = nt.nodes.new('ShaderNodeSeparateXYZ'); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -.02; mr.inputs['From Max'].default_value = .5; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
nt.links.new(tc.outputs['Generated'], sx.inputs[0]); nt.links.new(sx.outputs['Z'], mr.inputs['Value']); nt.links.new(mr.outputs[0], mx.inputs['Factor']); CI = [k for k in mx.inputs if k.type == 'RGBA']; nt.links.new([k for k in mx.outputs if k.type == 'RGBA'][0], BG.inputs['Color'])

# ------------------------------------------------------------------ who is in it
use('chars')
def hen_of(a, b, c, sc=None):                                       # the hen of 9005 in other colours
    keep = {k: m[k] for k in ('F', 'F2', 'CREAM', 'SCARF')}; i = str(a[0]) + str(b[1]); m['F'] = M('hf' + i, a, .78, sss=.2, sheen=.7); m['F2'] = M('hg' + i, b, .8, sss=.2, sheen=.7); m['CREAM'] = M('hc' + i, c, .8, sss=.3, sheen=.6); m['SCARF'] = M('hs' + i, sc, .9, sheen=1) if sc else m['F']; h = make_hen(); m.update(keep); return h
MOM = make_hen(); H2 = hen_of((250, 244, 236), (228, 216, 204), (255, 252, 246), (236, 84, 96)); H3 = hen_of((150, 84, 54), (112, 60, 42), (216, 160, 112), (250, 200, 70)); HERO = make_eagle('hero'); KING = make_eagle('king', main=(98, 60, 40), dark=(54, 34, 28), light=(150, 98, 60), scale=2.6, sc=None); ET = make_eaglet()
def make_chick():
    e = empty(); b = empty((0, 0, 0), e); Y = M('chy', (255, 220, 84), .9, sss=.3, sheen=.9); ball((0, .02, .17), (.165, .17, .155), Y, b, seg=32); ball((0, -.03, .36), (.135, .13, .13), Y, b, seg=32); ball((0, .17, .22), (.05, .08, .05), Y, b, seg=16); [ball((s * .16, .02, .18), (.035, .09, .07), M('chy2', (246, 200, 60), .9, sheen=.8), b, seg=16) for s in (-1, 1)]; cone((0, -.175, .345), .035, .09, m['BEAK'], b, rot=(math.pi / 2, 0, 0), v=16)
    for s in (-1, 1): ball((s * .058, -.128, .385), .026, m['PUPIL'], b, seg=16); ball((s * .058 - .008, -.151, .394), .008, m['GLINT'], b, seg=8); ball((s * .09, -.108, .335), (.022, .012, .016), m['BLUSH'], b, seg=10); cyl((s * .06, 0, .03), .012, .08, m['LEG'], e, v=8); ball((s * .06, -.025, .008), (.026, .04, .01), m['LEG'], e, seg=10)
    [ball((x, -.02, .49), (.012, .012, .035), Y, b, seg=8) for x in (-.02, .015)]; return e, b
CH = [make_chick() for _ in range(3)]
def pose_chick(i, t, pos, yaw=0, hop=0, peck=0, s=1.15, up=0): e, b = CH[i]; e.location = (pos[0], pos[1], pos[2] + .12 * hop); e.rotation_euler = (0, 0, yaw); e.scale = (s,) * 3; b.rotation_euler = (.75 * peck - .35 * up, .06 * math.sin(t * 7 + i), 0); b.location = (0, 0, 0)
def egg_part(top, r=.40, h=.52, z0=.06):
    n, k = 40, 14; vs, fs = [], []
    for i in range(k + 1):
        for j in range(n):
            a = j / n * math.tau; zz = z0 + .075 * (1 if j % 4 < 2 else -1) * (.6 + .4 * math.sin(j * 1.7)); f = i / k; th0 = math.acos(clamp(zz, -1, 1)); th = lerp(th0, 0 if top else math.pi, f); taper = 1 - .16 * math.cos(th) * (math.cos(th) > 0); vs.append((math.sin(th) * r * taper * math.cos(a), math.sin(th) * r * taper * math.sin(a), math.cos(th) * h * (1.06 if math.cos(th) > 0 else .92)))
    for i in range(k):
        for j in range(n): q = (i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j); fs.append(q[::-1] if not top else q)
    me = bpy.data.meshes.new('eggp'); me.from_pydata(vs, [], fs); me.update(); [setattr(p, 'use_smooth', True) for p in me.polygons]; o = bpy.data.objects.new('eggp', me); S.collection.objects.link(o); o.data.materials.append(EGGM); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = .022; md.offset = -1; return o
EGG = empty(); ETOP = add(egg_part(True), EGG); EBOT = add(egg_part(False), EGG)
def spots(par, top):
    g = random.Random(2)
    for i in range(34):
        z = 1 - (i + .5) / 34 * 2; a = i * 2.39996
        if (z > .2) != top and abs(z - .06) > .02 or abs(z - .06) < .16: continue
        q = math.sqrt(1 - z * z); tp = 1 - .16 * z * (z > 0); p = V((q * math.cos(a) * .40 * tp, q * math.sin(a) * .40 * tp, z * .52 * (1.06 if z > 0 else .92))); k = g.uniform(.022, .05); o = ball(p, (k, k * 1.25, .006), SPOT, par, seg=12); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = V((p.x / .16, p.y / .16, p.z / .27)).to_track_quat('Z', 'Y')
spots(ETOP, True); spots(EBOT, False); EWH = ball((0, 0, 0), 1, EGGM, EGG, seg=48)
for v_ in EWH.data.vertices: z_ = v_.co.z; tp_ = 1 - .16 * z_ * (z_ > 0); v_.co = (v_.co.x * .4005 * tp_, v_.co.y * .4005 * tp_, z_ * .5205 * (1.06 if z_ > 0 else .92))
SMALL = [ball((0, 0, 0), (.15, .15, .19), EGGW, seg=24) for _ in range(2)]
CRUMB = [ball((0, 0, 0), 1, (STRAW, YARD, EGGIN)[i % 3], seg=8) for i in range(42)]; GRAIN = [ball((0, 0, 0), (.03, .022, .018), SEED, seg=8) for _ in range(26)]; HAY = [cyl((0, 0, 0), .014, .4, STRAW if i % 2 else STRAW2, v=5) for i in range(46)]; FEA = [blade(HERO_ if False else bpy.data.materials['herod'], None) for _ in range(1)]
PLANK = [box((0, 0, 0), (.36, 1.1, .06), (WOOD, WOOD3, ROOFM)[i % 3], bevel=.02) for i in range(6)]; [setattr(o, 'name', 'plank') for o in PLANK]
ALL = [MOM, H2, H3, HERO, KING, ET]
bpy.ops.object.camera_add(); CAM = bpy.context.object; S.camera = CAM; CAM.data.sensor_fit = 'VERTICAL'; CAM.data.dof.use_dof = True; CAM.data.clip_end = 2000

# ------------------------------------------------------------------ the film
def rig_cam(t, t0, keys, shake=0, fstop=4.5, lens=48, sh=-.045):
    v = list(keys[0][2])
    for k0, dur, tgt in keys[1:]: q = ease(seg(t, k0, k0 + dur)); v = [lerp(x, y, q) for x, y in zip(v, tgt)]
    cx, cy, cz, w, az, el = v; w *= 1 - .035 * (1 - math.exp(-(t - t0) / 4)); d = w * lens / 13.5; c = V((cx, cy, cz))
    p = c + V((math.sin(az) * math.cos(el) * d, -math.cos(az) * math.cos(el) * d, math.sin(el) * d)) + V((math.sin(t * .5) * .03, 0, math.sin(t * .4) * .02)) + V((math.sin(t * 60) * shake, 0, math.cos(t * 47) * shake))
    CAM.location = p; CAM.rotation_euler = (c - p).to_track_quat('-Z', 'Y').to_euler(); CAM.data.lens = lens; CAM.data.shift_y = sh; CAM.data.dof.focus_distance = (c - p).length; CAM.data.dof.aperture_fstop = fstop
SKY = {'day': ((.24, .64, 1), (.03, .22, .85), .95), 'sunset': ((1, .42, .16), (.40, .20, .66), 1.05), 'night': ((.030, .045, .13), (.010, .016, .06), 1.0), 'moon': ((.05, .10, .34), (.008, .018, .10), 1.0), 'dawn': ((1, .62, .38), (.16, .38, .86), 1.0)}
def light(mode, *places):
    for n in ('day', 'sunset', 'night', 'moon', 'dawn'): COL[n].hide_render = n != mode
    for n in ('farm', 'fence', 'coopin', 'slope', 'sea', 'peak'): COL[n].hide_render = n not in places
    a, b, s = SKY[mode]; CI[0].default_value = (*a, 1); CI[1].default_value = (*b, 1); BG.inputs['Strength'].default_value = s
def flash(t, times, at=(0, 0, 0), k=1):                             # lightning: a double blink of the whole sky
    f = max([max(1 - (t - T) / .10, .75 * (1 - abs(t - T - .20) / .10)) if -.001 <= t - T < .30 else 0 for T in times] + [0]); f = clamp(f); FLASH.data.energy = 4.2 * f * k; FLASH2.data.energy = 1.3 * f * k; a, b, s = SKY['night']; BG.inputs['Strength'].default_value = s * (1 + 4 * f); on = any(0 <= t - T < .26 for T in times); BOLT.scale = (1, 1, 1) if on else (0, 0, 0); BOLT.location = at; return f
def rain(t, c, w=5, h=8, slant=.35):                                # falling water around a place
    for o, x, y, q, v in RAIN: z = ((q - t * 1.9 * v) % 1); o.scale = (1, 1, 1); o.location = (c[0] + x * w - slant * (z - .5) * h, c[1] + y * 3, c[2] + (z - .5) * h); o.rotation_euler = (0, -math.atan(slant), 0)
def talk(t, a, b): return pulse(t, a, b, .10) * (.30 + .70 * (.5 - .5 * math.cos(t * 13.5))) if b > a else 0
def say(t, i, j=None): return max(talk(t, w['s'] - .03, w['e'] + .05) for w in VOICE['lines'][i]['words'][slice(*(j or (0, None)))])
def crumbs(t, T, pos, n0=0, n=12, sp=1.0, up=1.0, dur=.75, size=1):
    u = (t - T) / dur
    if 0 <= u < 1:
        for i in range(n): o = CRUMB[(n0 + i) % len(CRUMB)]; a = i * 2.4; v = sp * (.55 + .5 * ((i * 7) % 5) / 4); o.location = (pos[0] + math.cos(a) * v * u * 1.5, pos[1] + math.sin(a) * v * u - .25 * u, pos[2] + up * (1.1 + .5 * (i % 3)) * u - 2.6 * u * u); o.scale = ((.035 + .022 * (i % 3)) * size * (1 - .5 * u),) * 3
def hay(t, c, k=1, w=3.2, sp=1.0):                                    # straw carried round and up by the wind
    for i, o in enumerate(HAY): q = (i * .618 + t * .33 * sp) % 1; a = i * 2.4 + t * 2.6 * sp; r = w * (.35 + .65 * ((i * 7) % 11) / 11) * (.5 + .7 * q); o.location = (c[0] + math.cos(a) * r, c[1] + math.sin(a) * r * .6, c[2] + q * 5.5); o.rotation_euler = (t * 5 + i, i, t * 3 + i * 2); o.scale = (k * min(1, 6 * q),) * 3
def egg_at(p, rot=(0, 0, 0), s=1, cap=(0, 0, 0), caprot=(0, 0, 0)): EGG.location = p; EGG.rotation_euler = rot; EGG.scale = (s,) * 3; ETOP.location = cap; ETOP.rotation_euler = caprot; EWH.scale = (1, 1, 1) if cap[2] == 0 else (0, 0, 0); ETOP.hide_render = EBOT.hide_render = cap[2] == 0   # one skin at a time, two in the same place flicker
bump = lambda t, T, b=.35: pulse(t, T - .03, T + b, .05) if t > T - .04 else 0

def s_roll(t):           # 0. an egg rolls down the mountain
    light('day', 'slope'); u = t / W(0, 'ונחתה'); x = SX + lerp(-5.4, 5.6, .55 * u + .45 * u * u); b = abs(math.sin(u * 9.5)) ** .8 * (.18 + .35 * u); dist = (x - SX) / math.cos(SA); n = V((math.sin(SA), 0, math.cos(SA))); p = V((x, 0, sl(x))) + n * (.40 + b); egg_at(p, (0, dist / .44, .12 * math.sin(u * 7)))
    [crumbs(t, u_ * W(0, 'ונחתה'), (SX + lerp(-5.4, 5.6, .55 * u_ + .45 * u_ * u_), -.2, sl(SX + lerp(-5.4, 5.6, .55 * u_ + .45 * u_ * u_)) + .1), 14 * i, 9, .8, .8, .5) for i, u_ in enumerate((.33, .66, .97))]
    cx = lerp(x, SX, .12); rig_cam(t, 0, [(0, 0, (cx + .5, 0, sl(cx) + .55, 5.0, -.12, .16)), (.3, 2.4, (cx + .35, 0, sl(cx) + .35, 4.2, .06, .10))], shake=.0)
def s_land(t):           # 0b. and lands in a coop full of hens
    light('day', 'farm', 'coopin'); a = L[0] + W(0, 'ונחתה'); T = W(0, 'בתוך') + .02; T2 = T + .55; k = seg(t, T - .62, T); q = seg(t, T, T2); e = ease(seg(t, T2, T2 + .7)); r = .36 * math.exp(-3 * max(0, t - T2)) * math.sin((t - T2) * 14) if t > T2 else 0
    p = V((-2.2, -2.4, 4.0)).lerp(V((-.75, 1.0, .55)), k) if t < T else V((-.75, 1.0, .55)).lerp(V((NE.x, NE.y, .72)), ease(q)); p.z = (lerp(3.6, .55, k * k) if t < T else lerp(.55, .72, q) + 1.15 * 4 * q * (1 - q)); egg_at(p, (r * .6, r + (1 - q) * 4 * (k - 1) + (6.28 * (1 - ease(q)) if t >= T else 0), 0))
    d = max(bump(t, T), .7 * bump(t, T2)); sc = seg(t, T - .25, T + .1); crumbs(t, T, (-.75, .8, .25), 0, 16, 1.3, 1.1); crumbs(t, T2, (NE.x, NE.y - .4, .45), 16, 12, 1.0, .8)
    j = pulse(t, T - .1, T + .5, .15); pose_hen(H2, t, (-1.7, 1.5, .15 + .45 * j), yaw=.75, look=(-.6 * sc, .5 - .5 * sc), wing=(j, j), beak=.8 * j, brow=.8, scale=.86, lid=0); pose_hen(H3, t + 1, (1.95, 2.1, .15 + .35 * j), yaw=-.7, look=(.6 * sc, .3 - .4 * sc), wing=(.8 * j, .8 * j), beak=.7 * j, brow=.8, scale=.82); pose_hen(MOM, t, (-.35, 2.35, .15 + .2 * j), yaw=.35, look=(-.4 * e, -.3 * e), brow=.7, beak=.35 * e * (t < T2 + 1), scale=.95, head=(.12 * e, .3 * e, .12 * e))
    rig_cam(t, a, [(0, 0, (-.1, 1.0, 1.35, 5.2, -.05, .10)), (T - .1, 1.6, (.15, 1.2, 1.05, 4.2, .05, .10))], shake=.03 * d)
def s_sit(t):            # 1. mother hen asks nothing; she sits on it
    light('day', 'farm', 'coopin'); q = W(1, 'לא'); si = W(1, 'פשוט') + .1; hp = seg(t, si, si + .55); sit = ease(seg(t, si + .45, si + .8)); sh = pulse(t, q, q + .75, .2); egg_at((NE.x, NE.y, .72), (0, .06 * math.sin(t * 5) * (1 - sit), 0)); [setattr(o, 'location', (NE.x + x, NE.y - .32, .42)) or setattr(o, 'scale', (.15, .15, .19)) for o, x in zip(SMALL, (-.42, .42))]
    x = lerp(NE.x - 1.25, NE.x, ease(hp)); y = lerp(NE.y - .35, NE.y + .12, ease(hp)); z = lerp(.15, .80, ease(hp)) + .55 * math.sin(math.pi * hp); d = bump(t, si + .55)
    pose_hen(MOM, t, (x, y, z), yaw=lerp(.95, .12, ease(hp)), look=(lerp(-.45, 0, sit), lerp(-.55, .1, sit) + .5 * sh), wing=(max(.75 * sh, .55 * pulse(t, si, si + .7)), max(.75 * sh, .55 * pulse(t, si, si + .7))), lid=.12 + .45 * sit, low=.35 * sit, brow=.3, head=(.15 * (1 - hp), 0, lerp(.22 * math.sin((t - L[1]) * 2.2), .10 * math.sin(t * 2.6), sit)), sit=sit, squash=1.1 * d, beak=.1 * sit); crumbs(t, si + .5, (NE.x, NE.y - .5, .5), 0, 12, .9, .7)
    pose_hen(H2, t, (NE.x + 1.35, 2.55, .15), yaw=-.75, look=(.4, -.1), brow=.4, scale=.82)
    rig_cam(t, L[1], [(0, 0, (NE.x - .35, 1.4, 1.05, 3.4, -.06, .08)), (si - .1, 1.6, (NE.x, 1.5, 1.35, 3.0, .06, .06))], shake=.015 * d)
def s_hatch(t):          # 2. he hatches, and looks a little different; nobody says a word
    light('day', 'farm', 'coopin'); T = W(2, 'בקע') - .02; o = seg(t, T, T + .28); sd = W(2, 'שונה'); nb = W(2, 'אבל'); sh = math.sin(t * 34) * .05 * pulse(t, L[2] - .3, T + .02, .1); up = ease(seg(t, T, T + .45)); po = pulse(t, T, T + .5, .15); z = lerp(-.44, .36, up) + .10 * po
    egg_at((NE.x, NE.y - .1, .70), (0, sh, 0), 1, (0, .07 * up, lerp(.001, .80, up) + .26 * po) if o > 0 else (0, 0, 0), (-.20 * up, .08 * math.sin(t * 4) + .5 * po, 0))
    lk = -1 if nb < t < nb + .9 else 1; look = (.9 * ease(seg(t, T + .5, T + .9)) * (1 - ease(seg(t, sd - .1, sd + .3))) - .8 * ease(seg(t, sd - .1, sd + .3)) * (1 - ease(seg(t, nb + .4, nb + .8))), .1)
    pose_eaglet(ET, t, (NE.x, NE.y - .1, .30 + z - .08), look=look, brow=.6, beak=.75 * po + .3 * pulse(t, sd - .3, sd + .5), scarf=0, legs=0, grow=lerp(.74, 1, ease(seg(t, T + .06, T + .40))) if o > 0 else 0, head=(-.45 * look[0], 0, .08 * math.sin(t * 3)), blinks=t > T + .6, squash=-.6 * po)
    crumbs(t, T, (NE.x, NE.y - .3, .95), 0, 16, 1.0, 1.2, .8)
    for i, (x, y) in enumerate(((-1.02, -.55), (-.62, -.82), (1.0, -.62))): pose_chick(i, t, (NE.x + x, NE.y + y, .16), yaw=(.9, .5, -.9)[i], hop=abs(math.sin(t * 7 + i)) * pulse(t, T, T + .8), up=.6 * up, s=1.05)
    g = ease(seg(t, nb - .05, nb + .3)) * (1 - ease(seg(t, nb + .95, nb + 1.3))); w_ = ease(seg(t, nb + 1.0, nb + 1.35)); pose_hen(MOM, t, (NE.x - 1.5, 2.45, .15), yaw=.65 - .1 * w_, look=(-.5, -.35), brow=.5, lid=.12, beak=.12, scale=.98, head=(.12, 0, .1))
    pose_hen(H2, t, (NE.x + .15, 2.85, .3), yaw=.0, look=(-.9 * g + .8 * w_, .1 + .7 * w_), head=(.45 * g - .5 * w_, 0, 0), brow=.8 * g, scale=.84, lid=.1 + .15 * w_, beak=.25 * w_); pose_hen(H3, t + 2, (NE.x + 1.45, 2.65, .2), yaw=-.35, look=(.9 * g - .8 * w_, .1 + .7 * w_), head=(-.35 * g + .7 * w_, 0, 0), brow=.8 * g, scale=.84, lid=.1 + .15 * w_, beak=.25 * w_)
    rig_cam(t, L[2], [(0, 0, (NE.x, 1.4, .85, 2.7, .05, .10)), (T + .05, .8, (NE.x, 1.4, 1.10, 2.9, -.04, .07)), (nb - .15, .8, (NE.x + .05, 1.8, 1.35, 3.9, -.03, .06))], shake=.02 * po)
def s_learn(t):          # 3. he learns to peck, to dig, and to jump low
    light('day', 'farm', 'coopin'); a = W(3, 'לנקר'); b = W(3, 'לחפור'); c = W(3, 'ולקפוץ'); pk = max(0, math.sin((t - a) * 9.5)) * pulse(t, a - .1, b - .15, .1); dg = pulse(t, b - .1, c - .1, .12); jp = seg(t, c + .1, E[3] + .1); hop = abs(math.sin((t - c - .1) * 6.6)) * pulse(t, c + .08, E[3] + .35, .06)
    for i, o in enumerate(GRAIN): x = -1.5 + (i * .618 % 1) * 3.0; o.location = (x, -2.05 + .55 * (i * .37 % 1), .03); o.scale = (.034, .026, .02) if (i % 3 or t < a + .6) else (0, 0, 0); o.rotation_euler = (0, 0, i)
    pose_eaglet(ET, t, (0, -1.7, .015 + .30 * hop), yaw=lerp(.35, 0, seg(t, c - .2, c + .1)), pitch=.75 * pk + .22 * dg, look=(0, -.6 * (pk + dg) + .15), brow=-.35 * dg + .5 * hop, beak=.35 * hop, wing=(.55 * hop + .15 * dg, .55 * hop + .15 * dg), step=dg, dist=.42 * (t - b) * 2.4 if dg > 0 else 0, squash=.7 * max(0, 1 - hop * 4) * pulse(t, c + .2, E[3] + .3) - .4 * hop, lid=.05 + .12 * dg, grow=1.12)
    [crumbs(t, b + .02 + .16 * i, (.0, -1.35, .06), (9 * i) % 40, 8, 1.1, .9, .5) for i in range(5)]
    for i, (x, y) in enumerate(((-1.15, -1.75), (1.05, -1.95), (1.35, -1.1))): pose_chick(i, t, (x, y, .015), yaw=(.45, -.4, -.7)[i], peck=max(0, math.sin((t - a) * 9.5 + .5 * i)) * pulse(t, a - .1, b - .15, .1) + .4 * dg, hop=2.2 * abs(math.sin((t - c - .1) * 6.6 + .25 * i)) * pulse(t, c + .08, E[3] + .35, .06), s=1.25)
    pose_hen(MOM, t, (-1.35, .25, .0), yaw=.55, look=(-.2, -.3), brow=.4, lid=.2, beak=.15, head=(.1, .35 * pk, 0), scale=1.0); pose_hen(H2, t, (1.75, .55, 0), yaw=-.6, look=(.2, -.3), scale=.9, head=(0, .5 * max(0, math.sin(t * 6)) * (t < b), 0))
    rig_cam(t, L[3], [(0, 0, (0, -1.6, .75, 3.6, -.10, .13)), (b - .15, .6, (.0, -1.6, .72, 3.0, .08, .10)), (c - .1, .6, (.0, -1.6, .95, 3.8, .0, .08))], shake=.012 * hop)
SDIR = (bpy.data.objects[DL[0].name].rotation_euler.to_matrix() @ V((0, 0, 1))).normalized()   # towards the day's sun
def s_shadow(t):         # 4. a huge shadow crosses the yard
    light('day', 'farm', 'coopin'); DL[0].data.angle = .012; T = W(4, 'צל'); k = seg(t, W(4, 'עבר') - .5, E[4] + .5); x = lerp(-9.5, 8.5, k); tg = V((x, -1.9, 0)); pose_eagle(KING, t, tuple(tg + SDIR * 15), yaw=math.pi / 2, pitch=1.35, fly=1, wing=(1, 1), flap=(.10 + .05 * math.sin(t * 3),) * 2, bend=(.12, .12), fan=1, tuck=0)
    ov = pulse(t, W(4, 'עבר') + .1, E[4] + .3, .2); du = [ease(seg(x, px - 2.4, px - .8)) for px in (-1.8, 1.7, .2)]
    pose_hen(MOM, t, (-1.8, -1.0, 0), yaw=.3, look=(0, .9), brow=.8, squash=1.2 * du[0], wing=(.3 * du[0],) * 2, beak=.4 * du[0], head=(0, -.25 * du[0], 0)); pose_hen(H2, t, (1.7, -.6, 0), yaw=-.35, look=(.2, .8), brow=.8, squash=1.2 * du[1], wing=(.5 * du[1],) * 2, beak=.5 * du[1], scale=.92, head=(0, -.2, 0)); pose_hen(H3, t, (.35, .5, 0), yaw=0, look=(0, .8), brow=.8, squash=1.2 * du[2], beak=.5 * du[2], scale=.9)
    pose_eaglet(ET, t, (.05, -2.05, 0), yaw=.1, look=(.0, .15 + .4 * ov), brow=.5, head=(0, -.1 * ov, 0), grow=1.12, pitch=.35 * (1 - ov) * max(0, math.sin(t * 9)))
    for i, (x_, y_) in enumerate(((-.75, -2.2), (.85, -2.35), (1.2, -1.75))): pose_chick(i, t, (x_, y_, 0), yaw=(.3, -.3, -.6)[i], up=ov, s=1.2)
    rig_cam(t, L[4], [(0, 0, (0, -1.4, .75, 5.8, -.10, .52)), (L[4], 2.8, (0, -1.4, .8, 5.0, .06, .44))], fstop=9)
def s_look(t):           # 5. he raises his head
    light('day', 'farm', 'coopin'); u = ease(seg(t, W(5, 'הרים') - .1, W(5, 'הרים') + .65)); hide(KING)
    pose_eaglet(ET, t, (.05, -2.05, 0), yaw=.12, look=(0, lerp(-.3, .95, u)), brow=.3 + .6 * u, lid=0, beak=.35 * u, head=(.05, -.42 * u, .05), grow=1.12, wing=(.1 * u, .1 * u)); pose_hen(MOM, t, (-1.6, -.5, 0), yaw=.4, look=(0, .8), brow=.7, head=(0, -.2, 0)); pose_chick(1, t, (.95, -1.7, 0), yaw=-.4, up=1, s=1.2)
    rig_cam(t, L[5], [(0, 0, (.02, -2.05, .75, 2.2, .10, .02)), (L[5], 1.6, (.02, -2.05, .90, 1.75, -.02, .0))])
def s_king(t):           # 5b. and sees an eagle among the clouds
    light('day'); a = W(5, 'וראה'); k = (t - a) / (E[5] - a + .5); f = math.sin((t - a) * 2.6); pose_eagle(KING, t, (lerp(-2.2, 1.6, k), lerp(6.5, .5, k), KZ), yaw=.42 - .15 * k, pitch=1.32, fly=1, roll=.22 * math.sin(k * 2.2), wing=(1, 1), flap=(.12 + .20 * f,) * 2, bend=(.10 - .22 * math.cos((t - a) * 2.6),) * 2, fan=1, look=(0, -.2), head=(0, .15, 0), brow=-.5)
    rig_cam(t, a, [(0, 0, (0, 3.2, KZ, 15.5, .10, -1.0)), (a, 2.5, (0, 2.4, KZ, 12.8, -.06, -.92))], fstop=16)
def s_wow(t):            # 6. wow, he whispers; who is that?
    light('day', 'farm', 'coopin'); q = W(6, 'מי'); w = pulse(t, L[6] - .05, W(6, 'וואו', end=True) + .15, .1); tr = ease(seg(t, q - .25, q + .1)); m_ = max(.85 * w, .7 * say(t, 6, (3, None)))
    pose_eaglet(ET, t, (.05, -2.05, .05 * abs(math.sin((t - q) * 9)) * tr), yaw=.12 - .55 * tr, look=(.45 * tr, lerp(.95, .45, tr)), brow=.95, lid=0, beak=m_, head=(-.25 * tr, lerp(-.42, -.15, tr), .10 * tr), grow=1.12, wing=(.15 + .35 * tr, .15 + .2 * tr)); pose_hen(MOM, t, (-1.75, -1.35, 0), yaw=.75, look=(-.5, -.2 + .2 * (1 - tr)), brow=.5, head=(.1, .15 * tr, 0))
    rig_cam(t, L[6], [(0, 0, (.02, -2.05, .82, 1.75, -.06, .0)), (q - .3, .8, (-.55, -1.9, .95, 2.9, -.02, .04))])
def s_tell(t):           # 7-8. that is an eagle, the king of the sky; we are not like that; and he believed her
    light('day', 'farm', 'coopin'); kg = pulse(t, W(7, 'מלך') - .2, E[7] + .15, .2); no = pulse(t, W(8, 'לא') - .1, W(8, 'כאלה', end=True) + .15, .12); us = pulse(t, W(8, 'אנחנו', n=1) - .1, W(8, 'תרנגולות', end=True) + .1, .15); be = ease(seg(t, W(8, 'והוא') - .1, W(8, 'והוא') + .5)); bk = max(say(t, 7), say(t, 8, (0, 5)))
    pose_hen(MOM, t, (-.95, -1.75, 0), yaw=.62 - .25 * us, look=(-.35 * (1 - kg), -.35 * (1 - kg) + .9 * kg), lid=.12 + .1 * us, brow=.4 + .2 * no, beak=.85 * bk, wing=(.35 * us, 1.55 * kg + .5 * us), head=(.12 + .28 * math.sin((t - L[8]) * 11) * no, -.12 * kg, 0))
    pose_eaglet(ET, t, (.62, -2.0, 0), yaw=-.62 + .35 * be, look=(.45 * (1 - be), .55 * (1 - be) + .25 * kg - .75 * be), brow=.9 * (1 - be), sad=.9 * be, lid=.0 + .30 * be, low=.1 * be, beak=.2 * kg, wing=(.25 * kg, .25 * kg), head=(-.25 * (1 - be), -.22 * (1 - be) + .22 * be + .10 * math.sin((t - W(8, 'האמין')) * 9) * pulse(t, W(8, 'האמין'), E[8] + .1), 0), grow=1.12, squash=.35 * be)
    for i, (x_, y_) in enumerate(((-1.55, -.85), (1.55, -1.35), (1.25, -.75))): pose_chick(i, t, (x_, y_, 0), yaw=(.5, -.6, -.4)[i], up=kg, hop=.8 * abs(math.sin(t * 8 + i)) * us, s=1.2)
    rig_cam(t, L[7], [(0, 0, (-.15, -1.9, 1.0, 3.3, .08, .04)), (L[8] - .2, 1.2, (-.10, -1.9, .95, 2.9, -.04, .04)), (W(8, 'והוא') - .15, 1.1, (.50, -2.0, .75, 1.9, -.10, .03))])
def s_years(t):          # 9. for years he looked up and dreamed; he never tried
    light('sunset', 'farm', 'fence'); a = L[9]; g = W(9, 'הסתכל') - .05; dr = W(9, 'וחלם'); nv = W(9, 'ואף'); big = t >= g; q = seg(t, a - .15, dr); SUNS.location = (lerp(14, 54, q), 170, lerp(20, 16, q) + 30 * math.sin(math.pi * q)); CE.location = (lerp(33, 38, seg(t, a, E[9] + 1)), 150, 41); CE.scale = (CEK * ease(seg(t, g, dr + .2)),) * 3
    op = pulse(t, nv - .15, E[9] + .1, .45); dn = ease(seg(t, E[9] - .35, E[9] + .2))
    if big: k = [clamp(lerp(.62, 1, eout(seg(t, g, g + .45))) + .06 * math.sin((t - g) * 12) * math.exp(-5 * (t - g)))][0]; pose_eagle(HERO, t, (.0, FY - .02, FZ), yaw=2.15, pitch=.10, look=(-.2, .55 * (1 - dn) - .5 * dn), head=(-.55 * op, -.30 * (1 - dn) + .30 * dn, .06), wing=(0, .30 * op), brow=.4, sad=.6 + .4 * dn, lid=.12 + .25 * dn, hunch=.5 + .5 * dn, grow=.80 * k, wind=.25)
    else: pose_eaglet(ET, t, (.0, FY - .02, FZ), yaw=2.15, look=(-.2, .8), head=(-.1, -.35, 0), grow=1.2)
    pose_hen(MOM, t, (-1.45, FY - .02, FZ), yaw=math.pi - .2, look=(0, -.1), lid=.5, head=(.2, 0, 0), scale=.92); pose_hen(H2, t + 1, (1.40, FY - .02, FZ), yaw=math.pi + .25, look=(0, -.1), lid=.45, scale=.86, head=(-.2, 0, 0)); [pose_chick(i, t, (x_, FY - .4, 0), yaw=.3 * i) for i, x_ in enumerate((-.7, .75))]
    rig_cam(t, a, [(0, 0, (.0, FY, 1.95, 4.6, -.20, -.11)), (a, 3.8, (.05, FY, 2.0, 4.0, -.27, -.13))], fstop=11)
def s_storm(t):          # 10. a great storm tears the roof off
    light('night', 'farm', 'coopin'); T = W(10, 'העיפה') + .05; rt = pulse(t, L[10] + .6, T + .1, .4); k = max(0, t - T); f = flash(t, (L[10] - .05, W(10, 'סופה') + .05, T + .02), (-7, 120, 20)); rain(t, (0, -1.5, 2.8), 4.6, 8.5, .55); hay(t, (0, .8, .4), seg(t, T - .1, T + .3), 3.0, 1.4)
    ROOF.location = (.0 + .02 * math.sin(t * 53) * rt + 1.4 * k + 2.6 * k * k, 1.7 + .9 * k * k, 2.62 + .07 * abs(math.sin(t * 31)) * rt + 3.4 * k + .8 * k * k); ROOF.rotation_euler = (.35 * k, .02 * math.sin(t * 37) * rt + 1.1 * k + .5 * k * k, .5 * k)
    for i, o in enumerate(PLANK):
        u = t - T - .05 * i
        if 0 < u < 2.2: o.scale = (.36, 1.1, .06); o.location = (-1.5 + .7 * i + 2.5 * u, .4 + .3 * i, 2.7 + (2.6 + .5 * (i % 3)) * u - .9 * u * u); o.rotation_euler = (4 * u + i, 5 * u, 3 * u)
    sc = seg(t, T, T + .3); cold = math.sin(t * 40) * .012
    pose_hen(MOM, t, (-1.25 + cold, 2.0, .15), yaw=.35, look=(-.1, .3 + .6 * sc), brow=.9, beak=.5 * sc, squash=.5, wing=(.2, .5), head=(0, -.2 * sc, 0), scale=.95); pose_hen(H2, t + 1, (1.45 - cold, 2.1, .15), yaw=-.4, look=(.1, .3 + .6 * sc), brow=.9, beak=.6 * sc, squash=.6, scale=.86); pose_hen(H3, t + 2, (-2.05, 2.5, .15), yaw=.5, look=(0, .7 * sc), brow=.9, beak=.5 * sc, squash=.7, scale=.84)
    pose_eagle(HERO, t, (.15, 1.55, .15), yaw=.05, look=(0, .2 + .7 * sc), head=(0, -.25 * sc, 0), brow=.6, sad=.8, beak=.35 * sc, hunch=1, lid=.05, wind=.6, grow=.80)
    rig_cam(t, L[10], [(0, 0, (0, .8, 1.75, 6.0, -.12, .06)), (T - .4, 1.3, (.1, .8, 2.45, 6.6, .02, .04))], shake=.02 * rt + .03 * pulse(t, T, T + .5) + .01, fstop=8)
def s_lift(t):           # 11. the wind lifts him, and he opens his wings
    light('night', 'farm', 'coopin'); ROOF.scale = (0, 0, 0); a = W(11, 'הרימה') - .12; op = W(11, 'פתח') - .05; z = .15 + path(t, [(0, 0, 1), (a, 3.4, 2.4), (op + .4, 5.2, 1.6)]); up = ease(seg(t, a, a + .5)); fl = math.sin(t * 15); o = .42 * ease(seg(t, op, op + .9)); f = flash(t, (L[11] + .05, op - .1), (8, 120, 18)); rain(t, (0, -1.0, z + 1.4), 4.4, 8.5, .45); hay(t, (0, 1.2, max(.2, z - 1.6)), 1, 2.2, 1.7)
    pose_eagle(HERO, t, (.1 + .18 * math.sin(t * 3) * up, 1.0, z), yaw=.10 + .25 * math.sin(t * 2.1) * up, pitch=.15 + .15 * up, roll=.20 * math.sin(t * 4.3) * up, look=(0, -.8 * up * (1 - seg(t, op, op + .3)) + .2), head=(0, .15 * up * (1 - seg(t, op, op + .3)), 0), brow=.7, sad=.9 * (1 - seg(t, op, op + .5)), beak=.75 * up * (1 - .5 * seg(t, op, op + .4)), wing=(o + .06 * up * (1 + fl), o + .06 * up * (1 - fl)), flap=(.2 * fl * up * (1 - o), -.2 * fl * up * (1 - o)), step=up * 1.2, dist=t * 2.2, lid=0, wind=1, hunch=1 - up, grow=.80, blinks=False)
    pose_hen(MOM, t, (-1.35, 2.0, .15), yaw=.45, look=(-.3, .9), brow=.95, beak=.7, head=(0, -.4, 0), wing=(.2, .9), scale=.95); pose_hen(H2, t, (1.5, 2.1, .15), yaw=-.5, look=(.3, .9), brow=.9, beak=.7, head=(0, -.35, 0), scale=.86); pose_hen(H3, t, (-2.1, 2.5, .15), yaw=.5, look=(0, .9), brow=.9, beak=.6, scale=.84)
    rig_cam(t, L[11], [(0, 0, (.05, 1.0, 1.25 + (z - .15) * .92, 4.4, -.08, .02)), (a, 1.6, (.05, 1.0, 1.35 + (z - .15) * .98, 3.9, .06, -.05))], shake=.022, fstop=6)
SKYZ = 40.0
def s_wings(t):          # 11b. for the first time, all the way; and they were huge
    light('night'); a = W(11, 'בפעם') - .15; en = W(11, 'הסוף') + .15; hg = W(11, 'והן') - .1; k = lerp(.42, 1, ease(seg(t, a + .1, en))); s_ = ease(seg(t, hg, hg + .9)); bt = math.sin((t - en) * 3.2) * seg(t, en, en + .4); f = flash(t, (a - .02, en - .05, W(11, 'ענקיות') + .05), (9.5, 60, SKYZ - 10), 1.2); rain(t, (0, -2, SKYZ + .6), lerp(4, 7, s_), lerp(9, 17, s_), .40)
    pose_eagle(HERO, t, (.0, 0, SKYZ - .6 + .10 * math.sin(t * 2)), yaw=.05, pitch=lerp(.28, .42, s_), look=(.75 * pulse(t, a + .2, en - .2, .25) - .75 * pulse(t, en - .15, hg + .4, .25), .15), head=(-.5 * pulse(t, a + .2, en - .2, .3) + .5 * pulse(t, en - .15, hg + .4, .3), -.05, 0), brow=lerp(.9, -.15, s_), beak=.35 + .35 * s_, wing=(k, k), flap=(-.10 + .16 * bt,) * 2, bend=(-.10 + .14 * bt,) * 2, rise=(.16 * s_ + .10 * bt,) * 2, sweep=.10 * s_, lid=0, wind=1, fan=.7, step=0, fly=.45, tuck=.3, blinks=False)
    rig_cam(t, a, [(0, 0, (0, 0, SKYZ + .75, 4.0, .10, .0)), (a, 1.9, (0, 0, SKYZ + .75, 5.2, -.04, -.03)), (hg - .1, 1.2, (0, 0, SKYZ + .85, 9.2, .0, -.08))], shake=.012, fstop=9)
def s_glide(t):          # 12. he did not learn to fly that night; he only found out that he always knew
    light('moon', 'sea'); a = L[12]; nw = W(12, 'תמיד') - .2; x = CX + (t - a) * .5 - 1.0; f = math.sin((t - a) * 2.1); s_ = ease(seg(t, nw, nw + .8))
    pose_eagle(HERO, t, (x, 0, 2.9 + .15 * f), yaw=.95, pitch=1.24, fly=1, roll=-.10 + .14 * math.sin((t - a) * 1.1), wing=(1, 1), flap=(.10 + .22 * f,) * 2, bend=(.06 - .18 * math.cos((t - a) * 2.1),) * 2, fan=.8, look=(.35 * s_, -.1), head=(-.45 * s_, .05, -.04), brow=.25, lid=.05 + .22 * s_, low=.25 * s_, beak=.28 + .15 * s_, wind=1)
    rig_cam(t, a, [(0, 0, (x + .1, 0, 3.4, 7.4, -.30, .07)), (a, 2.0, (x + .1, 0, 3.4, 5.6, -.10, .05)), (nw - .1, 1.4, (x + .55, -.4, 3.75, 2.9, .22, .03))], fstop=8)
def s_told(t):           # 13. maybe somebody told you too: we are not like that
    light('sunset', 'farm', 'coopin'); SUNS.location = (24, 150, 40); CE.scale = (0, 0, 0); no = pulse(t, W(13, 'לא') - .1, E[13] + .1, .12); dn = ease(seg(t, W(13, 'לא'), W(13, 'לא') + .5)); bk = say(t, 13, (4, None))
    pose_hen(MOM, t, (-.55, -2.1, 0), yaw=.35, look=(-.45, -.3), lid=.25, brow=.5, beak=.8 * bk, wing=(.1, .75), head=(.18 + .25 * math.sin((t - L[13]) * 11) * no, 0, 0)); pose_eaglet(ET, t, (.52, -2.2, 0), yaw=-.15, look=(0, .8 * (1 - dn) - .6 * dn), brow=.7 * (1 - dn), sad=.9 * dn, lid=.28 * dn, head=(-.05, -.28 * (1 - dn) + .2 * dn, 0), grow=1.12, squash=.3 * dn)
    rig_cam(t, L[13], [(0, 0, (0, -2.6, .95, 3.4, -.10, .02)), (L[13], 2.6, (.05, -2.4, .95, 2.8, .05, .03))], fstop=5)
def s_proud(t):          # 14. they did not lie; they just did not know who you are
    light('dawn', 'farm', 'coopin'); ROOF.scale = (0, 0, 0); a = L[14] - .15; kn = W(14, 'פשוט'); k = seg(t, a, E[14] + .3); hide(ET); fz = lerp(3.6, 1.35, seg(t, a - .2, E[14] + .2)); FEA[0].scale = (1, 1, 1); lay(FEA[0], (.45 + .45 * math.sin(t * 2.6), -.25, fz), (math.cos(t * 2.6), .25, .3 * math.sin(t * 2.6)), (0, -.8, .8), .22, .80)
    u = ease(seg(t, kn - .1, kn + .5)); pose_hen(MOM, t, (-.55, .95, .15), yaw=.12, look=(-.1, .9), brow=.8, lid=.05 + .15 * u, low=.35 * u, beak=.45 * (1 - u) + .2 * u, wing=(.0, 1.3 * u + .15 * math.sin(t * 9) * u), head=(.05, -.38, .06), tear=u); pose_hen(H2, t, (1.35, 1.5, .15), yaw=-.25, look=(0, .9), brow=.9, beak=.5, head=(0, -.35, 0), scale=.88); pose_hen(H3, t, (-1.9, 1.7, .15), yaw=.3, look=(0, .9), brow=.9, beak=.45, head=(0, -.35, 0), scale=.86); [pose_chick(i, t, (x_, .05, .16), yaw=y_, up=1, hop=abs(math.sin(t * 8 + i)), s=1.2) for i, (x_, y_) in enumerate(((.45, 0), (.95, -.2), (-1.35, .2)))]
    rig_cam(t, a, [(0, 0, (0, 1.0, 1.35, 5.0, .10, .20)), (a, 2.9, (-.15, 1.0, 1.40, 3.9, -.04, .10))], fstop=6)
def s_high(t):           # 15. do not let a coop decide how high you fly
    light('dawn', 'farm', 'coopin'); ROOF.scale = (0, 0, 0); a = L[15] - .15; k = (t - a) / (E[15] + .4 - a); hi = ease(seg(t, W(15, 'גבוה') - .5, E[15] + .5)); f = math.sin((t - a) * 3.0); p = V((lerp(-3.0, .4, k), lerp(-6.5, 4.0, k), 24 + 8 * k + 20 * hi))
    pose_eagle(HERO, t, tuple(p), yaw=math.pi - .28, pitch=1.30 - .25 * hi, fly=1, roll=.18 * math.sin(k * 3), wing=(1, 1), flap=(.08 + .24 * f,) * 2, bend=(.08 - .24 * math.cos((t - a) * 3.0),) * 2, fan=1, wind=1, head=(0, -.1, 0))
    rig_cam(t, a, [(0, 0, (p.x, p.y, p.z, 7.2, .15, 1.12)), (a + .5, 2.4, (p.x, p.y, p.z + .9, 8.2, -.12, .02))], fstop=18, sh=-.02)
def s_end(t):            # 16. follow for more stories
    light('dawn', 'peak'); a = L[16] - .15; w = math.sin(t * 7.5); gr = pulse(t, a + .25, END + 1, .35); T = a + .30; k = seg(t, a - .5, T); d = bump(t, T, .4)
    pose_eagle(HERO, t, (PX, -.05, .90 + .5 * (1 - ease(k))), yaw=.10, pitch=.10, wing=(1 - ease(seg(t, T, T + .45)), max(1 - ease(seg(t, T, T + .35)), 1.0 * gr)), flap=(0, -.35 * gr), rise=(0, (.75 + .26 * w) * gr), look=(0, .05), head=(.06, 0, .07 * math.sin(t * 2.4)), brow=.35, lid=.06, low=.35, beak=.45 + .12 * w, squash=.8 * d, wind=.7)
    rig_cam(t, a, [(0, 0, (PX + .1, 0, 1.95, 5.6, .06, .03)), (a, 1.7, (PX + .1, 0, 2.0, 4.1, -.05, .02))], fstop=6)
CUTS = [0, W(0, 'ונחתה') + .10, L[1], L[2], L[3], L[4], L[5], W(5, 'וראה') + .10, L[6], L[7], L[9], L[10], L[11], W(11, 'בפעם') + .05, L[12], L[13], L[14], L[15], L[16]]
SCN = [s_roll, s_land, s_sit, s_hatch, s_learn, s_shadow, s_look, s_king, s_wow, s_tell, s_years, s_storm, s_lift, s_wings, s_glide, s_told, s_proud, s_high, s_end]
CUTS = [round((c - .15 if c else c) * FPS) / FPS for c in CUTS]          # straight cuts, no fades
def scene_at(t): return max(i for i, c in enumerate(CUTS) if c <= t + 1e-6)
def pose(t, scene=None):
    for o in CRUMB + GRAIN + HAY + PLANK + SMALL + FEA + [r[0] for r in RAIN] + [EGG] + [c[0] for c in CH]: o.scale = (0, 0, 0)
    ROOF.scale = (1, 1, 1); ROOF.location = (0, 1.7, 2.62); ROOF.rotation_euler = (0, 0, 0); CE.scale = (0, 0, 0); BOLT.scale = (0, 0, 0); DL[0].data.angle = .06; FLASH.data.energy = FLASH2.data.energy = 0; [hide(c) for c in ALL]; SCN[scene_at(t) if scene is None else scene](t)

S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = SAMPLES; S.cycles.use_denoising = True; S.cycles.max_bounces = 4; S.cycles.diffuse_bounces = 2; S.cycles.glossy_bounces = 2; S.cycles.transmission_bounces = 2; S.render.use_persistent_data = True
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
