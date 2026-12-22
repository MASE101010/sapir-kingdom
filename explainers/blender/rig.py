"""Character rigs for the Blender story films: a hen and a cobra built as real bodies.
The hen: eyeballs that turn inside the head (the iris slides over the ball), upper and lower lids that are shells
turning over the ball, a hinged lower beak, legs that step on the ground.
The cobra: ONE skin swept along a spine (tail taper, belly, bands, a hood that is the neck itself flattening and
spreading, a head that grows out of the neck), rebuilt from the spine every frame, lying on the ground it touches."""
import bpy, bmesh, math
import numpy as np
from mathutils import Vector, Matrix
CUR = [None]
def into(o, col):
    for c in list(o.users_collection): c.objects.unlink(o)
    col.objects.link(o); return o
def add(o, parent=None): o.parent = parent; return into(o, CUR[0])
def lin(c): return tuple(((x / 255) ** 2.2) for x in c)
def M(name, color, rough=.6, sss=0, sheen=0, emit=0, metal=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; c = lin(color) + (1,)
    b.inputs['Base Color'].default_value = c; b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (.25, .12, .08); b.inputs['Subsurface Scale'].default_value = .2
    if sheen: b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Sheen Roughness'].default_value = .45
    if emit: b.inputs['Emission Color'].default_value = c; b.inputs['Emission Strength'].default_value = emit
    return m
def ball(loc, scale, mat, parent=None, rot=(0, 0, 0), seg=40):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=loc, segments=seg, ring_count=max(8, seg // 2), rotation=rot); o = bpy.context.object; o.scale = scale if isinstance(scale, tuple) else (scale,) * 3
    bpy.ops.object.shade_smooth(); o.data.materials.append(mat); return add(o, parent)
def cone(loc, r, h, mat, parent=None, rot=(0, 0, 0), r2=0, scale=(1, 1, 1), v=40):
    bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r2, depth=h, location=loc, rotation=rot, vertices=v); o = bpy.context.object; o.scale = scale; bpy.ops.object.shade_smooth(); o.data.materials.append(mat); return add(o, parent)
def cyl(loc, r, h, mat, parent=None, rot=(0, 0, 0), v=32, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, rotation=rot, vertices=v); o = bpy.context.object; o.scale = scale; bpy.ops.object.shade_smooth(); o.data.materials.append(mat); return add(o, parent)
def box(loc, size, mat, parent=None, rot=(0, 0, 0), bevel=.03):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.scale = size; o.data.materials.append(mat)
    if bevel: md = o.modifiers.new('b', 'BEVEL'); md.width = bevel; md.segments = 3
    return add(o, parent)
def torus(loc, R, r, mat, parent=None, rot=(0, 0, 0), scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot); o = bpy.context.object; o.scale = scale; bpy.ops.object.shade_smooth(); o.data.materials.append(mat); return add(o, parent)
def empty(loc=(0, 0, 0), parent=None):
    bpy.ops.object.empty_add(location=loc); return add(bpy.context.object, parent)
def dome(r, mat, parent, loc=(0, 0, 0), bottom=False):          # half a ball: an eyelid
    me = bpy.data.meshes.new('lid'); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=r)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if (v.co.z > -1e-4 if bottom else v.co.z < 1e-4) and abs(v.co.z) > 1e-4], context='VERTS'); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new('lid', me); bpy.context.scene.collection.objects.link(o); o.location = loc; o.data.materials.append(mat); return add(o, parent)
def tube(points, r, mat, parent=None):
    cu = bpy.data.curves.new('tube', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 8; cu.use_fill_caps = True
    sp = cu.splines.new('NURBS'); sp.points.add(len(points) - 1); sp.use_endpoint_u = True; sp.order_u = min(4, len(points))
    for i, p in enumerate(points): sp.points[i].co = (*p, 1)
    o = bpy.data.objects.new('tube', cu); bpy.context.scene.collection.objects.link(o); o.data.materials.append(mat); return add(o, parent)

MAT = {}
def mats():
    if MAT: return MAT
    MAT.update(F=M('feather', (240, 158, 86), .78, sss=.2, sheen=.7), F2=M('feather2', (214, 122, 58), .8, sss=.2, sheen=.7), CREAM=M('cream', (255, 232, 196), .8, sss=.3, sheen=.6), RED=M('red', (224, 48, 54), .45, sss=.4),
               BEAK=M('beak', (255, 190, 40), .35, sss=.2), BEAK2=M('beak2', (236, 150, 24), .4, sss=.2), WHITE=M('white', (255, 255, 255), .12), IRIS=M('iris', (112, 62, 22), .25), PUPIL=M('pupil', (14, 10, 12), .08),
               GLINT=M('glint', (255, 255, 255), .2, emit=4), BLUSH=M('blush', (255, 140, 140), .9, sss=.5), SCARF=M('scarf', (52, 120, 224), .9, sheen=1), BROW=M('brow', (96, 52, 22), .7), MOUTH=M('mouth', (130, 24, 40), .5),
               LEG=M('leg', (246, 160, 30), .45, sss=.2), TEAR=M('tear', (150, 215, 255), .05, emit=.5), BAND=M('band', (250, 250, 250), .95, sheen=.6), CEYE=M('ceye', (255, 214, 60), .12, emit=.25), FANG=M('fang', (255, 255, 250), .2),
               TONGUE=M('tongue', (226, 50, 70), .4), THORN=M('thorn', (250, 240, 214), .5), LEAF=M('leaf', (86, 190, 96), .6, sss=.3), HEART=M('heart', (242, 60, 90), .3, emit=1.5))
    m = bpy.data.materials.new('cobra'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'Col'
    nt.links.new(a.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .32; b.inputs['Subsurface Weight'].default_value = .12; b.inputs['Subsurface Radius'].default_value = (.25, .12, .08); b.inputs['Subsurface Scale'].default_value = .1
    MAT['COBRA'] = m; return MAT

# ------------------------------------------------------------------ the hen (front is -y, feet on z=0, about 1.65 tall)
def make_hen():
    m = mats(); h = {}; root = h['root'] = empty(); body = h['body'] = empty((0, 0, 0), root)
    ball((0, .02, .56), (.5, .54, .5), m['F'], body); ball((0, -.2, .47), (.37, .32, .37), m['CREAM'], body)
    h['tail'] = empty((0, .42, .86), body)
    for i in (-1, 0, 1): ball((i * .13, .1, .06 + (0 if i else .1)), (.1, .075, .3), m['F2'] if i else m['F'], h['tail'], rot=(.8, 0, i * .32))
    h['wings'] = []
    for s in (-1, 1):
        w = empty((s * .46, .02, .82), body); ball((s * .03, .02, -.27), (.11, .3, .34), m['F2'], w, rot=(0, s * -.16, 0)); ball((s * .05, .2, -.5), (.07, .16, .12), m['F2'], w, rot=(.5, 0, 0)); h['wings'].append(w)
    h['legs'] = []
    for s in (-1, 1):
        lg = empty((s * .17, .02, .24), root); ball((0, 0, 0), (.09, .09, .1), m['F'], lg); cyl((0, 0, -.12), .034, .22, m['LEG'], lg); ball((0, 0, -.225), .045, m['LEG'], lg, seg=16)
        for a in (-.5, 0, .5): ball((math.sin(a) * .09, -math.cos(a) * .09 - .0, -.228), (.03, .1, .026), m['LEG'], lg, rot=(0, 0, -a), seg=16)
        ball((0, .06, -.228), (.026, .05, .024), m['LEG'], lg, seg=12); h['legs'].append(lg)
    hd = h['head'] = empty((0, -.07, 1.24), body); ball((0, 0, 0), (.45, .43, .42), m['F'], hd); ball((0, -.03, -.16), (.36, .34, .22), m['F'], hd)
    for y, z, r in ((-.12, .4, .1), (.01, .46, .125), (.14, .41, .1)): ball((0, y, z), (r * .5, r, r), m['RED'], hd)
    for s in (-1, 1): ball((s * .045, -.4, -.25), (.04, .045, .085), m['RED'], hd)
    ball((0, -.36, -.07), .085, m['MOUTH'], hd)
    h['beakU'] = cone((0, -.5, -.035), .135, .3, m['BEAK'], hd, rot=(math.pi / 2, 0, 0), scale=(1.1, .72, 1)); ball((0, -.385, -.02), (.125, .06, .085), m['BEAK'], hd)
    h['beakL'] = empty((0, -.37, -.085), hd); cone((0, -.1, -.012), .11, .21, m['BEAK2'], h['beakL'], rot=(math.pi / 2, 0, 0), scale=(1, .5, 1))
    h['eyes'], h['lidsU'], h['lidsL'], h['brows'], h['tears'] = [], [], [], [], []
    for s in (-1, 1):
        ec = empty((s * .175, -.3, .075), hd); ec.rotation_euler = (0, 0, s * .22)           # the socket looks a little outward
        e = empty((0, 0, 0), ec); ball((0, 0, 0), .15, m['WHITE'], e, seg=48)
        ball((0, -.117, 0), (.092, .04, .092), m['IRIS'], e, seg=32); ball((0, -.131, 0), (.058, .03, .058), m['PUPIL'], e, seg=32); ball((s * -.03 + .012, -.148, .04), .022, m['GLINT'], e, seg=12); ball((.03, -.146, -.035), .011, m['GLINT'], e, seg=10)
        h['eyes'].append(e); h['lidsU'].append(dome(.158, m['F2'], ec)); h['lidsL'].append(dome(.156, m['F'], ec, bottom=True))
        b = ball((s * .19, -.385, .285), (.085, .024, .024), m['BROW'], hd, seg=16); h['brows'].append(b); ball((s * .33, -.26, -.1), (.07, .05, .055), m['BLUSH'], hd)
        h['tears'].append(ball((0, 0, 0), .035, m['TEAR'], hd, seg=14))
    torus((0, -.03, 1.0), .3, .085, m['SCARF'], body); ball((.17, -.33, .87), (.07, .06, .17), m['SCARF'], body, rot=(.2, .3, 0)); ball((.14, -.32, .98), .07, m['SCARF'], body)
    h['band'] = torus((0, -.03, 1.06), .31, .07, m['BAND'], body); h['heart'] = make_heart(body, (0, -.52, .62), .16)
    return h
def make_heart(parent, loc, s):
    m = mats(); e = empty(loc, parent)
    for k in (-1, 1): ball((k * .42, 0, .25), (.55, .32, .55), m['HEART'], e)
    cone((0, 0, -.42), .78, 1.0, m['HEART'], e, rot=(math.pi, 0, 0), scale=(1, .42, 1)); e.scale = (s,) * 3; return e
def pose_hen(h, t, pos=(0, 0, 0), yaw=0, look=(0, 0), lid=0, low=0, brow=0, beak=0, wing=(0, 0), walk=0, lean=0, roll=0, head=(0, 0, 0), squash=0, scale=1, band=False, tear=0, heart=0, blink=True):
    r = h['root']; ph = t * 9; hop = abs(math.sin(ph)) * .06 * walk
    r.location = (pos[0], pos[1], pos[2]); r.rotation_euler = (lean, roll, yaw); r.scale = (scale * (1 + squash * .12), scale * (1 + squash * .12), scale * (1 - squash * .16))
    br = 1 + math.sin(t * 2.3) * .012; h['body'].location = (0, 0, hop); h['body'].scale = (1, 1, br); h['body'].rotation_euler = (0, math.sin(ph) * .06 * walk, 0)
    for i, lg in enumerate(h['legs']): p = ph + i * math.pi; lg.rotation_euler = (math.sin(p) * .75 * walk, 0, 0); lg.location.z = .24 + max(0, math.cos(p)) * .07 * walk
    for i, w in enumerate(h['wings']): s = -1 if i == 0 else 1; w.rotation_euler = (wing[i] * -1.0, s * (.04 + wing[i] * 1.0 + math.sin(ph) * .1 * walk), 0)
    h['tail'].rotation_euler = (math.sin(ph - 1.1) * .16 * walk + math.sin(t * 2.3 - 1) * .03, 0, math.sin(ph * .5 - .6) * .12 * walk)
    h['head'].rotation_euler = (head[0] + math.sin(t * 1.7) * .02 + math.sin(ph - .7) * .05 * walk, head[2], head[1])
    b = 1 if (blink and (t * .31 + .17) % 1 > .965) else 0; close = max(lid, b)
    for i, e in enumerate(h['eyes']): e.rotation_euler = (-look[1] * .34, 0, -look[0] * .42)
    for l in h['lidsU']: l.rotation_euler = (math.radians(-58 + 150 * close), 0, 0)
    for l in h['lidsL']: l.rotation_euler = (math.radians(62 - 62 * max(low, close * .5)), 0, 0)
    for i, bw in enumerate(h['brows']): s = -1 if i == 0 else 1; bw.rotation_euler = (0, s * brow * .5, 0); bw.location.z = .285 + abs(brow) * .01 + (0 if brow >= 0 else .0) + lid * -.03
    h['beakL'].rotation_euler = (beak * .5, 0, 0); h['beakU'].rotation_euler = (math.pi / 2 - beak * .08, 0, 0)
    for i, tr in enumerate(h['tears']):
        s = -1 if i == 0 else 1; u = (t * .8 + i * .5) % 1; tr.location = (s * .22, -.42, -.06 - u * .45); k = (1 - u * .4) * .038 if tear else 0; tr.scale = (k, k, k * 1.4)
    h['band'].scale = (1, 1, 1) if band else (0, 0, 0); k = .16 * heart * (1 + math.sin(t * 6) * .08); h['heart'].scale = (k, k, k)

# ------------------------------------------------------------------ the cobra
NR, NV, R0, HL, LTOT = 140, 16, .13, .5, 3.8      # rings, ring verts, body radius, head length, body length (m)
GOLD, BROWN, BELLY, HOODIN = lin((226, 172, 58)), lin((150, 92, 22)), lin((255, 238, 190)), lin((250, 222, 150))
def make_cobra():
    m = mats(); c = {}; me = bpy.data.meshes.new('cobra')
    verts = [(0, 0, 0)] * (NR * NV + 2); faces = [[i * NV + j, i * NV + (j + 1) % NV, (i + 1) * NV + (j + 1) % NV, (i + 1) * NV + j] for i in range(NR - 1) for j in range(NV)]
    faces += [[NR * NV, (j + 1) % NV, j] for j in range(NV)] + [[NR * NV + 1, (NR - 1) * NV + j, (NR - 1) * NV + (j + 1) % NV] for j in range(NV)]
    me.from_pydata(verts, [], faces); me.update()
    for p in me.polygons: p.use_smooth = True
    me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    o = bpy.data.objects.new('cobra', me); bpy.context.scene.collection.objects.link(o); add(o); o.data.materials.append(m['COBRA']); sd = o.modifiers.new('s', 'SUBSURF'); sd.levels = 1; sd.render_levels = 1
    c['obj'] = o; hf = c['head'] = empty()
    c['eyes'], c['lids'], c['brows'] = [], [], []
    for s in (-1, 1):                                    # head frame: x side, y forward, z up
        ec = empty((s * .1, .012, .04), hf); ec.rotation_euler = (0, s * -.25, s * -.95); ball((0, 0, 0), .05, m['CEYE'], ec, seg=24); ball((0, .04, 0), (.012, .014, .034), m['PUPIL'], ec, seg=16); ball((.012, .047, .016), .009, m['GLINT'], ec, seg=8)
        c['eyes'].append(ec); c['lids'].append(dome(.055, m['COBRA_LID'] if 'COBRA_LID' in m else M('clid', (200, 148, 44), .35), ec)); c['brows'].append(ball((s * .062, .03, .083), (.03, .06, .012), M('cbrow%d' % s, (160, 104, 28), .4), hf, rot=(0, 0, s * .5)))
        ball((s * .022, .118, .028), .006, m['PUPIL'], hf, seg=8)
    c['tongue'] = empty((0, .13, -.008), hf); ball((0, .06, 0), (.012, .06, .005), m['TONGUE'], c['tongue'], seg=10)
    for s in (-1, 1): ball((s * .018, .135, 0), (.008, .04, .004), m['TONGUE'], c['tongue'], rot=(0, 0, s * -.3), seg=8)
    c['mouth'] = empty((0, .06, -.03), hf); ball((0, .02, -.02), (.075, .1, .045), m['MOUTH'], c['mouth']); ball((0, .03, -.075), (.07, .1, .022), M('cjaw', (255, 238, 190), .4), c['mouth'])
    for s in (-1, 1): cone((s * .04, .09, -.01), .013, .07, m['FANG'], c['mouth'], rot=(math.pi, 0, 0), v=12)
    c['tear'] = ball((0, 0, 0), .03, m['TEAR'], None, seg=12)
    c['thorns'] = [cone((0, 0, 0), .04, .34, m['THORN'], None, v=10) for _ in range(6)]; c['bands'] = [ball((0, 0, 0), 1, m['BAND'], None, seg=20) for _ in range(3)]; c['leaves'] = [ball((0, 0, 0), 1, m['LEAF'], None, seg=16) for _ in range(3)]
    return c
def catmull(P, n):
    P = np.asarray(P, dtype=float); k = len(P) - 1; out = np.zeros((500, 3))
    for i in range(500):
        x = i / 499 * k; j = min(int(x), k - 1); u = x - j; a, b, c, d = P[max(j - 1, 0)], P[j], P[j + 1], P[min(j + 2, k)]
        out[i] = .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)
    d = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(out, axis=0), axis=1)))); q = np.linspace(0, d[-1], n)     # even steps along the body
    return np.stack([np.interp(q, d, out[:, a]) for a in range(3)], axis=1), d[-1]
def pose_cobra(c, t, pts, face, hood=0, lid=0, tongue=0, mouth=0, thorns=(), bands=(), leaves=(), tear=0, angry=.5, head_dir=None, wr=1):
    """pts: the spine, tail first, in world space (z is the CENTRE of the body, so a body on the ground has z = R0)."""
    P, LEN = catmull(pts, NR); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; st = int(NR * (1 - HL / LEN))
    if head_dir is not None:                               # the head looks where it is told, eased over the last rings
        hd = np.array(head_dir, dtype=float); hd /= np.linalg.norm(hd)
        for i in range(st - 5, NR): k = min(1, (i - (st - 5)) / 9); T[i] = T[i] * (1 - k) + hd * k; T[i] /= np.linalg.norm(T[i])
        L = LEN / (NR - 1)
        for i in range(st - 4, NR): P[i] = P[i - 1] + T[i] * L
    cols = np.zeros((NR * NV + 2, 4), dtype=np.float32); cols[:, 3] = 1; cols[:, :3] = GOLD
    F = np.array([math.cos(face), math.sin(face), 0.0]); V = np.zeros((NR * NV + 2, 3)); fr = []
    for i in range(NR):
        u = i / (NR - 1); w = min(1, max(0, (abs(T[i, 2]) - .25) / .5)); D = np.array([0, 0, -1.0]) * (1 - w) + F * w; D -= D.dot(T[i]) * T[i]; n = np.linalg.norm(D)
        D = D / n if n > 1e-6 else F; S = np.cross(T[i], D)
        sh = LEN * (1 - u); r = R0 * wr * min(1, .05 + ((LEN - sh) / .9) ** .75); a = b = r
        g = hood * math.exp(-(((sh - 1.05) / .3) ** 2)); a *= 1 + 2.6 * g; b *= 1 - .45 * g
        if sh < HL: v = 1 - sh / HL; a = R0 * (1 + .62 * math.sin(math.pi * v ** .7)) * max(.03, 1 - v ** 5) ** .5; b = R0 * (.92 + .12 * math.sin(math.pi * v)) * max(.03, 1 - v ** 4) ** .5 * .86
        elif sh < HL + .2: k = (sh - HL) / .2; a *= 1 - .12 * math.sin(k * math.pi); b *= 1 - .12 * math.sin(k * math.pi)
        band = ((sh / .3) % 1) < .32 and sh > HL + .03
        for j in range(NV):
            ct = math.cos(j / NV * 2 * math.pi)
            if ct > .42: c3 = lin((226, 190, 110)) if (g > .25 and ((sh / .1) % 1) < .22) else BELLY
            elif g > .2 and ct > -.2: c3 = HOODIN
            else: c3 = BROWN if band else GOLD
            cols[i * NV + j, :3] = c3
        fr.append((P[i], S, D, T[i], a, b))
        for j in range(NV): th = j / NV * 2 * math.pi; V[i * NV + j] = P[i] + S * a * math.sin(th) + D * b * math.cos(th)
    V[NR * NV] = P[0]; V[NR * NV + 1] = P[-1] + T[-1] * .012
    c['obj'].data.vertices.foreach_set('co', V.ravel()); c['obj'].data.color_attributes['Col'].data.foreach_set('color', cols.ravel()); c['obj'].data.update()
    p, S, D, Tn, a, b = fr[min(NR - 1, int((NR - 1) * (1 - HL * .58 / LEN)))]; mw = Matrix(((S[0], Tn[0], -D[0], p[0]), (S[1], Tn[1], -D[1], p[1]), (S[2], Tn[2], -D[2], p[2]), (0, 0, 0, 1))) @ Matrix.Diagonal((R0 / .085, R0 / .085, R0 / .085, 1)); c['head'].matrix_world = mw
    for l in c['lids']: l.rotation_euler = (math.radians(-80 + 160 * max(lid, .3 * angry)), 0, 0)
    for i, bw in enumerate(c['brows']): s = -1 if i == 0 else 1; bw.scale = (0, 0, 0)
    fl = (t * 1.5) % 1; k = math.sin(fl * 2 * math.pi) if (tongue and fl < .5) else 0; c['tongue'].scale = (max(.001, k), max(.001, k), max(.001, k))
    c['mouth'].scale = (max(.001, mouth),) * 3; c['mouth'].rotation_euler = (-.5 * mouth, 0, 0)
    def ring(u): return fr[min(NR - 1, int(u * (NR - 1)))]
    for i, th in enumerate(c['thorns']):
        if i < len(thorns): p, S, D, Tn, a, b = ring(thorns[i]); k = ((i * 37) % 5 - 2) * .22; d = -D * math.cos(k) + S * math.sin(k); th.location = p + d * (b + .11); th.rotation_euler = Vector(d).to_track_quat('Z', 'Y').to_euler(); th.scale = (1, 1, 1)
        else: th.scale = (0, 0, 0)
    for arr, us, kk in ((c['bands'], bands, 1.12), (c['leaves'], leaves, 1.3)):
        for i, o in enumerate(arr):
            if i < len(us):
                p, S, D, Tn, a, b = ring(us[i]); o.matrix_world = Matrix(((S[0], Tn[0], -D[0], p[0]), (S[1], Tn[1], -D[1], p[1]), (S[2], Tn[2], -D[2], p[2]), (0, 0, 0, 1))) @ Matrix.Diagonal((a * kk, .11 if kk < 1.2 else .16, b * kk if kk < 1.2 else b * .5, 1))
                if kk > 1.2: o.location = p - D * b * 1.05
            else: o.scale = (0, 0, 0)
    u = (t * .8) % 1; hp = Vector(c['head'].matrix_world @ Vector((.1, .0, .02))) - Vector((0, 0, u * .5)); c['tear'].location = hp; k = .032 * (1 - u * .4) if tear else 0; c['tear'].scale = (k, k, k * 1.4)
    return fr
def lying(base, ang=0, wig=0, amp=.3, lift=0, n=22):
    """on the ground, the head at base, the body trailing behind it in the direction -ang; lift raises the head."""
    ca, sa = math.cos(ang), math.sin(ang); out = []; x = 0; prev = None; i = 0; raw = []
    for i in range(400):                                   # a meander of exactly LTOT
        xx = -i * .009; yy = math.sin(i * .012 * 4.6 + wig) * amp * min(1, i * .012 / .5); raw.append((xx, yy))
    d = [0]
    for i in range(1, len(raw)): d.append(d[-1] + math.hypot(raw[i][0] - raw[i - 1][0], raw[i][1] - raw[i - 1][1]))
    for k in range(n):
        q = LTOT * (1 - k / (n - 1)); j = min(len(d) - 1, max(0, int(np.searchsorted(d, q)))); x, y = raw[j]; u = k / (n - 1)
        out.append((base[0] + x * ca - y * sa, base[1] + x * sa + y * ca, (base[2] if len(base) > 2 else 0) + R0 + lift * max(0, (u - .8) / .2) ** 1.6))
    return out
def coiled(base, face, rise, sway=0, reach=None, z0=0):
    """a coil lying on the ground at base (the inner loop resting on the outer one), the neck raised `rise` m, facing `face`."""
    bx, by = base; fx, fy = math.cos(face), math.sin(face); need = LTOT - (rise + .6); raw = []; th = 0; ln = 0; prev = None
    while ln < need:
        r = .27 + .042 * th; q = (bx + math.cos(face + math.pi - th) * r, by + math.sin(face + math.pi - th) * r * .95, th)
        if prev: ln += math.hypot(q[0] - prev[0], q[1] - prev[1])
        raw.append(q); prev = q; th += .3
    over = max(.01, th - 2 * math.pi)                         # the inner part that has an outer loop under it lies on that loop
    co = [(x, y, z0 + R0 + (R0 * 1.85 * min(1, max(0, (over - a) / 1.2)) if th > 2 * math.pi else 0)) for x, y, a in raw]
    pts = co[::-1]; top = co[0][2] + R0 * 1.2
    nk = [(bx - fx * .22, by - fy * .22, top + rise * .25), (bx - fx * .2 + sway * .3, by - fy * .2, top + rise * .58), (bx - fx * .1 + sway * .8, by - fy * .1, top + rise * .88), (bx + fx * .12 + sway, by + fy * .12, top + rise), (bx + fx * .42 + sway, by + fy * .42, top + rise - .02)]
    if reach is not None:
        tx, ty, tz, k = reach; b0 = np.array(nk[0]); T = np.array((tx, ty, tz)); mid = (b0 + T) / 2 + np.array((0, 0, .5 * (1 - .5 * k)))
        for j, u in enumerate((0, .3, .6, .86, 1)): q = (1 - u) ** 2 * b0 + 2 * u * (1 - u) * mid + u * u * T; nk[j] = tuple(np.array(nk[j]) * (1 - k) + q * k)
    return pts + nk
