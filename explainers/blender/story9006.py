"""9006, the crabs in the bucket: the film in Blender (Cycles), every frame a function of the time (same flags as story9005.py).
Times come from explainers/dubs/9006.voice.json."""
import bpy, sys, math, random, json, os
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rig, crab
from rig import M, ball, cone, cyl, box, torus, empty, tube, add, mats
from crab import make_crab, pose_crab, hide, smooth
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
arg = lambda k, d: A[A.index('--' + k) + 1] if '--' + k in A else d
OUT = arg('out', 'out/b9006'); SAMPLES = int(arg('samples', 32)); PCT = int(arg('pct', 75)); FPS = 24
VOICE = json.load(open(os.path.join(HERE, '..', 'dubs', '9006.voice.json'))); L = [l['start'] for l in VOICE['lines']]; E = [l['end'] for l in VOICE['lines']]; END = VOICE['duration'] + .8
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
for n in ('beach', 'front', 'day', 'night', 'sunset', 'chars'):
    c = bpy.data.collections.new(n); S.collection.children.link(c); COL[n] = c
def use(n): rig.CUR[0] = COL[n]
def area(loc, energy, size, color, target):
    bpy.ops.object.light_add(type='AREA', location=loc); l = bpy.context.object; l.data.energy = energy; l.data.size = size; l.data.color = color; l.rotation_euler = (V(target) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); return add(l)
def sun(rot, energy, color, angle=.06):
    bpy.ops.object.light_add(type='SUN'); l = bpy.context.object; l.data.energy = energy; l.data.color = color; l.data.angle = angle; l.rotation_euler = [math.radians(a) for a in rot]; return add(l)
mats(); SAND = M('sand', (244, 196, 116), .95); SAND2 = M('sand2', (228, 172, 96), .95); WET = M('wet', (204, 150, 90), .6); PAIL = M('pail', (20, 128, 214), .4); PAILB = M('pailb', (255, 250, 238), .4); RIMM = M('rimm', (250, 196, 60), .35); STEEL = M('steel', (236, 240, 246), .3)
CLOUD = M('cloud', (255, 255, 255), .9, emit=.5); SUNM = M('sunm', (255, 236, 170), .5, emit=7); MOON = M('moon', (255, 246, 216), .5, emit=5); STAR = M('star', (255, 255, 255), .5, emit=6); FOAM = M('foam', (255, 255, 255), .7, emit=.15); SHELL = M('shell', (255, 206, 196), .5, sss=.2); STARF = M('starf', (255, 128, 84), .7, sss=.2); PALM = M('palm', (84, 172, 96), .6, sss=.2); TRUNK = M('trunk', (166, 118, 78), .85)
def noise_bump(m, scale, strength):
    nt = m.node_tree; b = nt.nodes['Principled BSDF']; n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 3; bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = strength; nt.links.new(n.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal']); return n
noise_bump(SAND, 14, .12); WATER = M('water', (0, 150, 190), .32); WN = noise_bump(WATER, 1.2, .5)

# ------------------------------------------------------------------ the beach and the bucket
use('beach'); BB, BT, BH = 1.72, 2.12, 3.3; SHORE = 8.0
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, SHORE - 150, 0)); g = bpy.context.object; g.scale = (400, 300, 1); g.data.materials.append(SAND); add(g)
box((0, SHORE + .6, -.045), (400, 2.6, .1), WET, bevel=0)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, SHORE + 251.6, -.03)); g = bpy.context.object; g.scale = (900, 500, 1); g.data.materials.append(WATER); add(g)
for i in range(2): tube([(x, SHORE + 1.7 + i * 2.6 + math.sin(x * .55 + i * 2) * .3, -.03) for x in range(-24, 25, 2)], .07 + .015 * i, FOAM)
for x, y, r in ((-13, 14, 6), (14, 13, 7)): pass
for x, y, s in ((-6.2, 5.2, 1.0), (7.0, 6.4, 1.15)):               # two palms frame the sea
    lean = -.5 if x > 0 else .5; tube([(x, y, -.2), (x + lean * .5, y, 2.2 * s), (x + lean * 1.4, y, 4.4 * s), (x + lean * 2.8, y, 6.4 * s)], .2 * s, TRUNK); tp = (x + lean * 2.8, y, 6.4 * s)
    for i in range(8): a = i * math.pi / 4 + .2; o = tube([tp, (tp[0] + math.cos(a) * 1.0 * s, tp[1] + math.sin(a) * 1.0 * s, tp[2] + .55 * s), (tp[0] + math.cos(a) * 2.1 * s, tp[1] + math.sin(a) * 2.1 * s, tp[2] + .1 * s), (tp[0] + math.cos(a) * 2.7 * s, tp[1] + math.sin(a) * 2.7 * s, tp[2] - .9 * s)], .16 * s, PALM)
for i in range(16):
    x = random.uniform(-6, 6); y = random.uniform(-3.4, 5.5)
    if abs(x) > 2.6 or y > 3: ball((x, y, .0), (random.uniform(.05, .13),) * 2 + (.05,), SHELL if i % 3 else SAND2, seg=12)
sf = empty((2.75, -1.1, .05)); [ball((math.cos(a) * .17, math.sin(a) * .17, 0), (.17, .07, .05), STARF, sf, rot=(0, 0, a), seg=16) for a in [k * math.tau / 5 for k in range(5)]]
def wall(a0, a1, r0, r1, z0, z1, mat, th=.07, n=64):
    vs, fs = [], []
    for i in range(n + 1):
        a = lerp(a0, a1, i / n); c, s = math.cos(a), math.sin(a); vs += [(c * r0, s * r0, z0), (c * r1, s * r1, z1), (c * (r1 - th), s * (r1 - th), z1), (c * (r0 - th), s * (r0 - th), z0)]
    for i in range(n):
        for j in range(4): fs.append((i * 4 + j, (i + 1) * 4 + j, (i + 1) * 4 + (j + 1) % 4, i * 4 + (j + 1) % 4))
    fs += [(0, 1, 2, 3), (n * 4 + 3, n * 4 + 2, n * 4 + 1, n * 4)]
    me = bpy.data.meshes.new('wall'); me.from_pydata(vs, [], fs); me.update(); [setattr(p, 'use_smooth', True) for p in me.polygons]; o = bpy.data.objects.new('wall', me); S.collection.objects.link(o); o.data.materials.append(mat); md = o.modifiers.new('e', 'EDGE_SPLIT'); md.split_angle = .7; return add(o)
BR = lambda z: lerp(BB, BT, z / BH)                               # the bucket's radius at a height
CA0, CA1 = math.radians(-22), math.radians(202)                   # the part that stays when we look inside
def bucket_part(a0, a1):
    wall(a0, a1, BB, BT, 0, BH, PAIL); wall(a0, a1, BR(1.15) + .012, BR(1.95) + .012, 1.15, 1.95, PAILB, th=.03); k = 40; tube([(math.cos(lerp(a0, a1, i / k)) * (BT + .01), math.sin(lerp(a0, a1, i / k)) * (BT + .01), BH) for i in range(k + 1)], .085, RIMM)
bucket_part(CA0, CA1); cyl((0, 0, .05), BB - .05, .1, PAILB, v=64); cyl((0, 0, .11), BB - .09, .03, SAND2, v=64)
for s in (-1, 1): ball((s * (BT + .08), 0, BH - .22), (.1, .16, .16), RIMM)
tube([(-(BT + .16), 0, BH - .22), (-(BT + .2), 1.0, BH - .1), (-1.6, 2.35, BH - .55), (0, 2.75, BH - .75), (1.6, 2.35, BH - .55), (BT + .2, 1.0, BH - .1), (BT + .16, 0, BH - .22)], .05, STEEL)
use('front'); bucket_part(CA1, CA0 + math.tau)
use('day'); ball((-26, 150, 46), 6, SUNM); DL = [sun((44, 6, 26), 4.4, (1, .92, .78)), area((-3.5, -8, 6.0), 560, 5, (1, .95, .9), (0, 0, .9)), sun((60, 0, -38), .9, (.8, .9, 1)), area((1.0, -2.2, 8.5), 420, 2.5, (1, .97, .92), (0, 0, .4))]
for x, z, s in ((-34, 27, 1.2), (24, 34, 1.5), (52, 22, 1.1), (-66, 38, 1.4), (4, 48, 1.0)):
    for dx, dz, r in ((-4, 0, 3), (0, 1.4, 4.2), (4.4, .2, 3.2), (7.4, -.6, 2)): ball((x + dx * s, 150, z + dz * s), (r * s * 1.25, r * s * .8, r * s * .8), CLOUD, seg=24)
use('night'); ball((16, 150, 52), 5.5, MOON); [ball((random.uniform(-70, 70), 150, random.uniform(14, 110)), random.uniform(.16, .4), STAR, seg=6) for _ in range(90)]
NL = [area((-4, -5, 8), 620, 5, (.58, .72, 1), (0, 0, .8)), area((4.5, 4, 7.5), 700, 3, (.7, .82, 1), (0, 0, 1.2)), area((2.5, -7, 3), 60, 5, (.55, .65, 1), (0, 0, 1))]
use('sunset'); ball((6, 150, 13), 9, M('sun2', (255, 196, 112), .5, emit=6)); SL = [sun((68, 0, 158), 1.6, (1, .66, .42)), area((-4, -8, 5.5), 620, 6, (1, .84, .7), (0, 0, 1)), area((5, 5, 7), 700, 4, (1, .62, .42), (0, 0, 1.2)), area((-3.5, 15, 4.5), 420, 5, (1, .82, .68), (0, 22, .4))]
for x, z, s in ((-30, 30, 1.3), (34, 38, 1.4), (-6, 52, 1.0)):
    for dx, dz, r in ((-4, 0, 3), (0, 1.2, 4), (4.4, .2, 3)): ball((x + dx * s, 150, z + dz * s), (r * s * 1.5, r * s * .7, r * s * .6), M('cl%d%d' % (x, dx), (255, 176, 150), .9, emit=.35), seg=24)
W_ = bpy.data.worlds.new('w'); S.world = W_; W_.use_nodes = True; BG = W_.node_tree.nodes['Background']
nt = W_.node_tree; tc = nt.nodes.new('ShaderNodeTexCoord'); sx = nt.nodes.new('ShaderNodeSeparateXYZ'); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -.02; mr.inputs['From Max'].default_value = .5; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
nt.links.new(tc.outputs['Generated'], sx.inputs[0]); nt.links.new(sx.outputs['Z'], mr.inputs['Value']); nt.links.new(mr.outputs[0], mx.inputs['Factor']); CI = [k for k in mx.inputs if k.type == 'RGBA']; nt.links.new([k for k in mx.outputs if k.type == 'RGBA'][0], BG.inputs['Color'])

use('chars')
HERO = make_crab('hero', (244, 92, 52), (255, 196, 140), .84); PAL = make_crab('pal', (150, 104, 226), (222, 200, 255), .88); TEAL = make_crab('teal', (40, 176, 160), (190, 244, 226), .8); SUNNY = make_crab('sunny', (246, 178, 40), (255, 236, 170), .82); TINY = make_crab('tiny', (255, 128, 160), (255, 220, 226), .5)
ALL = [HERO, PAL, TEAL, SUNNY, TINY]
RING = [torus((0, 0, 0), 1, .03, FOAM) for _ in range(6)]; DROP = [ball((0, 0, 0), .06, M('drop', (196, 236, 255), .05, emit=.25), seg=14) for _ in range(16)]
def zz(s=.2): e = empty(); m = STAR; tube([(-1, 0, 1), (.0, 0, 1), (1, 0, 1)], .16, m, e); tube([(1, 0, 1), (0, 0, 0), (-1, 0, -1)], .16, m, e); tube([(-1, 0, -1), (0, 0, -1), (1, 0, -1)], .16, m, e); return e
ZZ = [zz() for _ in range(4)]
bpy.ops.object.camera_add(); CAM = bpy.context.object; S.camera = CAM; CAM.data.sensor_fit = 'VERTICAL'; CAM.data.dof.use_dof = True

# ------------------------------------------------------------------ the film
def rig_cam(t, t0, keys, shake=0, fstop=4.5, k=1):
    v = list(keys[0][2])
    for k0, dur, tgt in keys[1:]: q = ease(seg(t, k0, k0 + dur)); v = [lerp(x, y, q) for x, y in zip(v, tgt)]
    cx, cy, cz, w, az, el = v; w *= 1 - .035 * (1 - math.exp(-(t - t0) / 4)); lens = 48; d = w * lens / 13.5; c = V((cx, cy, cz))
    p = c + V((math.sin(az) * math.cos(el) * d, -math.cos(az) * math.cos(el) * d, math.sin(el) * d)) + V((math.sin(t * .5) * .03, 0, math.sin(t * .4) * .02)) + V((math.sin(t * 60) * shake, 0, math.cos(t * 47) * shake))
    CAM.location = p; CAM.rotation_euler = (c - p).to_track_quat('-Z', 'Y').to_euler(); CAM.data.lens = lens; CAM.data.shift_y = -.045; CAM.data.dof.focus_distance = (c - p).length; CAM.data.dof.aperture_fstop = fstop
SKY = {'day': ((.22, .62, 1), (.02, .2, .85), .95), 'night': ((.05, .09, .26), (.008, .014, .07), .8), 'sunset': ((1, .56, .34), (.30, .22, .52), .75)}
def light(mode, front=False, boost=0):
    DL[3].data.energy = 420 + 500 * boost
    for n in ('day', 'night', 'sunset'): COL[n].hide_render = n != mode
    COL['front'].hide_render = not front; a, b, s = SKY[mode]; CI[0].default_value = (*a, 1); CI[1].default_value = (*b, 1); BG.inputs['Strength'].default_value = s
def talk(t, a, b): return pulse(t, a, b, .12) * (.35 + .65 * (.5 - .5 * math.cos(t * 13))) if b > a else 0
F0 = .125                                                          # the bucket's floor
SPOT = {'hero': (-.88, -.35), 'pal': (.28, .35), 'teal': (1.0, -.28), 'sunny': (-.42, .95), 'tiny': (.12, -.98)}
P = lambda n, z=0: (SPOT[n][0], SPOT[n][1], F0 + z)
def wx(z, off=.0): return -(BR(z) - .07) + off                      # the inside of the left wall at a height
def climb(z, y=-.2):                                               # a crab on the left wall, its feet to the wall: (pos, roll)
    k = ease(clamp(z / .5)); r = .5 * k; return (lerp(SPOT['hero'][0], wx(z + .2, .5), k), lerp(SPOT['hero'][1], y, k), F0 + z), r
def steps(k, n): q = k * n; i = math.floor(q); return min(1, (i + ease(clamp((q - i) * 1.35))) / n) if k < 1 else 1.0       # a climb goes by pulls, not like a lift
def holds(z, n, k, y=-.35):                                        # the two claws take turns on the wall above
    q = k * n; a = math.floor(q) % 2; u = ease(clamp((q - math.floor(q)) * 1.35)); hi, lo = z + 1.12, z + .82
    zl, zr = (lerp(lo, hi, u), hi - .25 * u) if a == 0 else (hi - .25 * u, lerp(lo, hi, u)); zl, zr = min(zl, BH + .06 - F0), min(zr, BH + .06 - F0)
    return ((wx(zl, .08), y - .22, F0 + zl), (wx(zr, .1), y + .28, F0 + zr))
def idle(c, n, t, ph, **k): pose_crab(c, t, P(n), ph=ph, **k)
def laugh(t, a, b): q = pulse(t, a, b, .15); return dict(mouth=q * (.55 + .45 * abs(math.sin(t * 11))), squash=q * .35 * math.sin(t * 11), lid=.62 * q, brow=.3 * q)
def fall(z0, t, a, b): return z0 * (1 - ein(seg(t, a, b))) if t < b else 0
def thump(t, b): return pulse(t, b - .02, b + .32, .08)

def s_out(t):            # 0. the beach, the bucket, then a look inside: full of crabs
    light('day', True, boost=1); up = W(0, 'מלא')
    for c, n, ph in ((HERO, 'hero', 0), (PAL, 'pal', 1.3), (TEAL, 'teal', 2.1), (SUNNY, 'sunny', 3.4), (TINY, 'tiny', 4.2)): idle(c, n, t, ph, pitch=-.42, look=(math.sin(t * .9 + ph) * .3, .9), claws=(('l', -.7, -.3, .75 + .16 * math.sin(t * 4 + ph)), ('l', .7, -.3, .75 + .16 * math.sin(t * 4 + ph + 1.5))), pinch=(.5 + .5 * math.sin(t * 7 + ph), .5 + .5 * math.sin(t * 7 + ph + 2)), brow=.4)
    rig_cam(t, 0, [(0, 0, (0, 0, 2.1, 6.2, .22, .05)), (.25, 2.5, (0, -.05, .5, 4.1, 0, 1.2))])
def s_in(t):             # 1-3. nobody even tries; one crab looks up, and sees the sea; they laugh at him
    light('day'); up = W(2, 'הרים'); sea = W(2, 'וראה', -.1); say = L[3]; se = W(3, 'מכאן', end=True); ha = W(3, 'וכולם', -.05); he = E[3] + .25; bored = 1 - ease(seg(t, up - .1, up + .4)); lk = ease(seg(t, up, up + .7)); back = ease(seg(t, say - .1, say + .3))
    pose_crab(HERO, t, P('hero'), yaw=lerp(0, .35, back), look=(lerp(-.1, .3, lk) * (1 - back) + .4 * back, 1.0 * lk * (1 - back * .8) - .25 * bored), lid=.42 * bored, brow=.5 * lk - .1, mouth=max(.45 * pulse(t, sea, sea + 1.0), talk(t, say, se)), squash=-.5 * pulse(t, up, up + .5), claws=(None, ('l', .5, -.5, 1.25) if False else None) if t < say else (None, tuple(('l', *V((.68, -.33, .42)).lerp(V((.55, -.45, 1.3)), pulse(t, say - .05, ha + .5, .3))))), sad=.6 * ease(seg(t, ha + .3, ha + .8)))
    for c, n, ph, d in ((PAL, 'pal', 1.3, 0), (TEAL, 'teal', 2.1, .1), (SUNNY, 'sunny', 3.4, .18), (TINY, 'tiny', 4.2, .12)):
        l = laugh(t, ha + d, he); at = ease(seg(t, say, say + .3)); q = pulse(t, ha + d, he, .15)
        idle(c, n, t, ph, look=((SPOT['hero'][0] - SPOT[n][0]) * .6 * at + math.sin(t * .7 + ph) * .25 * (1 - at), -.15 * (1 - at)), lid=max(.45 * (1 - at) * (n != 'tiny'), l['lid']) if n != 'tiny' or True else 0, mouth=l['mouth'], squash=l['squash'], brow=l['brow'], claws=(None, None) if q == 0 else (('l', -.68 + .3 * q, -.33, .42 + .12 * q + .06 * math.sin(t * 11) * q), ('l', .68 - .3 * q, -.33, .42 + .12 * q + .06 * math.sin(t * 11 + 1) * q)))
    rig_cam(t, L[1], [(0, 0, (0, 0, 1.05, 4.3, .06, .2)), (L[1] + .2, 2.4, (0, 0, .8, 3.7, -.04, .2)), (up - .2, 1.0, (-.55, 0, .85, 3.0, -.04, .13)), (sea, 1.1, (-.2, 0, 1.5, 5.2, 0, .21)), (say - .15, .9, (-.15, 0, .85, 3.6, .02, .19))])
def s_climb(t):          # 4-7. up the wall by pulls; almost there, his best friend takes his leg, and brings him down
    light('day'); a, b = L[4] + .1, W(5, 'למעלה', -.05); k = seg(t, a, b); n = 7; z = 2.12 * steps(k, n); grab = W(5, 'תפס', .12); q1 = W(6, 'לאן'); q1e = W(6, 'הולך', end=True); q2 = VOICE['lines'][6]['words'][9]['s']; pull = W(7, 'משך'); land = W(7, 'למטה', .25)
    dn = seg(t, pull, land); z = lerp(z, 1.75, ease(seg(t, grab, grab + .35))) * (1 - ein(dn)) if t > grab else z; pos, roll = climb(z); str_ = pulse(t, grab, pull + .2, .2); th = thump(t, land)
    zp = 1.02 * steps(seg(t, L[5] - .3, grab), 4) * (1 - ein(dn)); kp = ease(clamp(zp / .5)); ppos = (lerp(SPOT['pal'][0], wx(zp, .72), kp) if t > L[5] - .3 else SPOT['pal'][0], lerp(SPOT['pal'][1], -.12, kp), F0 + zp)
    foot = V(pos) + V((.12, -.12, .1)); hc = holds(z, n, k) if t < pull and k > .03 else (None, None)
    if t >= grab and t < pull: j = math.sin(t * 9) * .02; hc = ((wx(z + 1.0, .08), -.55, F0 + z + 1.0 + j), (wx(z + 1.2, .1), -.05, F0 + z + 1.2 - j))
    if dn > 0 and t < land + .6: hc = (('l', -.75, -.3, 1.0), ('l', .75, -.3, 1.0)) if t < land else (None, None)
    pose_crab(HERO, t, pos, roll=roll * (1 - ein(dn)), look=(lerp(-.1, .55, ease(seg(t, grab, grab + .3))) * (1 - dn), lerp(.8, -.9, ease(seg(t, grab, grab + .3))) * (1 - ease(seg(t, land, land + .3)))), lid=.12 * (1 - seg(t, grab, grab + .2)) + .3 * ease(seg(t, land + .2, land + .6)), brow=lerp(-.35, .8, ease(seg(t, grab, grab + .25))), mouth=max(.7 * pulse(t, grab, grab + .7), .9 * pulse(t, pull, land + .1, .1), .25 * str_), claws=hc, pinch=(.1, .1) if t < pull else (.8, .8), step=1 if 0 < k < 1 else 0, dist=z * .9, hang=str_ * .8, squash=1.1 * th, sad=ease(seg(t, land + .3, land + .7)))
    tk = max(talk(t, q1, q1e), talk(t, q1e + .1, E[6])); g = ease(seg(t, grab - .3, grab)); rest = V((ppos[0] + .45, -.4, ppos[2] + .75)); cl = tuple(rest.lerp(foot, g)) if (t > grab - .3 and t < land) else None
    pose_crab(PAL, t, ppos, roll=.42 * kp, ph=1.3, look=(-.5 * ease(seg(t, L[4], L[4] + .5)), .9 * ease(seg(t, L[4] + .4, L[4] + 1.2)) * (1 - ease(seg(t, land, land + .3)))), lid=.25 * (t < L[5] - .4) + .1, brow=.45 * g, mouth=tk, claws=((wx(zp + .85, .08), -.4, F0 + zp + .85) if 0 < kp and t < land and t > L[5] - .2 else None, cl), pinch=(.1, .05 if t >= grab else .9), step=1 if L[5] - .3 < t < grab else 0, dist=zp, squash=.8 * th)
    for c, nn, ph in ((TEAL, 'teal', 2.1), (SUNNY, 'sunny', 3.4), (TINY, 'tiny', 4.2)): idle(c, nn, t, ph, look=((pos[0] - SPOT[nn][0]) * .55, clamp((z + .1 - .3) * .8, 0, 1)), lid=.2 if nn != 'tiny' else 0, squash=.35 * th, mouth=.3 * pulse(t, grab, grab + .8) + (.3 if nn == 'tiny' and L[4] + 1 < t < grab else 0), brow=.3)
    rig_cam(t, L[4], [(0, 0, (-.5, 0, 1.0, 3.7, -.03, .1)), (L[4] + .4, max(1.2, b - L[4] - .6), (-.75, 0, 1.45, 4.4, .02, .06)), (grab - .1, .8, (-.7, 0, 1.3, 3.9, .06, .06)), (q1e, 1.6, (-.7, 0, 1.25, 3.65, .08, .07)), (pull + .1, .7, (-.45, 0, .95, 3.9, .03, .15))], shake=.03 * th)
def s_try(t):            # 8-9. again: two hold him; a third time: all of them, a whole tower
    light('day'); two = W(8, 'משכו'); l1 = E[8] + .02; three = L[9]; all_ = W(9, 'משכו'); l2 = E[9] + .1; n1, n2 = 5, 5
    k1 = seg(t, L[8] - .1, two - .1); k2 = seg(t, three - .05, all_ - .05); first = t < l1 + .12
    if first: z = 1.95 * steps(k1, n1) * (1 - ein(seg(t, two + .3, l1))); k, n = k1, n1; gr, dnb = two, l1; ds = two + .3
    else: z = 2.2 * steps(k2, n2) * (1 - ein(seg(t, all_ + .5, l2))); k, n = k2, n2; gr, dnb = all_, l2; ds = all_ + .5
    pos, roll = climb(z); dn = seg(t, ds, dnb); th = max(thump(t, l1), thump(t, l2)); held = ease(seg(t, gr - .12, gr + .1)) * (1 - seg(t, dnb, dnb + .1)); sh = held * math.sin(t * 16) * .02
    hc = holds(z, n, k) if 0 < k and dn == 0 else ((('l', -.75, -.3, 1.0), ('l', .75, -.3, 1.0)) if 0 < dn < 1 else (None, None))
    pose_crab(HERO, t, (pos[0], pos[1], pos[2] + sh), roll=roll * (1 - ein(dn)), look=(.4 * held, lerp(.8, -.7, held)), brow=lerp(-.5, .8, held), mouth=.8 * held * (.6 + .4 * math.sin(t * 9)), claws=hc, pinch=(.1, .1) if dn == 0 else (.9, .9), step=1 if 0 < k < 1 else 0, dist=z * .9, hang=.8 * held * (1 - dn), squash=1.1 * th, lid=.25 * ease(seg(t, l2 + .1, l2 + .4)), sad=ease(seg(t, l2 + .1, l2 + .5)))
    foot = V(pos) + V((.15, -.15, .08))
    def helper(c, nn, ph, zt, x, y, start, tgt, on=True):            # climbs up behind him and holds on
        u = ease(seg(t, start, gr - .05)) * on * (1 - ein(dn)); p = V(P(nn)).lerp(V((x, y, F0 + zt)), u); g = ease(seg(t, gr - .25, gr)) * on * (1 - seg(t, dnb - .02, dnb + .05)); rest = p + V((-.3, -.45, .7)); cl = tuple(rest.lerp(tgt, g)) if g > 0 else None
        pose_crab(c, t, tuple(p + V((0, 0, sh * .6 * u))), roll=.3 * u, ph=ph, look=((pos[0] - p.x) * .7, clamp((pos[2] - p.z) * .7, 0, 1)), brow=-.4 * u, lid=.15, claws=(cl, ('l', .8, -.35, .8 + .1 * math.sin(t * 9 + ph)) if u > .5 else None), pinch=(.05, .6), step=1 if 0 < u < 1 and dn == 0 else 0, dist=u * 1.2, squash=.7 * th, mouth=.45 * g); return p
    pp = helper(PAL, 'pal', 1.3, .95, wx(.95, .85), -.1, L[8] + .1 if first else three, foot); tgt2 = foot + V((.18, -.02, -.02)) if first else pp + V((.25, -.25, .25))
    helper(TEAL, 'teal', 2.1, .55 if first else .3, -.25 if first else -.15, -.3, L[8] + .3 if first else three + .1, tgt2 if first else tgt2)
    sp = helper(SUNNY, 'sunny', 3.4, .62, -.55, .45, three + .1, foot + V((.2, .15, 0)), on=not first); helper(TINY, 'tiny', 4.2, .0, .0, -.95, three + .3, V((.1, -.65, .55)), on=False)
    rig_cam(t, L[8], [(0, 0, (-.6, 0, 1.2, 4.1, .05, .1)), (three - .2, 1.0, (-.55, 0, 1.25, 4.3, -.03, .1)), (all_ + .4, .7, (-.4, 0, 1.1, 4.3, 0, .16))], shake=.035 * th)
def s_night(t):          # 10-12. everyone sleeps; he understands; and he climbs, quietly
    light('night'); und = W(10, 'הבין'); a = VOICE['lines'][12]['words'][6]['s'] - .1; b = E[12] + .55; k = seg(t, a, b); n = 6; z = 2.55 * steps(k, n); pos, roll = climb(z); over = ease(seg(t, b - .5, b)); aw = ease(seg(t, L[10] + .5, L[10] + 1.2)); can = W(11, 'יכול', .0); can2 = [w for w in VOICE['lines'][11]['words'] if 'יכול' in w['d']][-1]['s']; idea = ease(seg(t, can2 - .5, can2)); side = math.sin((t - L[11]) * 1.9) * pulse(t, L[11] + .9, can2 - .4, .5); ex = pulse(t, L[11] + .7, can2 + .1, .5); fx_ = pulse(t, can2 - .1, a, .3)
    pose_crab(HERO, t, (pos[0] - .35 * over, pos[1], pos[2] + .28 * over), roll=roll, look=(.45 * (1 - aw) + side * .9 if k == 0 else -.2, lerp(-.3, .1, aw) + .9 * idea - .55 * ex if k == 0 else .9), lid=lerp(.75, .0, aw) + .15 * (1 - idea) * (k == 0), brow=lerp(.3, -.1, idea), mouth=.35 * pulse(t, can2, can2 + .6), sad=.5 * (1 - idea), claws=holds(z, n, k) if k > .02 else tuple(('l', *V((sd * .7, -.33, .42)).lerp(V((sd * .5, -.62, .72)), ex).lerp(V((sd * .74, -.3, 1.22)), fx_)) for sd in (-1, 1)), pinch=(.1 + .6 * ex * (.5 + .5 * math.sin(t * 6)), .1 + .6 * ex * (.5 + .5 * math.sin(t * 6 + 2))), step=.8 if 0 < k < 1 else 0, dist=z * .9)
    for c, nn, ph in ((PAL, 'pal', 1.3), (TEAL, 'teal', 2.1), (SUNNY, 'sunny', 3.4)): idle(c, nn, t, ph, lid=1, blink=False, squash=.28 * math.sin(t * 1.9 + ph), look=(0, -.4), mouth=.12 + .1 * math.sin(t * 1.9 + ph), claws=(('l', -.62, -.42, .2), ('l', .62, -.42, .2)))
    pose_crab(TINY, t, P('tiny'), ph=4.2, lid=lerp(1, .05, ease(seg(t, a + .8, a + 1.3))), blink=False, look=((pos[0] - .1) * .6, clamp(z * .5, 0, 1)), squash=.2 * math.sin(t * 2.2), claws=(('l', -.62, -.42, .2), ('l', .62, -.42, .2)))
    for i, o in enumerate(ZZ): nn = ('pal', 'teal', 'sunny', 'pal')[i]; u = ((t * .38) + i * .27) % 1; s = .085 * math.sin(u * math.pi) ** .6; o.scale = (s,) * 3; o.location = (SPOT[nn][0] + .3 + math.sin(u * 5 + i) * .1, SPOT[nn][1] - .25, F0 + 1.05 + u * .95)
    rig_cam(t, L[10], [(0, 0, (0, 0, 1.2, 4.6, .05, .2)), (L[10] + .5, 1.8, (-.6, 0, .95, 3.2, -.03, .1)), (L[11] - .2, can2 - L[11], (-.84, 0, .72, 2.2, .2, .1)), (a - .3, 1.1, (-.7, 0, 1.1, 3.6, .02, .08)), (a + .9, max(1, b - a - 1.1), (-.8, 0, 1.5, 4.5, .04, .07))])
def s_wake(t):           # 13. morning: they wake, and his place is empty
    light('day'); w = L[13]; find = W(13, 'התעוררו', .35)
    for c, nn, ph, d in ((PAL, 'pal', 1.3, 0), (TEAL, 'teal', 2.1, .16), (SUNNY, 'sunny', 3.4, .26), (TINY, 'tiny', 4.2, .05)):
        o = ease(seg(t, w - .25 + d, w + .2 + d)); f = ease(seg(t, find + d * .5, find + .35 + d * .5)); idle(c, nn, t, ph, lid=1 - o, look=((SPOT['hero'][0] - SPOT[nn][0]) * .8 * f, -.2 * f), brow=.8 * f, mouth=.6 * pulse(t, find + d, find + 1.4, .15), squash=-.5 * pulse(t, find + d, find + .5 + d), blink=False)
    hide(HERO); rig_cam(t, w, [(0, 0, (0, 0, 1.0, 4.4, .04, .2)), (find - .2, .8, (-.2, 0, .85, 4.0, 0, .18))])
SX, SY, SZ = 0, 22, -.03
def water(t, x, y, on=1, s=1):
    for i, o in enumerate(RING[:3]): u = (t * .5 + i / 3) % 1; q = (.5 + 1.1 * u) * s; o.location = (x, y, SZ + .015); o.scale = (q * on, q * on, 1.1 * (1 - u) * on + .001)
def s_sea(t):            # 13. and he is already in the sea
    light('day'); a = VOICE['lines'][13]['words'][2]['s'] - .3; bob = math.sin(t * 2.6) * .05; j = seg(t, a - .1, a + .6); jump = .9 * math.sin(math.pi * j) * (j < 1); sp = seg(t, a + .5, a + 1.5); wv = math.sin(t * 8)
    pose_crab(HERO, t, (SX + .05, SY, SZ - .3 + bob + jump), yaw=.12 * math.sin(t * 1.3), roll=.1 * math.sin(t * 2.2) + (1 - j) * .5, look=(.1, .3), brow=.4, mouth=.75 + .2 * wv, lid=.05, claws=(('l', -.62, -.3, 1.25 + .12 * wv), ('l', .62, -.3, 1.25 - .12 * wv)), pinch=(.6, .6), blink=False); water(t, SX + .05, SY, ease(seg(t, a + .4, a + .9)))
    for i, o in enumerate(DROP):
        an = i * 2.4; q = 1 - sp; v = 1.0 + (i % 4) * .35; r = sp * (.5 + (i % 3) * .3) + .4
        if 0 < sp < 1: o.scale = ((.05 + .04 * (i % 2)) * q,) * 3; o.location = (SX + math.cos(an) * r, SY + math.sin(an) * r * .7, SZ + max(0, v * 2.6 * sp - 3.4 * sp * sp))
    rig_cam(t, a, [(0, 0, (SX, SY, .75, 4.4, .05, .12)), (a + .3, 2.0, (SX, SY, .55, 3.2, -.05, .1))])
def s_tiny(t):           # 14. and the smallest one looks up
    light('day'); up = W(14, 'הסתכל', -.1); ask = W(14, 'רגע', -.05); e = E[14]; lk = ease(seg(t, up, up + .6)); st = ease(seg(t, W(14, 'אפשר'), W(14, 'אפשר') + .4))
    pose_crab(TINY, t, P('tiny'), ph=4.2, yaw=.0, look=(-.25 * lk, 1.0 * lk * (1 - .5 * pulse(t, ask, e + .4, .3))), brow=.6 * lk, mouth=max(talk(t, ask, W(14, 'רגע', end=True)), talk(t, W(14, 'אפשר'), e)), squash=-.4 * pulse(t, ask - .1, ask + .4), claws=(None, tuple(('l', *V((.68, -.33, .42)).lerp(V((.5, -.4, 1.35)), ease(seg(t, ask - .15, ask + .2)))))), pinch=(.3, .5))
    for c, nn, ph, d in ((PAL, 'pal', 1.3, 0), (TEAL, 'teal', 2.1, .12), (SUNNY, 'sunny', 3.4, .2)): f = ease(seg(t, ask + .1 + d, ask + .5 + d)); idle(c, nn, t, ph, look=((SPOT['tiny'][0] - SPOT[nn][0]) * .8 * f - .4 * (1 - f), -.55 * f + .5 * (1 - f)), brow=.8 * f + .2, mouth=.55 * st, lid=.1 * (1 - f))
    hide(HERO); rig_cam(t, L[14], [(0, 0, (0, 0, 1.0, 4.1, -.03, .18)), (L[14] + .2, 1.8, (.1, 0, .62, 2.25, .03, .12)), (e - .7, 1.0, (.15, 0, .8, 2.9, .0, .14))])
def s_moral(t):          # 15-16. some will hold you, the closest ones; do not be angry, climb on: a claw waits above
    light('sunset'); a = L[15] + .2; pl = W(15, 'שימשכו'); go = W(16, 'פשוט'); top = E[16] + .2; k1 = seg(t, a, pl); k2 = seg(t, go, top); z = 1.35 * steps(k1, 4) - .28 * pulse(t, pl, go, .4) + (2.45 - 1.35) * steps(k2, 4); k = k1 if k2 == 0 else k2; held = ease(seg(t, pl - .1, pl + .15)) * (1 - ease(seg(t, go - .5, go - .1))); near = ease(seg(t, W(15, 'קרובים'), E[15])); s = .5
    x = wx(z + .15, .36); pos = (x, -.3, F0 + z); y = -.42; q = (k * 4) % 2 < 1; hl, hr = z + (.62 if q else .48), z + (.48 if q else .62); hero = V((wx(BH, .12) - .0, .12, BH + .02))
    ht = ease(seg(t, go, go + .6)); hand = V((wx(BH, .55), -.45, lerp(BH + .25, F0 + z + .85, ht)))
    pose_crab(TINY, t, pos, roll=.45, ph=4.2, look=(.5 * held, lerp(.9, -.8, held * (1 - .3 * near))), brow=lerp(-.3, .7, held), mouth=.35 * held + .6 * pulse(t, top - .5, top + 1), claws=((wx(hl, .06), y - .1, F0 + min(hl, BH - F0)), (wx(hr, .1), y + .2, F0 + min(hr, BH - F0)) if ht < .6 else tuple(hand + V((-.05, .02, -.1)))), pinch=(.1, .1), step=1 if (0 < k1 < 1 or 0 < k2 < 1) else 0, dist=z, hang=.7 * held)
    foot = V(pos) + V((.12, -.12, .06)); u = ease(seg(t, a + .2, pl - .1)); let = ease(seg(t, go - .5, go - .1)); pp = V(P('pal')).lerp(V((-.62, -.15, F0 + .28)), u); rest = pp + V((-.35, -.4, .8)); wave = ease(seg(t, go + .4, go + .9))
    pose_crab(PAL, t, tuple(pp), ph=1.3, roll=.2 * u * (1 - let), look=((x - pp.x) * .8, .8), brow=.5 * held + .5 * let, sad=.5 * let * (1 - wave), lid=.1, claws=(tuple(rest.lerp(foot, ease(seg(t, pl - .3, pl)) * (1 - let))) if t < go else ('l', -.6, -.4, lerp(.75, 1.3, wave) + .1 * math.sin(t * 8) * wave), None), pinch=(.05 if held > .5 else .7, .3), mouth=.2 * near * held + .5 * wave)
    for c, nn, ph in ((TEAL, 'teal', 2.1), (SUNNY, 'sunny', 3.4)): idle(c, nn, t, ph, look=((x - SPOT[nn][0]) * .55, clamp(z * .6, 0, 1)), brow=.3, lid=.12 * (1 - wave), mouth=.4 * wave)
    hu = ease(seg(t, W(16, 'תכעסו') - 1.1, W(16, 'תכעסו') + .5)); pose_crab(HERO, t, (lerp(-BT - .75, wx(BH, -.32), ease(seg(hu, .45, 1))), .1, lerp(-1.3, BH + .02, eout(hu))), yaw=.7, roll=.25, look=(.5, -.8), brow=.3, mouth=.45 * pulse(t, go, top + 1, .3), lid=.05, claws=(None, tuple(V((lerp(-BT - .75, wx(BH, -.32), ease(seg(hu, .45, 1))) + .6, -.25, lerp(-1.3, BH + .02, eout(hu)) + .75)).lerp(hand, ease(seg(hu, .85, 1))))), pinch=(.3, .5 if ht < .6 else .1))
    rig_cam(t, L[15], [(0, 0, (-.6, 0, 1.0, 4.1, .04, .12)), (a + .2, 1.8, (-.7, 0, 1.15, 3.7, .03, .08)), (go - .7, 1.6, (-.8, 0, 1.55, 4.6, .02, .07))])
def s_end(t):            # 17. two crabs in the sea
    light('sunset'); w = math.sin(t * 8); b = math.sin(t * 2.4) * .05
    pose_crab(HERO, t, (SX - .42, SY, SZ - .3 + b), yaw=.15, roll=.06 * math.sin(t * 2), look=(.1, .15), mouth=.6 + .15 * w, brow=.4, claws=(('l', -.62, -.3, 1.25 + .14 * w), None), pinch=(.6, .4)); pose_crab(TINY, t, (SX + .72, SY - .25, SZ - .14 - b), yaw=-.15, ph=4.2, roll=-.08 * math.sin(t * 2.4), look=(-.1, .2), mouth=.7 - .15 * w, brow=.5, claws=(('l', -.62, -.3, 1.2 - .14 * w), ('l', .62, -.3, 1.2 + .14 * w)), pinch=(.6, .6))
    for i, o in enumerate(RING): u = (t * .5 + i / 3) % 1; h = i < 3; q = (.5 + 1.0 * u) * (1 if h else .6); o.location = (SX + (-.42 if h else .72), SY - (0 if h else .25), SZ + .015); o.scale = (q, q, 1.1 * (1 - u) + .001)
    rig_cam(t, L[17], [(0, 0, (SX + .08, SY, .75, 3.9, .06, .1)), (L[17], 2.4, (SX + .08, SY, .6, 3.1, -.04, .09))])
SEA = VOICE['lines'][13]['words'][2]['s'] - .3
CUTS = [0, L[1], L[4], L[8], L[10], L[13], SEA, L[14], L[15], L[17]]; SCN = [s_out, s_in, s_climb, s_try, s_night, s_wake, s_sea, s_tiny, s_moral, s_end]
CUTS = [round((c - .2 if c and i != 6 else c) * FPS) / FPS for i, c in enumerate(CUTS)]; FADE = 5
def scene_at(t): return max(i for i, c in enumerate(CUTS) if c <= t + 1e-6)
def pose(t, scene=None):
    for o in RING + DROP + ZZ: o.scale = (0, 0, 0)
    for c in ALL: hide(c)
    WN.inputs['Scale'].default_value = 1.6 + math.sin(t * .8) * .02; run = SCN[scene_at(t) if scene is None else scene]; smooth(run, t); [hide(c) for c in ALL]; run(t)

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
        prev = None; pi = None; N = ('hero', 'pal', 'teal', 'sunny', 'tiny')
        for f in frames:
            t = f / FPS; i = scene_at(t); pose(t, i); bpy.context.view_layer.update(); cur = {'cam': np.array(CAM.matrix_world.translation)}
            for nme, c in zip(N, ALL):
                if c['root'].scale[0] > .01:
                    cur[nme] = np.array(c['root'].matrix_world.translation); cur[nme + '_eye'] = np.array(c['ec'][0].matrix_world.translation)
                    for j in (0, 1): cur[nme + '_claw%d' % j] = np.array(c['claws'][j][0].matrix_world.translation)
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
