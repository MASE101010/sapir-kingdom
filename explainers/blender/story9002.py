"""9002, the hen and the cobra who never asked: the film in Blender (Cycles), every frame a function of the time.
   python3 explainers/blender/story9002.py -- --chunk 3/16 --out frames [--samples 32] [--pct 75]
   python3 explainers/blender/story9002.py -- --list 30,300 --out out/b9002 --samples 8 --pct 30
Times come from explainers/dubs/9002.voice.json (the dub's line starts; a draft until the dub exists)."""
import bpy, sys, math, random, json, os
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rig
from rig import M, ball, cone, cyl, box, torus, empty, tube, add, make_hen, pose_hen, make_cobra, pose_cobra, lying, coiled, make_heart, R0, mats
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
arg = lambda k, d: A[A.index('--' + k) + 1] if '--' + k in A else d
OUT = arg('out', 'out/b9002'); SAMPLES = int(arg('samples', 32)); PCT = int(arg('pct', 75)); FPS = 24
VOICE = json.load(open(os.path.join(HERE, '..', 'dubs', '9002.voice.json'))); L = [l['start'] for l in VOICE['lines']]; E = [l['end'] for l in VOICE['lines']]; END = VOICE['duration'] + .8
def W(i, word, dt=0):
    for w in VOICE['lines'][i]['words']:
        if word in w.get('d', w['w']): return w['s'] + dt
    return L[i] + dt
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; random.seed(11)
clamp = lambda x, a=0, b=1: max(a, min(b, x)); lerp = lambda a, b, k: a + (b - a) * k
seg = lambda t, a, b: clamp((t - a) / (b - a)) if b != a else float(t >= a)
ease = lambda k: k * k * (3 - 2 * k); eout = lambda k: 1 - (1 - k) ** 3
def back(k): c = 1.70158; return 1 + (c + 1) * (k - 1) ** 3 + c * (k - 1) ** 2
pulse = lambda t, a, b, f=.2: seg(t, a, a + f) * (1 - seg(t, b - f, b))
V = Vector; COL = {}
for n in ('desert', 'night', 'dawn', 'coop', 'mount', 'river', 'chars'):
    c = bpy.data.collections.new(n); S.collection.children.link(c); COL[n] = c
def use(n): rig.CUR[0] = COL[n]
def area(loc, energy, size, color, target):
    bpy.ops.object.light_add(type='AREA', location=loc); l = bpy.context.object; l.data.energy = energy; l.data.size = size; l.data.color = color; l.rotation_euler = (V(target) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); return add(l)
def sun(rot, energy, color, angle=.06):
    bpy.ops.object.light_add(type='SUN'); l = bpy.context.object; l.data.energy = energy; l.data.color = color; l.data.angle = angle; l.rotation_euler = [math.radians(a) for a in rot]; return add(l)
def point(loc, energy, color, r=.4):
    bpy.ops.object.light_add(type='POINT', location=loc); l = bpy.context.object; l.data.energy = energy; l.data.color = color; l.data.shadow_soft_size = r; return add(l)
mats(); SAND = M('sand', (226, 180, 118), .95); SAND2 = M('sand2', (206, 156, 98), .95); ROCK = M('rock', (176, 92, 70), .9); CACT = M('cactus', (70, 160, 110), .6, sss=.2); THORN = M('thorn2', (250, 240, 214), .5)
WOOD = M('wood', (178, 112, 60), .7); WOODD = M('woodd', (122, 74, 40), .8); STRAW = M('straw', (232, 186, 84), .9); STONE = M('stone', (150, 152, 162), .9); FIRE = M('fire', (255, 150, 40), .5, emit=9); FIRE2 = M('fire2', (255, 220, 110), .5, emit=12)
RUG = M('rug', (86, 150, 120), 1, sheen=.8); GRASS = M('grass', (120, 190, 96), .9); SNOW = M('snow', (245, 248, 255), .7, sss=.4); PEAK = M('peak', (140, 160, 196), .9); WATER = M('water', (40, 150, 170), .08); CROC = M('croc', (96, 160, 80), .5, sss=.15)
CROC2 = M('croc2', (190, 220, 140), .5); WHITE = M('w2', (255, 255, 255), .3); DARK = M('dark', (16, 12, 14), .3); MOON = M('moon', (255, 246, 216), .5, emit=5); STAR = M('star', (255, 255, 255), .5, emit=6); GOLDM = M('goldm', (255, 204, 60), .3, emit=1.2)
PINK = M('pink', (255, 122, 162), .5); BOWLM = M('bowl', (245, 247, 251), .3); SEED = M('seed', (232, 190, 90), .9)

# ------------------------------------------------------------------ the desert (x around 0)
use('desert')
bpy.ops.mesh.primitive_plane_add(size=300); g = bpy.context.object; g.data.materials.append(SAND); add(g)
for x, y, r in ((-5, 7, 5), (6, 9, 6), (0, 16, 9), (-12, 14, 7), (13, 15, 8)): ball((x, y, -r * .82), (r, r, r), SAND2)
for x, y, w, hh in ((-22, 75, 16, 9), (4, 80, 20, 13), (30, 78, 14, 8), (-48, 80, 18, 11), (52, 84, 20, 12)): box((x, y, hh / 2), (w, 8, hh), ROCK, bevel=.25); box((x, y, hh * .25), (w * 1.5, 9, hh * .5), ROCK, bevel=.25)
def cactus(x, y, s=1, arm=True):
    r = empty((x, y, 0)); cyl((0, 0, .95), .24, 1.9, CACT, r); ball((0, 0, 1.9), .24, CACT, r); ball((0, 0, 2.16), .07, PINK, r)
    if arm: tube([(.2, 0, .9), (.62, 0, .9), (.66, 0, 1.0), (.66, 0, 1.5)], .15, CACT, r); ball((.66, 0, 1.5), .15, CACT, r); tube([(-.2, 0, .6), (-.56, 0, .6), (-.6, 0, .7), (-.6, 0, 1.05)], .13, CACT, r); ball((-.6, 0, 1.05), .13, CACT, r)
    for i in range(26): a = i * 2.4; z = .25 + (i * .37) % 1.6; cone((math.cos(a) * .27, math.sin(a) * .27, z), .014, .12, THORN, r, rot=(0, math.pi / 2, a) if True else (0, 0, 0), v=8)
    r.scale = (s, s, s); return r
CACTUS = cactus(.2, .3, 1.0); cactus(-3.6, 5, 1.3); cactus(4.4, 6.5, 1.1, False); cactus(-6.5, 9, 1.5)
for i in range(10): ball(((random.random() - .5) * 9, (random.random() - .3) * 5, .0), (random.uniform(.06, .16),) * 2 + (.05,), STONE, seg=10)
use('night')
for i in range(70): ball(((random.random() - .5) * 90, 70, 8 + random.random() * 40), random.uniform(.06, .16), STAR, seg=6)
ball((-10, 68, 26), 3.4, MOON); NL = [area((-5, -4, 8), 900, 6, (.6, .74, 1), (0, 0, 1)), area((5, -6, 2.5), 160, 6, (.5, .62, 1), (0, 0, 1)), area((3, 5, 3), 260, 3, (1, .8, .6), (0, 0, 1))]
SPOT = area((-1.6, -3, 5), 0, 1.6, (1, .9, .75), (-1.2, 0, 1)); RIM = area((2.2, 5, 3.2), 0, 2.5, (.7, .85, 1), (1.2, 0, 1.2))
use('dawn'); ball((9, 68, 9), 4, M('sunb', (255, 236, 180), .5, emit=6)); DL = [sun((60, 0, 40), 4.2, (1, .84, .66)), area((-5, -5, 3), 220, 7, (.75, .82, 1), (0, 0, 1))]

# ------------------------------------------------------------------ the coop (x around 40)
use('coop'); CO = 40.0
def cb(p): return (p[0] + CO, p[1], p[2])
box(cb((0, 0, -.05)), (10, 10, .1), WOOD, bevel=0); box(cb((0, 3.2, 2.6)), (10, .2, 5.2), WOODD, bevel=0); box(cb((-4, 0, 2.6)), (.2, 10, 5.2), WOODD, bevel=0); box(cb((4, 0, 2.6)), (.2, 10, 5.2), WOODD, bevel=0)
for i in range(-5, 6): box(cb((i * .9, 0, .003)), (.03, 10, .01), WOODD, bevel=0); box(cb((i * .9, 3.09, 2.6)), (.03, .02, 5.2), WOOD, bevel=0)
cyl(cb((.2, -.2, .012)), 2.3, .02, RUG, v=48); torus(cb((.2, -.2, .02)), 1.9, .04, M('rugring', (240, 220, 150), 1))
FP = empty(cb((-2.4, 2.8, 0))); box((0, 0, 1.15), (2.3, .8, 2.3), STONE, FP, bevel=.08); box((0, -.1, 2.42), (2.7, 1.0, .18), WOODD, FP); box((0, -.36, .72), (1.35, .3, 1.3), M('soot', (22, 18, 16), 1), FP, bevel=0)
for i in range(3): cyl(((i - 1) * .12, -.5, .18 + (i % 2) * .1), .09, 1.0, M('bark', (92, 62, 44), .9), FP, rot=(0, math.pi / 2, (i - 1) * .35))
FLAMES = [cone((0, 0, 0), .17, .62, FIRE if i % 2 else FIRE2, FP) for i in range(8)]; FIREL = point(cb((-2.4, 1.9, .8)), 900, (1, .58, .25), .5)
WIN = empty(cb((2.2, 3.08, 2.7))); WINM = M('win', (30, 40, 110), .5, emit=.6); cyl((0, 0, 0), .85, .04, WINM, WIN, rot=(math.pi / 2, 0, 0), v=48); torus((0, -.03, 0), .85, .1, WOOD, WIN, rot=(math.pi / 2, 0, 0)); box((0, -.04, 0), (1.7, .06, .08), WOOD, WIN, bevel=0); box((0, -.04, 0), (.08, .06, 1.7), WOOD, WIN, bevel=0)
NEST = cb((1.0, .2, 0)); torus((NEST[0], NEST[1], .16), .86, .17, STRAW); cyl((NEST[0], NEST[1], .08), .86, .16, M('hay', (240, 213, 138), 1), v=48)
for i in range(24): a = i * .9; cyl((NEST[0] + math.cos(a) * .95, NEST[1] + math.sin(a) * .95, .2 + (i % 3) * .06), .015, .5, STRAW, rot=(math.pi / 2 + (i % 5 - 2) * .2, 0, a + 1.4), v=6)
NZ = .2                                                       # the nest floor: the cobra lies on it
box(cb((-1.6, 3.0, 3.4)), (1.5, .3, .08), WOOD); [cyl(cb((-2.1 + i * .5, 2.95, 3.62)), .13, .36, M('jar%d' % i, c, .3), v=24) for i, c in enumerate(((210, 90, 80), (90, 150, 200), (230, 190, 90)))]
DOOR = empty(cb((-3.89, -.6, 0))); box((0, 0, 1.3), (.04, 1.5, 2.6), M('doorlight', (210, 235, 250), .5, emit=3), DOOR, bevel=0); DOORL = area(cb((-3.7, -.6, 1.3)), 0, 1.6, (.85, .93, 1), cb((0, -.6, .6)))
CL = [area(cb((2.5, -5, 4.5)), 320, 5, (1, .86, .7), cb((0, 0, .8))), area(cb((-3, -4, 3)), 90, 4, (.7, .8, 1), cb((0, 0, .8)))]; WSUN = area(cb((2.2, 2.6, 2.7)), 0, 1.5, (1, .93, .78), cb((.4, -.6, 0)))
BOWL = empty(cb((0, 0, 0))); cyl((0, 0, .08), .26, .16, BOWLM, BOWL); cyl((0, 0, .155), .22, .03, SEED, BOWL)

# ------------------------------------------------------------------ the mountain (x around 80)
use('mount'); MO = 80.0; SL = math.radians(24)
slope = box((MO + 3 * math.sin(SL), 6, -3 * math.cos(SL)), (40, 60, 6), GRASS, rot=(0, -SL, 0), bevel=0)
def on_slope(u): x = lerp(-3.2, 2.6, u); return V((MO + x, 0, x * math.tan(SL) + .45 / math.cos(SL) * 0 + 3 / math.cos(SL) - 3 + x * 0))
for x, y, hh in ((-7, 26, 13), (4, 30, 17), (13, 24, 11)): cone((MO + x, y, hh / 2 - 2), hh * .55, hh, PEAK, v=5); cone((MO + x, y, hh - 2 - hh * .14), hh * .16, hh * .29, SNOW, v=5)
HERB = empty((0, 0, 0)); [ball((math.sin(a) * .1, 0, .2), (.07, .02, .2), mats()['LEAF'], HERB, rot=(0, a, 0)) for a in (-.7, -.25, .25, .7)]
ML = [sun((50, 0, -30), 4, (1, .96, .88)), area((MO - 6, -6, 4), 300, 8, (.8, .88, 1), (MO, 0, 1))]

# ------------------------------------------------------------------ the river (x around 120)
use('river'); RO = 120.0
box((RO, -48.2, -.5), (200, 100, 1), SAND, bevel=.12); box((RO, 51.6, -.6), (200, 100, 1), WATER, bevel=0)
box((RO, 40, 1.5), (200, 8, 3), ROCK, bevel=.6)
for x, y in ((-3.2, 2.4), (-2.8, 2.7), (3.4, 2.2), (3.0, 2.6), (-.6, 3.4)): cyl((RO + x, y, .8), .025, 1.8, GRASS, v=8); ball((RO + x, y, 1.6), (.05, .05, .16), WOODD, seg=10)
CR = empty((RO, 0, 0)); CRU = empty((0, 0, .1), CR); CRL = empty((0, 0, .08), CR)        # the crocodile's head looks along -y
ball((0, .9, .0), (.5, 1.2, .34), CROC, CR); ball((0, -.2, .12), (.36, .5, .2), CROC, CRU); box((0, -.95, .1), (.5, 1.3, .16), CROC, CRU, bevel=.07); box((0, -.9, -.05), (.46, 1.2, .12), CROC2, CRL, bevel=.05)
for s in (-1, 1):
    ball((s * .22, -.1, .32), .12, CROC, CRU); ball((s * .25, -.17, .34), .07, mats()['CEYE'], CRU); ball((s * .26, -.23, .34), (.02, .02, .05), DARK, CRU, seg=10); ball((s * .12, -1.55, .2), .03, DARK, CRU, seg=8)
    for i in range(7): cone((s * .23, -.4 - i * .17, 0), .035, .11, WHITE, CRU, rot=(math.pi, 0, 0), v=8); cone((s * .21, -.45 - i * .17, .03), .03, .09, WHITE, CRL, v=8)
ROCKS = ball((0, 0, 0), (.16, .13, .11), STONE, seg=12); RL = [sun((58, 0, 40), 3.6, (1, .9, .76)), area((RO - 5, -6, 3), 260, 8, (.78, .86, 1), (RO, 0, 1))]

W_ = bpy.data.worlds.new('w'); S.world = W_; W_.use_nodes = True; BG = W_.node_tree.nodes['Background']
use('chars'); HEN = make_hen(); COB = make_cobra()
FLY = [cone((0, 0, 0), .04, .34, mats()['THORN'], v=10) for _ in range(4)]; FEATH = [ball((0, 0, 0), (.05, .02, .13), mats()['F'], seg=12) for _ in range(6)]
ICON = [empty(), empty(), make_heart(None, (0, 0, 0), .2)]
cyl((0, 0, 0), .26, .05, WHITE, ICON[0], rot=(math.pi / 2, 0, 0)); torus((0, 0, 0), .26, .035, DARK, ICON[0], rot=(math.pi / 2, 0, 0)); box((0, -.04, .09), (.03, .02, .2), DARK, ICON[0], bevel=0); box((.06, -.04, 0), (.14, .02, .03), DARK, ICON[0], bevel=0)
for k, (z, r) in enumerate(((.16, -.5), (-.14, -.5))): box((.03 - k * .06, 0, z), (.12, .06, .4), GOLDM, ICON[1], rot=(0, r, 0), bevel=.01)
HEARTS = [make_heart(None, (0, 0, 0), .1) for _ in range(3)]; LEAFB = empty(); [ball((math.sin(a) * .1, 0, .16), (.07, .02, .18), mats()['LEAF'], LEAFB, rot=(0, a, 0)) for a in (-.6, 0, .6)]
bpy.ops.object.camera_add(); CAM = bpy.context.object; S.camera = CAM; CAM.data.sensor_fit = 'VERTICAL'; CAM.data.dof.use_dof = True

# ------------------------------------------------------------------ the film
def hide(o, h=True): o.scale = (0, 0, 0) if h else (1, 1, 1)
def yaw_to(dx, dy): return math.atan2(dx, -dy)                 # the hen's yaw so its front points along (dx, dy)
def cam(pos, look, lens, fstop=3.2, focus=None, age=0, off=(0, 0, 0), shake=0, t=0):
    p = V(pos); lk = V(look); push = 1 - .06 * (1 - math.exp(-age / 2.5)); p = lk + (p - lk) * push + V((math.sin(t * .5) * .03, 0, math.sin(t * .4) * .02)) + V((math.sin(t * 85) * shake, 0, math.cos(t * 70) * shake))
    CAM.location = p + V(off); CAM.rotation_euler = (lk - p).to_track_quat('-Z', 'Y').to_euler(); CAM.data.lens = lens; CAM.data.shift_y = -.03; CAM.data.dof.focus_distance = (V(focus or look) - p).length; CAM.data.dof.aperture_fstop = fstop
def shot(c, width, lens=45, elev=.12, az=0, **k):          # frame `width` metres around the point c
    d = width * lens / 13.5; cam((c[0] + math.sin(az) * d, c[1] - math.cos(az) * d * math.cos(elev), c[2] + d * math.sin(elev)), c, lens, **k)
BASE = {}
def show(o): o.scale = BASE.get(o.name, (1, 1, 1))
def light(mode):
    for n in ('desert', 'night', 'dawn', 'coop', 'mount', 'river'): COL[n].hide_render = True
    c, s = {'night': ((.03, .045, .16), .5), 'moral': ((.008, .012, .05), .25), 'dawn': ((.62, .5, .5), .6), 'coop': ((.03, .025, .02), .25), 'coopday': ((.2, .2, .22), .5), 'mount': ((.45, .68, 1), 1.1), 'river': ((.8, .6, .5), 1.0)}[mode]
    BG.inputs['Color'].default_value = (*c, 1); BG.inputs['Strength'].default_value = s
    for n in {'night': ('desert', 'night'), 'moral': ('desert', 'night'), 'dawn': ('desert', 'dawn'), 'coop': ('coop',), 'coopday': ('coop',), 'mount': ('mount',), 'river': ('river',)}[mode]: COL[n].hide_render = False
    for l, e in zip(NL, (900, 160, 260)): l.data.energy = 0 if mode == 'moral' else e
    SPOT.data.energy = 900 if mode == 'moral' else 0; RIM.data.energy = 1500 if mode == 'moral' else 0
def fire(t, on, day):
    FIREL.data.energy = (900 + math.sin(t * 11) * 90 + math.sin(t * 17) * 60) * on
    for k, f in enumerate(FLAMES): s = on * (.75 + .35 * abs(math.sin(t * 7 + k * 1.3))); f.location = ((k - 3.5) * .11, -.42, .3 + .31 * s); f.scale = (max(.01, on), max(.01, on), max(.01, s))
    WSUN.data.energy = 2200 * day; CL[0].data.energy = lerp(320, 420, day); b = WINM.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (lerp(.03, .5, day), lerp(.05, .75, day), lerp(.3, 1, day), 1); b.inputs['Emission Strength'].default_value = lerp(.6, 6, day)
NB = (NEST[0], NEST[1]); HC = V((CO - 1.05, -.5, 0))                                        # where the hen stands in the coop
TH5 = (.3, .45, .58, .72, .86)
def pose(t):
    i = 0
    while i + 1 < len(L) and L[i + 1] <= t: i += 1
    a = t - L[i]; tng = 1
    for o in FLY + FEATH + HEARTS + [BOWL, LEAFB, HERB, ROCKS] + ICON:
        if o.name not in BASE: BASE[o.name] = tuple(o.scale)
        o.scale = (0, 0, 0)
    CACTUS.location = (.2, .3, 0)
    DOORL.data.energy = 0; hide(DOOR)
    if i <= 3:      # night: the cobra is stuck on the cactus, the hen comes and asks, he says nothing
        light('night'); cx, cy = .2, .3; w = math.sin(t * 6) * .05
        sp = [(cx - .9, cy - .9, R0), (cx - .5, cy - .6, R0), (cx - .1, cy - .42, .2), (cx + .34, cy - .2, .5), (cx + .42, cy + .2, .75), (cx + .1, cy + .42, .95), (cx - .3, cy + .2, 1.1), (cx - .36, cy - .2, 1.22), (cx - .0, cy - .42, 1.3), (cx + .42, cy - .36, 1.26 + w), (cx + .84, cy - .3, 1.2 + w), (cx + 1.1, cy - .42, .95 + w * 2), (cx + 1.26, cy - .6, .68 + w * 3)]
        stop = W(2, 'שאלה', -.3); wk = 1 - seg(t, stop - .3, stop) if i == 2 else (1 if i < 2 else 0); hx = lerp(4.8, 2.45, ease(seg(t, L[2], stop))) if i >= 2 else 9; q0 = W(2, 'למה'); talk = pulse(t, q0, E[2], .1) * abs(math.sin(t * 15)) if i == 2 else 0
        shut = seg(t, L[3] + .1, L[3] + .5) if i == 3 else 0
        fr = pose_cobra(COB, t, sp, 0, lid=max(.45, shut), thorns=TH5, tear=1 if i < 3 else 0, head_dir=(.8 - shut * .2, -.5 - shut * .2, -.45 - shut * .35), angry=0)
        pose_hen(HEN, t, pos=(hx, .25, 0), yaw=yaw_to(-1, -.3), walk=wk, look=(0, .25), brow=.8 * (1 - wk), beak=talk, head=(-.12 * (1 - wk) + talk * .04, 0, .08 * (1 - wk)), squash=pulse(t, stop, stop + .3, .1) * .5 if i == 2 else 0)
        if i == 0: shot((.55, 0, 1.0), 3.3, age=a, t=t)
        elif i == 1: hp_ = fr[-12][0]; shot((hp_[0] - .15, hp_[1], hp_[2] + .12), 1.9, 60, az=.2, fstop=2.6, age=a, t=t)
        elif i == 2: shot((1.35, 0, .95), 3.8, age=a, t=t)
        else: hp_ = fr[-12][0]; shot((hp_[0] - .1, hp_[1], hp_[2] + .08), 1.5, 60, az=.2, fstop=2.6, age=a, t=t)
    elif i == 4:    # home: the thorns come out one by one, bandages, food
        light('coop'); fire(t, 1, 0); t1, t2, t3 = W(4, 'שלפה'), W(4, 'חבשה'), W(4, 'והאכילה'); each = (t2 - t1) / 4; us = (.35, .5, .65, .8)
        left = tuple(u for j, u in enumerate(us) if t < t1 + j * each + .12); nb = 0 if t < t2 else min(3, 1 + int((t - t2) / .22)); face = math.pi + .25
        fr = pose_cobra(COB, t, coiled(NB, face, .55, math.sin(t * 2) * .03, z0=NZ), face, lid=lerp(.6, .25, seg(t, t3, t3 + .6)), thorns=left, bands=(.42, .6, .78)[:nb], tear=1 if t < t2 else 0, tongue=t > t3 + .4, angry=0)
        pull = 0
        for j, u in enumerate(us):
            tt = t - (t1 + j * each + .12); pull = max(pull, pulse(t, t1 + j * each - .18, t1 + j * each + .3, .15))
            if 0 < tt < .8: p = V(fr[int(u * (rig.NR - 1))][0]); k = tt / .8; FLY[j].location = p + V((-1.0 * k, -.5 * k, .9 * math.sin(k * math.pi) + .2 - k * .5)); FLY[j].rotation_euler = (k * 9, k * 5, 0); show(FLY[j])
        act = max(pull, pulse(t, t2, t2 + .8, .15), pulse(t, t3, t3 + 1.1, .2)); bk = eout(seg(t, t3, t3 + .5))
        if t > t3: show(BOWL); BOWL.location = (CO + lerp(-.9, .05, bk), -.95, 0)
        pose_hen(HEN, t, pos=HC + V((.25 + pull * .22, 0, 0)), yaw=yaw_to(1, -.35), look=(.1, -.25), brow=.5 * (1 - seg(t, t2, t3)), lean=pull * .22, head=(pull * .25, 0, 0), wing=(.15 * act, .75 * act), beak=pull * .5, low=seg(t, t3, t3 + .5) * .5)
        shot((CO + .1, 0, .9), 3.5, age=a, t=t)
    elif i in (5, 6):   # the next morning he crawls for the door; she asks again; he turns his head away
        light('coopday'); fire(t, 0, 1); hide(DOOR, False); DOORL.data.energy = 500; d5 = L[6] - L[5]
        hx = lerp(.0, -1.35, ease(seg(t, L[5] + .2, L[6] - .3))); sh = W(6, 'ושוב'); away = ease(seg(t, sh, sh + .5)) if i == 6 else 0
        pose_cobra(COB, t, lying((CO + hx, -.75), math.pi + .05, t * 5 if i == 5 else 3, amp=.26, lift=.1 + .25 * (i == 6)), math.pi, lid=max(.4, away * .95), bands=(.42, .6, .78), head_dir=(-1 + away * .6, -.1 - away * .9, .1), angry=0)
        ent = ease(seg(t, L[5] + d5 * .45, L[5] + d5 * .85)); hp = V((CO + lerp(4.6, .75, ent), .95, 0)); wk = 1 - seg(t, L[5] + d5 * .75, L[5] + d5 * .85) if i == 5 else 0; q1 = W(6, 'שאלה')
        talk = pulse(t, L[6], q1, .1) * abs(math.sin(t * 15)) if i == 6 else 0
        pose_hen(HEN, t, pos=hp, yaw=yaw_to(-1, -.55), walk=wk, look=(0, -.3), brow=-.3 * (i == 5) + .8 * (i == 6), beak=talk + (.5 * pulse(t, L[6] - .5, L[6], .1) if i == 5 else 0), head=(talk * .05 + .1 * (i == 6), 0, 0), wing=(0, .5 * pulse(t, L[6], q1, .2)) if i == 6 else (0, 0))
        shot((CO - .25, 0, .8), 3.6 if i == 5 else 3.3, age=a, t=t)
    elif i == 7:    # up the mountain for healing leaves, then days of care
        cut = W(7, 'וטיפלה', -.15)
        if t < cut:
            light('mount'); g0 = W(7, 'הביאה'); u = ease(seg(t, L[7], g0)); got = seg(t, g0, g0 + .3); top = V((MO + 2.75, 0, 0))
            def gz(x): return (x - MO) * math.tan(SL)
            x = lerp(MO - 1.9, MO + 1.2, u); hp = V((x, 0, gz(x))); HERB.location = (MO + 1.95, -.2, gz(MO + 1.95)); HERB.scale = (0, 0, 0) if got > .5 else (1.6, 1.6, 1.6)
            if got > .5: LEAFB.scale = (1.3, 1.3, 1.3); LEAFB.location = hp + V((.75, -.25, 1.15)); LEAFB.rotation_euler = (0, .5, 0)
            pose_hen(HEN, t, pos=hp, yaw=yaw_to(1, -.3), walk=1 - got, lean=.0, roll=-SL * .6, look=(0, .3), wing=(0, .3 * got), beak=.3 * got, head=(-.15, 0, 0))
            pose_cobra(COB, t, lying((MO + 60, 60), 0), 0)
            shot((hp.x + .5, 0, hp.z + 1.0), 3.8, age=a, t=t)
        else:
            u = seg(t, cut, L[8]); day = .5 - .5 * math.cos(u * math.pi * 4); light('coopday' if day > .5 else 'coop'); fire(t, 1 - day, day); face = math.pi + .25
            pose_cobra(COB, t, coiled(NB, face, .7, math.sin(t * 2) * .03, z0=NZ), face, lid=.25, bands=(.42, .6, .78), leaves=(.42, .6, .78), tongue=1, angry=0)
            pose_hen(HEN, t, pos=HC + V((.3, 0, 0)), yaw=yaw_to(1, -.35), look=(.1, -.2), wing=(0, .4 + .3 * math.sin(t * 5)), low=.4, head=(.08, 0, 0))
            shot((CO + .1, 0, .9), 3.5, age=t - cut, t=t)
    elif i in (8, 9):   # the river: the crocodile, then the hen and the stone
        light('river'); c0 = W(8, 'תנין', -.3); th = W(9, 'אבן', .3); hit = th + .45; u = eout(seg(t, c0, c0 + .7)); gone = eout(seg(t, hit + .15, hit + 1.3)) if i == 9 else 0
        cp = V((RO - .25, .45, 0)); face = .9; scare = seg(t, c0, c0 + .2); cd = V((-1.5, -1.6, 0)).normalized(); cpos = V((RO + 2.8, 3.6, -.45)).lerp(V((RO + 1.35, 1.9, .0)), u) + V((2.2, 2.4, -.5)) * gone
        CR.location = cpos; CR.rotation_euler = (0, 0, math.atan2(cd.x, -cd.y)); CR.scale = (1.5, 1.5, 1.5); op = (.15 + .85 * u * (.85 + .15 * math.sin(t * 9))) if t < hit or i == 8 else .1; CRU.rotation_euler = (op * .45, 0, 0); CRL.rotation_euler = (-op * .3, 0, 0)
        pose_cobra(COB, t, coiled((cp.x, cp.y), face, .6, math.sin(t * 2) * .03 - scare * .0, reach=(cp.x - .5, cp.y - .5, .9, .5 * scare * (1 - gone))), face, lid=0 if scare and not gone else .3, bands=(.6,), tongue=not scare, angry=0, hood=.5 * scare * (1 - gone))
        if i == 9:
            ent = eout(seg(a, 0, .55)); hp = V((RO + lerp(-5, -1.4, ent), -.4, 0)); wind = seg(t, L[9] + .5, th); thr = seg(t, th, th + .25)
            pose_hen(HEN, t, pos=hp, yaw=yaw_to(1, -.45), walk=1 - seg(a, .4, .55), wing=(0, wind * (1 - thr) * 1.1 + thr * (1 - seg(t, th + .25, th + .6)) * .3), brow=-.8, look=(0, .2), lean=-.15 * wind * (1 - thr) + .2 * thr * (1 - seg(t, th + .2, th + .6)), beak=.4 * pulse(t, hit, hit + 1, .2))
            hand = hp + V((.6, -.1, 1.2 + .5 * wind)); tgt = cpos + V((-.9, -1.0, .45)); k = seg(t, th, hit)
            if t < hit: ROCKS.scale = BASE[ROCKS.name] if t > L[9] + .45 else (0, 0, 0); ROCKS.location = hand.lerp(tgt, k) + V((0, 0, 1.1 * math.sin(k * math.pi))); ROCKS.rotation_euler = (k * 7, k * 4, 0)
            elif t < hit + .5: k2 = (t - hit) / .5; show(ROCKS); ROCKS.location = tgt + V((-.6 * k2, -.3 * k2, .7 * math.sin(k2 * math.pi) - .3 * k2))
            if hit < t < hit + .3: CR.rotation_euler = (0, .25 * math.sin((t - hit) * 30), CR.rotation_euler[2])
        else: pose_hen(HEN, t, pos=(RO - 60, 60, 0))
        shot((RO + (.45 if i == 8 else .0), .6, .7), 3.2 if i == 8 else 3.7, elev=.16, age=a, t=t, shake=.03 * pulse(t, hit, hit + .3, .05) if i == 9 else 0)
    elif i in (10, 11, 12):   # healed; she turns to lead him home; he strikes
        light('dawn'); CACTUS.location = (3.3, 2.6, 0); cpos = (1.05, .1); face = math.pi + .55; turn = W(11, 'והסתובבה'); b = W(12, 'הכיש', -.05); turned = ease(seg(t, turn, turn + .45)) if i >= 11 else 0
        rise = lerp(.5, 1.25, back(seg(a, 0, .9))) if i == 10 else 1.25; hx = -.75 - seg(t, turn + .45, b) * .35 if i >= 11 else -.75; hp = V((hx, -.1, 0))
        wind = ease(seg(t, b - .55, b - .12)); hitk = seg(t, b - .12, b); rec = ease(seg(t, b + .3, b + 1.0)); rk = max(0, hitk - .0) * (1 - rec); hurt = 1.0 if t >= b and i == 12 else 0.0; fall = ease(seg(t, b + .25, b + .9)) if i == 12 else 0
        neck = hp + V((.16, .05, 1.08))
        pose_cobra(COB, t, coiled(cpos, face, rise - wind * .25 * (1 - hitk), math.sin(t * 1.8) * .04 * (1 - hitk) + wind * .18 * (1 - hitk), reach=(neck.x + .1, neck.y, neck.z + .05, rk) if rk > 0 else None), face, hood=(seg(a, .3, 1.0) if i == 10 else 1) * (1 - .55 * rk), lid=.1 if i == 10 else lerp(.15, .45, seg(t, turn, turn + .5)), tongue=i != 12, mouth=seg(t, b - .2, b - .05) * (1 - seg(t, b + .25, b + .5)), angry=0 if i == 10 else seg(t, turn, turn + .5))
        yw = yaw_to(1, -.3) * (1 - turned) + yaw_to(-1, -.3) * turned if turned < 1 else yaw_to(-1, -.3); talk = pulse(t, L[11], W(11, 'אמרה'), .1) * abs(math.sin(t * 15)) if i == 11 else 0
        pose_hen(HEN, t, pos=hp, yaw=yw + turned * (1 - turned) * 2.2, look=(0, .2 * (1 - hurt)), low=.6 if i == 10 else .3 * (1 - turned) * (i == 11), brow=-.2 * (i == 10) + hurt * .9, wing=(.5 + .5 * math.sin(t * 12), .5 + .5 * math.sin(t * 12 + 1)) if i == 10 else (hurt * (1 - fall) * .9, hurt * (1 - fall) * .9), beak=talk + hurt * .7 * (1 - fall * .5),
                 walk=.7 if (i >= 11 and t > turn + .45 and not hurt) else 0, head=(talk * .05 - hurt * .25 * (1 - fall), 0, 0), squash=pulse(t, b, b + .3, .06) * .8 + fall * 1.4, lean=fall * .12, lid=fall * .5, blink=not hurt)
        if hurt:
            for j, fo in enumerate(FEATH):
                k = (t - b) / (.8 + j * .08)
                if k < 1: show(fo); fo.location = neck + V(((random.Random(j).random() - .4) * 1.4 * eout(k), -.3 * k, .9 * math.sin(k * 2.6) * (.5 + random.Random(j + 9).random()) - k * k * .7)); fo.rotation_euler = (k * 6, k * 4 * (j % 3), j)
        shot((.15 if i < 12 else -.05, 0, 1.1), 3.4 if i < 12 else 3.6, age=a, t=t, shake=.05 * pulse(t, b, b + .4, .04) if i == 12 else 0)
    elif i == 13:   # on the ground: after all I did for you?
        light('dawn'); CACTUS.location = (3.3, 2.6, 0); talk = pulse(t, L[13], W(13, 'לחשה'), .1) * abs(math.sin(t * 12)) * .6
        pose_hen(HEN, t, pos=(-1.0, -.1, 0), yaw=yaw_to(1, -.7), lean=-.06, squash=1.4, look=(.3, .5), brow=1, lid=.3, beak=talk, tear=1, head=(-.12, 0, .12), wing=(0, .55), blink=False)
        pose_cobra(COB, t, coiled((1.05, .1), math.pi + .55, 1.25, math.sin(t * 1.8) * .04), math.pi + .55, hood=1, lid=.4, angry=1)
        shot((-.95, 0, .9), 2.3, 55, elev=.06, fstop=2.8, age=a, t=t)
    elif i == 14:   # the cobra answers, from below
        light('dawn'); CACTUS.location = (3.3, 2.6, 0); sp = pulse(t, W(14, 'מתי'), E[14], .1) * abs(math.sin(t * 12)); face = math.pi + .5
        pose_cobra(COB, t, coiled((1.15, .1), face, 1.3, math.sin(t * 1.5) * .05), face, hood=1, lid=.4, angry=1, mouth=sp * .5, tongue=sp < .1, head_dir=(-.8, -.5, -.35))
        pose_hen(HEN, t, pos=(-60, 60, 0))
        shot((.9, 0, 1.25), 2.3, 50, elev=-.08, az=-.3, fstop=2.8, age=a, t=t)
    elif i in (15, 16):  # the moral: she gives time, strength and heart to a shadow that never asked
        light('moral'); CACTUS.location = (3.6, 3.0, 0); ws = [W(15, 'זמן'), W(15, 'כוח'), W(15, 'ולב')]; go = ease(seg(t, W(16, 'אף'), E[16] + .8)) if i == 16 else 0; given = 1 if i == 16 else seg(t, ws[0], ws[2] + 1); face = math.pi + .15
        if go > 0: pose_cobra(COB, t, lying((1.3 + go * 5, .3), 0, t * 6, amp=.25, lift=.15), 0, lid=.35, angry=1)
        else: pose_cobra(COB, t, coiled((1.3, .3), face, 1.25, math.sin(t * 1.5) * .04), face, hood=1, lid=.35, angry=1)
        hp = V((-1.2, 0, 0)); act = max(pulse(t, w0 - .1, w0 + .5, .15) for w0 in ws) if i == 15 else 0
        pose_hen(HEN, t, pos=hp, yaw=yaw_to(1, -.3), look=(0, .1 - given * .4), brow=given, wing=(0, act * .9), lid=given * .3, head=(given * .2, 0, 0), tear=i == 16, lean=given * .08)
        if i == 15:
            for j, w0 in enumerate(ws):
                k = seg(t, w0, w0 + 1.2)
                if 0 < k < 1: sc = back(min(1, k * 4)) * (1 - max(0, k - .8) * 5); o = ICON[j]; o.location = (hp + V((.6, -.3, 1.3))).lerp(V((1.1, -.2, 1.7)), ease(k)) + V((0, 0, .5 * math.sin(k * math.pi))); s0 = .2 if j == 2 else 1; o.scale = (sc * s0,) * 3; o.rotation_euler = (0, 0, math.sin(t * 3) * .3)
        shot((.05, 0, 1.05), 3.6, age=a, t=t)
    else:           # she gets up, bandaged, her heart still hers; follow
        light('dawn'); CACTUS.location = (2.4, 3.2, 0); up = ease(seg(a, .2, 1.5)) if i == 17 else 1; wave = i == 18
        pose_hen(HEN, t, pos=(0, -.1, 0), yaw=yaw_to(.25, -1), squash=1.4 * (1 - up) + (.3 * math.sin(t * 5) if wave else 0), head=(.3 * (1 - up), 0, 0), look=(0, .1), brow=.8 * (1 - up), low=.55 * up, band=True, heart=up, wing=(.8 + .3 * math.sin(t * 11), .1) if wave else (0, 0), beak=.3 if wave else 0)
        pose_cobra(COB, t, lying((60, 60), 0), 0)
        if wave:
            for j, ho in enumerate(HEARTS): u = ((t - L[18]) * .45 + j * .33) % 1; k = .1 * math.sin(u * math.pi); ho.scale = (k, k, k); ho.location = ((j - 1) * .75 + math.sin(u * 6 + j) * .08, -.4, 2.0 + u * 1.0)
        shot((0, 0, .95), 2.6 if i == 17 else 2.3, 50, fstop=2.8, age=a, t=t)
    return i

S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = SAMPLES; S.cycles.use_denoising = True; S.cycles.max_bounces = 4; S.cycles.diffuse_bounces = 2; S.cycles.glossy_bounces = 2; S.cycles.transmission_bounces = 2; S.render.use_persistent_data = True
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 1080, 1920, PCT; S.render.fps = FPS
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 95
os.makedirs(OUT, exist_ok=True)
if __name__ == '__main__':
    NF = int(END * FPS); frames = range(0, NF)
    if arg('chunk', ''): ci, cn = [int(x) for x in arg('chunk', '').split('/')]; frames = range(ci * NF // cn, (ci + 1) * NF // cn)
    if arg('list', ''): frames = [int(x) for x in arg('list', '').split(',')]
    print('frames', len(frames), 'of', NF)
    for f in frames:
        pose(f / FPS); S.render.filepath = os.path.abspath(os.path.join(OUT, 'f%05d' % f)); bpy.ops.render.render(write_still=True)
    print('done')
