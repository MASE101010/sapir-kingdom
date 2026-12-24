"""9007, the donkey in the well: the film in Blender (Cycles), every frame a function of the time (same flags as story9005.py).
Times come from explainers/dubs/9007.voice.json."""
import bpy, sys, math, random, json, os
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rig, donkey
from rig import M, ball, cone, cyl, box, torus, empty, tube, add, mats
from crab import hide, smooth
from donkey import make_donkey, pose_donkey, make_bear, pose_bear
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
arg = lambda k, d: A[A.index('--' + k) + 1] if '--' + k in A else d
OUT = arg('out', 'out/b9007'); SAMPLES = int(arg('samples', 32)); PCT = int(arg('pct', 75)); FPS = 24
VOICE = json.load(open(os.path.join(HERE, '..', 'dubs', '9007.voice.json'))); L = [l['start'] for l in VOICE['lines']]; E = [l['end'] for l in VOICE['lines']]; END = VOICE['duration'] + .8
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
for n in ('back', 'front', 'day', 'sunset', 'chars'):
    c = bpy.data.collections.new(n); S.collection.children.link(c); COL[n] = c
def use(n): rig.CUR[0] = COL[n]
def area(loc, energy, size, color, target):
    bpy.ops.object.light_add(type='AREA', location=loc); l = bpy.context.object; l.data.energy = energy; l.data.size = size; l.data.color = color; l.rotation_euler = (V(target) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); return add(l)
def sun(rot, energy, color, angle=.06):
    bpy.ops.object.light_add(type='SUN'); l = bpy.context.object; l.data.energy = energy; l.data.color = color; l.data.angle = angle; l.rotation_euler = [math.radians(a) for a in rot]; return add(l)
mats(); GRASS = M('grass', (110, 190, 74), .95, sheen=.3); SOIL = M('soil', (150, 98, 60), .97); SOIL2 = M('soil2', (118, 74, 46), .97); DIRT = M('dirt', (134, 86, 52), .97); DIRT2 = M('dirt2', (164, 110, 68), .97); STN = [M('st%d' % i, c, .85) for i, c in enumerate(((150, 134, 118), (128, 114, 102), (170, 152, 132)))]; MORT = M('mort', (84, 72, 64), .95)
WOOD = M('wood', (184, 122, 70), .75); BARN = M('barn', (206, 58, 52), .7); ROOF = M('roof', (112, 70, 62), .8); WHT = M('wht', (250, 246, 238), .7); LEAF = M('leafg', (74, 160, 70), .85, sheen=.4); LEAF2 = M('leafg2', (112, 190, 82), .85, sheen=.4); PATH = M('path', (222, 184, 126), .95); HILL = M('hill', (126, 196, 96), .95); HILL2 = M('hill2', (152, 210, 120), .95)
CLOUD = M('cloud', (255, 255, 255), .9, emit=.5); SUNM = M('sunm', (255, 236, 170), .5, emit=7); FLO = [M('fl%d' % i, c, .7) for i, c in enumerate(((255, 214, 64), (255, 122, 150), (250, 250, 255)))]; BAD = M('bad', (222, 44, 56), .4, sss=.2, emit=.12); INK = M('ink', (40, 34, 52), .5); BADW = M('badw', (255, 255, 255), .5, emit=.3); WORM = M('worm', (244, 150, 150), .6, sss=.3)
def noise_bump(m, scale, strength):
    nt = m.node_tree; b = nt.nodes['Principled BSDF']; n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 4; bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = strength; nt.links.new(n.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
for m_, s_, k_ in ((SOIL, 7, .5), (DIRT, 9, .6), (DIRT2, 9, .5), (GRASS, 16, .35), (PATH, 12, .2)): noise_bump(m_, s_, k_)

# ------------------------------------------------------------------ the well, cut open like an ant farm; the farm above it
H, R, RO, RIM = 6.2, 1.75, 2.12, .72                                # ground level (the well's floor is 0), inner and outer radius, height of the rim
use('back')
for s in (-1, 1): box((s * (RO + 5.88), 2.02, H / 2 - 1.05), (12, 4, H + 2), SOIL, bevel=0)
box((0, .6, -5.06), (30, 5.4, 10), SOIL, bevel=0); box((0, 3.4, H / 2 - .06), (2 * RO + .2, 1.2, H), SOIL2, bevel=0); cyl((0, 0, -.12), R + .05, .26, STN[1], v=64)
for i in range(46):                                                # stones, roots and worms in the cut earth
    s = random.choice((-1, 1)); x = s * random.uniform(RO + .3, 6.5); z = random.uniform(.3, H - .5); k = random.uniform(.07, .22); ball((x, -.0, z), (k * 1.3, .07, k), STN[i % 3] if i % 2 else SOIL2, rot=(0, random.uniform(-.6, .6), 0), seg=18)
for x, z in ((-2.9, 3.6), (2.8, 1.7), (3.0, 4.6)): tube([(x + .1 * k, -.03, z + .1 * math.sin(k * 1.6)) for k in range(6)], .045, WORM)
[ball((random.uniform(-5, 5), -2.1, random.uniform(-3.2, -.5)), (random.uniform(.08, .24), .07, random.uniform(.06, .16)), STN[i % 3] if i % 2 else SOIL2, seg=18) for i in range(26)]
for x in (-3.2, 2.9, -2.6): tube([(x, -.02, H), (x + .1, -.03, H - .5), (x - .12, -.03, H - .9), (x + .05, -.02, H - 1.3)], .035, WOOD)
def ring(z0, z1, a0, a1, r0, r1, n, flat=False):                    # courses of rounded stones
    rows = max(1, round((z1 - z0) / .42)); hh = (z1 - z0) / rows
    for j in range(rows):
        for i in range(n):
            a = a0 + (a1 - a0) * (i + .5 + (.5 if j % 2 else 0)) / n
            if a > a1: continue
            rm = (r0 + r1) / 2; w = (a1 - a0) / n * rm * .94; box((math.cos(a) * rm, math.sin(a) * rm, z0 + hh * (j + .5)), ((r1 - r0) * random.uniform(.92, 1.06), w, hh * .93), STN[random.randrange(3)], rot=(0, 0, a), bevel=.16)
def arc_wall(a0, a1, r0, r1, z0, z1, mat, n=48):
    vs, fs = [], []
    for i in range(n + 1): a = lerp(a0, a1, i / n); c, s = math.cos(a), math.sin(a); vs += [(c * r0, s * r0, z0), (c * r1, s * r1, z0), (c * r1, s * r1, z1), (c * r0, s * r0, z1)]
    for i in range(n):
        for j in range(4): fs.append((i * 4 + j, (i + 1) * 4 + j, (i + 1) * 4 + (j + 1) % 4, i * 4 + (j + 1) % 4))
    fs += [(0, 1, 2, 3), (n * 4 + 3, n * 4 + 2, n * 4 + 1, n * 4)]
    me = bpy.data.meshes.new('arc'); me.from_pydata(vs, [], fs); me.update(); o = bpy.data.objects.new('arc', me); S.collection.objects.link(o); o.data.materials.append(mat); return add(o)
arc_wall(0, math.pi, R + .05, RO - .03, 0, H + RIM - .04, MORT); ring(0, H, 0, math.pi, R, RO, 11); [box((s_ * (R + RO) / 2, -.01, .207 + .4133 * j), (RO - R + .02, .16, .385), STN[random.randrange(3)], bevel=.14) for s_ in (-1, 1) for j in range(15)]; ring(H, H + RIM, 0, math.pi, R - .04, RO + .08, 11)
def sector(a0, a1, r0, r1, z, mat, n=64): arc_wall(a0, a1, r0, r1, z - .3, z, mat, n)
sector(0, math.pi, RO - .05, 70, H, GRASS)
def tuft(x, y, z=H): e = empty((x, y, z)); [cone((math.cos(a) * .05, math.sin(a) * .05, .1), .03, .24, LEAF2, e, rot=(math.sin(a) * .35, math.cos(a) * .35, 0), v=6) for a in (0, 2.1, 4.2)]
def flower(x, y, m, z=H): cyl((x, y, z + .14), .015, .28, LEAF, v=8); [ball((x + math.cos(a) * .06, y - .02, z + .3 + math.sin(a) * .06), (.045, .025, .045), m, seg=10) for a in [k * math.tau / 5 for k in range(5)]]; ball((x, y - .04, z + .3), .035, FLO[0] if m != FLO[0] else FLO[1], seg=10)
for i in range(60):
    x, y = random.uniform(-9, 9), random.uniform(.6, 14)
    if math.hypot(x, y) > RO + .4: tuft(x, y) if i % 3 else flower(x, y, FLO[i % 3 if i % 2 else 1])
bx, by = -6.5, 19; box((bx, by, H + 2), (5.4, 4, 4), BARN, bevel=.05); [box((bx + s * 1.62, by, H + 4.55), (3.9, 4.6, .22), ROOF, rot=(0, s * .62, 0), bevel=.04) for s in (-1, 1)]; box((bx, by - 2.03, H + 1.3), (2.0, .1, 2.6), WHT, bevel=.03); box((bx, by - 2.06, H + 1.3), (1.75, .1, 2.35), BARN, bevel=.03); [box((bx, by - 2.12, H + 1.3), (.14, .06, 2.85), WHT, rot=(0, s * .63, 0), bevel=.02) for s in (-1, 1)]; ball((bx, by - 2.02, H + 4.1), (.5, .1, .5), WHT, seg=28)
cone((bx, by - 1.95, H + 4.6), 2.5, 1.5, BARN, v=4, rot=(0, 0, math.pi / 4), scale=(1.05, .6, 1))
for i in range(15): x = -9 + i * 1.3; box((x, 10.5, H + .55), (.16, .12, 1.1), WHT, bevel=.03)
for z in (.4, .8): box((0.1, 10.45, H + z), (19, .08, .13), WHT, bevel=.02)
for x, y, s in ((4.6, 15, 1.2), (9.5, 18, 1.5), (-13, 17, 1.4), (13.5, 24, 1.8), (1.0, 26, 1.5)): cyl((x, y, H + .9 * s), .22 * s, 1.9 * s, WOOD); [ball((x + dx * s, y + dy, H + (2.5 + dz) * s), r * s, LEAF if k % 2 else LEAF2, seg=28) for k, (dx, dy, dz, r) in enumerate(((0, 0, .3, 1.0), (-.7, 0, -.1, .7), (.7, -.1, -.05, .75), (.1, -.4, .8, .7)))]
for x, y, r, m_ in ((-22, 62, 24, HILL), (20, 66, 27, HILL2), (52, 64, 22, HILL), (-56, 66, 26, HILL2)): ball((x, y, H - r * .62), r, m_, seg=48)
pth = tube([(3.38, 0, 0), (3.7, 2.5, 0), (3.2, 6, 0), (4.0, 10, 0), (2.6, 16, 0), (3.5, 30, 0)], .75, PATH); pth.location = (0, 0, H); pth.scale = (1, 1, .03)
use('front'); pth = tube([(.4, -20, 0), (1.0, -16, 0), (2.4, -8, 0), (3.05, -4, 0), (3.22, -1.6, 0), (3.4, .15, 0)], .75, PATH); pth.location = (0, 0, H); pth.scale = (1, 1, .03); [box((s_ * (RO + 6.02), 0, H - .021), (12, .6, .03), GRASS, bevel=0) for s_ in (-1, 1)]; sector(math.pi, math.tau, RO - .05, 70, H, GRASS); arc_wall(math.pi, math.tau, R + .05, RO - .03, H - 1.2, H + RIM - .04, MORT); ring(H - .8, H + RIM, math.pi, math.tau, R - .04, RO + .08, 11)
for i in range(22):
    x, y = random.uniform(-5, 5.5), random.uniform(-3.4, -.6)
    if math.hypot(x, y) > RO + .4 and not (1.9 < x < 4.6): tuft(x, y) if i % 3 else flower(x, y, FLO[i % 3 if i % 2 else 2])
use('day'); ball((24, 150, H + 50), 6, SUNM); DL = [sun((46, 6, 28), 4.2, (1, .93, .8)), area((-3, -8.5, H + 3.5), 620, 5, (1, .95, .9), (0, 0, H)), area((2.6, -6.5, 3.2), 330, 4, (1, .93, .84), (0, 0, 1.6)), area((0, .2, H + 3.6), 260, 2.2, (1, .97, .9), (0, 0, 0)), sun((62, 0, -36), .8, (.8, .9, 1))]
for x, z, s in ((-30, 26, 1.3), (22, 33, 1.4), (50, 24, 1.1), (-62, 38, 1.4)):
    for dx, dz, r in ((-4, 0, 3), (0, 1.4, 4.2), (4.4, .2, 3.2), (7.4, -.6, 2)): ball((x + dx * s, 150, H + z + dz * s), (r * s * 1.25, r * s * .8, r * s * .8), CLOUD, seg=24)
use('sunset'); ball((9, 150, H + 21), 10, M('sun2', (255, 206, 124), .5, emit=6)); SL = [sun((66, 0, 158), 1.7, (1, .68, .44)), area((-3.5, -9.5, H + 2.5), 1150, 6, (1, .85, .72), (0, 0, H + .5)), area((2.6, -6.5, 3.2), 360, 4, (1, .8, .64), (0, 0, 1.8)), area((0, .3, H + 3.4), 420, 2.0, (1, .76, .5), (0, 0, 0))]
for x, z, s in ((-30, 34, 1.3), (36, 40, 1.4)):
    for dx, dz, r in ((-4, 0, 3), (0, 1.2, 4), (4.4, .2, 3)): ball((x + dx * s, 150, H + z + dz * s), (r * s * 1.5, r * s * .7, r * s * .6), M('cl%d%d' % (x, dx), (255, 184, 156), .9, emit=.35), seg=24)
W_ = bpy.data.worlds.new('w'); S.world = W_; W_.use_nodes = True; BG = W_.node_tree.nodes['Background']
nt = W_.node_tree; tc = nt.nodes.new('ShaderNodeTexCoord'); sx = nt.nodes.new('ShaderNodeSeparateXYZ'); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -.02; mr.inputs['From Max'].default_value = .5; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
nt.links.new(tc.outputs['Generated'], sx.inputs[0]); nt.links.new(sx.outputs['Z'], mr.inputs['Value']); nt.links.new(mr.outputs[0], mx.inputs['Factor']); CI = [k for k in mx.inputs if k.type == 'RGBA']; nt.links.new([k for k in mx.outputs if k.type == 'RGBA'][0], BG.inputs['Color'])

use('chars'); DON = make_donkey(); BEAR = make_bear(); ALL = [DON, BEAR]
EARTH = empty(); cyl((0, 0, -.5), R - .02, 1, DIRT, EARTH, v=64); TOP = empty(); ball((0, 0, 0), (R - .03, R - .03, .13), DIRT2, TOP, seg=56); [ball((math.cos(a) * r, math.sin(a) * r, .06), (k * 1.4, k * 1.2, k), DIRT if i % 2 else DIRT2, TOP, seg=16) for i, (a, r, k) in enumerate([(random.uniform(0, math.tau), random.uniform(.9, 1.6), random.uniform(.08, .2)) for _ in range(26)])]
def make_clod(): e = empty(); [ball((random.uniform(-.2, .2), random.uniform(-.16, .16), random.uniform(-.15, .15)), random.uniform(.11, .2), DIRT if i % 2 else DIRT2, e, seg=16) for i in range(7)]; return e
CLOD = [make_clod() for _ in range(5)]; CRUMB = [ball((0, 0, 0), 1, DIRT if i % 2 else DIRT2, seg=10) for i in range(36)]; DUSTM = M('dust', (232, 206, 170), 1); DUSTM.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .28; DUST = [ball((0, 0, 0), 1, DUSTM, seg=16) for _ in range(12)]
def ic_words():                                                    # what people throw at you: a mean word, a failure, a thumb turned down
    a = empty(); ball((0, 0, .06), (.36, .13, .27), BAD, a, seg=32); cone((-.17, 0, -.24), .1, .26, BAD, a, rot=(math.pi, .5, 0)); [box((x, -.13, .07), (.055, .05, .2), BADW, a, rot=(0, r, 0), bevel=.015) for x, r in ((-.15, .5), (-.07, -.5), (.03, .5), (.11, -.5), (.19, .5))]
    b = empty(); [box((0, 0, 0), (.17, .16, .82), BAD, b, rot=(0, r, 0), bevel=.05) for r in (.785, -.785)]
    c = empty(); ball((0, 0, .1), (.27, .16, .2), BAD, c, seg=28); [ball((.17, -.05, .22 - .1 * i), (.15, .13, .06), BAD, c, seg=20) for i in range(4)]; ball((-.12, 0, -.2), (.085, .1, .26), BAD, c, rot=(0, .15, 0), seg=24); box((-.36, 0, .1), (.13, .24, .34), BADW, c, bevel=.04); return [a, b, c]
ICON = ic_words()
bpy.ops.object.camera_add(); CAM = bpy.context.object; S.camera = CAM; CAM.data.sensor_fit = 'VERTICAL'; CAM.data.dof.use_dof = True

# ------------------------------------------------------------------ the film
def rig_cam(t, t0, keys, shake=0, fstop=4.5, k=1):
    v = list(keys[0][2])
    for k0, dur, tgt in keys[1:]: q = ease(seg(t, k0, k0 + dur)); v = [lerp(x, y, q) for x, y in zip(v, tgt)]
    cx, cy, cz, w, az, el = v; w *= 1 - .035 * (1 - math.exp(-(t - t0) / 4)); lens = 48; d = w * lens / 13.5; c = V((cx, cy, cz))
    p = c + V((math.sin(az) * math.cos(el) * d, -math.cos(az) * math.cos(el) * d, math.sin(el) * d)) + V((math.sin(t * .5) * .03, 0, math.sin(t * .4) * .02)) + V((math.sin(t * 60) * shake, 0, math.cos(t * 47) * shake))
    CAM.location = p; CAM.rotation_euler = (c - p).to_track_quat('-Z', 'Y').to_euler(); CAM.data.lens = lens; CAM.data.shift_y = -.045; CAM.data.dof.focus_distance = (c - p).length; CAM.data.dof.aperture_fstop = fstop
SKY = {'day': ((.22, .62, 1), (.02, .2, .85), .95), 'sunset': ((1, .40, .13), (.42, .17, .62), 1.15)}
def light(mode, front=False):
    for n in ('day', 'sunset'): COL[n].hide_render = n != mode
    COL['front'].hide_render = not front; a, b, s = SKY[mode]; CI[0].default_value = (*a, 1); CI[1].default_value = (*b, 1); BG.inputs['Strength'].default_value = s
def talk(t, a, b): return pulse(t, a, b, .12) * (.35 + .65 * (.5 - .5 * math.cos(t * 13))) if b > a else 0
def earth(z):
    EARTH.scale = (1, 1, z) if z > .03 else (0, 0, 0); EARTH.location = (0, 0, z); TOP.location = (0, 0, z - .06); TOP.scale = (1, 1, 1) if z > .1 else (0, 0, 0)
def path(t, keys):                                                 # [(time, value, how long it takes)] a value that goes by steps
    v = keys[0][1]
    for a, x, d in keys[1:]: v = lerp(v, x, ease(seg(t, a, a + d)))
    return v
def clods(t, lands, zf, x=0, y=0, fall=.62, top=H + 1.9, x0=-.55, y0=1.0, objs=None, spin=2.5):   # earth on its way down; each lands at its time on the height zf(t)
    objs = objs or CLOD
    for i, T in enumerate(lands):
        k = (t - (T - fall)) / fall
        if 0 <= k < 1: o = objs[i % len(objs)]; q = seg(t, T - fall, T - fall + .12); o.location = (lerp(x0, x, k), lerp(y0, y, k), lerp(top, zf(T), k * k)); o.scale = (.5 + .5 * q,) * 3; o.rotation_euler = (k * spin, k * spin * .7, k) if objs is CLOD else (0, .5 * math.sin(k * 5), 0)
def crumbs(t, T, pos, n0=0, n=12, sp=1.0, up=1.0, dur=.75, size=1):          # a burst of crumbs
    u = (t - T) / dur
    if 0 <= u < 1:
        for i in range(n): o = CRUMB[(n0 + i) % len(CRUMB)]; a = i * 2.4; v = sp * (.55 + .5 * ((i * 7) % 5) / 4); o.location = (pos[0] + math.cos(a) * v * u * 1.5, pos[1] + math.sin(a) * v * u - .25 * u, pos[2] + up * (1.1 + .5 * (i % 3)) * u - 2.6 * u * u); o.scale = ((.05 + .035 * (i % 3)) * size * (1 - .5 * u),) * 3
def dust(t, T, pos, r=1.0, dur=.9, n0=0, n=6):
    u = (t - T) / dur
    if 0 <= u < 1:
        for i in range(n): o = DUST[(n0 + i) % len(DUST)]; a = i * math.tau / n + .3; o.location = (pos[0] + math.cos(a) * r * (.35 + eout(u)), pos[1] + math.sin(a) * r * .5 * (.35 + eout(u)) - .2, pos[2] + .12 + .35 * u); o.scale = ((.17 + .05 * (i % 3)) * r * math.sin(math.pi * min(1, .25 + .75 * u)),) * 3
def bump(t, T, a=.05, b=.35): return pulse(t, T - .03, T + b, a) if t > T - .04 else 0
def digging(t, T, base, gap=1.6):                                       # the farmer: a throw whose earth leaves the blade at T; returns hands and shovel in the world
    u = (t - T); g_ = min(1.5, gap) / 2; lift = ease(seg(u, -g_, -.08)); th = ease(seg(u, -.12, .14)); bk = ease(seg(u, .18, g_)); b = V(base); w = lambda A, B, C: A.lerp(B, lift).lerp(C, th).lerp(A, bk); p = w(V((-1.0, -.45, .8)), V((-.95, -.8, 1.15)), V((.95, -1.2, 1.2))); g = w(V((.15, -.5, 1.35)), V((.4, -.55, .9)), V((-.4, -.5, .9))); g = p + (g - p).normalized() * 1.42; return (tuple(b + g.lerp(p, .1)), tuple(b + g.lerp(p, .56))), (tuple(b + g), tuple(b + p)), 1 if -.8 * g_ < u < 0 else 0
BP = (-.75, 2.62, H)                                               # where the farmer stands, behind the well
def s_fall(t):           # 0. he falls in; the camera falls with him
    light('day'); T = max(.95, W(0, 'באר') - .35); k = seg(t, -.35, T); z = lerp(H + 2.2, 0, k * k); d = bump(t, T, .05, .5); aft = ease(seg(t, T + .5, T + 1.1)); earth(0)
    pose_donkey(DON, t, (0, .0, z), yaw=.55 + .7 * (1 - k), roll=.35 * math.sin(k * 5) * (1 - k), pitch=-.2 * (1 - k), look=(.2 * aft, -.7 * (1 - aft) + .8 * aft), brow=.9, mouth=.95 * (t < T) + .5 * d, sad=1, ears=(-1.6 * (t < T) + .9 * d + .55 * aft,) * 2, tuck=1 - seg(t, T - .1, T), squash=1.4 * d, head=(0, .35 * aft - .25 * d, 0), lid=.9 * pulse(t, T, T + .45, .1), blinks=False)
    hide(BEAR); dust(t, T, (0, 0, 0), 1.3); crumbs(t, T, (0, 0, .2), 0, 14, 1.2, .8)
    rig_cam(t, -1, [(0, 0, (0, 0, H - .5, 5.2, .05, .06)), (-.1, T + .15, (0, 0, 1.25, 4.5, 0, .05)), (T + .6, 1.6, (0, 0, .95, 3.7, -.05, .05))], shake=.05 * d)
def s_call(t):           # 1. he calls for hours: the light goes round; then the farmer looks in
    light('day'); a = W(1, 'צעק'); hrs = W(1, 'שעות', end=True); come = W(1, 'שהאיכר'); pk = W(1, 'והציץ'); br = max(pulse(t, a - .05, a + .55, .1), pulse(t, a + .75, a + 1.35, .1)) if t < come else 0; earth(0); hope = ease(seg(t, pk - .1, pk + .4))
    pose_donkey(DON, t, (0, 0, 0), yaw=.4, look=(-.15, .95), brow=.7 - .2 * hope, mouth=.9 * br + .35 * hope * pulse(t, pk, E[1] + .5), sad=.8 * (1 - hope), head=(-.1, .5 + .12 * br, .05 * math.sin(t * 9) * br), neck=.12 * br, ears=(.35 - .7 * hope - .4 * br, .35 - .7 * hope - .4 * br), squash=-.35 * br)
    b = ease(seg(t, come - .2, pk + .25)); pose_bear(BEAR, t, (lerp(-4.6, BP[0], b), lerp(3.2, BP[1], b), H), yaw=.9 * (1 - b), pitch=.42 * ease(seg(t, pk - .15, pk + .3)), look=(.15, -.9 * hope), brow=.5, mouth=.4 * pulse(t, pk, pk + .8), head=(0, -.12 * hope, 0), hands=((-1.15, 1.75, H + RIM + .05), (-.1, 1.75, H + RIM + .05)) if t > pk - .1 else (None, None), step=1 - b, dist=b * 3)
    rig_cam(t, L[1], [(0, 0, (0, 0, 1.15, 3.9, -.04, .04)), (come - .55, 1.3, (-.1, 0, H - .1, 4.6, .03, .0)), (pk + .7, 1.0, (-.2, 0, H + .55, 3.7, 0, .03))])
def s_think(t):          # 2. he thinks: old donkey, dry well, not worth it
    light('day'); no = W(2, 'לא'); o = W(2, 'זקן'); dr = W(2, 'והבאר'); n = pulse(t, no, E[2] + .2, .2); earth(0); hide(DON); sl = seg(t, L[2] - .3, L[2] + .3)
    pose_bear(BEAR, t, BP, pitch=lerp(.4, .06, ease(sl)), look=(.5 * math.sin((t - L[2]) * 1.4) * (1 - n), lerp(-.8, .4, ease(sl)) * (1 - pulse(t, dr, no, .3)) - .8 * pulse(t, dr, no, .3) - .3 * n), brow=lerp(.1, -.7, n), lid=.22 + .15 * n, sad=1, head=(.35 * math.sin((t - no) * 9) * n + .12 * math.sin(t * .9), .08, -.12 * (1 - n)), hands=(None, ('l', .22, -.62, 1.52 + .035 * math.sin(t * 7))) if t < no else (None, None), mouth=0)
    rig_cam(t, L[2], [(0, 0, (-.45, 1.4, H + 1.0, 3.3, .1, .03)), (L[2], 3.2, (-.65, 1.6, H + 1.25, 2.6, -.06, .02))])
def s_throw(t):          # 3. he takes the shovel, and throws
    light('day'); T0 = W(3, 'לזרוק') + .1; T1 = T0 + 1.45; T = T0 if t < T0 + .75 else T1; hands, sv, ld = digging(t, T, BP); earth(.12 * seg(t, T0 + .5, T0 + .9)); hide(DON)
    pose_bear(BEAR, t, BP, pitch=.12 + .25 * pulse(t, T - .1, T + .35, .15), look=(.2, -.6), brow=-.3, lid=.15, sad=.5, hands=(hands[1], hands[0]), shovel=sv, load=ld, head=(.1, .15, 0), squash=.3 * bump(t, T + .1)); clods(t, (T0 + .62, T1 + .62), lambda q: .3, .1, .1, x0=BP[0] + .8, y0=1.35, top=H + 1.6)
    rig_cam(t, L[3], [(0, 0, (-.5, 1.2, H + .85, 4.4, -.1, .03)), (T0 + .35, 1.3, (-.1, .5, H - .4, 4.9, .04, .08))])
def s_cry(t):            # 4. it lands on his back; he understands
    light('day'); T = W(4, 'נפלה') + .1; un = W(4, 'הבין'); cr = W(4, 'בכה') - .15; earth(.14); z = .1; p = ease(seg(t, T, T + .08)); u = ease(seg(t, un - .1, un + .5)); c = ease(seg(t, cr, cr + .5)); hide(BEAR); d = bump(t, T, .05, .4)
    pose_donkey(DON, t, (-.1, 0, z), yaw=.75, look=(lerp(-.1, .2, u) * (1 - c), lerp(.7, 1.0, u) * (1 - c) - .6 * c), pile=.95 * p, squash=.9 * d, brow=.6 + .4 * u, sad=1, mouth=.6 * d + .22 * c * (.5 + .5 * math.sin(t * 8)), head=(-.35 * (1 - c) - .2 * c, .3 * u * (1 - c) - .35 * c, 0), neck=.3 * c, ears=(.4 + .6 * c, .4 + .6 * c), tear=c, lid=.12 + .4 * c, low=.3 * c)
    clods(t, (T,), lambda q: z + 1.25, -.12, .1, y0=.6); crumbs(t, T, (-.1, 0, 1.4), 0, 12, .9, .7)
    rig_cam(t, L[4], [(0, 0, (0, 0, 1.3, 4.0, .02, .05)), (un - .2, 1.2, (.2, 0, 1.15, 3.0, -.04, .04)), (cr, 2.0, (.35, 0, 1.15, 2.4, -.08, .04))], shake=.02 * d)
Z5 = .85
def s_more(t):           # 5. more earth, and more; and then, silence
    light('day'); a = W(5, 'אדמה') - .1; b = [w for w in VOICE['lines'][5]['words'] if 'אדמה' in w['d']][1]['s'] - .05; q = W(5, 'שקט') - .1; ls = (a, a + .32, b, b + .3); z = path(t, [(0, .14, .1), (a, .3, .3), (a + .32, .45, .3), (b, .65, .3), (b + .3, Z5, .3)]); earth(z); d = max(bump(t, T, .05, .28) for T in ls); T = min((a - .55, b - .55), key=lambda x: abs(x - t)); hands, sv, ld = digging(t, T, BP, b - a); still = ease(seg(t, q - .2, q + .3)); hide(DON)
    pose_bear(BEAR, t, BP, pitch=.14 + .14 * still, look=(.2, -.8), brow=lerp(-.3, .6, still), hands=(hands[1], hands[0]), shovel=sv, load=ld, head=(.3 * still, -.02, .25 * still), sad=.4)
    clods(t, ls, lambda x: .8, .05, .0, x0=BP[0] + .8, y0=1.2); dust(t, ls[2] + .05, (0, -.2, z + .3), 1.6, 1.5); dust(t, ls[3] + .05, (0, -.2, z + .2), 1.9, 1.9, 6)
    rig_cam(t, L[5], [(0, 0, (0, .2, H - 1.2, 5.6, .03, .1)), (b - .2, 1.0, (0, 0, 2.6, 5.4, 0, .06)), (q - .2, 1.6, (-.3, .6, H + .6, 4.2, -.05, .04))], shake=.02 * d)
def s_peek(t):           # 6. he looks in, and cannot believe it
    light('day'); a = W(6, 'הציץ') - .1; w = W(6, 'ולא') - .1; e = ease(seg(t, w, w + .3)); p = ease(seg(t, a - .2, a + .35)); earth(Z5); hide(DON)
    pose_bear(BEAR, t, BP, ph=.55, pitch=.15 + .3 * p - .12 * pulse(t, w, w + .5), look=(.1, -.9), brow=.4 + .6 * e, lid=.1 * (1 - e), mouth=.85 * e, head=(.05, -.14 * p, .06 * math.sin(t * 20) * pulse(t, w, w + .5)), hands=((-1.2, 1.75, H + RIM + .05), (-.15, 1.75, H + RIM + .05)), squash=-.5 * pulse(t, w, w + .4))
    if e > 0: hq = pulse(t, w, w + .45, .12); BEAR['hat'].location = (0, .02, .5 + .28 * hq)
    rig_cam(t, L[6], [(0, 0, (-.5, 1.3, H + .95, 3.3, .08, .02)), (w - .1, .5, (-.6, 1.3, H + 1.0, 2.35, -.04, .0))])
def climb_step(t, z, lands, shakes, stps, h=.0):                       # the donkey's own dance: earth, shake, step
    d = max([bump(t, T, .05, .3) for T in lands] + [0]); pl = max([ease(seg(t, T, T + .06)) * (1 - ease(seg(t, s_ + .02, s_ + .22))) for T, s_ in zip(lands, shakes)] + [0]); sk = max([pulse(t, s_ - .02, s_ + .38, .1) for s_ in shakes] + [0]); hop = max([pulse(t, s_, s_ + .4, .18) for s_ in stps] + [0]); return d, pl, sk, hop
def s_rise(t):           # 7. every time: it lands, he shakes it off, he steps on it
    light('day'); T = W(7, 'שנפלה') + .15; sk = W(7, 'ניער'); st = W(7, 'ועלה') + .1; Z7 = 1.45; z = path(t, [(0, Z5, .1), (st, Z7, .45)]); ze = path(t, [(0, Z5, .1), (sk + .15, Z7, .5)]); d, pl, s_, hop = climb_step(t, z, (T,), (sk,), (st,)); earth(ze); zz_ = max(z, ze - .1); joy = ease(seg(t, st, st + .5)); hide(BEAR)
    pose_donkey(DON, t, (-.1, 0, zz_ + .32 * hop), yaw=.7, look=(.1, .5 * (1 - joy) + .3 * pl), pile=pl, shake=s_, squash=.8 * d - .4 * hop, brow=-.35, lid=.14, mouth=.5 * joy * pulse(t, st, E[7] + .3), sad=.4 * (1 - joy), ears=(.35 * (1 - joy) + .4 * d, .35 * (1 - joy) + .4 * d), head=(-.2, .15 + .1 * joy, 0), step=hop, dist=.9 * seg(t, st, st + .5))
    clods(t, (T,), lambda q: Z5 + 1.25, -.12, .1, y0=.6); crumbs(t, T, (-.1, 0, Z5 + 1.4), 0, 8, .8, .7); [crumbs(t, sk + .1 * j, (-.1, 0, Z5 + 1.45), 8 + 9 * j, 9, 1.5, 1.2) for j in range(3)]
    rig_cam(t, L[7], [(0, 0, (.0, 0, 1.9, 4.3, .03, .05)), (T, 1.6, (.1, 0, 2.1, 3.7, -.05, .05)), (st, 1.0, (.05, 0, 2.6, 3.9, -.02, .05))], shake=.02 * d)
def s_beat(t):           # 8. earth, shake, step: the rhythm
    light('day'); T = W(8, 'אדמה') - .05; sk = W(8, 'ניעור') - .05; st = W(8, 'צעד') - .05; Z0, Z1 = 1.45, 2.15; z = path(t, [(0, Z0, .1), (st, Z1, .35)]); ze = path(t, [(0, Z0, .1), (sk + .1, Z1, .45)]); d, pl, s_, hop = climb_step(t, z, (T,), (sk,), (st,)); earth(ze); hide(BEAR)
    pose_donkey(DON, t, (-.05, 0, max(z, ze - .1) + .34 * hop), yaw=.5, look=(.0, .45), pile=pl, shake=s_, squash=.9 * d - .4 * hop, brow=-.45, lid=.12, mouth=.35 * hop, sad=0, ears=(.1 + .4 * d, .1 + .4 * d), head=(-.1, .15, 0), step=hop, dist=.9 * seg(t, st, st + .4))
    clods(t, (T,), lambda q: Z0 + 1.25, -.05, .1, y0=.6); crumbs(t, T, (0, 0, Z0 + 1.4), 0, 8, .8, .7); [crumbs(t, sk + .08 * j, (0, 0, Z0 + 1.45), 8 + 9 * j, 9, 1.5, 1.2) for j in range(3)]
    rig_cam(t, L[8], [(0, 0, (.1, 0, 2.55, 3.1, .12, .04)), (st - .2, .7, (.05, 0, 3.15, 3.5, .04, .04))], shake=.025 * d)
def s_both(t):           # 9. he throws, he climbs
    light('day'); a = L[9]; n = 4; pr = (E[9] + .25 - a) / n; ls = [a + .1 + pr * i for i in range(n)]; sh = [x + pr * .3 for x in ls]; sts = [x + pr * .55 for x in ls]; Z = [2.15, 2.85, 3.55, 4.2, 4.8]; z = path(t, [(0, Z[0], .1)] + [(sts[i], Z[i + 1], pr * .42) for i in range(n)]); ze = path(t, [(0, Z[0], .1)] + [(sh[i] + .05, Z[i + 1], pr * .5) for i in range(n)]); d, pl, s_, hop = climb_step(t, z, ls, sh, sts); earth(ze)
    zb = max(z, ze - .1); pose_donkey(DON, t, (-.05, 0, zb + .25 * hop), yaw=.55, look=(.05, .6), pile=pl, shake=.8 * s_, squash=.7 * d - .4 * hop, brow=-.45, mouth=.45 * hop, ears=(-.1 + .5 * d, -.1 + .5 * d), head=(-.1, .2, 0), step=1, dist=(t - a) * .9)
    T = min(ls, key=lambda x: abs(x - .5 - t)) - .5; hands, sv, ld = digging(t, T, BP, pr); pose_bear(BEAR, t, BP, pitch=.14 + .15 * pulse(t, T - .1, T + .3, .12), look=(.2, -.5), brow=-.2, hands=(hands[1], hands[0]), shovel=sv, load=ld, head=(.1, .12, 0), mouth=.25)
    clods(t, ls, lambda q: Z[min(n - 1, max(0, int((q - a) / pr)))] + 1.2, -.05, .1, fall=.5, x0=BP[0] + .8, y0=1.2); [crumbs(t, x, (0, 0, Z[i] + 1.4), 9 * i, 9, 1.4, 1.1, .6) for i, x in enumerate(sh)]
    rig_cam(t, L[9], [(0, 0, (0, .2, 3.7, 5.6, -.05, .04)), (a + .2, max(1.4, E[9] - a), (0, .2, 5.4, 5.1, .05, .06))], shake=.018 * d)
OUTP = V((3.05, -.75, H))
def s_ears(t):           # 10. two long ears over the rim
    light('day', True); a = W(10, 'שתי') if any('שתי' == w['d'] for w in VOICE['lines'][10]['words']) else L[10] + .3; b = W(10, 'הציצו'); z = path(t, [(0, 4.05, .1), (a - .1, 4.95, .5), (b - .05, 5.25, .4), (E[10] - .15, 5.75, .4)]); earth(min(z, 5.4)); tw = pulse(t, a, b, .2); wow = ease(seg(t, b, b + .3))
    pose_donkey(DON, t, (.1, 0, z), yaw=.1, look=(-.2 + .5 * math.sin(t * 2), .1), brow=.4, ears=(-.1 + .35 * math.sin(t * 7) * tw, -.1 - .35 * math.sin(t * 7) * tw), head=(0, .1, 0))
    pose_bear(BEAR, t, (-1.4, 2.5, H), yaw=.35, pitch=.12 - .15 * wow, look=(.65, -.35), brow=.5 + .5 * wow, mouth=.8 * wow, lid=.1 * (1 - wow), hands=((-2.2, 1.7, H + 1.05), (-1.35, 1.65, H + 1.2)), shovel=((-2.25, 1.75, H + 1.9), (-2.2, 1.65, H + .35)), head=(.25, .1, 0))
    rig_cam(t, L[10], [(0, 0, (0, 0, H + .75, 4.4, .04, .1)), (a, 1.6, (-.25, 0, H + 1.05, 4.0, -.03, .09))])
def s_out(t):            # 11-12. he jumps out, shakes the dust off, looks him in the eye, and thanks him
    light('day', True); j = W(11, 'יצא') - .15; k = seg(t, j, j + .62); sh_ = W(11, 'ניער'); ey = W(11, 'והסתכל'); th = L[12]; d = bump(t, j + .62, .05, .4); s_ = pulse(t, sh_ - .05, sh_ + .75, .15); e = ease(seg(t, ey - .1, ey + .5)); p = V((.1, 0, 5.75)).lerp(OUTP, ease(k)); p.z = lerp(5.75, H, k) + 2.1 * math.sin(math.pi * k) * (k < 1); earth(5.35); tl = max(talk(t, L[12], W(12, 'תודה', end=True)), talk(t, W(12, 'בלי'), E[12])); drop = seg(t, W(12, 'הייתי'), W(12, 'הייתי') + .45)
    pose_donkey(DON, t, tuple(p), yaw=lerp(.6, -.62, ease(seg(t, j + .3, ey))), look=(-.45 * e, .12 * e + .1), brow=lerp(-.2, .15, e), mouth=max(.7 * pulse(t, j, j + .5), .8 * tl), shake=s_, squash=1.1 * d, ears=(.3 * d - .15, .3 * d - .15), tuck=pulse(t, j, j + .6, .12), head=(-.28 * e, .06 + .06 * tl, 0), step=0, lid=.1)
    dust(t, j + .62, (OUTP.x, OUTP.y, H), 1.2); [dust(t, sh_ + .15 * i, (OUTP.x, OUTP.y, H + 1.2), 1.3, 1.0, 6 * (i % 2)) for i in range(2)]; [crumbs(t, sh_ + .12 * i, (OUTP.x, OUTP.y, H + 1.3), 9 * i, 9, 1.6, 1.1) for i in range(3)]
    g = V((-1.35, .75, H + 1.95)); bl = V((-1.3, .62, H + .4)); f = ein(drop); pose_bear(BEAR, t, (-1.55 - .55 * 0, 2.5, H) if False else (-1.9, 2.2, H), yaw=.85, look=(.55, -.1), brow=.9, mouth=.5 * (1 - .6 * e) + .25 * drop, sad=1, lid=.06, head=(.15, .05 + .22 * ease(seg(t, W(12, 'זרקת'), E[12])), 0), hands=((-2.75, 1.45, H + 1.05), (-1.6, 1.35, H + 1.25)) if drop == 0 else (None, None), shovel=(tuple(V((-2.85, 1.5, H + 1.9)).lerp(V((-4.1, 1.0, H + .1)), f)), tuple(V((-2.8, 1.4, H + .35)).lerp(V((-2.7, .9, H + .12)), f))))
    rig_cam(t, L[11], [(0, 0, (.1, .2, H + 1.25, 4.8, .12, .08)), (j + .05, .9, (.85, .55, H + 1.15, 5.2, .55, .08)), (ey, 1.4, (.8, .65, H + 1.05, 4.8, .6, .07)), (th - .1, 1.0, (2.6, -.5, H + 1.3, 2.9, .12, .03)), (W(12, 'הייתי') - .3, .9, (.8, .65, H + 1.05, 4.9, .55, .07))], shake=.03 * d)
def s_leave(t):          # 13. and he walks away, and does not come back
    light('sunset', True); a = L[13] - .2; k = seg(t, a, a + 7); earth(5.35); y = lerp(-.4, 17, k); x = 3.0 + .55 * math.sin(k * 3.2)
    pose_donkey(DON, t, (x, y, H), yaw=math.pi - .12 + .1 * math.sin(t), look=(0, .2), ears=(-.05 + .15 * math.sin(t * 5), -.05 - .15 * math.sin(t * 5)), step=1, dist=17.4 * k * .5, head=(.12 * math.sin(t * 2), .1, 0))
    pose_bear(BEAR, t, (-1.6, 2.2, H), yaw=2.2, look=(.4, 0), brow=.8, sad=1, lid=.3, head=(.3, .25, 0), hands=(None, None))
    rig_cam(t, a, [(0, 0, (1.4, 0, H + 1.3, 5.0, -.02, .08)), (a + .2, 3.0, (1.7, 3, H + 1.7, 5.2, .05, .07))])
def s_moral(t):          # 14-16. mean words, failures, people who did not believe: they fall on you too; be buried, or climb
    light('sunset'); a = W(14, 'מילים') + .1; b = W(14, 'כישלונות') + .15; c = W(14, 'אנשים') + .3; ls = (a, b, c); bur = W(15, 'להיקבר'); up = [w for w in VOICE['lines'][15]['words'] if 'ואפשר' in w['d']][0]['s'] + .1; clm = W(15, 'לעלות'); sh = W(16, 'תתנערו') + .05; stp = W(16, 'ותעלו') + .1; stp2 = W(16, 'צעד') + .0
    ze = path(t, [(0, .6, .1), (a, .8, .3), (b, 1.0, .3), (c, 1.25, .3), (bur - .2, 1.75, .8), (sh + .1, 2.7, .7), (stp2 - .1, 3.5, .5)]); z = path(t, [(0, .5, .1), (up, 1.65, .5), (stp, 2.65, .4), (stp2, 3.45, .4)]); d = max(bump(t, T, .05, .3) for T in ls); dn = ease(seg(t, a, c + .4)) * (1 - ease(seg(t, up, up + .4))); hop = max(pulse(t, x, x + .45, .18) for x in (up, stp, stp2)); s_ = pulse(t, sh - .05, sh + .55, .12); joy = ease(seg(t, up + .2, up + .8)); earth(ze); hide(BEAR); bu = pulse(t, bur - .2, up + .1, .3)
    pose_donkey(DON, t, (-.05, 0, z + .3 * hop), yaw=lerp(.55, .3, joy), look=(.1, .7 * (1 - dn) - .5 * dn * (1 - bu) + .7 * bu), brow=lerp(.9 * dn + .2, -.35, joy), sad=dn, mouth=.35 * d + .5 * hop, squash=.9 * d - .4 * hop, shake=s_, ears=(.95 * dn - .1 * joy, .95 * dn - .1 * joy), head=(-.1, -.25 * dn * (1 - bu) + .32 * bu + .2 * joy, 0), lid=.12 + .3 * dn, tear=.8 * dn * (1 - joy), step=hop, dist=.8 * (seg(t, stp, stp + .4) + seg(t, stp2, stp2 + .4)))
    xs = ((-.35, -.35), (-.15, -.5), (.5, -.5)); hz = (.5 + 1.75, .5 + 1.6, .5 + 1.5)
    for i, T in enumerate(ls):
        o = ICON[i]; f = .85; k = (t - (T - f)) / f; rest = seg(t, T, T + .5); side = (-1.32, -.62, 1.12)[i]
        if k > 0: o.scale = ((1.25 if k < 1 else 1.0) * min(1, k * 5),) * 3; o.location = (xs[i][0], xs[i][1], lerp(H + 1.8, hz[i], k * k)) if k < 1 else (lerp(xs[i][0], side, eout(rest)), lerp(xs[i][1], -.75 - .1 * i, rest), max(ze + (.16, .32, .16)[i], lerp(hz[i], ze + (.16, .32, .16)[i], ein(rest)) + .35 * math.sin(math.pi * rest))); o.rotation_euler = (0, .35 * math.sin(k * 5), 0) if k < 1 else (0, lerp(.0, (-.5, .3, .6)[i], rest), 0)
        if ze > 2.2: o.scale = tuple(x * (1 - ease(seg(ze, 2.2, 2.6))) for x in o.scale)
        crumbs(t, T, (xs[i][0], -.2, hz[i]), 12 * i, 10, .9, .7)
    clods(t, (bur, bur + .35, bur + .7), lambda q: 1.6, .3, -.1, x0=0, y0=.6); [crumbs(t, sh + .1 * j, (0, 0, z + 1.3), 9 * j, 9, 1.6, 1.2) for j in range(3)]; dust(t, up + .1, (0, 0, 1.6), 1.2)
    rig_cam(t, L[14], [(0, 0, (0, 0, 2.2, 5.0, .04, .05)), (L[14] + .4, 1.4, (0, 0, 1.75, 4.2, -.03, .05)), (bur - .2, .9, (.05, 0, 1.75, 3.9, .04, .05)), (up, .9, (0, 0, 2.5, 4.0, .0, .05)), (stp - .1, 1.3, (0, 0, 4.2, 4.6, -.03, .05))], shake=.025 * d)
def s_end(t):            # 17. out in the light
    light('sunset', True); w = math.sin(t * 6); earth(5.35); pose_donkey(DON, t, (.9, -2.7, H), yaw=-.18, look=(.05, .12), brow=.3, mouth=.45 + .1 * w, ears=(-.1 + .3 * w, -.1 - .1 * w), head=(.05, .08, .1 * math.sin(t * 2.2)), lid=.08); hide(BEAR)
    rig_cam(t, L[17], [(0, 0, (.7, -2.7, H + 1.1, 4.3, .05, .07)), (L[17] - .1, 2.2, (.8, -2.7, H + 1.15, 3.3, -.04, .05))])
CUTS = [0, L[1], L[2], L[3], L[4], L[5], L[6], L[7], L[8], L[9], L[10], L[11], L[13], L[14], L[17]]; SCN = [s_fall, s_call, s_think, s_throw, s_cry, s_more, s_peek, s_rise, s_beat, s_both, s_ears, s_out, s_leave, s_moral, s_end]
CUTS = [round((c - .15 if c else c) * FPS) / FPS for c in CUTS]; FADE = 0          # straight cuts: Michael does not want fades between scenes (24.12)
def scene_at(t): return max(i for i, c in enumerate(CUTS) if c <= t + 1e-6)
def pose(t, scene=None):
    run = SCN[scene_at(t) if scene is None else scene]; smooth(run, t, .19, 7)
    for o in CLOD + CRUMB + DUST + ICON: o.scale = (0, 0, 0)
    BEAR['shovel'].scale = (0, 0, 0); BEAR['hat'].location = (0, .02, .5); [hide(c) for c in ALL]; run(t)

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
        prev = None; pi = None; N = ('donkey', 'bear')
        for f in frames:
            t = f / FPS; i = scene_at(t); pose(t, i); bpy.context.view_layer.update(); cur = {'cam': np.array(CAM.matrix_world.translation)}
            for nme, c in zip(N, ALL):
                if c['root'].scale[0] > .01:
                    cur[nme] = np.array(c['root'].matrix_world.translation); cur[nme + '_eye'] = np.array(c['eyes'][0]['ec'].matrix_world.translation)
                    if nme == 'bear': cur['paw0'], cur['paw1'] = [np.array(q[3].matrix_world.translation) for q in c['arms']]
                    if nme == 'bear' and c['shovel'].scale[0] > .01: cur['shovel'] = np.array(c['shovel'].matrix_world.translation)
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
