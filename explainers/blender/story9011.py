"""9011, the elephant and the rope: the film in Blender (Cycles), every frame a function of the time (same flags as story9010.py). Times come from explainers/dubs/9011.voice.json.
The ropes are simulated once by rope9011.py (9011.rope.npz). Checked by inspect3d.py."""
import bpy, sys, math, random, json, os
import numpy as np
from mathutils import Vector, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rig, fast
from rig import M, ball, empty, add, mats, lin
from crab import hide
import nature, elephant as EL, savanna as SV
from elephant import trunk_curl
from bird import make_bird, pose_bird
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
arg = lambda k, d: A[A.index('--' + k) + 1] if '--' + k in A else d
OUT = arg('out', 'out/b9011'); SAMPLES = int(arg('samples', 32)); PCT = int(arg('pct', 75)); FPS = 24
VOICE = json.load(open(os.path.join(HERE, '..', 'dubs', '9011.voice.json'))); L = [l['start'] for l in VOICE['lines']]; E = [l['end'] for l in VOICE['lines']]; END = VOICE['duration'] + .75
def W(i, word, dt=0, end=False, n=0):
    k = [w for w in VOICE['lines'][i]['words'] if word in w['d']]
    if len(k) <= n: raise SystemExit('no word %s in line %d' % (word, i))
    return k[n]['e' if end else 's'] + dt
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; random.seed(11); rig.CUR[0] = S.collection; mats()
clamp = lambda x, a=0, b=1: max(a, min(b, x)); lerp = lambda a, b, k: a + (b - a) * k
seg = lambda t, a, b: clamp((t - a) / (b - a)) if b != a else float(t >= a)
ease = lambda k: k * k * (3 - 2 * k); eout = lambda k: 1 - (1 - k) ** 3; ein = lambda k: k ** 2.2
pulse = lambda t, a, b, f=.2: seg(t, a, a + f) * (1 - seg(t, b - f, b)); V = Vector; TAU = math.tau
def talk(t, a, b): return pulse(t, a, b, .10) * (.30 + .70 * (.5 - .5 * math.cos(t * 13.5))) if b > a else 0
def say(t, i, j=None): return max(talk(t, w['s'] - .03, w['e'] + .05) for w in VOICE['lines'][i]['words'][slice(*(j or (0, None)))])
G = GROUND = SV.ground; PEG = SV.PEG; PZ = G(*PEG); g_ = nature.gravity(2.7, 3.1)
SV.build(); SV.sky(); SUN = SV.sun(); PG2 = SV.peg(); [bpy.data.objects.remove(o) for o in list(SV.MOUND)]; PG = SV.peg(); MOUND = list(SV.MOUND)
AD = EL.make_elephant('ad', 'adult'); CA = EL.make_elephant('ca', 'calf', main=(140, 164, 206)); BD = make_bird()
RA = [SV.Rope(46), SV.Rope(14), SV.Rope(14)]; RC = [SV.Rope(40), SV.Rope(12), SV.Rope(12)]; SOIL = M('clod', (170, 120, 76), .98); g0 = random.Random(5); CLOD = [ball((0, 0, 0), 1, SOIL, seg=10) for _ in range(46)]; HOLE = ball((PEG[0], PEG[1], PZ + .012), (.085, .085, .012), M('hole', (72, 46, 32), 1), seg=24)
def puff_mat():
    m = bpy.data.materials.new('dust'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); x = nt.nodes.new('ShaderNodeMixShader'); a = nt.nodes.new('ShaderNodeBsdfTransparent'); d = nt.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (*lin((222, 184, 134)), 1); lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .35; oi = nt.nodes.new('ShaderNodeObjectInfo'); mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; iv = nt.nodes.new('ShaderNodeMath'); iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1
    nt.links.new(lw.outputs['Facing'], iv.inputs[1]); pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.2; nt.links.new(iv.outputs[0], pw.inputs[0]); nt.links.new(pw.outputs[0], mu.inputs[0]); nt.links.new(oi.outputs['Alpha'], mu.inputs[1]); nt.links.new(mu.outputs[0], x.inputs[0]); nt.links.new(a.outputs[0], x.inputs[1]); nt.links.new(d.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], o.inputs[0]); return m
PM = puff_mat(); PUFF = [ball((0, 0, 0), 1, PM, seg=20) for _ in range(40)]; [setattr(o, 'visible_shadow', False) for o in PUFF]
def dust(t, T, x, y, i0=0, n=8, size=1., dur=1.1, seed=0):             # dust rises, spreads and thins out
    u = (t - T) / dur
    if not 0 <= u < 1: return
    for i in range(n): o = PUFF[(i0 + i) % len(PUFF)]; a = i * 2.4 + seed; r = (.10 + .42 * eout(u)) * size * (.7 + .3 * ((i * 7) % 5) / 4); s = (.05 + .15 * eout(u)) * size * (.7 + .6 * ((i * 3) % 7) / 6); px, py = x + math.cos(a) * r, y + math.sin(a) * r * .8; o.location = (px, py, G(px, py) + s * .7 + .22 * u * size * ((i * 5) % 3) / 2); o.scale = (s, s, s * .8); o.color = (1, 1, 1, .62 * (1 - u) ** 1.4 * min(1, u * 9))
def clods(t, T, x, y, z, n=30, i0=0, up=1., sp=1.):                       # earth thrown up: parabolas, then it lies where it fell
    if t < T: return
    for i in range(n): q = random.Random(i + 71); o = CLOD[(i0 + i) % len(CLOD)]; a, v, vz = q.uniform(0, TAU), q.uniform(.25, 1.1) * sp, q.uniform(1.3, 3.4) * up; s = q.uniform(.012, .038); u = t - T; px, py = x + math.cos(a) * .05, y + math.sin(a) * .05; z0 = z + .02; f = (vz + math.sqrt(vz * vz + 2 * g_ * .02)) / g_; w = min(u, f); X, Y = px + math.cos(a) * v * w, py + math.sin(a) * v * w; o.location = (X, Y, z0 + vz * w - g_ * w * w / 2 if u < f else G(X, Y) + s * .4); o.rotation_euler = (w * 7 + i, w * 5, i); o.scale = (s, s * .8, s * .7)
# ---- the peg: standing, or tied to the end of its rope
TIE = .20
def stand(e, lean=0, az=0, lift=0, shake=0, t=0): e.scale = (1, 1, 1); e.matrix_basis = Matrix.Translation((PEG[0], PEG[1], PZ + lift)) @ Euler((.05, .20, 0)).to_matrix().to_4x4() if not lean and not shake else Matrix.Translation((PEG[0], PEG[1], PZ + lift)) @ Matrix.Rotation(lean + shake * math.sin(t * 47), 4, V((-math.sin(az), math.cos(az), 0))) @ Euler((.05, .20, 0)).to_matrix().to_4x4()
def lay_peg(e, tie, up):                                              # the point where the rope is tied, and where its head points
    e.scale = (1, 1, 1); R = V((0, 0, 1)).rotation_difference(V(up)).to_matrix().to_4x4(); e.matrix_basis = Matrix.Translation(V(tie)) @ R @ Matrix.Translation((0, 0, -TIE))
def peg_tie(e, toward): p = e.matrix_basis @ V((0, 0, TIE)); d = V(toward) - p; ax = (e.matrix_basis.to_3x3() @ V((0, 0, 1))).normalized(); d -= ax * d.dot(ax); return p + d.normalized() * .072
# ---- the rope round the leg
RF = os.path.join(HERE, '9011.rope.npz'); ROPE = dict(np.load(RF)) if os.path.exists(RF) else {}; LAST = {}
def cuff(c, R, toward, leg='frf'):
    k = c['q']['lr']; bpy.context.view_layer.update(); z = c['M'][leg].translation.z + .10 * k + .02; K = SV.ring(c, leg, z, .012); R[1].lay(K); R[2].lay(SV.ring(c, leg, z + .031, .012)); return V(min(K, key=lambda q: (V(q) - V(toward)).length))
def rope(c, R, name, t, e, leg='frf', toward=None):                       # ties the elephant c to the peg e with the simulated line
    a = cuff(c, R, toward or (PEG[0], PEG[1], PZ + .2), leg); b = peg_tie(e, a) if e is not None else None; LAST[name] = (a, b)
    if name in ROPE:
        X = ROPE[name]; q = clamp((t - float(ROPE[name + '_t'])) * FPS, 0, len(X) - 1); i = int(q); P = X[i] + (X[min(i + 1, len(X) - 1)] - X[i]) * (q - i); u = np.linspace(0, 1, len(P))[:, None]; P = P + (np.array(a) - P[0]) * (1 - u) ** 6
        if b is not None: P = P + (np.array(b) - P[-1]) * u ** 6
        R[0].lay(P); return P
def fwd(y): return V((math.sin(y), -math.cos(y), 0))
def side(y): return V((math.cos(y), math.sin(y), 0))
def at(c, p, yaw, **k): x, y = p; EL.pose_elephant(c, pose.t, pos=(x, y, G(x, y)), yaw=yaw, ground=G, **k)
def headtop(c, off=(0, -.04, .47)): b = c['q']['hd']; return c['root'].matrix_basis @ (c['M']['head'] @ (c['H'] - V(c['B']['head'][1]) + V(off) * b)) if False else Matrix.LocRotScale(c['root'].location, c['root'].rotation_euler, None) @ (c['M']['head'] @ (c['H'] - V(c['B']['head'][1]) + V(off) * b))
def on_peg(t, **k): d = dict(yaw=-.95, head=(0, 0, 0)); d.update(k); pose_bird(BD, t, pos=(PEG[0] + .062, PEG[1] - .012, PZ + .316), **d)
def jumps(t, keys):                                                     # a bird's head: holds still, then jumps to the next look
    v = keys[0][1]
    for T, q in keys[1:]: v = tuple(lerp(a, b, eout(seg(t, T, T + .10))) for a, b in zip(v, q))
    return v
CAM = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); S.collection.objects.link(CAM); S.camera = CAM; CAM.data.sensor_fit = 'HORIZONTAL'; CAM.data.sensor_width = 13.5; CAM.data.dof.use_dof = True; CAM.data.clip_end = 400
def cam(t, t0, keys, fstop=3.2, lens=48, sh=-.045, shake=0, focus=None):
    v = list(keys[0][2])
    for k0, dur, tgt in keys[1:]: q = ease(seg(t, k0, k0 + dur)); v = [lerp(x, y, q) for x, y in zip(v, tgt)]
    cx, cy, cz, w, az, el = v; w *= 1 - .03 * (1 - math.exp(-(t - t0) / 4)); d = w * lens / 13.5; c = V((cx, cy, cz)); p = c + V((math.sin(az) * math.cos(el) * d, -math.cos(az) * math.cos(el) * d, math.sin(el) * d)) + V((math.sin(t * .5) * .02, 0, math.sin(t * .4) * .015)) * w * .4 + V((math.sin(t * 60) * shake, 0, math.cos(t * 47) * shake)); p.z = max(p.z, G(p.x, p.y) + .10)
    CAM.location = p; CAM.rotation_euler = (c - p).to_track_quat('-Z', 'Y').to_euler(); CAM.data.lens = lens; CAM.data.shift_y = sh; CAM.data.dof.focus_distance = ((V(focus) if focus else c) - p).length; CAM.data.dof.aperture_fstop = fstop
SKYBG = S.world.node_tree.nodes['Background']; RAMP = [n for n in S.world.node_tree.nodes if n.type == 'VALTORGB'][0].color_ramp.elements
def daylight(k=0.):                                                     # 0 the story's afternoon; -1..1 the day of the calf, from morning to evening
    if k == 0: rot, col, en, top, low = (58, 6, -52), (1, .86, .66), 4.2, (96, 168, 226), (252, 226, 184)
    else: u = (k + 1) / 2; rot = (62 - 34 * math.sin(math.pi * u), 0, lerp(70, -75, u)); w = abs(k) ** 2.2; col = (1, lerp(.95, .66, w), lerp(.86, .36, w)); en = lerp(4.4, 3.4, w); top = tuple(lerp(a, b, w) for a, b in zip((104, 178, 232), (150, 150, 206))); low = tuple(lerp(a, b, w) for a, b in zip((240, 236, 214), (255, 184, 122)))
    SUN.rotation_euler = [math.radians(a) for a in rot]; SUN.data.color = col; SUN.data.energy = en; el = sorted(RAMP, key=lambda e: e.position); el[0].color = (*lin(low), 1); el[2].color = (*lin(top), 1); el[1].color = (*lin(tuple(a * .45 + b * .55 for a, b in zip(top, low))), 1)
# ---- where he stands
P1, Y1 = (-.35, .55), .55                                               # by the peg, looking at the bird
YW = -1.0; PE = (-.42, .72); STEP = 1.05                                  # walking out; where the rope stops him
def out_at(d): p = V((*PE, 0)) - fwd(YW) * d; return (p.x, p.y)
def ears(t, t0, f, base=.75): return (float(base + nature.follow(f, t, t0, 1.6, .28)), .10)
def s_walk(t):           # 0. a giant walks, and the thin rope stops him
    daylight(); T = 1.85; d = 1.55 * (1 - (lambda u: u + .10 * math.sin(math.pi * u) * u)(seg(t, -.9, T))) ; wk = 1 - ease(seg(t, T - .35, T + .1)); lk = ease(seg(t, T + .1, T + .7)); jerk = nature.follow(lambda s: 0. if s < T else .07 * math.exp(-(s - T) * 5), t, 0, 2, .3)
    at(AD, out_at(d), YW, dist=-d, walk=wk, chest=(0, float(jerk), 0), head=(.45 * lk, .02 + .16 * lk, 0), look=(.4 * lk, -.5 * lk), lid=.12 + .12 * lk, brow=.3, sad=.2 + .5 * lk, ears=ears(t, 0, lambda s: .10 * math.sin(s * 5) * (s < T) - .25 * seg(s, T, T + .3), .72), trunk=trunk_curl(.12, .1 * lk, 0, 1.4, t)); stand(PG); rope(AD, RA, 'walk', t, PG); [dust(t, x, *(lambda p: (p[0] + .2, p[1] - .1))(out_at(1.55 * (1 - seg(x, -.9, T)))), 8 * i, 7, 1.1) for i, x in enumerate((.25, .85, 1.45))]
    cam(t, 0, [(0, 0, (-.28, .2, 1.30, 3.55, -.42, .035)), (.6, 2.2, (-.70, .1, 1.40, 3.15, -.50, .03))], 5)
def s_peg(t):            # 1. along the rope to the little peg
    daylight(); a = CUTS[1]; at(AD, P1, Y1, head=(.10, .16, .04), look=(.35, -.7), lid=.22, sad=.7, brow=.25, ears=(.75, .1), trunk=trunk_curl(.10, .15, 0, 1, t)); stand(PG); rope(AD, RA, 'still', t, PG); cam(t, a, [(0, 0, (.30, -.10, .24, .95, .30, .10)), (a, 2.0, (PEG[0] - .10, PEG[1], .24, .78, .22, .14))], 2.4)
def calm(t, **k): d = dict(head=(.10, .16, .04), look=(.35, -.7), lid=.16, sad=.4, brow=.35, ears=ears(t, CUTS[scene_at(t)], lambda s: .08 * math.sin(s * 1.9), .75), trunk=trunk_curl(.10, .15, 0, 1, t)); d.update(k); at(AD, P1, Y1, **d); stand(PG); rope(AD, RA, 'still', t, PG)
def s_land(t):           # 2. the bird
    daylight(); a = CUTS[2]; T = W(2, 'נחתה') + .06; k = seg(t, T - .85, T); calm(t, head=(.12, lerp(-.02, .17, ease(k)), .04), look=(.45, lerp(.1, -.75, ease(k)))); q = V((PEG[0] + .062, PEG[1] - .012, PZ + .316)); f = 1 - eout(k); p = q + V((1.5 * f, -.5 * f, 1.35 * f + .10 * math.sin(math.pi * k))); fl = 1 - seg(t, T - .02, T + .16); cr = float(nature.follow(lambda s: 0. if s < T else math.exp(-(s - T) * 9), t, a, 3, .4)) if t > T else 0; hd = jumps(t, [(0, (0, 0, 0)), (T + .30, (.5, -.05, 0)), (W(2, 'למה') - .12, (-.15, -.50, .20)), (W(2, 'הולך') - .05, (-.05, -.45, -.18))])
    pose_bird(BD, t, pos=tuple(p), yaw=-.95, pitch=-.35 * fl * (k < 1), spread=fl, flap=.95 * math.sin(t * TAU * 6.5) if fl > 0 else 0, crouch=clamp(cr * 1.3), head=hd, look=(0, .35), beak=say(t, 2, (3, None)), legs=.5 * fl)
    cam(t, a, [(0, 0, (.62, -.1, 1.12, 2.75, .12, .02)), (T + .2, 1.5, (.78, -.15, .98, 2.45, .06, .02))], 4)
def s_cant(t):           # 3. impossible
    daylight(); a = CUTS[3]; w3 = W(3, 'חזק'); no = pulse(t, L[3] - .05, W(3, 'ענה') + .1, .12); r = ease(seg(t, W(3, 'החבל') - .55, W(3, 'החבל') + .55)) * (1 - ease(seg(t, W(3, 'ממני') - .1, CUTS[4] + .3))); m = say(t, 3, (0, 2)) + say(t, 3, (4, None)); sh = .16 * no * math.sin((t - L[3]) * 8)
    at(AD, P1, Y1, head=(.06 + sh, .10 + .10 * r, .03), look=(.4, -.35 - .45 * r), lid=.20, sad=.8, brow=.4, mouth=.75 * m, ears=ears(t, a, lambda s: .5 * .16 * math.sin((s - L[3]) * 8) * pulse(s, L[3] - .05, W(3, 'ענה') + .1, .12), .75), trunk=trunk_curl(.34, .25, .42 * (1 - r), 1, t), reach=((.62, -.25, .22), r)); stand(PG); rope(AD, RA, 'still', t, PG); on_peg(t, head=(-.15, -.45, .10), look=(0, .4)); cam(t, a, [(0, 0, (.05, -.35, 1.72, 2.05, .30, .0)), (W(3, 'החבל') - .5, .8, (.28, -.35, 1.30, 2.45, .24, .03))], 3.4)
def s_look1(t):          # 4a. she looks at the rope
    daylight(); a = CUTS[4]; calm(t); hd = jumps(t, [(0, (-.1, -.40, .1)), (W(4, 'הסתכלה') - .05, (-.55, .34, .0)), (W(4, 'החבל') + .1, (-.45, .36, .22))]); on_peg(t, yaw=-.55, head=hd, look=(-.2, -.35), beak=0, crouch=.25); cam(t, a, [(0, 0, (PEG[0] - .16, PEG[1], .38, 1.02, .05, .05))], 2.2, focus=(PEG[0], PEG[1] - .1, .5))
def s_look2(t):          # 4b. and then up at the elephant: how big he is from here
    daylight(); a = CUTS[5]; calm(t, head=(.10, .20, .02), look=(.25, -.85), lid=.10); on_peg(t, yaw=-1.75, head=jumps(t, [(0, (0, -.1, 0)), (a + .12, (.1, -.62, 0))]), crouch=.1); u = ease(seg(t, a, CUTS[6])); CAMK = V((2.25, -1.75, .42)); c = V((.0, .0, lerp(1.15, 1.75, u))); CAM.location = CAMK; CAM.rotation_euler = (c - CAMK).to_track_quat('-Z', 'Y').to_euler(); CAM.data.lens = 15.5; CAM.data.shift_y = -.06; CAM.data.dof.focus_distance = 2.4; CAM.data.dof.aperture_fstop = 5
def s_look3(t):          # 4c. and at the rope again
    daylight(); a = CUTS[6]; calm(t); on_peg(t, yaw=-.55, head=jumps(t, [(0, (-.05, -.2, 0)), (a + .12, (-.5, .36, -.2)), (W(4, 'החבל', n=1) + .15, (.35, -.1, .28))]), look=(0, -.1), lid=.04, crouch=.2); cam(t, a, [(0, 0, (PEG[0] - .10, PEG[1], .40, .92, .12, .05))], 2.2, focus=(PEG[0], PEG[1] - .1, .5))
# ---- when he was small
YC = -1.12; PC0 = (.28, -.02)
def calf_pull(t, k, p=0): f = fwd(YC); q = V((*PC0, 0)) + f * (.03 * math.sin(t * 7.5) * k); return q
CF = {}
def calf(t, pull=1., heave=0., near=0., **k):                                       # leaning with all his weight against the rope: the tied foot stays back, the others dig in and stay where they are
    f, s_ = fwd(YC), side(YC); P0_ = V((*PC0, 0)) - f * near; q = P0_ + f * (.045 * heave * pull); b = CA['B']; ft = {}
    for n, dx, dy in (('fl', 0, .06), ('fr', 0, -.075), ('hl', 0, .02), ('hr', 0, -.10)): p = V(b[n + 'f'][1]); w = P0_ + s_ * (p.x + dx) + f * (-p.y + dy); ft[n] = V((w.x, w.y, G(w.x, w.y) + p.z + (.05 * pull if n == 'fr' else 0)))
    d = dict(pitch=0, chest=(0, .10 * pull + .04 * heave, 0), neck=(0, .10 * pull, 0), head=(0, -.05 + .10 * heave, .06 * math.sin(t * 3)), feet=ft, bob=-.035 * pull, look=(0, .1), brow=-.5 * pull, sad=.3, low=.3, lid=.10, ears=(.55 - .25 * pull, .15), trunk=trunk_curl(.35, 0, .35 * pull, 1.2, t)); d.update(k); x, y = q.x, q.y; EL.pose_elephant(CA, t, pos=(x, y, G(x, y)), yaw=YC, ground=G, **d)
def heave(t, f=1.35): u = (t * f) % 1; return math.sin(math.pi * min(1, u / .62)) ** 1.5 if u < .62 else 0
def s_small(t):          # 5. a small elephant, the same rope
    daylight(-.55); a = CUTS[7]; T = W(5, 'קשרו'); st_ = ease(seg(t, T - .1, T + .25)); calf(t, 0, 0, .18, head=(.75 * ease(seg(t, T + .1, T + .5)) - .1, .08 * st_, .10 * math.sin(t * 2)), look=(.45 * st_, .25 - .6 * st_), brow=.6, sad=0 + .5 * st_, lid=.04, low=.3 * (1 - st_), ears=ears(t, a, lambda s: .16 * math.sin(s * 7) * (s < T), .85), trunk=trunk_curl(.45, .2 * math.sin(t * 3), .30, 1.6, t), mouth=.35 * (1 - st_)); stand(PG); rope(CA, RC, 'small', t, PG); cam(t, a, [(0, 0, (.02, -.25, .55, 1.70, -.42, .05)), (T - .2, 1.0, (.62, -.3, .48, 2.25, -.36, .07))], 2.8)
def s_pull(t):           # 6. a whole day
    a = CUTS[8]; F, U, P2 = W(6, 'נפלתי') + .05, W(6, 'קמתי') - .05, W(6, 'ומשכתי') - .05; day = lerp(-.55, .97, ease(seg(t, a, E[6]))); daylight(day if abs(day) > .02 else .02); fall = ein(seg(t, F, F + .28)) * (1 - ease(seg(t, U, U + .55))); b_ = float(nature.follow(lambda s: 0. if s < F + .28 else math.exp(-(s - F - .28) * 7), t, a, 3, .3)) if t > F + .28 else 0; pl = (1 - seg(t, F - .1, F + .1)) + ease(seg(t, P2, P2 + .3)); hv = heave(t) * pl; up = (1 - seg(t, F, F + .1)) + seg(t, U + .45, U + .55)
    calf(t, pl, hv, sit=fall, bob=-.03 * pl + .05 * b_ * fall, head=(0, -.05 + .10 * hv - .20 * fall, .08 * math.sin(t * 3)), lid=clamp(.10 + .45 * hv + .8 * pulse(t, F + .1, F + .55, .1)), brow=-.6 * pl + .5 * fall, sad=.4 * fall, mouth=.55 * pulse(t, F, F + .5, .08), ears=ears(t, a, lambda s: .5 * ein(seg(s, F, F + .28)) * (1 - seg(s, F + .28, F + .6)) - .12 * heave(s), .45)); stand(PG, shake=.010 * hv, t=t, az=math.pi); rope(CA, RC, 'pull', t, PG); p = V((*PC0, 0)) - fwd(YC) * .3; dust(t, F + .24, p.x, p.y, 0, 14, 1.1, 1.2)
    [dust(t, x, PC0[0] + .1, PC0[1] - .1, 14 + 5 * (i % 4), 5, .55, .8, i) for i, x in enumerate(np.arange(math.ceil(a * 1.35) / 1.35 + .1, E[6] + .3, 1 / 1.35)) if x < F - .1 or x > P2]; cam(t, a, [(0, 0, (.16, -.25, .54, 2.10, -.40, .06)), (F - .3, .7, (-.02, -.2, .54, 1.95, -.46, .07)), (P2, 1.2, (.18, -.25, .54, 2.10, -.36, .06))], 3.2)
def s_stuck(t):          # 7a. the rope does not move
    daylight(.97); a = CUTS[9]; hv = heave(t); calf(t, 1, hv); stand(PG, shake=.012 * hv, t=t, az=math.pi); rope(CA, RC, 'stuck', t, PG); cam(t, a, [(0, 0, (PEG[0] - .16, PEG[1], .22, .74, .18, .10)), (a, 1.8, (PEG[0] - .12, PEG[1], .22, .66, .24, .10))], 2.2)
def s_stop(t):           # 7b. so he stopped trying
    daylight(.93); a = CUTS[10]; k = ease(seg(t, W(7, 'הפסקתי') - .25, W(7, 'הפסקתי') + .55)); calf(t, 1 - k, heave(t) * (1 - k) * .5, sit=.75 * k, head=(.10 * k, .05 + .30 * k, .10 * k), look=(.2 * k, -.6 * k), lid=.12 + .28 * k, low=.1, brow=.4, sad=1, tear=k, ears=ears(t, a, lambda s: -.38 * ease(seg(s, W(7, 'הפסקתי') - .1, W(7, 'הפסקתי') + .5)), .45), trunk=trunk_curl(.35 - .22 * k, 0, .35 * (1 - k), .5, t)); stand(PG); rope(CA, RC, 'stop', t, PG); cam(t, a, [(0, 0, (.10, -.3, .58, 1.75, -.40, .05)), (a + .3, 1.8, (-.02, -.35, .56, 1.45, -.46, .04))], 2.8)
# ---- now
def s_when(t):           # 8. and when did you last try?
    daylight(); a = CUTS[11]; calm(t, look=(.4, -.7)); T = W(8, 'בפעם'); on_peg(t, yaw=-.75, head=jumps(t, [(0, (-.10, -.42, 0)), (T, (-.15, -.40, .42)), (E[8] - .8, (-.12, -.44, .30))]), look=(-.1, .35), beak=say(t, 8, (0, 4)), brow=.4, lid=.02); cam(t, a, [(0, 0, (PEG[0] - .10, PEG[1], .44, 1.05, .10, .02)), (a, 2.8, (PEG[0] - .06, PEG[1], .48, .86, .06, .02))], 2.2, focus=(PEG[0], PEG[1] - .1, .5))
def s_silent(t):         # 9. he does not remember
    daylight(); a = CUTS[12]; k = ease(seg(t, L[9] + .5, L[9] + 1.1)); n = ease(seg(t, W(9, 'זכר') - .2, W(9, 'זכר') + .4)); at(AD, P1, Y1, head=(.05 - .25 * k + .28 * n, .06 - .08 * k + .16 * n, .05 * k), look=(.35 - .85 * k + .5 * n, .1 + .45 * k - 1.1 * n), lid=.14 + .55 * pulse(t, L[9], L[9] + .28, .1), low=.15, brow=.6, sad=.5, ears=ears(t, a, lambda s: .10 * math.sin(s * 1.6) - .1, .72), trunk=trunk_curl(.12, -.1, 0, 1, t)); stand(PG); rope(AD, RA, 'still', t, PG); on_peg(t); cam(t, a, [(0, 0, (.02, -.55, 1.92, 2.0, .34, .0)), (a, 3.2, (.04, -.6, 1.92, 1.72, .22, .0))], 2.8)
def lead(c, p, yaw, n): q = V(c['B'][n + 'f'][1]); w = V((*p, 0)) + side(yaw) * q.x + fwd(yaw) * (-q.y); return V((w.x, w.y, G(w.x, w.y) + q.z))
def stepping(t):                                                         # one leg, one step: the foot is held by the rope until the peg gives way
    a = L[10] - .15; T0 = POP; back = .50; u1 = seg(t, W(10, 'הרים') - .05, W(10, 'ועשה')); u2 = seg(t, W(10, 'ועשה'), W(10, 'צעד') + .30); strain = ease(seg(t, W(10, 'צעד') + .3, T0)); free = ease(seg(t, T0 - .02, T0 + .85)); p0 = out_at(back); f = fwd(YW); q = V((*p0, 0)) + f * (.10 * ease(u1) + .16 * ease(u2) + .10 * strain + .30 * free); ft = {n: lead(AD, p0, YW, n) for n in ('fl', 'hl', 'hr')}
    w = lead(AD, p0, YW, 'fr') + f * (.10 * ease(u1) + HELD * ease(u2) + .04 * strain + (.92 - .14 - HELD) * free); w.z = G(w.x, w.y) + V(AD['B']['frf'][1]).z + .34 * ease(u1) * (1 - .30 * ease(u2)) * (1 - ein(seg(t, T0 + .55, T0 + .85))); ft['fr'] = w; return (q.x, q.y), ft, strain, free
POP = W(11, 'קפצה') + .04; HELD = .30
def s_step(t):           # 10. he lifts a foot, and takes a step
    daylight(); a = CUTS[13]; p, ft, st, fr = stepping(t); tr = .010 * st * math.sin(t * 50); at(AD, p, YW, feet=ft, chest=(0, .05 * st, 0), head=(0, .1, 0), ears=(.7, .1)); stand(PG, lean=.03 * st, az=math.pi - .4, shake=.006 * st, t=t); rope(AD, RA, 'step', t, PG); on_peg(t, head=(-.1, -.3, 0)); c = ft['fr']; cam(t, a, [(0, 0, (.42, .0, .44, 1.55, .14, .05)), (W(10, 'ועשה') - .2, 1.2, (.32, .0, .42, 1.75, .18, .05))], 3.2, focus=(c.x, c.y - .2, .3))
def peg_fly(t):                                                          # out like a carrot: up, over, down, a bounce, and it lies there
    d = (V((*out_at(0), 0)) - V((PEG[0], PEG[1], 0))).normalized(); land = V((PEG[0], PEG[1], 0)) + d * 1.02 + V((.0, -.42, 0)); a0 = V((PEG[0] + .04, PEG[1], PZ + TIE)); T = .92; u = t - POP; ax = V((-d.y, d.x, 0)); zl = G(land.x, land.y) + .075; land.z = zl
    if u < T: p = V(nature.throw(t, POP, a0, land, T, g_)); an = ein(u / T) * .4 + u / T * 1.0; an *= TAU * .75 + 0
    else:
        v = .30; n = [(.30, .16), (.16, .06)]; r = u - T; p = land.copy(); an = TAU * 1.05
        for D, H in n:
            if r < D: p.z += 4 * H * (r / D) * (1 - r / D); break
            r -= D
        p += d * (.10 * eout(min(1, (u - T) / .5)))
    up = Matrix.Rotation(an, 3, ax) @ V((0, 0, 1)); k = ease(seg(u, T * .75, T + .25)); up = up.lerp(d + V((0, 0, .06)), k).normalized(); return p, up
def s_pop(t):            # 11a. the peg
    daylight(); a = CUTS[14]; p, ft, st, fr = stepping(t); at(AD, p, YW, feet=ft, head=(0, .1, 0), ears=(.7, .1)); s = ease(seg(t, a, POP)); HOLE.scale = (.085, .085, .012) if t > POP else (0, 0, 0)
    if t < POP: stand(PG, lean=.03 + .22 * s ** 2, az=math.pi - .4, shake=.012 * s, t=t, lift=.05 * s ** 3); [setattr(o, 'location', MAT0[o.name] + V((0, 0, .03 * s ** 2))) for o in MOUND]
    else: lay_peg(PG, *peg_fly(t))
    rope(AD, RA, 'pop', t, PG); clods(t, POP, PEG[0], PEG[1], PZ, 40, 0, 1.0, 1.0); dust(t, POP, PEG[0], PEG[1], 0, 16, 1.0, 1.3); fl = seg(t, POP - .03, POP + .06); u = max(0, t - POP); q = V((PEG[0] + .062, PEG[1] - .012, PZ + .316 + .05 * s ** 3)) + V((.55 * eout(min(1, u / .8)), -.30 * u, .95 * eout(min(1, u / .7)))); pose_bird(BD, t, pos=tuple(q), yaw=-.75, roll=.02 * s * math.sin(t * 47) * (t < POP), pitch=-.3 * fl, spread=fl, flap=1.0 * math.sin(t * TAU * 7.5), head=(-.1, .30 * s * (1 - fl) + .3 * fl, 0), look=(-.1, -.5), beak=.9 * fl, lid=0, legs=.6 * fl)
    cam(t, a, [(0, 0, (PEG[0] - .20, PEG[1], .40, 1.25, .16, .06)), (POP - .05, .45, (PEG[0] - .22, PEG[1], .66, 1.75, .14, .05))], 3.4, shake=.006 * math.exp(-u * 6) * (t > POP))
PA_ = (lambda p: (p.x, p.y))(V((*out_at(.5), 0)) + fwd(YW) * .72)
def after(t, **k):                                                        # he stands one step further, the peg lies behind his foot
    p = PA_; at(AD, p, YW, **k); HOLE.scale = (.085, .085, .012); clods(t, POP, PEG[0], PEG[1], PZ, 40); return p
def s_carrot(t):         # 11b. it falls behind him, and he turns his head
    daylight(); a = CUTS[15]; k = ease(seg(t, a + .15, a + .75)); after(t, head=(.62 * k, .10 * k, -.05 * k), neck=(.30 * k, 0, 0), look=(.75 * k, -.45 * k), lid=.02, brow=.9 * k, sad=0, mouth=.45 * k, ears=ears(t, a, lambda s: .35 * ease(seg(s, a + .15, a + .5)), .65), trunk=trunk_curl(.20, .35 * k, .25 * k, 1, t)); lay_peg(PG, *peg_fly(t)); rope(AD, RA, 'carrot', t, PG); hp = headtop(AD); hov = V((.55, -.75, 1.65 + .05 * math.sin(t * 9))); pose_bird(BD, t, pos=tuple(hov), yaw=-1.0, spread=1, flap=.95 * math.sin(t * TAU * 6.5), pitch=-.2, head=(0, .25, 0), look=(0, -.3), beak=.6, legs=.5); u = t - POP - .92; lp = peg_fly(POP + .92)[0]; dust(t, POP + .90, lp.x, lp.y, 20, 10, .7, .9); cam(t, a, [(0, 0, (-.72, .0, 1.28, 3.6, -.40, .04))], 4.5)
YT = .45; LAND = peg_fly(99); PT_ = (lambda p: (p.x, p.y))(LAND[0] - fwd(YT) * 1.72 - side(YT) * .22)            # he turned round to it
def turned(t, **k): at(AD, PT_, YT, **k); HOLE.scale = (.085, .085, .012); clods(t, POP, PEG[0], PEG[1], PZ, 40)
def s_small_rope(t):     # 12. such a small rope
    daylight(); a = CUTS[16]; pk = W(12, 'החבל') + .05; r = ease(seg(t, a, pk)); lift = ease(seg(t, pk + .05, CUTS[17] + .05)); p0, u0 = peg_fly(99); hp = HOLD(t); turned(t, head=(.10, .28 - .20 * lift, 0), neck=(0, .10 * (1 - lift), 0), look=(.10, -.75 + .3 * lift), lid=.16, brow=.5, sad=.3, ears=ears(t, a, lambda s: .1 * math.sin(s * 2), .75), trunk=trunk_curl(.3, .3, .1, 0, t), reach=(tuple(p0.lerp(hp, lift) + V((0, 0, .06))), r)); tipp = EL.tip(AD)
    if lift > 0: lay_peg(PG, tuple(p0.lerp(tipp + V((0, 0, -.175)), ease(clamp(lift * 3)))), tuple(u0.lerp(V((.15, 0, 1)), lift).normalized()))
    else: lay_peg(PG, p0, u0)
    rope(AD, RA, 'lift', t, PG); sit_on_head(t); cam(t, a, [(0, 0, (.12, -.1, 1.10, 2.85, .08, .05)), (pk, 1.2, (.16, -.3, 1.46, 2.15, .10, .02))], 3.4)
def HOLD(t): f, s_ = fwd(YT), side(YT); p = V((*PT_, 0)); return p + f * 1.62 + s_ * .12 + V((0, 0, 1.12))
def sit_on_head(t, **k): d = dict(yaw=AD['root'].rotation_euler.z + .3, look=(0, -.2), crouch=.35); d.update(k); pose_bird(BD, t, pos=tuple(headtop(AD)), **d)
def s_years(t):          # 13a. all these years it was not the rope that held him
    daylight(); a = CUTS[17]; no = pulse(t, W(13, 'לא') - .1, W(13, 'אותו') + .2, .2); hp = HOLD(t); turned(t, head=(.06 + .10 * no * math.sin(t * 5), .10, .04), look=(.10, -.62), lid=.20, brow=.5, sad=.6, ears=ears(t, a, lambda s: .1 * math.sin(s * 1.7), .72), reach=(tuple(hp + V((0, 0, .03 * math.sin(t * 1.5)))), 1), trunk=trunk_curl(.3, .3, .1, 0, t)); lay_peg(PG, tuple(EL.tip(AD) + V((0, 0, -.175))), (.10 * math.sin(t * 2.2) + .12, .05, 1)); rope(AD, RA, 'hold', t, PG); sit_on_head(t); cam(t, a, [(0, 0, (.16, -.45, 1.56, 2.1, .10, .0)), (a, 3.4, (.16, -.55, 1.54, 1.75, .04, .0))], 2.8)
def s_memory(t):         # 13b. the memory did: the little one is still standing there
    daylight(); a = CUTS[18]; k = ease(seg(t, W(13, 'הזיכרון'), W(13, 'הזיכרון') + .8)); u = ease(seg(t, W(13, 'החזיק', n=1), W(13, 'החזיק', n=1) + .5)); at(AD, P1, Y1 - .10, head=(.24, .30, .05), neck=(.10, .10, 0), look=(.45, -.85), lid=.24, sad=.6, brow=.4, ears=(.70, .1), trunk=trunk_curl(.3, .2, .1, .4, t), reach=((.40, -1.72, G(*MEM) + .60), k)); stand(PG); PG2.scale = (0, 0, 0)
    EL.pose_elephant(CA, t, pos=(*MEM, G(*MEM)), yaw=-.35, ground=G, head=(-.25 * u, .22 - .42 * u, .08), look=(-.3 * u, -.4 + .8 * u), lid=.22 - .12 * u, sad=1 - .5 * u, brow=.5, low=.1 + .2 * u, ears=(.35 + .35 * u, .1), trunk=trunk_curl(.15, 0, 0, .8, t)); rope(CA, RC, 'mem', t, PG); cam(t, a, [(0, 0, (.50, -.6, 1.12, 2.95, .06, .03)), (a, 2.0, (.52, -.7, 1.10, 2.75, .04, .03))], 5)
MEM = (1.18, -1.32)
def s_you(t):            # 14. you have such a rope too
    daylight(); a = CUTS[19]; f = V((.0, -1, 0)); T = W(14, 'משהו') - .1; q = ease(seg(t, T, T + .6)); p = (0., .4); m = V((.34, -1.62, 1.30 + .10 * q + .02 * math.sin(t * 2))); at(AD, p, .12, head=(.05, .02 + .04 * q, .06 * math.sin(t * 1.3)), look=(.05, lerp(.05, -.35, q)), lid=.10 + .08 * q, brow=.25, sad=.45 + .3 * q, low=.15, ears=ears(t, a, lambda s: .12 * math.sin(s * 1.8), .85), trunk=trunk_curl(.3, .1, .3, 0, t), reach=(tuple(m), 1)); lay_peg(PG, tuple(EL.tip(AD) + V((0, 0, -.175))), (.14 * math.sin(t * 2.0), .05, 1)); rope(AD, RA, 'you', t, PG); sit_on_head(t, yaw=.3, look=(.1, 0), head=jumps(t, [(0, (0, 0, 0)), (a + 1.0, (-.3, .1, .2)), (T + .2, (.2, .2, -.2)), (T + 1.4, (0, 0, .1))])); cam(t, a, [(0, 0, (.02, -.8, 1.62, 2.45, .02, .0)), (T, 2.2, (.12, -1.1, 1.52, 1.65, .05, .01))], 3.2, focus=(.2, -1.2, 1.5))
def s_size(t):           # 15. but you are not that size any more
    daylight(); a = CUTS[20]; u = ease(seg(t, a, CUTS[21])); at(AD, (0., 1.0), .62, head=(-.05, -.16 - .06 * u, 0), look=(0, .15), lid=.10, low=.35, brow=.2, sad=-.2, mouth=.3, ears=(.85 + .20 * u, 0), trunk=trunk_curl(.62 + .20 * u, .30 + .2 * u, .42 + .25 * u, .8, t), chest=(0, -.04 * u, 0)); PG.scale = (0, 0, 0); sit_on_head(t, spread=.8 * pulse(t, a + .9, a + 1.9, .2), flap=.7 * math.sin(t * 30), yaw=.2, crouch=.1); C = V((1.25, -4.4, lerp(.35, .28, u))); c = V((0., .3, lerp(1.35, 1.72, u))); CAM.location = C; CAM.rotation_euler = (c - C).to_track_quat('-Z', 'Y').to_euler(); CAM.data.lens = 18.5; CAM.data.shift_y = -.05; CAM.data.dof.focus_distance = 5; CAM.data.dof.aperture_fstop = 8
YG = -1.25
def s_again(t):          # 16. pull again: he just goes, and the peg hops after him
    daylight(); a = CUTS[21]; d = 1.15 * (t - a + .3); p = V((1.35, .1, 0)) + fwd(YG) * d; at(AD, (p.x, p.y), YG, dist=d, walk=1, head=(.10, -.05, .03 * math.sin(d * 5)), look=(.1, .1), low=.40, lid=.06, brow=.4, sad=-.4, mouth=.5, ears=ears(t, a, lambda s: .14 * math.sin(s * 5.6), .75), trunk=trunk_curl(.45, .1, .45, 1.4, t), tail=(.2 * math.sin(t * 5), .5)); drag(t, 'again', leg='frf'); sit_on_head(t, yaw=YG + .5, head=jumps(t, [(0, (0, 0, 0)), (a + .5, (.3, .1, .2))])); [dust(t, a - .5 + .42 * i, *(lambda q: (q.x + .3, q.y - .1))(V((1.35, .1, 0)) + fwd(YG) * 1.15 * (.42 * i - .2)), 7 * (i % 5), 6, 1.0, 1.0, i) for i in range(8)]; HOLE.scale = (.085, .085, .012); cam(t, a, [(0, 0, (p.x - .78, p.y - .4, 1.28, 3.45, -.48, .03))], 5)
def drag(t, name, leg='frf'):
    X = ROPE.get(name)
    if X is None: PG.scale = (1, 1, 1); LAST[name] = (cuff(AD, RA, (PEG[0], PEG[1], PZ), 'frf'), None); return
    P = rope(AD, RA, name, t, None); d = V(P[-6]) - V(P[-1]); d = d.normalized(); d.z = clamp(d.z, -.15, .5); lay_peg(PG, tuple(V(P[-1]) + V((0, 0, .045))), tuple(d.normalized()))
YF = .10
def s_follow(t):         # 17. follow for more stories
    daylight(); a = CUTS[22]; d = .85 * (t - a) + .2; p = V((-.10, 2.6, 0)) + fwd(YF) * d; wv = math.sin(t * 6.5); at(AD, (p.x, p.y), YF, dist=d, walk=1, head=(.05, -.10, .05 * math.sin(t * 3)), look=(0, .05), low=.45, lid=.04, brow=.5, sad=-.45, mouth=.8, ears=ears(t, a, lambda s: .22 * math.sin(s * 6.5), .85), trunk=trunk_curl(.62, .55 * wv, .85, .4, t)); PG.scale = (0, 0, 0); hp = headtop(AD); pose_bird(BD, t, pos=tuple(hp + V((0, 0, .10 * abs(math.sin(t * 8))))), yaw=YF, spread=.9, flap=.8 * math.sin(t * 28), look=(0, 0), beak=.6, head=(0, 0, .15 * wv)); [dust(t, a - .3 + .5 * i, .1, 2.2 - .45 * i, 7 * (i % 5), 6, 1.0, 1.0, i) for i in range(7)]; HOLE.scale = (.085, .085, .012); cam(t, a, [(0, 0, (.02, 1.3, 1.62, 3.1, .04, .02)), (a, 2.6, (.02, .2, 1.62, 3.0, .02, .02))], 5)
CUTS = [0, L[1], L[2], L[3], L[4], W(4, 'ואז') + .05, W(4, 'ושוב') + .05, L[5], L[6], L[7], W(7, 'אז') + .02, L[8], L[9], L[10], L[11], W(11, 'כמו') + .06, L[12], L[13], W(13, 'הזיכרון') + .05, L[14], L[15], L[16], L[17]]
SCN = [s_walk, s_peg, s_land, s_cant, s_look1, s_look2, s_look3, s_small, s_pull, s_stuck, s_stop, s_when, s_silent, s_step, s_pop, s_carrot, s_small_rope, s_years, s_memory, s_you, s_size, s_again, s_follow]
CUTS = [round((c - .15 if c else c) * FPS) / FPS for c in CUTS]
def scene_at(t): return max(i for i, c in enumerate(CUTS) if c <= t + 1e-6)
MAT0 = {o.name: V(o.location) for o in MOUND}
def pose(t, scene=None):
    pose.t = t; BD['root'].scale = (0, 0, 0); [setattr(o, 'scale', (0, 0, 0)) for o in CLOD + PUFF]; HOLE.scale = (0, 0, 0); PG2.scale = PG.scale = (0, 0, 0); [setattr(o, 'location', MAT0[o.name]) for o in MOUND]
    for c in (AD, CA): c['root'].location = (0, 400, 0); c['root'].scale = (0, 0, 0)
    for R in (RA, RC): [r.lay([(0, 400, 0), (0, 400, .1)]) for r in R]
    n = scene_at(t) if scene is None else scene; [setattr(c['root'], 'scale', (1, 1, 1)) for c, on in ((AD, n not in (7, 8, 9, 10)), (CA, n in (7, 8, 9, 10, 18))) if on]; SCN[n](t)
S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = SAMPLES; S.cycles.use_denoising = True; S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = .05; S.cycles.adaptive_min_samples = 8; S.cycles.max_bounces = 4; S.cycles.diffuse_bounces = 2; S.cycles.glossy_bounces = 2; S.cycles.transmission_bounces = 2; S.cycles.transparent_max_bounces = 16; S.render.use_persistent_data = True
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 1080, 1920, PCT; S.render.fps = FPS
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - High Contrast'; S.view_settings.exposure = -.10; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 95
# ---- for inspect3d.py
def _ob(c): return [c['skin'].o] if c['root'].scale[0] > 0 else []
BODIES = {'adult': lambda: _ob(AD), 'calf': lambda: _ob(CA), 'bird': lambda: [BD['skin'].o] if BD['root'].scale[0] > 0 else [], 'peg': lambda: [o for o in PG.children if o.type == 'MESH'] if PG.scale[0] > 0 else []}; TOUCH = {('adult', 'bird'): .05, ('bird', 'peg'): .03, ('adult', 'peg'): .05}; SKINS = [AD['skin'], CA['skin'], BD['skin']]
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); NF = int(END * FPS); frames = range(0, NF)
    if arg('chunk', ''): ci, cn = [int(x) for x in arg('chunk', '').split('/')]; frames = range(ci * NF // cn, (ci + 1) * NF // cn)
    if arg('list', ''): frames = [int(float(x) * FPS) if 's' in arg('unit', '') else int(x) for x in arg('list', '').split(',')]
    print('frames', len(frames), 'of', NF, [round(c, 2) for c in CUTS])
    for f in frames: pose(f / FPS); S.render.filepath = os.path.abspath(os.path.join(OUT, 'f%05d' % f)); bpy.ops.render.render(write_still=True)
    print('done')
