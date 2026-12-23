"""9005, the hen and the cobra who never asked: the film in Blender (Cycles), every frame a function of the time.
   python3 explainers/blender/story9005.py -- --chunk 3/16 --out frames [--samples 32] [--pct 75]
   python3 explainers/blender/story9005.py -- --list 30,300 --out out/b9005 --samples 8 --pct 30
Times come from explainers/dubs/9005.voice.json (the dub's line starts; a draft until the dub exists)."""
import bpy, sys, math, random, json, os
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rig
from rig import M, ball, cone, cyl, box, torus, empty, tube, add, make_hen, pose_hen, make_cobra, pose_cobra, coiled, leave, loft, _prof, make_heart, R0, mats
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
arg = lambda k, d: A[A.index('--' + k) + 1] if '--' + k in A else d
OUT = arg('out', 'out/b9005'); SAMPLES = int(arg('samples', 32)); PCT = int(arg('pct', 75)); FPS = 24
VOICE = json.load(open(os.path.join(HERE, '..', 'dubs', '9005.voice.json'))); L = [l['start'] for l in VOICE['lines']]; E = [l['end'] for l in VOICE['lines']]; END = VOICE['duration'] + .8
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
DOOR = empty(cb((-3.89, -.6, 0))); box((0, 0, 1.3), (.04, 1.5, 2.6), M('doorlight', (210, 235, 250), .5, emit=3), DOOR, bevel=0); [box((.03, y, 1.32), (.14, .14, 2.7), WOOD, DOOR) for y in (-.8, .8)]; box((.03, 0, 2.68), (.16, 1.9, .16), WOOD, DOOR); DOORL = area(cb((-3.7, -.6, 1.3)), 0, 1.6, (.85, .93, 1), cb((0, -.6, .6)))
CL = [area(cb((2.5, -5, 4.5)), 320, 5, (1, .86, .7), cb((0, 0, .8))), area(cb((-3, -4, 3)), 90, 4, (.7, .8, 1), cb((0, 0, .8)))]; WSUN = area(cb((2.2, 2.6, 2.7)), 0, 1.5, (1, .93, .78), cb((.4, -.6, 0)))
BOWL = empty(cb((0, 0, 0))); cyl((0, 0, .08), .26, .16, BOWLM, BOWL); cyl((0, 0, .155), .22, .03, SEED, BOWL)

# ------------------------------------------------------------------ the mountain (x around 80)
use('mount'); MO = 80.0; SL = math.radians(24)
slope = box((MO + 3 * math.sin(SL), 6, -3 * math.cos(SL)), (40, 60, 6), GRASS, rot=(0, -SL, 0), bevel=0)
def on_slope(u): x = lerp(-3.2, 2.6, u); return V((MO + x, 0, x * math.tan(SL) + .45 / math.cos(SL) * 0 + 3 / math.cos(SL) - 3 + x * 0))
for x, y, hh in ((-7, 26, 13), (4, 30, 17), (13, 24, 11)): cone((MO + x, y, hh / 2 - 2), hh * .55, hh, PEAK, v=5); cone((MO + x, y, hh - 2 - hh * .14), hh * .16, hh * .29, SNOW, v=5)
HERB = empty((0, 0, 0)); [ball((math.sin(a) * .1, 0, .2), (.07, .02, .2), M('herb%d' % i, (46, 140, 70), .6, sss=.2), HERB, rot=(0, a, 0)) for i, a in enumerate((-.7, -.25, .25, .7))]; [ball((x, -.03, z), .055, PINK, HERB, seg=14) for x, z in ((-.2, .36), (.02, .43), (.2, .36))]
ML = [sun((50, 0, -30), 4, (1, .96, .88)), area((MO - 6, -6, 4), 300, 8, (.8, .88, 1), (MO, 0, 1))]

# ------------------------------------------------------------------ the river (x around 120)
use('river'); RO = 120.0
box((RO, -48.2, -.5), (200, 100, 1), SAND, bevel=.12); box((RO, 51.6, -.6), (200, 100, 1), WATER, bevel=0)
for x, r in ((-16, 9), (-5, 7), (5, 8), (15, 9), (26, 10)): ball((RO + x, 46, -r * .45), (r * 1.2, r * .8, r), ROCK if x % 2 else SAND2)
for x, y in ((-3.2, 2.4), (-2.8, 2.7), (3.4, 2.2), (3.0, 2.6), (-.6, 3.4)): cyl((RO + x, y, .8), .025, 1.8, GRASS, v=8); ball((RO + x, y, 1.6), (.05, .05, .16), WOODD, seg=10)
CR = empty((RO, 0, 0)); CRH = empty((0, 0, .06), CR); CRH.rotation_euler = (0, 0, math.pi); CRU = empty((0, 0, 0), CRH); CRL = empty((0, 0, -.02), CRH)     # CR looks along -y
CEY = M('croceye', (255, 206, 40), .12, emit=.2); CMOU = M('crocmouth', (176, 54, 66), .5, sss=.2)
loft(_prof((.33, .37, .33, .26, .235, .25, .21), (.24, .27, .2, .15, .125, .14, .11), -.25, 1.32), CROC, CRU, 1); loft(_prof((.31, .345, .31, .245, .22, .225, .185), (.17, .16, .13, .1, .085, .08, .06), -.25, 1.26), CROC2, CRL, -1)
ball((0, .5, -.004), (.235, .66, .022), CMOU, CRU); ball((0, .5, .004), (.215, .62, .022), CMOU, CRL); ball((0, .42, .03), (.12, .45, .03), M('croctongue', (232, 110, 120), .5, sss=.3), CRL)
def _w(y, ws): k = (y + .25) / 1.57 * (len(ws) - 1); q = min(int(k), len(ws) - 2); return ws[q] + (ws[q + 1] - ws[q]) * (k - q)
for sd in (-1, 1):
    ball((sd * .19, .1, .25), .125, CROC, CRU); ec = empty((sd * .205, .165, .285), CRU); ec.rotation_euler = (0, 0, sd * -.45); ball((0, 0, 0), .1, CEY, ec); ball((0, .078, 0), (.02, .03, .06), DARK, ec, seg=16); ball((.02, .1, .035), .014, WHITE, ec, seg=8)
    lid = ball((0, .0, .055), (.118, .11, .062), CROC, ec); lid.rotation_euler = (.25, sd * .5, 0); ball((sd * .085, 1.2, .125), (.045, .06, .035), CROC, CRU, seg=16); ball((sd * .09, 1.245, .145), (.016, .02, .012), DARK, CRU, seg=8)
    for q in range(8): y = .2 + q * .135; cone((sd * (_w(y, (.33, .37, .33, .26, .235, .25, .21)) - .035), y, -.055), .034, .12 if q % 3 else .16, WHITE, CRU, rot=(math.pi, 0, 0), v=10)
    for q in range(7): y = .27 + q * .135; cone((sd * (_w(y, (.31, .345, .31, .245, .22, .225, .185)) - .05), y, .05), .03, .11, WHITE, CRL, v=10)
    ball((sd * .5, .55, -.12), (.17, .3, .15), CROC, CR); ball((sd * .56, .25, -.2), (.13, .2, .06), CROC, CR)
    for q in range(6): cone((sd * .13, .25 + q * .26, .36 - q * .03), .06, .15, CROC2, CR, scale=(.6, 1, 1), v=10)
for x in (-.1, .1): cone((x, 1.2 - .06, -.05), .028, .1, WHITE, CRU, rot=(math.pi, 0, 0), v=10)
ball((0, .95, -.02), (.52, 1.25, .4), CROC, CR); ball((0, .2, .0), (.4, .5, .3), CROC, CR); ball((0, .7, -.12), (.46, 1.1, .34), CROC2, CR)
ROCKS = ball((0, 0, 0), (.16, .13, .11), STONE, seg=12); RL = [sun((58, 0, 40), 3.6, (1, .9, .76)), area((RO - 5, -6, 3), 260, 8, (.78, .86, 1), (RO, 0, 1))]

W_ = bpy.data.worlds.new('w'); S.world = W_; W_.use_nodes = True; BG = W_.node_tree.nodes['Background']
use('chars'); HEN = make_hen(); COB = make_cobra()
FLY = [cone((0, 0, 0), .04, .34, mats()['THORN'], v=10) for _ in range(4)]; FEATH = [ball((0, 0, 0), (.05, .02, .13), mats()['F'], seg=12) for _ in range(6)]
ICON = [empty(), empty(), make_heart(None, (0, 0, 0), .2)]
cyl((0, 0, 0), .26, .05, WHITE, ICON[0], rot=(math.pi / 2, 0, 0)); torus((0, 0, 0), .26, .035, DARK, ICON[0], rot=(math.pi / 2, 0, 0)); box((0, -.04, .09), (.03, .02, .2), DARK, ICON[0], bevel=0); box((.06, -.04, 0), (.14, .02, .03), DARK, ICON[0], bevel=0)
BP = [(.06, .34), (-.2, -.04), (-.02, -.04), (-.1, -.34), (.2, .08), (.02, .08), (.14, .34)]; bm_ = bpy.data.meshes.new('bolt'); nb_ = len(BP)      # strength: a lightning bolt
bm_.from_pydata([(x, y, z) for y in (-.05, .05) for x, z in BP], [], [list(range(nb_)), list(range(2 * nb_ - 1, nb_ - 1, -1))] + [[q, q + nb_, (q + 1) % nb_ + nb_, (q + 1) % nb_] for q in range(nb_)]); bm_.update(); bo_ = bpy.data.objects.new('bolt', bm_); S.collection.objects.link(bo_); bo_.data.materials.append(GOLDM); add(bo_, ICON[1])
HEARTS = [make_heart(None, (0, 0, 0), .1) for _ in range(3)]; LEAFB = empty(); [ball((math.sin(a) * .1, 0, .16), (.07, .02, .18), mats()['LEAF'], LEAFB, rot=(0, a, 0)) for a in (-.6, 0, .6)]
bpy.ops.object.camera_add(); CAM = bpy.context.object; S.camera = CAM; CAM.data.sensor_fit = 'VERTICAL'; CAM.data.dof.use_dof = True

# ------------------------------------------------------------------ the film: eight scenes, each ONE continuous camera; scenes dissolve
def yaw_to(dx, dy): return math.atan2(dx, -dy)                 # the hen's yaw so its front points along (dx, dy)
def rig_cam(t, t0, keys, shake=0, fstop=3.5):
    """keys: (time, seconds, (cx, cy, cz, width, azimuth, elevation)); the camera eases from one to the next and never jumps."""
    v = list(keys[0][2])
    for k0, dur, tgt in keys[1:]: k = ease(seg(t, k0, k0 + dur)); v = [lerp(x, y, k) for x, y in zip(v, tgt)]
    cx, cy, cz, w, az, el = v; w *= 1 - .035 * (1 - math.exp(-(t - t0) / 4)); lens = 48; d = w * lens / 13.5
    c = V((cx, cy, cz)); p = c + V((math.sin(az) * math.cos(el) * d, -math.cos(az) * math.cos(el) * d, math.sin(el) * d)) + V((math.sin(t * .5) * .03, 0, math.sin(t * .4) * .02)) + V((math.sin(t * 60) * shake, 0, math.cos(t * 47) * shake))
    CAM.location = p; CAM.rotation_euler = (c - p).to_track_quat('-Z', 'Y').to_euler(); CAM.data.lens = lens; CAM.data.shift_y = -.045; CAM.data.dof.focus_distance = (c - p).length; CAM.data.dof.aperture_fstop = fstop
BASE = {}
def show(o, k=1): o.scale = tuple(x * k for x in BASE.get(o.name, (1, 1, 1)))
LOOKS = {'night': ((.03, .045, .16), .5), 'moral': ((.008, .012, .05), .25), 'dawn': ((.62, .5, .5), .6), 'mount': ((.45, .68, 1), 1.1), 'river': ((.8, .6, .5), 1.0)}
SETS = {'night': ('desert', 'night'), 'moral': ('desert', 'night'), 'dawn': ('desert', 'dawn'), 'coop': ('coop',), 'mount': ('mount',), 'river': ('river',)}
def light(mode, day=0, on=1, t=0):
    for n in ('desert', 'night', 'dawn', 'coop', 'mount', 'river'): COL[n].hide_render = n not in SETS[mode]
    c, s = LOOKS[mode] if mode != 'coop' else (tuple(lerp(a, b, day) for a, b in zip((.03, .025, .02), (.2, .2, .22))), lerp(.25, .45, day))
    BG.inputs['Color'].default_value = (*c, 1); BG.inputs['Strength'].default_value = s
    for l, e in zip(NL, (900, 160, 260)): l.data.energy = 0 if mode == 'moral' else e
    SPOT.data.energy = 600 if mode == 'moral' else 0; RIM.data.energy = 1500 if mode == 'moral' else 0
    if mode == 'coop':
        FIREL.data.energy = (800 + math.sin(t * 5) * 50 + math.sin(t * 7.3) * 40) * on
        for k, f in enumerate(FLAMES): q = on * (.75 + .3 * abs(math.sin(t * 4 + k * 1.3))); f.location = ((k - 3.5) * .11, -.42, .3 + .31 * q); f.scale = (max(.01, on), max(.01, on), max(.01, q))
        WSUN.data.energy = 900 * day; CL[0].data.energy = lerp(320, 230, day); b = WINM.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (lerp(.03, .5, day), lerp(.05, .75, day), lerp(.3, 1, day), 1); b.inputs['Emission Strength'].default_value = lerp(.6, 4, day)
NB = (NEST[0], NEST[1]); AWAY = [(60 + i * .5, 60, R0) for i in range(12)]
def talk(t, a, b): return pulse(t, a, b, .12) * (.5 - .5 * math.cos(t * 13)) if b > a else 0        # a beak that opens and closes smoothly
def walk(t, t0, t1, d):                                      # (how far 0..d, how much it is walking 0..1): speeds up, slows down, and the steps match the ground
    k = seg(t, t0, t1); return ease(k) * d, min(1, 6 * k * (1 - k) * 1.2)

def s_night(t):         # 0-3. once upon a night: stuck on the cactus, crying; she comes and asks; he looks away
    light('night'); cx, cy = .2, .3; w = math.sin(t * 2.6) * .045; q = W(2, 'למה'); st = W(3, 'שתק'); shut = ease(seg(t, st - .25, st + .35))
    sp = [(cx - 2.6, cy - .5, R0), (cx - 1.9, cy - .8, R0), (cx - 1.2, cy - .75, R0), (cx - .6, cy - .62, R0 + .02), (cx - .1, cy - .5, .24), (cx + .33, cy - .3, .48), (cx + .42, cy + .16, .7), (cx + .1, cy + .42, .88), (cx - .32, cy + .22, 1.02), (cx - .38, cy - .2, 1.14), (cx - .02, cy - .44, 1.24), (cx + .4, cy - .42, 1.27 + w * .4), (cx + .78, cy - .42, 1.2 + w), (cx + 1.08, cy - .5, 1.02 + w * 1.6)]
    P = pose_cobra(COB, t, sp, -.5, lid=lerp(.42, 1, shut), low=.2, angry=-.8, thorns=(.42, .53, .64, .75, .86), tear=1, axis=(cx, cy), head_dir=(lerp(.85, .35, shut), lerp(-.55, -.8, shut), lerp(-.25, -.6, shut)), look=(.2 * (1 - shut), .1))
    a0, a1 = L[2] - 1.2, q - .1; d, wk = walk(t, a0, a1, 2.6); tk = talk(t, q, E[2])
    pose_hen(HEN, t, pos=(5.0 - d, .15, 0), yaw=yaw_to(-1, -.35), walk=wk, dist=d, look=(0, -.05), brow=.8 * ease(seg(t, a1 - .3, a1 + .3)), beak=tk, head=(tk * .05 + .06, 0, 0), wing=(0, .35 * pulse(t, q, E[2], .3)))
    rig_cam(t, 0, [(0, 0, (.35, .3, 1.25, 4.3, -.12, .1)), (.4, 3.2, (.95, 0, 1.05, 2.4, .1, .06)), (a0 - .1, 1.7, (1.35, .1, .95, 3.4, 0, .08)), (st - .3, 1.1, (1.45, 0, 1.0, 3.15, .05, .06))])
US = (.38, .52, .66, .8)
def s_home(t):          # 3. thorns out one by one, bandages, food
    light('coop', 0, 1, t); t1, t2, t3 = W(4, 'הוציאה'), W(4, 'חבשה'), W(4, 'והאכילה'); each = (t2 - t1) / 4; f = math.pi + .3; tp = [t1 + j * each + .15 for j in range(4)]
    P = pose_cobra(COB, t, coiled(NB, f, .5, math.sin(t * 1.6) * .03, z0=NZ), f, lid=lerp(.5, .12, seg(t, t3, t3 + .8)), low=.35 * seg(t, t3 + .3, t3 + .8), angry=lerp(-.8, -.2, seg(t, t2, t3)), thorns=tuple(u if t < tp[j] else -1 for j, u in enumerate(US)), tear=t < t2, tongue=t > t3 + .5, bands=(.45, .6, .78))
    for j, o in enumerate(COB['thorns'][:4]):
        if t >= tp[j]: o.scale = (0, 0, 0)
    for j, o in enumerate(COB['bands']): k = back(seg(t, t2 + j * .2, t2 + j * .2 + .3)); o.scale = [x * k for x in o.scale]
    pull = 0
    for j, u in enumerate(US):
        k = (t - tp[j]) / .8; pull = max(pull, pulse(t, tp[j] - .3, tp[j] + .3, .28))
        if 0 < k < 1: p = V(P[int(u * (rig.NR - 1))]); FLY[j].location = p + V((-.9 * k, -.6 * k, .25 + .9 * math.sin(k * math.pi) - k * .6)); FLY[j].rotation_euler = (k * 7, k * 4, 0); show(FLY[j], 1 - max(0, k - .8) * 5)
    act = max(pull * .6, pulse(t, t2 - .1, t2 + .8, .25), pulse(t, t3 - .1, t3 + 1.0, .25)); bk = ease(seg(t, t3 - .1, t3 + .5)); show(BOWL); BOWL.location = (CO + lerp(-1.25, -.1, bk), lerp(-1.0, -.95, bk), 0)
    pose_hen(HEN, t, pos=(CO - .72 + pull * .12, -.4, 0), yaw=yaw_to(1, -.35), look=(-.1, -.2), brow=.5 * (1 - seg(t, t2, t3)), lean=pull * .16, head=(pull * .22, 0, 0), wing=(.1 * act, .8 * act), beak=pull * .5, low=seg(t, t3, t3 + .5) * .5)
    rig_cam(t, L[4], [(0, 0, (CO + .15, 0, .95, 3.0, 0, .12)), (t1 - .3, 2.2, (CO + .3, 0, .9, 2.6, .05, .1)), (t2, 1.5, (CO + .15, 0, .9, 2.85, 0, .11))])
def s_morning(t):       # 4-5. he slides off the nest toward the door, still bandaged, and drops; she hurries over and asks; he shuts his eyes
    light('coop', 1, 0, t); DOOR.scale = (1, 1, 1); DOORL.data.energy = 260; go = L[5] - .1; dn = W(5, 'חלש'); q = W(6, 'אמרה'); st = W(6, 'ושוב'); shut = ease(seg(t, st, st + .5))
    k = ease(seg(t, go, go + .7)); u = seg(t, go + .55, dn + .15); dist = 1.95 * ease(u) * .6 + 1.95 * .4 * u; fall = ease(seg(t, dn - .05, dn + .35))
    path, h = leave(NB, math.pi, .45, k, dist, math.pi, z0=NZ, rim=.36, lift=.24 * (1 - fall))
    pose_cobra(COB, t, path, math.pi, flat=k, bands=(.45, .6, .78), lid=max(lerp(.3, .7, fall), shut), low=.2, angry=-.8, tear=fall > .9, head_dir=(-1, -.35 - .25 * fall, lerp(.05, -.02, fall)) if k > .95 else None)
    DOOR.location = (CO - 3.89, 1.75, 0); DOORL.location = (CO - 3.7, 1.75, 1.3); a0 = dn - 1.75; a1 = L[6] - .05; d, wk = walk(t, a0, a1, 4.0); tk = talk(t, L[6], q - .1)
    pose_hen(HEN, t, pos=(CO + 3.05 - d, 1.25 - .15 * d / 4.0, 0), yaw=yaw_to(-1, -.35), walk=wk, dist=d, look=(0, -.35), brow=.8, beak=tk, wing=(0, .2 * wk + .4 * pulse(t, L[6], q, .3)), head=(.12 * ease(seg(t, a1 - .2, a1 + .3)) + tk * .05, 0, 0))
    rig_cam(t, L[5], [(0, 0, (CO + .55, 0, .95, 2.9, -.05, .14)), (go + .3, 2.2, (CO - 1.45, .3, .85, 3.3, .42, .13)), (st - .3, 1.3, (CO - 1.45, .3, .8, 2.9, .42, .11))])
def gz(x): return (x - MO) * math.tan(SL)
def s_mount(t):         # 6a. up to the top for the herbs
    light('mount'); g0 = W(7, 'קטפה'); d, wk = walk(t, L[7] - .3, g0 - .05, 2.9); x = MO - 1.9 + d; hp = V((x, 0, gz(x))); got = ease(seg(t, g0, g0 + .45)); hx = MO + 1.75; pose_cobra(COB, t, AWAY, 0)
    HERB.location = V((hx, -.2, gz(hx))).lerp(hp + V((.66, -.26, 1.02)), got) + V((0, 0, .25 * math.sin(got * math.pi))); show(HERB, 1.5 - .4 * got)
    pose_hen(HEN, t, pos=hp, yaw=yaw_to(1, -.35), walk=wk, dist=d, look=(0, -.2 + .4 * got), roll=-SL * .35, wing=(0, .75 * ease(seg(t, g0 - .25, g0 + .25))), low=.5 * got, head=(.12 * pulse(t, g0 - .2, g0 + .4, .2), 0, 0), beak=.35 * got)
    rig_cam(t, L[7], [(0, 0, (MO - .9, 0, gz(MO - .9) + 1.05, 3.0, 0, .06)), (L[7], g0 - L[7], (MO + 1.1, 0, gz(MO + 1.1) + 1.05, 2.9, 0, .06))])
def s_care(t):          # 6b. days and nights beside the nest
    c0 = W(7, 'וטיפלה', -.1); u = seg(t, c0, L[8]); day = .5 - .5 * math.cos(u * math.pi * 3); light('coop', day, 1 - day, t); f = math.pi + .3
    pose_cobra(COB, t, coiled(NB, f, .5 + .25 * u, math.sin(t * 1.6) * .03, z0=NZ), f, lid=lerp(.4, .1, u), low=.3, angry=-.3, bands=(.45, .6, .78), leaves=(.5, .66, .84), tongue=1)
    pose_hen(HEN, t, pos=(CO - .72, -.4, 0), yaw=yaw_to(1, -.35), look=(-.1, -.15), wing=(0, .45 + .25 * math.sin(t * 3.4)), low=.45, head=(.08 + .04 * math.sin(t * 3.4), 0, 0))
    rig_cam(t, c0, [(0, 0, (CO + .15, 0, .95, 2.85, 0, .11))])
def s_river(t):         # 8-10. the crocodile lunges out of the water; she grabs a stone and throws it; he still says nothing
    light('river'); c0 = W(8, 'תנין', -.3); gr = W(9, 'תפסה', .1); th = W(9, 'זרקה', .1); hit = th + .4; u = eout(seg(t, c0, c0 + .7)); gone = ease(seg(t, hit + .3, hit + 1.7)); sc = ease(seg(t, c0 + .05, c0 + .4)) * (1 - ease(seg(t, hit + .6, hit + 1.4)))
    cp = (RO - .05, .0); f = -.75; aw = ease(seg(t, L[10] + .3, L[10] + 1.0)); toh = ease(seg(t, hit + .8, hit + 1.5)) * (1 - aw)
    pose_cobra(COB, t, coiled(cp, f, .8, math.sin(t * 1.6) * .03 * (1 - sc), reach=(cp[0] - .42, cp[1] - .1, 1.12, .55 * sc) if sc > 0 else None), f, hood=.8 * sc, lid=max(.1, aw), low=.2 * aw, angry=-1 * sc - .3 * aw, mouth=.45 * sc, bands=(.6,), tongue=t < c0 - .3, head_dir=(lerp(lerp(.6, .9, sc), -.75, toh) + .3 * aw, lerp(lerp(-.8, .1, sc), -.65, toh) - .1 * aw, .05 - .3 * aw))
    cd = V((-1, -.5, 0)).normalized(); cpos = V((RO + 4.4, 3.2, -.75)).lerp(V((RO + 2.25, 1.0, .12)), u) + V((2.4, 2.2, -1.0)) * gone + V((0, 0, .45 * math.sin(seg(t, c0, c0 + .7) * math.pi)))
    snap = .72 + .28 * math.cos((t - c0) * 6); op = ease(seg(t, c0 - .05, c0 + .4)) * snap * (1 - ease(seg(t, hit, hit + .18))); sh = math.sin((t - hit) * 20) * math.exp(-(t - hit) * 5) if t > hit else 0
    CR.location = cpos; CR.rotation_euler = (0, .12 * sh, math.atan2(cd.x, -cd.y) + .1 * sh); CR.scale = (1.2,) * 3; CRU.rotation_euler = (op * .55, 0, 0); CRL.rotation_euler = (-op * .3, 0, 0)
    d, wk = walk(t, L[9] - .2, gr - .1, 3.3); hp = V((RO - 4.7 + d, -.55, 0)); wind = ease(seg(t, gr + .1, th)); thr = ease(seg(t, th, th + .2)); bk = ease(seg(t, th + .35, th + .9)); ask = ease(seg(t, L[10] - .3, L[10] + .3))
    pose_hen(HEN, t, pos=hp, yaw=yaw_to(1, -.35), walk=wk, dist=d, wing=(.15 * wk, max(.35 * pulse(t, gr - .2, gr + .3, .2), 1.3 * wind * (1 - thr) + .75 * thr * (1 - bk))), brow=lerp(-.8, .7, ask), look=(0, .15 - .2 * ask), lean=.25 * pulse(t, gr - .25, gr + .3, .2) - .16 * wind * (1 - thr) + .22 * thr * (1 - bk), head=(-.1 * wind * (1 - thr) + .1 * ask, 0, 0), beak=.6 * pulse(t, th - .05, th + .6, .15))
    bpy.context.view_layer.update(); hand = HEN['wings'][1].matrix_world @ V((.06, -.12, -.56)); tgt = cpos + cd * 1.35 + V((0, -.05, .32)); grd = V((RO - 1.02, -.95, .1)); k = seg(t, th + .08, hit); gk = ease(seg(t, gr - .05, gr + .12)); show(ROCKS)
    if t < hit: ROCKS.location = grd.lerp(hand, gk).lerp(tgt, k) + V((0, 0, .7 * math.sin(k * math.pi))); ROCKS.rotation_euler = (k * 7, k * 4, 0)
    else: k2 = seg(t, hit, hit + .6); t0 = V((RO + 2.25, 1.0, .12)) + cd * 1.35 + V((0, -.05, .32)); ROCKS.location = V((t0.x - .25 * k2, t0.y - .9 * k2, .1 + (t0.z - .1) * (1 - k2) + .5 * math.sin(k2 * math.pi))); ROCKS.rotation_euler = (7 + k2 * 5, 4, 0)
    rig_cam(t, L[8], [(0, 0, (RO + .5, .2, .95, 3.0, 0, .13)), (c0 - .4, .9, (RO + .85, .3, .95, 3.7, 0, .13)), (L[9] - .2, 1.3, (RO + .1, .3, .98, 4.7, 0, .13)), (hit + .8, 1.8, (RO - .6, 0, .95, 3.1, .05, .1))], shake=.03 * pulse(t, hit, hit + .35, .05), fstop=5)
def s_bite(t):          # 9-13. healed; she turns to lead him home; he strikes; she sinks down and asks; he answers. One shot, no cuts
    light('dawn'); CACTUS.location = (3.3, 2.6, 0); base = (1.0, .1); f = math.pi + .5; turn = W(12, 'הסתובבה', -.25); b = W(12, 'הכיש'); q = W(13, 'לחשה'); m0 = W(14, 'מתי')
    rise = lerp(.5, 1.1, ease(seg(t, L[11] - .1, L[11] + 1.2))); tn = ease(seg(t, turn, turn + .8)); mean = ease(seg(t, turn + .3, turn + 1.0)); wind = ease(seg(t, b - .8, b - .17)); hk = ease(seg(t, b - .17, b)); rec = ease(seg(t, b + .3, b + 1.15)); fall = ease(seg(t, b + .2, b + .95)); hurt = 1 if t >= b else 0
    d, wk = walk(t, turn + .7, b - .15, .28); hp = V((-.62 - d, -.12, 0)); nk = V((hp.x + .42, hp.y + .06, 1.08)); rk = hk * (1 - rec); ans = pulse(t, m0, E[14], .15) * (.5 - .5 * math.cos(t * 11))
    pose_cobra(COB, t, coiled(base, f, rise - wind * .22 * (1 - rk), math.sin(t * 1.5) * .05 * (1 - wind), reach=(lerp(base[0] + .5, nk.x, 1 if hk else 0) + .22, nk.y, nk.z + .04, rk) if rk > 0 else ((base[0] + .35, base[1] + .15, 1.35, .45 * wind) if wind > 0 and not hk else None)), f, hood=ease(seg(t, L[11] + .5, L[11] + 1.4)) * (1 - .5 * rk),
               lid=lerp(.05, .28, mean), low=.35 * (1 - mean), angry=lerp(-.1, 1, mean), tongue=(1 - mean) or rec, mouth=max(ease(seg(t, b - .3, b - .1)) * (1 - ease(seg(t, b + .15, b + .5))), ans * .3), head_dir=(-1, -.12, -.05) if rk > .5 else None)
    face = ease(seg(t, L[13] - .15, L[13] + .55)); yw = lerp(lerp(yaw_to(1, -.35), yaw_to(-1, -.4), tn), yaw_to(1, -.75), face); tk = talk(t, W(11, 'בוא'), E[11]) + talk(t, L[13], q - .1) * .6; fl = ease(seg(t, L[11], L[11] + .4)) * (1 - ease(seg(t, L[11] + 1.3, L[11] + 1.8)))
    pose_hen(HEN, t, pos=hp, yaw=yw, look=(0, lerp(.1, .3, face)), low=.6 * (1 - tn), brow=-.2 * fl + ease(seg(t, b, b + .2)), wing=(fl * (.5 + .4 * math.sin(t * 9)) + .8 * pulse(t, b, b + .8, .1), fl * (.5 + .4 * math.sin(t * 9 + 1)) + .8 * pulse(t, b, b + .8, .1) + .25 * pulse(t, W(11, 'בוא'), turn, .3)), beak=tk + .7 * pulse(t, b, b + .7, .1), walk=wk, dist=d,
             head=(tk * .05 - .2 * pulse(t, b, b + .6, .1) + .1 * fall * (1 - face), 0, 0), lean=.12 * pulse(t, b, b + .5, .08), sit=fall, lid=.3 * fall, tear=t > L[13] - .1, blink=not (b - .1 < t < b + .6))
    if hurt:
        for j, fo in enumerate(FEATH):
            k = (t - b) / (1.3 + j * .12); rr = random.Random(j)
            if k < 1: show(fo, 1 - max(0, k - .75) * 4); fo.location = nk + V(((rr.random() - .55) * 1.3 * eout(k), -.25 - .5 * k, .75 * math.sin(min(1, k * 1.7) * math.pi / 2) * (.5 + rr.random()) - k * k * 1.1)); fo.rotation_euler = (k * 5, k * 3 * (j % 3), j)
    rig_cam(t, L[11], [(0, 0, (.35, 0, 1.0, 3.0, 0, .08)), (turn, 1.2, (-.14, 0, 1.0, 3.3, 0, .08)), (b + .5, 1.2, (-.55, 0, .85, 2.3, .05, .07)), (L[14] - .35, .9, (.82, 0, 1.2, 2.2, -.12, -.03))], shake=.035 * pulse(t, b, b + .4, .05))
def s_moral(t):         # 14-15. she gives time, strength and heart; he slides away without a word
    light('moral'); CACTUS.location = (3.6, 3.0, 0); ws = [W(15, 'זמן'), W(15, 'כוח'), W(15, 'ולב')]; g0 = L[16] - .1; k = ease(seg(t, g0 - .5, g0 + 1.05)); dist = 1.4 * max(0, t - g0 - .8) ** 2 / (max(0, t - g0 - .8) + .4); out = -.12; f = lerp(-math.pi + .35, out, k); given = seg(t, ws[0], ws[2] + 1)
    p = leave((1.05, .3), -math.pi + .35, 1.0, k, dist, out, lift=.2)[0] if k > 0 else coiled((1.05, .3), -math.pi + .35, 1.0, math.sin(t * 1.5) * .04); pose_cobra(COB, t, p, f, flat=k, hood=max(0, 1 - 1.6 * k), lid=.3, angry=.8, tongue=1)
    hp = V((-.9, 0, 0)); act = max(pulse(t, w0 - .2, w0 + .5, .2) for w0 in ws)
    pose_hen(HEN, t, pos=hp, yaw=yaw_to(1, -.4), look=(0, .1 - given * .3), brow=given, wing=(0, act * .8), lid=given * .25, head=(given * .15, 0, 0), tear=t > L[16], lean=given * .05)
    for j, w0 in enumerate(ws):
        u = seg(t, w0 - .1, w0 + 1.3)
        if 0 < u < 1: q = back(min(1, u * 4)) * (1 - max(0, u - .85) / .15); o = ICON[j]; o.location = (hp + V((.65, -.3, 1.25))).lerp(V((.85, -.25, 1.35)), ease(u)) + V((0, 0, .5 * math.sin(u * math.pi))); show(o, q); o.rotation_euler = (0, 0, math.sin(t * 3) * .25)
    rig_cam(t, L[15], [(0, 0, (.1, 0, 1.0, 3.0, 0, .08)), (L[16] + .9, 1.9, (-.5, 0, .95, 2.6, 0, .07))])
def s_end(t):           # 16-17. she stands up, bandaged, her heart still hers; waves
    light('dawn'); CACTUS.location = (2.4, 3.2, 0); up = ease(seg(t, L[17] + .1, L[17] + 1.5)); wv = ease(seg(t, L[18] - .2, L[18] + .3)); pose_cobra(COB, t, AWAY, 0)
    pose_hen(HEN, t, pos=(0, -.1, .1 * math.sin(up * math.pi)), yaw=yaw_to(.25, -1), sit=1 - up, head=(.2 * (1 - up), .06 * math.sin(t * 2), 0), look=(0, .1), brow=.8 * (1 - up), low=.55 * up, band=True, heart=up, wing=(wv * (1.0 + .3 * math.sin(t * 9)), .08), beak=.3 * wv)
    for j, ho in enumerate(HEARTS): u = ((t - L[18]) * .45 + j * .33) % 1; q = wv * math.sin(u * math.pi); show(ho, q); ho.location = ((j - 1) * .7 + math.sin(u * 6 + j) * .08, -.4, 1.75 + u * .8)
    rig_cam(t, L[17], [(0, 0, (0, 0, .85, 2.3, 0, .07)), (L[17] + .2, 1.6, (0, 0, .95, 2.45, 0, .06)), (L[18] - .2, 1.2, (0, 0, 1.0, 2.2, 0, .06))])
CUTS = [0, L[4], L[5], L[7], W(7, 'וטיפלה', -.1), L[8], L[11], L[15], L[17]]; SCN = [s_night, s_home, s_morning, s_mount, s_care, s_river, s_bite, s_moral, s_end]
CUTS = [round((c - .2 if c and i != 4 else c) * FPS) / FPS for i, c in enumerate(CUTS)]; FADE = 5          # a scene change is a dissolve of 2 x FADE frames, in the pause before the line
def scene_at(t): return max(i for i, c in enumerate(CUTS) if c <= t + 1e-6)
def pose(t, scene=None):
    for o in FLY + FEATH + HEARTS + [BOWL, LEAFB, HERB, ROCKS] + ICON:
        if o.name not in BASE: BASE[o.name] = tuple(o.scale)
        o.scale = (0, 0, 0)
    CACTUS.location = (.2, .3, 0); DOORL.data.energy = 0; DOOR.scale = (0, 0, 0); SCN[scene_at(t) if scene is None else scene](t)

S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = SAMPLES; S.cycles.use_denoising = True; S.cycles.max_bounces = 4; S.cycles.diffuse_bounces = 2; S.cycles.glossy_bounces = 2; S.cycles.transmission_bounces = 2; S.render.use_persistent_data = True
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 1080, 1920, PCT; S.render.fps = FPS
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 95
os.makedirs(OUT, exist_ok=True)
if __name__ == '__main__':
    NF = int(END * FPS); frames = range(0, NF)
    if arg('chunk', ''): ci, cn = [int(x) for x in arg('chunk', '').split('/')]; frames = range(ci * NF // cn, (ci + 1) * NF // cn)
    if arg('list', ''): frames = [int(x) for x in arg('list', '').split(',')]
    print('frames', len(frames), 'of', NF)
    jobs = []                                                   # every frame, and near a cut also the other scene's picture (x*.jpg), which the join blends in
    for f in frames:
        t = f / FPS; i = scene_at(t); jobs.append((f, i, 'f'))
        for n in range(1, len(CUTS)):
            c = round(CUTS[n] * FPS)
            if c - FADE <= f < c + FADE: jobs.append((f, n if i < n else n - 1, 'x'))
    if '--probe' in A:                                          # no pictures: how far every part moves from frame to frame, to find jumps
        import numpy as np
        prev = None; pi = None
        for f in frames:
            t = f / FPS; i = scene_at(t); pose(t, i); bpy.context.view_layer.update(); me = COB['obj'].data; co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co)
            parts = {'hen_' + k: HEN[k].matrix_world.translation.copy() for k in ('root', 'head', 'tail', 'beakL')}; parts.update({'wing%d' % n: (HEN['wings'][n].matrix_world @ V((0, 0, -.5))) for n in (0, 1)}); parts.update({'foot%d' % n: (HEN['legs'][n].matrix_world @ V((0, 0, -.2))) for n in (0, 1)}); parts['cam'] = CAM.matrix_world.translation.copy(); parts['croc'] = CR.matrix_world.translation.copy(); parts['stone'] = ROCKS.matrix_world.translation.copy(); parts['herb'] = HERB.matrix_world.translation.copy()
            cur = {k: np.array(v) for k, v in parts.items()}; cur['cobra'] = co.reshape(-1, 3)
            if prev is not None and pi == i:
                for k in cur:
                    m = np.linalg.norm(np.atleast_2d(cur[k] - prev[k]), axis=1).max()
                    if m > (.16 if k == 'cobra' else .14): print('MOVE %6.2f %-8s %.2f m %s' % (t, k, m, SCN[i].__name__))
            prev, pi = cur, i
        sys.exit()
    if '--main' in A: jobs = [j for j in jobs if j[2] == 'f']
    for f, i, kind in jobs:
        pose(f / FPS, i); S.render.filepath = os.path.abspath(os.path.join(OUT, '%s%05d' % (kind, f))); bpy.ops.render.render(write_still=True)
    print('done')
