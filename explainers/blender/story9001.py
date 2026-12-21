"""9001, the hen and the cobra: the whole film in Blender (Cycles). Everything is a function of the time t, so any
frame renders alone and the frames can be split between machines.
   python3 explainers/blender/story9001.py -- --frames 0-1297 --out out/b9001 [--samples 48] [--pct 100] [--step 1]
Times come from explainers/dubs/9001.voice.json (the dub's line starts; a draft until the dub exists)."""
import bpy, sys, math, random, json, os
from mathutils import Vector, Euler
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
arg = lambda k, d: A[A.index('--' + k) + 1] if '--' + k in A else d
F0, F1 = [int(x) for x in arg('frames', '0-0').split('-')]; OUT = arg('out', 'out/b9001'); SAMPLES = int(arg('samples', 48)); PCT = int(arg('pct', 100)); STEP = int(arg('step', 1)); FPS = 24
HERE = os.path.dirname(os.path.abspath(__file__)); VOICE = json.load(open(os.path.join(HERE, '..', 'dubs', '9001.voice.json')))
L = [l['start'] for l in VOICE['lines']]; END = VOICE['duration'] + .6
def W(i, word, dt=0):
    for w in VOICE['lines'][i]['words']:
        if word in w.get('d', w['w']): return w['s'] + dt
    return L[i] + dt
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; random.seed(7)

# ---------------------------------------------------------------- small tools
clamp = lambda x, a=0, b=1: max(a, min(b, x)); lerp = lambda a, b, k: a + (b - a) * k
seg = lambda t, a, b: clamp((t - a) / (b - a)) if b != a else float(t >= a)
ease = lambda k: k * k * (3 - 2 * k); eout = lambda k: 1 - (1 - k) ** 3
def back(k): c = 1.70158; return 1 + (c + 1) * (k - 1) ** 3 + c * (k - 1) ** 2
pulse = lambda t, a, b, f=.25: seg(t, a, a + f) * (1 - seg(t, b - f, b))
V = Vector
def M(name, color, rough=.6, sss=0, sheen=0, emit=0, alpha=1):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; c = tuple(((x / 255) ** 2.2) for x in color) + (1,)
    b.inputs['Base Color'].default_value = c; b.inputs['Roughness'].default_value = rough
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (.25, .12, .08); b.inputs['Subsurface Scale'].default_value = .25
    if sheen: b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Sheen Roughness'].default_value = .45
    if emit: b.inputs['Emission Color'].default_value = c; b.inputs['Emission Strength'].default_value = emit
    if alpha < 1: b.inputs['Alpha'].default_value = alpha
    return m
COL = {}
def into(o, col):
    for c in list(o.users_collection): c.objects.unlink(o)
    COL[col].objects.link(o); return o
CUR = ['night']
def add(o, parent=None): o.parent = parent; return into(o, CUR[0])
def ball(loc, scale, mat, parent=None, rot=(0, 0, 0), seg_=40):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=loc, segments=seg_, ring_count=max(8, seg_ // 2), rotation=rot); o = bpy.context.object; o.scale = scale if isinstance(scale, tuple) else (scale,) * 3
    bpy.ops.object.shade_smooth(); o.data.materials.append(mat); return add(o, parent)
def cone(loc, r, h, mat, parent=None, rot=(0, 0, 0), r2=0):
    bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r2, depth=h, location=loc, rotation=rot, vertices=40); o = bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(mat); return add(o, parent)
def cyl(loc, r, h, mat, parent=None, rot=(0, 0, 0), v=32):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, rotation=rot, vertices=v); o = bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(mat); return add(o, parent)
def box(loc, size, mat, parent=None, rot=(0, 0, 0), bevel=.03):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.scale = size; o.data.materials.append(mat)
    if bevel: md = o.modifiers.new('b', 'BEVEL'); md.width = bevel; md.segments = 3
    return add(o, parent)
def torus(loc, R, r, mat, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot); o = bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(mat); return add(o, parent)
def empty(loc=(0, 0, 0), parent=None):
    bpy.ops.object.empty_add(location=loc); return add(bpy.context.object, parent)
def area(loc, energy, size, color, target=(0, 0, .7)):
    bpy.ops.object.light_add(type='AREA', location=loc); l = bpy.context.object; l.data.energy = energy; l.data.size = size; l.data.color = color
    l.rotation_euler = (V(target) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); return add(l)
for n in ('night', 'coop', 'chars'):
    c = bpy.data.collections.new(n); S.collection.children.link(c); COL[n] = c

# ---------------------------------------------------------------- materials
FEATHER = M('feather', (232, 150, 84), .75, sss=.25, sheen=.6); CREAM = M('cream', (252, 236, 208), .8, sss=.3, sheen=.6); RED = M('red', (226, 52, 52), .45, sss=.4)
BEAK = M('beak', (250, 170, 40), .4, sss=.2); WHITE = M('white', (255, 255, 255), .15); PUPIL = M('pupil', (38, 24, 18), .1); GLINT = M('glint', (255, 255, 255), .2, emit=3)
BLUSH = M('blush', (250, 150, 140), .9, sss=.5); SCARF = M('scarf', (52, 120, 220), .9, sheen=1); SNOW = M('snow', (240, 246, 255), .65, sss=.6); BROW = M('brow', (110, 64, 30))
BELLY = M('belly', (238, 226, 170), .45, sss=.25); PINE = M('pine', (30, 92, 74), .8); BARK = M('bark', (92, 62, 44), .9); MARK = M('mark', (70, 50, 28), .45); TONGUE = M('tongue', (226, 60, 70), .4)
TEAR = M('tear', (150, 210, 255), .05, emit=.4); WOOD = M('wood', (176, 112, 60), .7); WOODD = M('woodd', (120, 74, 40), .8); STRAW = M('straw', (226, 178, 78), .9); STONE = M('stone', (150, 152, 162), .9)
BLANKET = M('blanket', (232, 84, 84), .95, sheen=1); RUG = M('rug', (86, 150, 120), 1, sheen=.8); FIRE = M('fire', (255, 150, 40), .5, emit=9); FIRE2 = M('fire2', (255, 220, 110), .5, emit=12)
WINN = M('winnight', (30, 40, 110), .5, emit=.6); HEART = M('heart', (240, 70, 90), .35, emit=1.2); BAND = M('band', (250, 250, 250), .9); FL = M('flake', (255, 255, 255), .5, emit=1.5)
def mix_mat(name, c1, c2, rough=.38):          # the cobra's skin: healthy colour <-> frozen pale, by a value we set per frame
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    f = lambda c: tuple(((x / 255) ** 2.2) for x in c) + (1,); mx.inputs['A'].default_value = f(c1); mx.inputs['B'].default_value = f(c2); nt.links.new(mx.outputs['Result'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Subsurface Weight'].default_value = .15; b.inputs['Subsurface Radius'].default_value = (.25, .12, .08); b.inputs['Subsurface Scale'].default_value = .2
    return m, mx.inputs['Factor']
COBRA, PALE1 = mix_mat('cobra', (150, 118, 62), (150, 176, 196)); HOODM, PALE2 = mix_mat('hood', (128, 98, 50), (132, 160, 184))

# ---------------------------------------------------------------- the hen
def make_hen():
    CUR[0] = 'chars'; h = {}; root = h['root'] = empty(); body = h['body'] = empty((0, 0, 0), root)
    ball((0, 0, .55), (.5, .52, .5), FEATHER, body); ball((0, -.2, .47), (.36, .3, .36), CREAM, body)
    for i in (-1, 0, 1): ball((i * .13, .5, .82 + (0 if i else .09)), (.1, .08, .3), FEATHER, body, rot=(.75, 0, i * .3))
    h['wings'] = []
    for s in (-1, 1):
        w = empty((s * .47, .02, .82), body); ball((s * .03, 0, -.26), (.12, .3, .34), FEATHER, w, rot=(0, s * -.18, 0)); h['wings'].append(w)
    h['legs'] = []
    for s in (-1, 1):
        lg = empty((s * .17, -.02, .2), root); cyl((0, 0, -.1), .035, .22, BEAK, lg)
        for k in (-1, 0, 1): ball((k * .07, -.08, -.175), (.035, .1, .03), BEAK, lg, rot=(0, 0, -k * .4), seg_=16)
        h['legs'].append(lg)
    hd = h['head'] = empty((0, -.06, 1.22), body)
    ball((0, 0, 0), (.46, .44, .43), FEATHER, hd)
    for x, y, z, r in ((0, -.1, .43, .1), (0, .02, .48, .125), (0, .14, .43, .1)): ball((x, y, z), r, RED, hd)
    h['beakU'] = cone((0, -.47, -.055), .1, .2, BEAK, hd, rot=(math.pi / 2, 0, 0)); h['beakL'] = empty((0, -.4, -.09), hd); cone((0, -.06, -.02), .08, .15, BEAK, h['beakL'], rot=(math.pi / 2, 0, 0))
    ball((0, -.4, -.24), (.055, .05, .09), RED, hd)
    h['eyes'], h['pupils'], h['brows'] = [], [], []
    for s in (-1, 1):
        e = empty((s * .19, -.36, .06), hd); ball((0, 0, 0), (.13, .09, .145), WHITE, e); p = empty((0, 0, 0), e)
        ball((-s * .005, -.075, -.015), (.085, .04, .1), PUPIL, p); ball((.03, -.115, .03), .026, GLINT, p, seg_=16); ball((-.03, -.11, -.06), .012, GLINT, p, seg_=12)
        h['eyes'].append(e); h['pupils'].append(p); ball((s * .32, -.3, -.1), (.08, .05, .06), BLUSH, hd)
        b = ball((s * .19, -.4, .235), (.075, .02, .016), BROW, hd, seg_=16); h['brows'].append(b)
    torus((0, -.03, .97), .3, .085, SCARF, body); ball((.16, -.33, .84), (.07, .06, .17), SCARF, body, rot=(.2, .25, 0))
    h['tears'] = [ball((0, 0, 0), .035, TEAR, hd, seg_=14) for _ in range(2)]
    h['band'] = torus((0, 0, -.2), .135, .05, BAND, h['wings'][1], rot=(0, .25, 0)); h['band'].scale = (.9, 1.9, 1)
    return h
def pose_hen(h, t, pos=(0, 0, 0), yaw=0, look=(0, 0), sad=0, blink=None, talk=0, walk=0, squash=0, head=(0, 0, 0), wing=(0, 0), cry=0, lean=0, band=False, scale=1, surprise=0):
    r = h['root']; hop = abs(math.sin(t * 9)) * .07 * walk
    r.location = (pos[0], pos[1], pos[2] + hop); r.rotation_euler = (lean, math.sin(t * 9) * .07 * walk, yaw); r.scale = (scale,) * 3
    br = 1 + math.sin(t * 2.4) * .012; h['body'].scale = (1 + squash * .1, 1 + squash * .1, br * (1 - squash * .14)); h['body'].location = (0, 0, 0)
    for i, lg in enumerate(h['legs']): lg.rotation_euler = (math.sin(t * 9 + i * math.pi) * .7 * walk, 0, 0)
    for i, w in enumerate(h['wings']): s = -1 if i == 0 else 1; w.rotation_euler = (wing[i] * -1.1, s * (.05 + wing[i] * .9 + math.sin(t * 9) * .12 * walk), 0)
    h['head'].rotation_euler = (head[0] + .1 * sad + math.sin(t * 1.7) * .02, head[1], head[2] + math.sin(t * 9) * .05 * walk)
    b = blink if blink is not None else (1 if (t * .37 + .13) % 1 > .955 else 0)
    for i, e in enumerate(h['eyes']): e.scale = (1 + surprise * .12, 1, max(.08, (1 - b) * (1 - sad * .12) + surprise * .15))
    for p in h['pupils']: p.location = (look[0] * .035, 0, look[1] * .04); p.scale = (1 - surprise * .25,) * 3
    for i, bw in enumerate(h['brows']): s = -1 if i == 0 else 1; bw.rotation_euler = (0, s * (.35 * sad - .25 * surprise) * -1 + s * .0, 0); bw.location.z = .235 + .03 * sad + .05 * surprise; bw.rotation_euler.y = s * .5 * sad - s * .15 * surprise
    h['beakL'].rotation_euler = (-(abs(math.sin(t * 15)) * .38 * talk + surprise * .3), 0, 0)
    for i, tr in enumerate(h['tears']):
        s = -1 if i == 0 else 1; u = (t * .8 + i * .5) % 1; tr.location = (s * .21, -.42, -.05 - u * .42); tr.scale = ((1 - u * .5) * .035 * (1 if cry else 0),) * 3 if cry else (0, 0, 0)
    h['band'].hide_render = not band

# ---------------------------------------------------------------- the cobra
NP = 48
def make_cobra():
    CUR[0] = 'chars'; c = {}
    cu = bpy.data.curves.new('cobra', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .085; cu.bevel_resolution = 10; cu.use_fill_caps = True
    sp = cu.splines.new('NURBS'); sp.points.add(NP - 1); sp.use_endpoint_u = True; sp.order_u = 4
    o = bpy.data.objects.new('cobra', cu); S.collection.objects.link(o); into(o, 'chars'); o.data.materials.append(COBRA); c['spline'] = sp
    hd = c['head'] = empty(); c['hood'] = empty((0, 0, 0), hd)
    ball((-.06, 0, -.3), (.07, .36, .42), HOODM, c['hood'], rot=(0, .12, 0)); ball((-.005, 0, -.3), (.03, .25, .34), BELLY, c['hood'], rot=(0, .12, 0))
    for k in range(5): ball((.025, 0, -.52 + k * .1), (.012, .2 - abs(k - 2) * .03, .012), MARK, c['hood'], seg_=12)
    ball((.1, 0, .03), (.24, .17, .13), COBRA, hd); c['jaw'] = empty((0, 0, 0), hd); ball((.13, 0, -.035), (.2, .14, .075), BELLY, c['jaw'])
    c['eyes'], c['lids'] = [], []
    for s in (-1, 1):
        e = empty((.2, s * .115, .085), hd); ball((0, 0, 0), (.066, .05, .066), M('ceye', (255, 214, 80), .15), e); ball((.028, s * .02, 0), (.03, .016, .05), PUPIL, e, seg_=16); ball((.038, s * .028, .02), .012, GLINT, e, seg_=10)
        lid = ball((.19, s * .12, .14), (.085, .05, .018), COBRA, hd, rot=(s * .25, .25, 0), seg_=16); c['eyes'].append(e); c['lids'].append(lid)
        ball((.31, s * .035, .045), .012, MARK, hd, seg_=10)
    c['tongue'] = empty((.3, 0, -.02), hd); ball((.06, 0, 0), (.05, .01, .007), TONGUE, c['tongue'], seg_=10)
    for s in (-1, 1): ball((.13, s * .02, 0), (.07, .008, .006), TONGUE, c['tongue'], rot=(0, 0, s * .25), seg_=10)
    c['fangs'] = [cone((.26, s * .05, -.07), .016, .09, WHITE, hd, rot=(math.pi, 0, 0)) for s in (-1, 1)]
    return c
def coil_pts(base, face, rise, lunge=0, sway=0):
    bx, by = base; pts = []
    for i in range(34):
        u = i / 33; a = u * math.pi * 5 + 2.2; rad = .62 - u * .34; pts.append([bx + math.cos(a) * rad, by + math.sin(a) * rad * .9, .09 + u * .1, .3 + .7 * min(1, u * 5)])
    cx, cy = pts[-1][0], pts[-1][1]; fx, fy = math.cos(face), math.sin(face)
    for i in range(1, 15):
        v = i / 14; lean = math.sin(v * math.pi) * -.22 * (1 - lunge) + v * (.2 + lunge * 1.35) + math.sin(v * 3 + sway) * .04 * v
        side = math.sin(sway * .7) * .05 * v
        pts.append([cx + (bx - cx) * min(1, v * 1.6) + fx * lean - fy * side, cy + (by - cy) * min(1, v * 1.6) + fy * lean + fx * side, .19 + v * (1.05 * rise - lunge * .35 * v), 1 + .25 * math.sin(v * math.pi)])
    return pts
def lying_pts(base, ang=0, wig=0):
    bx, by = base; pts = []
    for i in range(NP):
        u = i / (NP - 1); x = (u - .5) * 2.1; y = math.sin(u * 7 + wig) * .14; ca, sa = math.cos(ang), math.sin(ang)
        pts.append([bx + x * ca - y * sa, by + x * sa + y * ca, .09, .3 + .7 * min(1, u * 5)])
    return pts
def pose_cobra(c, t, pts, face, pale=0, hood=1, lid=0, tongue=0, fang=False, pitch=0, look_dir=None):
    sp = c['spline']
    for i, p in enumerate(pts): sp.points[i].co = (p[0], p[1], p[2], 1); sp.points[i].radius = p[3]
    h = c['head']; h.location = pts[-1][:3]; d = V(pts[-1][:3]) - V(pts[-3][:3])
    yaw = face if look_dir is None else look_dir; h.rotation_euler = (0, pitch, yaw)
    c['hood'].scale = (1, max(.18, hood), max(.5, .55 + .45 * hood)); c['hood'].rotation_euler = (0, 0, 0)
    for i, l in enumerate(c['lids']): l.location.z = lerp(.2, .1, lid); l.scale = (.085, .05, lerp(.012, .05, lid))
    c['tongue'].scale = (max(.01, tongue),) * 3; c['tongue'].location.x = .22 + .1 * tongue
    c['jaw'].rotation_euler = (0, .35 if fang else 0, 0)
    for f in c['fangs']: f.hide_render = not fang
    PALE1.default_value = pale; PALE2.default_value = pale
def blend(a, b, k): return [[lerp(x, y, k) for x, y in zip(p, q)] for p, q in zip(a, b)]

# ---------------------------------------------------------------- the sets
CUR[0] = 'night'
bpy.ops.mesh.primitive_plane_add(size=120); g = bpy.context.object; g.data.materials.append(SNOW); add(g)
for x, y, r in ((-1.9, 1.3, .9), (1.9, 1.6, 1.2), (.2, 3.0, 1.5), (-3.0, 2.6, 1.4), (3.1, 3.3, 1.5), (-2.6, -2.2, 1.0), (2.8, -2.6, 1.2)): ball((x, y, -r * .55), (r, r, r * .7), SNOW)
for x, y, s in ((-2.2, 3.4, 1.25), (2.2, 4.0, 1.5), (-.6, 6.2, 1.2), (.9, 7.7, 1.8), (-3.8, 7.2, 1.6), (3.8, 6.7, 1.3), (-5.2, 4.2, 1.5), (5.4, 4.6, 1.7)):
    cyl((x, y, .25 * s), .12 * s, .5 * s, BARK)
    for i in range(3): cone((x, y, (.85 + i * .55) * s), (.75 - i * .18) * s, .95 * s, PINE); cone((x, y, (1.2 + i * .55) * s), (.5 - i * .12) * s, .36 * s, SNOW)
FLAKES = [(ball((0, 0, 0), random.uniform(.012, .03), FL, seg_=8), random.random(), random.random(), random.random(), random.random()) for _ in range(150)]
ball((-9, 60, 26), 3.2, M('moon', (255, 246, 216), .5, emit=6))
# the little coop outside: a warm window in the cold
HOUSE = empty((3.4, 5.2, 0)); box((0, 0, .9), (2.2, 1.8, 1.8), WOOD, HOUSE, bevel=.06); cone((0, 0, 2.35), 1.75, 1.2, M('roof', (190, 70, 60), .8), HOUSE, rot=(0, 0, math.pi / 4)); cone((0, 0, 2.6), 1.3, .8, SNOW, HOUSE, rot=(0, 0, math.pi / 4))
box((-.35, -.92, .62), (.62, .06, 1.15), WOODD, HOUSE, bevel=.03); ball((.5, -.92, 1.15), (.28, .03, .28), M('winwarm', (255, 200, 110), .5, emit=7), HOUSE)
NL = [area((-4, -3, 6), 420, 5, (.62, .75, 1)), area((4, -5, 2.5), 70, 6, (.5, .62, 1)), area((2.5, 4, 3.5), 380, 2.5, (1, .76, .5))]

CUR[0] = 'coop'; CO = 40.0                                   # the coop interior stands far away on the x axis
def cb(loc, *a, **k): return (loc[0] + CO, loc[1], loc[2])
box(cb((0, 0, -.05)), (9, 9, .1), WOOD, bevel=0); box(cb((0, 3.0, 2.5)), (9, .2, 5), WOODD, bevel=0); box(cb((-3.6, 0, 2.5)), (.2, 9, 5), WOODD, bevel=0); box(cb((3.6, 0, 2.5)), (.2, 9, 5), WOODD, bevel=0)
for i in range(-4, 5): box(cb((i * .9, 0, .003)), (.03, 9, .01), WOODD, bevel=0)
cyl(cb((.1, -.2, .012)), 1.9, .02, RUG, v=48); torus(cb((.1, -.2, .02)), 1.55, .04, M('rugring', (240, 220, 150), 1))
FP = empty(cb((-1.9, 2.6, 0))); box((0, 0, 1.15), (2.3, .8, 2.3), STONE, FP, bevel=.08); box((0, -.1, 2.42), (2.7, 1.0, .18), WOODD, FP); box((0, -.36, .72), (1.35, .3, 1.3), M('soot', (22, 18, 16), 1), FP, bevel=0)
for i in range(3): cyl((0 + (i - 1) * .12, -.5, .18 + (i % 2) * .1), .09, 1.0, BARK, FP, rot=(0, math.pi / 2, (i - 1) * .35))
FLAMES = [cone((0, 0, 0), .17, .62, FIRE if i % 2 else FIRE2, FP) for i in range(8)]
bpy.ops.object.light_add(type='POINT', location=cb((-1.9, 1.7, .8))); FIREL = add(bpy.context.object); FIREL.data.color = (1, .58, .25); FIREL.data.shadow_soft_size = .5
WIN = empty(cb((1.9, 2.88, 2.6))); WING = cyl((0, 0, 0), .8, .04, WINN, WIN, rot=(math.pi / 2, 0, 0), v=48); torus((0, -.03, 0), .8, .1, WOOD, WIN, rot=(math.pi / 2, 0, 0)); box((0, -.04, 0), (1.6, .06, .08), WOOD, WIN, bevel=0); box((0, -.04, 0), (.08, .06, 1.6), WOOD, WIN, bevel=0)
BED = empty(cb((.95, .3, 0))); cyl((0, 0, .22), 1.02, .44, STRAW, BED, v=48); torus((0, 0, .44), 1.02, .1, M('basket', (196, 138, 44), .9), BED); cyl((0, 0, .45), .92, .06, M('hay', (240, 213, 138), 1), BED, v=48)
BLK = ball((0, -.05, .47), (.8, .66, .3), BLANKET, BED); BOWL = empty(cb((-.2, -1.25, 0))); cyl((0, 0, .08), .24, .16, M('bowl', (245, 247, 251), .3), BOWL); cyl((0, 0, .15), .2, .03, M('seed', (232, 190, 90), .9), BOWL)
SHELF = box(cb((-1.9, 2.82, 3.3)), (1.5, .3, .08), WOOD); [cyl(cb((-2.4 + i * .5, 2.75, 3.52)), .13, .36, M('jar%d' % i, c, .3), v=24) for i, c in enumerate(((210, 90, 80), (90, 150, 200), (230, 190, 90)))]
CL = [area(cb((2.5, -4, 4.5)), 200, 5, (1, .86, .7), target=cb((0, 0, .8))), area(cb((-3, -3, 3)), 60, 4, (.7, .8, 1), target=cb((0, 0, .8)))]
bpy.ops.object.light_add(type='AREA', location=cb((1.9, 2.5, 2.6))); SUN = add(bpy.context.object); SUN.data.size = 1.4; SUN.rotation_euler = (math.radians(-62), 0, math.radians(10)); SUN.data.color = (1, .93, .78)
HEARTS = [ball(cb((0, 0, 0)), .1, HEART, seg_=20) for _ in range(3)]

W_ = bpy.data.worlds.new('w'); S.world = W_; W_.use_nodes = True; BG = W_.node_tree.nodes['Background']
HEN = make_hen(); COB = make_cobra()
bpy.ops.object.camera_add(); CAM = bpy.context.object; S.camera = CAM; CAM.data.sensor_fit = 'VERTICAL'; CAM.data.dof.use_dof = True

# ---------------------------------------------------------------- the film
T = dict(l=L, find=W(1, 'מצאה'), please=L[2], pity=L[3], carry=W(3, 'נשאה'), cover=L[4], fire=W(4, 'הדליקה'), feed=W(4, 'והאכילה'), warm=L[5], strong=W(5, 'והתחזק'), morning=L[6], bite=W(6, 'הכיש'),
         why=L[7], calm=L[8], knew=L[9], moral=L[10], good=L[11], cta=L[12])
SHOTS = [  # t, set, cam pos, look-at, lens, fstop, focus point   (coop coordinates are relative to CO)
    (0, 'coop', (1.0, -8.0, 2.2), (.12, 0, 1.0), 46, 3.2, (.3, -.2, 1)),                    # the hook: she tucks him in
    (L[1], 'night', (.6, -10.5, 2.8), (-.1, -.3, .7), 52, 2.8, (-.4, 0, 1)),                 # the frozen night, she walks in and finds him
    (T['please'], 'night', (-.2, -3.5, .55), (1.25, -.5, .35), 48, 2.6, (1.5, -.5, .3)),    # the cobra, close: please
    (T['pity'], 'night', (1.9, -5.6, 1.7), (-.6, .1, 1.05), 80, 2.2, (-.7, .1, 1.2)),        # her face
    (T['carry'], 'night', (-1.2, -11, 2.4), (1.0, 1.2, 1.0), 58, 3.5, (.5, 0, 1)),           # she carries him to the coop
    (T['cover'], 'coop', (.9, -8.4, 2.6), (.3, .1, 1.0), 44, 3.2, (.3, 0, 1)),               # blanket, fire, food
    (T['warm'], 'coop', (-.9, -5.9, 1.5), (.35, .3, 1.15), 36, 2.8, (.95, .3, 1.1)),        # he warms up and rises
    (T['morning'], 'coop', (1.0, -8.6, 2.3), (-.2, 0, 1.0), 38, 3.5, (.3, 0, 1)),            # morning: the strike
    (T['why'], 'coop', (1.7, -6.6, 1.5), (-.95, -.6, .95), 55, 2.4, (-.95, -.6, 1.15)),    # why? I saved you
    (T['calm'], 'coop', (-1.5, -5.0, 1.2), (.9, .3, 1.4), 50, 2.6, (.95, .3, 1.5)),        # the cobra, calm, from below
    (T['moral'], 'night', (0, -9.5, 2.4), (1.0, 1.6, .9), 36, 4, (1.6, 2.2, 1)),       # he slides away into the snow, she watches from the door
    (T['good'], 'coop', (.6, -7.6, 2.6), (-.2, -.2, 1.0), 62, 2.6, (-.3, -.4, 1.1)),         # she is fine: bandaged, warm, a heart
    (T['cta'], 'coop', (.3, -6.4, 2.2), (-.25, -.4, 1.0), 70, 2.4, (-.3, -.5, 1.1)),         # she waves
]
def shot_at(t):
    i = 0
    while i + 1 < len(SHOTS) and SHOTS[i + 1][0] <= t: i += 1
    return i, SHOTS[i]
DOOR = V((3.05, 4.1, 0))                                      # in front of the house door, in the night set
def pose(t):
    i, (t0, where, cp, look, lens, fstop, focus) = shot_at(t); age = t - t0; off = V((CO, 0, 0)) if where == 'coop' else V((0, 0, 0))
    COL['night'].hide_render = where != 'night'; COL['coop'].hide_render = where != 'coop'
    # camera: a slow push in, a small drift
    cpos = V(cp); lk = V(look); push = 1 - .05 * (1 - math.exp(-age / 3)); cpos = lk + (cpos - lk) * push + V((math.sin(t * .6) * .02, 0, math.sin(t * .45) * .015))
    if i == 7 and t > T['bite']: k = max(0, 1 - (t - T['bite']) / .4); cpos += V((math.sin(t * 80) * .06 * k, 0, math.cos(t * 70) * .05 * k))
    CAM.location = cpos + off; CAM.rotation_euler = (lk - cpos).to_track_quat('-Z', 'Y').to_euler(); CAM.data.lens = lens; CAM.data.shift_y = -.07
    CAM.data.dof.focus_distance = (V(focus) - cpos).length; CAM.data.dof.aperture_fstop = fstop
    # light and sky
    night = where == 'night'; dawn = night and t >= T['moral']
    BG.inputs['Color'].default_value = (.2, .16, .22, 1) if dawn else (.05, .065, .2, 1) if night else (.03, .025, .02, 1); BG.inputs['Strength'].default_value = 1.0 if dawn else .5 if night else .25
    NL[0].data.energy = 300 if dawn else 420; NL[0].data.color = (1, .78, .66) if dawn else (.62, .75, 1); NL[2].data.energy = 520 if dawn else 380
    morning = (not night) and t >= T['morning']; fire_on = seg(t, T['fire'], T['fire'] + .5) if t < T['morning'] or i == 0 else .55
    if i == 0: fire_on = 1
    FIREL.data.energy = (900 + math.sin(t * 11) * 90 + math.sin(t * 17) * 60) * fire_on
    for k, f in enumerate(FLAMES): s = fire_on * (.75 + .35 * abs(math.sin(t * 7 + k * 1.3))); f.location = ((k - 3.5) * .11, -.42, .3 + .31 * s); f.scale = (max(.01, fire_on), max(.01, fire_on), max(.01, s))
    SUN.data.energy = 700 if morning else 0; CL[0].data.energy = 170 if morning else 200; WINN.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (1, .8, .5, 1) if morning else (.03, .05, .3, 1)
    WINN.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 9 if morning else .6
    for fl, a, b, c, d in FLAKES: u = (t * (.07 + d * .07) + a) % 1; fl.location = ((b - .5) * 10 + math.sin(t * .8 + a * 9) * .2, (c - .3) * 9, 6 - u * 6.2)
    for hrt in HEARTS: hrt.scale = (0, 0, 0)
    BLK.scale = (0, 0, 0); BOWL.location.z = -5
    bed = V((.95, .3, 0)); cface = math.atan2(-.9 - .3, -.95 - .95)              # in the coop the cobra faces the hen's spot
    hen_c = V((-.95, -.6, 0))
    kw = dict(pale=0, hood=1, lid=0, tongue=1 if (t * 1.3) % 1 > .8 else 0)
    if i == 0:      # hook: tucked in, she pats the blanket; he looks at her, a little too awake
        BLK.scale = (.8, .66, .3); pose_hen(HEN, t, pos=hen_c + off + V((.55, .35, 0)), yaw=.95, look=(.8, -.5), wing=(0, .5 + .2 * math.sin(t * 6)), head=(.12, 0, -.1))
        pose_cobra(COB, t, [[p[0] + CO, p[1], p[2] + .42, p[3]] for p in coil_pts((bed.x, bed.y), cface, .55, sway=t * 1.5)], cface, hood=.25, lid=.35, tongue=kw['tongue'])
    elif i == 1:    # she walks in from the left, stops, gasps
        k = ease(seg(t, L[1], T['find'])); x = lerp(-3.4, -.75, k); stop = seg(t, T['find'] - .1, T['find'] + .25)
        pose_hen(HEN, t, pos=(x, .2, 0), yaw=lerp(1.2, .55, stop), walk=1 - stop, look=(.8 * stop, -.8 * stop), surprise=pulse(t, T['find'], T['find'] + 1.2, .15), sad=seg(t, T['find'] + .8, T['find'] + 1.4) * .7, head=(.25 * stop, 0, 0))
        pose_cobra(COB, t, lying_pts((.55, -.8), .25, 0), 0, pale=1, hood=.2, lid=1, tongue=0, look_dir=.25)
    elif i == 2:    # he lifts his head a little: please
        up = ease(seg(t, T['please'], T['please'] + .6)) * (.9 + .1 * math.sin(t * 5)); a = lying_pts((.55, -.8), .25, 0); b = [list(p) for p in a]
        for j in range(NP - 9, NP): v = (j - (NP - 9)) / 8; b[j][2] += .42 * v * v * up; b[j][0] -= .12 * v * up; b[j][1] += .1 * v * up
        pose_hen(HEN, t, pos=(-.75, .2, 0), yaw=.55, look=(.8, -.8), sad=.8, head=(.25, 0, 0))
        pose_cobra(COB, t, b, 0, pale=1, hood=.3, lid=.55 + .15 * math.sin(t * 3), tongue=0, look_dir=3.6, pitch=-.25 * up)
    elif i == 3:    # her face: she cannot leave him
        pose_hen(HEN, t, pos=(-.75, .2, 0), yaw=.55, look=(.6, -.6), sad=1, head=(.22, 0, .12 * math.sin(t * 1.2)), cry=0, wing=(.25, .25))
        pose_cobra(COB, t, lying_pts((.55, -.8), .25, 0), 0, pale=1, hood=.2, lid=1, tongue=0, look_dir=.25)
    elif i == 4:    # she carries him on her back toward the warm window
        k = ease(seg(t, T['carry'], L[4] - .2)); p = V((-.8, -.2, 0)).lerp(DOOR + V((-.4, -1.1, 0)), k); yaw = -.55
        pose_hen(HEN, t, pos=p, yaw=yaw + math.pi, walk=1, look=(0, .2), sad=.3, lean=.12)
        pts = []
        for j in range(NP):
            u = j / (NP - 1); lx = (u - .5) * 1.5; lz = 1.12 - abs(u - .5) ** 2 * 2.6 + math.sin(t * 9) * .02; ly = .25 + math.sin(u * 9) * .05
            ca, sa = math.cos(yaw + math.pi), math.sin(yaw + math.pi); pts.append([p.x + lx * ca - ly * sa, p.y + lx * sa + ly * ca, max(.09, lz + abs(math.sin(t * 9)) * .07), .3 + .7 * min(1, u * 5)])
        pose_cobra(COB, t, pts, 0, pale=1, hood=.2, lid=1, tongue=0, look_dir=yaw + math.pi, pitch=.5)
    elif i == 5:    # blanket on, fire on, the bowl
        bk = back(seg(t, T['cover'] + .2, T['cover'] + .9)); BLK.scale = (.8 * bk, .66 * bk, .3 * bk) if t > T['cover'] + .2 else (0, 0, 0)
        fk = seg(t, T['feed'], T['feed'] + .5); BOWL.location.z = 0 if t > T['feed'] - .1 else -5; BOWL.location.x = CO + lerp(-.9, .0, eout(fk)); BOWL.location.y = lerp(-1.0, -.75, eout(fk))
        act = pulse(t, T['cover'], T['cover'] + 1.1, .2) + pulse(t, T['feed'], T['feed'] + 1.2, .2); turn = pulse(t, T['fire'] - .1, T['feed'] - .2, .3)
        pose_hen(HEN, t, pos=hen_c + off + V((.55, .35, 0)), yaw=lerp(.95, 2.3, turn), look=(.7 * (1 - turn), -.4), wing=(.6 * turn, .7 * act * (.7 + .3 * math.sin(t * 8))), head=(.1, 0, 0), squash=.3 * math.sin(t * 6) * act)
        pose_cobra(COB, t, [[q[0] + CO, q[1], q[2] + .42, q[3]] for q in coil_pts((bed.x, bed.y), cface, .35, sway=t)], cface, pale=lerp(1, .6, seg(t, T['fire'], L[5])), hood=.2, lid=.8, tongue=0)
    elif i == 6:    # warm, then strong: the colour comes back, he rises, the hood opens
        k = ease(seg(t, T['warm'], T['strong'] + .9)); BLK.scale = (.8, .66, .3 * (1 - .6 * seg(t, T['strong'], T['strong'] + .6)))
        pose_hen(HEN, t, pos=hen_c + off + V((.3, .2, 0)), yaw=.95, look=(.8, .1), head=(.05, 0, 0))
        pose_cobra(COB, t, [[q[0] + CO, q[1], q[2] + .42, q[3]] for q in coil_pts((bed.x, bed.y), cface, lerp(.35, 1.0, k), sway=t * 1.4)], cface, pale=lerp(.6, 0, k), hood=lerp(.2, 1, ease(seg(t, T['strong'], T['strong'] + .7))), lid=lerp(.8, .15, k), tongue=kw['tongue'] * k)
    elif i == 7:    # morning. she brings the bowl, he strikes
        b = T['bite']; wind = ease(seg(t, b - .7, b - .12)); hit = seg(t, b - .12, b + .0); back_ = ease(seg(t, b + .25, b + 1.0)); lunge = hit * (1 - back_) - wind * .25 * (1 - hit)
        BOWL.location = (CO - .2, -1.05, 0); rec = seg(t, b, b + .25)
        pose_hen(HEN, t, pos=hen_c + off + V((.25 - .45 * eout(rec), .1 - .25 * eout(rec), 0)), yaw=.95, look=(.8, .1), walk=seg(t, L[6], L[6] + .8) * (1 - seg(t, L[6] + .8, L[6] + 1.1)), surprise=pulse(t, b - .05, b + 1.5, .08), wing=(.6 * rec, .9 * rec), squash=-.5 * pulse(t, b, b + .4, .08), lean=-.18 * rec)
        pose_cobra(COB, t, [[q[0] + CO, q[1], q[2] + .42, q[3]] for q in coil_pts((bed.x, bed.y), cface, 1.0, lunge=max(-.3, lunge), sway=t * 1.2)], cface, hood=1, lid=.35 * wind, tongue=0, fang=hit > .3 and back_ < .6)
    elif i == 8:    # why? I saved you
        pose_hen(HEN, t, pos=hen_c + off, yaw=.95, look=(.7, .1), sad=1, cry=1, talk=pulse(t, L[7], VOICE['lines'][7]['end'], .1), head=(.05, 0, .08 * math.sin(t * 2)), wing=(0, .85), band=False)
        pose_cobra(COB, t, [[q[0] + CO, q[1], q[2] + .42, q[3]] for q in coil_pts((bed.x, bed.y), cface, 1.0, sway=t)], cface, hood=1, lid=.3, tongue=0)
    elif i == 9:    # the cobra, calm: you knew what I was
        talk = pulse(t, T['knew'], VOICE['lines'][9]['end'], .1)
        pose_hen(HEN, t, pos=hen_c + off, yaw=.95, look=(.7, .1), sad=1, cry=1, wing=(0, .85))
        pose_cobra(COB, t, [[q[0] + CO, q[1], q[2] + .42, q[3]] for q in coil_pts((bed.x, bed.y), cface, 1.05, sway=t * .8)], cface, hood=1, lid=.45, tongue=1 if (t * 2.2) % 1 > .6 and talk else 0, pitch=.12)
    elif i == 10:   # dawn: he slides away between the trees, she watches from her door
        k = seg(t, T['moral'], T['good']); pose_hen(HEN, t, pos=(2.5, 3.0, 0), yaw=-.9, look=(.6, -.3), sad=.7, wing=(0, .85), band=True, head=(.05, 0, .1))
        base = V((1.5, 2.0, 0)).lerp(V((-2.2, .5, 0)), k); ang = math.pi + .42; pts = lying_pts((base.x, base.y), ang, wig=t * 6)
        pose_cobra(COB, t, pts, 0, hood=.2, lid=.3, tongue=kw['tongue'], look_dir=ang)
    else:           # she is all right: home, warm, bandaged; a heart; then a wave
        wave = i == 12; pose_hen(HEN, t, pos=hen_c + off + V((.7, .2, 0)), yaw=.12, look=(0, .1), sad=0, band=True, wing=(.9 + .35 * math.sin(t * 9) if wave else 0, .5), head=(-.05, 0, .1 * math.sin(t * 2.2)), squash=.25 * math.sin(t * 5) if wave else 0, talk=0)
        for n, hrt in enumerate(HEARTS):
            u = ((t - T['good']) * .45 + n * .33) % 1; hrt.location = (CO - .25 + (n - 1) * .45 + math.sin(u * 6 + n) * .08, -.5, 2.0 + u * 1.1); s = .13 * math.sin(u * math.pi) * (1 if t > T['good'] + .4 else 0); hrt.scale = (s, s * .7, s)
        pose_cobra(COB, t, lying_pts((CO + 30, 30), 0), 0, hood=.2)                       # gone
    return i

S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = SAMPLES; S.cycles.use_denoising = True; S.render.use_persistent_data = True
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 1080, 1920, PCT; S.render.fps = FPS
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.render.image_settings.file_format = 'JPEG' if PCT < 100 else 'PNG'; S.render.image_settings.quality = 92
os.makedirs(OUT, exist_ok=True)
if __name__ == '__main__':
    if arg('chunk', ''):
        ci, cn = [int(x) for x in arg('chunk', '').split('/')]; NF = int(END * FPS); F0, F1 = ci * NF // cn, (ci + 1) * NF // cn - 1
    print('frames', F0, F1, 'of', int(END * FPS), 'duration', END)
    for f in ([int(x) for x in arg('list', '').split(',')] if arg('list', '') else range(F0, F1 + 1, STEP)):
        pose(f / FPS); S.render.filepath = os.path.abspath(os.path.join(OUT, 'f%05d' % f)); bpy.ops.render.render(write_still=True)
    print('done')
