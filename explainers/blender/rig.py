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
    h['tail'] = empty((0, .44, .62), body)
    for i in (-1, 0, 1):
        q = empty((i * .06, 0, 0), h['tail']); q.rotation_euler = (-.72, i * .34, 0); ball((0, 0, .2 if i else .25), (.1, .07, .23 if i else .27), m['F2'] if i else m['F'], q)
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
        b = ball((s * .19, -.325, .262), (.085, .045, .026), m['BROW'], hd, seg=16); h['brows'].append(b); ball((s * .33, -.26, -.1), (.07, .05, .055), m['BLUSH'], hd)
        h['tears'].append(ball((0, 0, 0), .035, m['TEAR'], hd, seg=14))
    torus((0, -.03, 1.0), .3, .085, m['SCARF'], body); ball((.17, -.33, .87), (.07, .06, .17), m['SCARF'], body, rot=(.2, .3, 0)); ball((.14, -.32, .98), .07, m['SCARF'], body)
    h['band'] = torus((0, -.03, 1.06), .31, .07, m['BAND'], body); h['heart'] = make_heart(body, (0, -.52, .62), .16)
    return h
def make_heart(parent, loc, s):
    m = mats(); e = empty(loc, parent)
    for k in (-1, 1): ball((k * .42, 0, .25), (.55, .32, .55), m['HEART'], e)
    cone((0, 0, -.42), .78, 1.0, m['HEART'], e, rot=(math.pi, 0, 0), scale=(1, .42, 1)); e.scale = (s,) * 3; return e
lerp_ = lambda a, b, k: a + (b - a) * k
def pose_hen(h, t, pos=(0, 0, 0), yaw=0, look=(0, 0), lid=0, low=0, brow=0, beak=0, wing=(0, 0), walk=0, lean=0, roll=0, head=(0, 0, 0), squash=0, scale=1, band=False, tear=0, heart=0, blink=True, dist=None, sit=0):
    r = h['root']; ph = t * 9 if dist is None else dist * 9.5; hop = abs(math.sin(ph)) * .06 * walk
    r.location = (pos[0], pos[1], pos[2]); r.rotation_euler = (lean, roll, yaw); r.scale = (scale * (1 + squash * .12), scale * (1 + squash * .12), scale * (1 - squash * .16))
    br = 1 + math.sin(t * 2.3) * .012; h['body'].location = (0, 0, hop - .05 * sit); h['body'].scale = (1, 1, br); h['body'].rotation_euler = (0, math.sin(ph) * .06 * walk, 0)
    for i, lg in enumerate(h['legs']): p = ph + i * math.pi; lg.rotation_euler = (math.sin(p) * .75 * walk - 1.35 * sit, 0, 0); lg.location.z = lerp_(.24 + max(0, math.cos(p)) * .07 * walk, .12, sit); lg.location.y = .02 - .22 * sit
    for i, w in enumerate(h['wings']): s = -1 if i == 0 else 1; w.rotation_euler = (wing[i] * -1.0, s * (.04 + wing[i] * 1.0 + math.sin(ph) * .1 * walk), 0)
    h['tail'].rotation_euler = (math.sin(ph - 1.1) * .16 * walk + math.sin(t * 2.3 - 1) * .03, 0, math.sin(ph * .5 - .6) * .12 * walk)
    h['head'].rotation_euler = (head[0] + math.sin(t * 1.7) * .02 + math.sin(ph - .7) * .05 * walk, head[2], head[1])
    bt = ((t * .31 + .17) % 1) / .31 - 2.95; b = max(0, 1 - abs(bt) / .11) if blink else 0; b = b * b * (3 - 2 * b); close = max(lid, b)
    for i, e in enumerate(h['eyes']): e.rotation_euler = (-look[1] * .34, 0, -look[0] * .42)
    for l in h['lidsU']: l.rotation_euler = (math.radians(-58 + 150 * close), 0, 0)
    for l in h['lidsL']: l.rotation_euler = (math.radians(62 - 62 * max(low, close * .5)), 0, 0)
    for i, bw in enumerate(h['brows']): s = -1 if i == 0 else 1; bw.rotation_euler = (0, s * brow * .5, 0); bw.location.z = .262 + abs(brow) * .01 + (0 if brow >= 0 else .0) + lid * -.03
    h['beakL'].rotation_euler = (beak * .5, 0, 0); h['beakU'].rotation_euler = (math.pi / 2 - beak * .08, 0, 0)
    for i, tr in enumerate(h['tears']):
        s = -1 if i == 0 else 1; u = (t * .8 + i * .5) % 1; tr.location = (s * .22, -.42, -.06 - u * .45); k = (1 - u * .4) * .038 if tear else 0; tr.scale = (k, k, k * 1.4)
    h['band'].scale = (1, 1, 1) if band else (0, 0, 0); k = .16 * heart * (1 + math.sin(t * 6) * .08); h['heart'].scale = (k, k, k)

# ------------------------------------------------------------------ the cobra
NR, NV, R0, LTOT = 210, 24, .13, 4.4                        # rings, ring verts, body radius, body length (m), the same in every shot
GOLD, BROWN, BELLY, STRIPE, HOODIN = lin((232, 176, 58)), lin((142, 84, 20)), lin((255, 238, 190)), lin((222, 182, 98)), lin((250, 222, 150))
def loft(prof, mat, parent, up, n=28, m=28):
    """half a head: prof(v) -> (half width, height) for v along +y; flat on the mouth side (z = 0), domed on the other."""
    vs, fs = [], []
    for i in range(n + 1):
        v = i / n; w, h, y = prof(v)
        for j in range(m): a = 2 * math.pi * j / m; ca, sa = math.cos(a), math.sin(a); x = w * math.copysign(abs(ca) ** .9, ca); z = h * abs(sa) ** .85 if sa > 0 else -.012 * abs(sa); vs.append((x, y, z * up))
    for i in range(n):
        for j in range(m): q = [i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j]; fs.append(q if up > 0 else q[::-1])
    fs.append(list(range(m))); fs.append(list(range(n * m, n * m + m))[::-1])
    me = bpy.data.meshes.new('loft'); me.from_pydata(vs, [], fs); me.update()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new('loft', me); bpy.context.scene.collection.objects.link(o); o.data.materials.append(mat); return add(o, parent)
def _prof(ws, hs, y0, y1):
    def f(v):
        k = v * (len(ws) - 1); i = min(int(k), len(ws) - 2); u = k - i; u = u * u * (3 - 2 * u); r = 1 if v < .86 else max(0, 1 - ((v - .86) / .14) ** 2) ** .5
        return (ws[i] + (ws[i + 1] - ws[i]) * u) * r, (hs[i] + (hs[i + 1] - hs[i]) * u) * r, y0 + (y1 - y0) * v
    return f
def make_cobra():
    m = mats(); c = {}; me = bpy.data.meshes.new('cobra')
    verts = [(0, 0, 0)] * (NR * NV + 2); faces = [[i * NV + j, i * NV + (j + 1) % NV, (i + 1) * NV + (j + 1) % NV, (i + 1) * NV + j] for i in range(NR - 1) for j in range(NV)]
    faces += [[NR * NV, (j + 1) % NV, j] for j in range(NV)] + [[NR * NV + 1, (NR - 1) * NV + j, (NR - 1) * NV + (j + 1) % NV] for j in range(NV)]
    me.from_pydata(verts, [], faces); me.update()
    for p in me.polygons: p.use_smooth = True
    me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); at = me.attributes.new('Sc', 'FLOAT_VECTOR', 'POINT')
    sc = np.zeros((NR * NV + 2, 3), dtype=np.float32)
    for i in range(NR):
        for j in range(NV): th = j / NV * 2 * math.pi; sc[i * NV + j] = (math.cos(th) * R0, math.sin(th) * R0, i / (NR - 1) * LTOT * .7)
    at.data.foreach_set('vector', sc.ravel())
    nt = m['COBRA'].node_tree; b = nt.nodes['Principled BSDF']; an = nt.nodes.new('ShaderNodeAttribute'); an.attribute_name = 'Sc'; vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 26; bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .35; bp.inputs['Distance'].default_value = .012; bp.invert = True
    nt.links.new(an.outputs['Vector'], vo.inputs['Vector']); nt.links.new(vo.outputs['Distance'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    o = bpy.data.objects.new('cobra', me); bpy.context.scene.collection.objects.link(o); add(o); o.data.materials.append(m['COBRA'])
    c['obj'] = o; hf = c['head'] = empty()                     # head frame: x side, y forward, z up; the mouth line is z = 0
    SK = M('cskin', (232, 176, 58), .34, sss=.1); SK2 = M('cskin2', (196, 132, 34), .36, sss=.1); JW = M('cjaw', (255, 238, 190), .4, sss=.15)
    loft(_prof((.118, .17, .2, .178, .14, .105), (.115, .15, .165, .14, .1, .07), -.2, .32), SK, hf, 1)
    ball((0, -.03, .115), (.1, .15, .06), SK2, hf)              # the dark crown
    c['jaw'] = empty((0, -.12, -.004), hf); loft(_prof((.115, .16, .185, .165, .13, .095), (.1, .085, .07, .06, .05, .04), -.08, .425), JW, c['jaw'], -1)
    c['mouth'] = ball((0, .04, -.004), (.135, .2, .02), m['MOUTH'], hf)
    c['gum'] = ball((0, .16, .012), (.13, .2, .016), m['MOUTH'], c['jaw'])
    c['fangs'] = [cone((s * .065, .235, -.045), .017, .11, m['FANG'], hf, rot=(math.pi + .12, 0, 0), v=14) for s in (-1, 1)]
    IR = M('ciris', (255, 206, 40), .12, emit=.15); c['eyes'], c['lids'], c['low'] = [], [], []
    for s in (-1, 1):
        ec = empty((s * .118, .085, .105), hf); ec.rotation_euler = (.1, 0, s * -.72); e = empty((0, 0, 0), ec)
        ball((0, 0, 0), .082, m['WHITE'], e, seg=36); ball((0, .031, 0), (.068, .056, .068), IR, e, seg=32); ball((0, .047, 0), (.024, .0425, .05), m['PUPIL'], e, seg=24)
        ball((.022, .078, .028), .014, m['GLINT'], e, seg=10); ball((-.016, .082, -.022), .007, m['GLINT'], e, seg=8)
        c['eyes'].append(e); lt = empty((0, 0, 0), ec); c['lids'].append((lt, dome(.0885, SK, lt))); c['low'].append(dome(.087, SK, ec, bottom=True))
        ball((s * .04, .292, .052), (.011, .012, .009), m['PUPIL'], hf, seg=10)
    c['tongue'] = empty((0, .28, -.006), hf); ball((0, .08, 0), (.016, .09, .006), m['TONGUE'], c['tongue'], seg=12)
    for s in (-1, 1): ball((s * .026, .19, 0), (.01, .055, .005), m['TONGUE'], c['tongue'], rot=(0, 0, s * -.35), seg=10)
    c['tear'] = ball((0, 0, 0), .03, m['TEAR'], None, seg=12)
    c['thorns'] = [cone((0, 0, 0), .036, .3, m['THORN'], None, v=10) for _ in range(6)]; c['bands'] = [ball((0, 0, 0), 1, m['BAND'], None, seg=24) for _ in range(3)]; c['leaves'] = [ball((0, 0, 0), 1, m['LEAF'], None, seg=16) for _ in range(3)]
    return c
def dense(P, n=900):                                           # a smooth line through the points (centripetal enough for these), and its running length
    P = np.asarray(P, dtype=float); k = len(P) - 1; x = np.linspace(0, k, n); j = np.minimum(x.astype(int), k - 1); u = (x - j)[:, None]
    a, b, c, d = P[np.maximum(j - 1, 0)], P[j], P[j + 1], P[np.minimum(j + 2, k)]
    o = .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)
    return o, np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(o, axis=0), axis=1))))
def smooth(X, k):
    ker = np.hanning(k + 2)[1:-1]; ker /= ker.sum(); Y = np.pad(X, ((k // 2, k // 2), (0, 0)), 'edge'); return np.stack([np.convolve(Y[:, a], ker, 'valid') for a in range(X.shape[1])], axis=1)
def pose_cobra(c, t, path, face, hood=0, lid=0, tongue=0, mouth=0, thorns=(), bands=(), leaves=(), tear=0, angry=0, head_dir=None, look=(0, 0), axis=None, head_at=None, low=0, flat=0):
    """path: a line the body lies on, tail end first (z is the CENTRE of the body). The cobra takes the last LTOT metres of it up to
    head_at (metres along the path; its end by default), so the body never changes its length and slides along its own track."""
    D0, dd = dense(path); end = dd[-1] if head_at is None else min(head_at, dd[-1]); q = np.linspace(end - LTOT, end, NR); P = np.stack([np.interp(q, dd, D0[:, a]) for a in range(3)], axis=1); L = LTOT / (NR - 1)
    if q[0] < 0: n0 = int(np.sum(q < 0)); dr = P[n0] - P[min(NR - 1, n0 + 4)]; dr[2] = 0; dr /= np.linalg.norm(dr) + 1e-9; P[:n0] = P[n0] + dr * ((n0 - np.arange(n0))[:, None] * L)
    if flat > 0: P = P * (1 - flat) + smooth(P, 31) * flat     # on the move the track has no sharp corners
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
    if head_dir is not None:                                  # the head looks where it is told: the last 30 cm of the neck bend to it
        hd = np.array(head_dir, dtype=float); hd /= np.linalg.norm(hd); n = int(.34 / L); st = NR - n
        for i in range(st, NR): k = min(1, (i - st) / (n * .75)); k = k * k * (3 - 2 * k); T[i] = T[i] * (1 - k) + hd * k; T[i] /= np.linalg.norm(T[i]) + 1e-9; P[i] = P[i - 1] + T[i] * L
    F = np.array([math.cos(face), math.sin(face), 0.0]); w = np.clip((np.abs(T[:, 2]) - .2) / .55, 0, 1)[:, None] * (1 - flat); B = np.tile(F, (NR, 1))
    if axis is not None: B = np.array([axis[0], axis[1], 0.0]) - P; B[:, 2] = 0; B /= np.linalg.norm(B, axis=1)[:, None] + 1e-9; w = np.maximum(w, np.clip((P[:, 2] - R0 * 1.4) / .3, 0, 1)[:, None])
    D = np.array([0, 0, -1.0]) * (1 - w) + B * w; D = smooth(D, 17); D -= (D * T).sum(1)[:, None] * T; D /= np.linalg.norm(D, axis=1)[:, None] + 1e-9; S = np.cross(T, D)
    sh = LTOT - np.linspace(0, LTOT, NR); r = R0 * np.minimum(1, .06 + ((LTOT - sh) / 1.1) ** .72); r = r * (1 - .2 * np.exp(-((sh - .2) / .28) ** 2)) * (1 + .1 * np.exp(-((sh - 2.3) / .8) ** 2))
    g = hood * np.where(sh < .62, np.exp(-(np.abs(sh - .62) / .25) ** 2.7), np.exp(-(np.abs(sh - .62) / .46) ** 2.3)); A = r * (1 + 2.7 * g); Bk = r * (1 - .5 * g); tip = np.clip(.45 + sh / .16, 0, 1); A = A * tip; Bk = Bk * tip
    th = np.arange(NV) / NV * 2 * math.pi; si, co = np.sin(th), np.cos(th); cup = (g * .16)[:, None] * si[None, :] ** 2
    V = P[:, None, :] + S[:, None, :] * (A[:, None] * si[None, :])[..., None] + D[:, None, :] * (Bk[:, None] * co[None, :] + cup)[..., None]
    cols = np.ones((NR * NV + 2, 4), dtype=np.float32); C3 = np.empty((NR, NV, 3), dtype=np.float32); band = ((sh / .32) % 1 < .34) & (sh > .34); C3[:] = GOLD; C3[band] = BROWN
    C3[np.broadcast_to((g > .15)[:, None] & (co > -.25)[None, :], (NR, NV))] = HOODIN; bel = np.broadcast_to((co > .42)[None, :], (NR, NV)); C3[bel] = BELLY; C3[bel & ((sh / .085) % 1 < .24)[:, None]] = STRIPE
    cols[:NR * NV, :3] = C3.reshape(-1, 3); cols[NR * NV:, :3] = GOLD
    VV = np.concatenate((V.reshape(-1, 3), P[:1], P[-1:] + T[-1:] * .01)); me = c['obj'].data; me.vertices.foreach_set('co', VV.ravel()); me.color_attributes['Col'].data.foreach_set('color', cols.ravel()); me.update()
    p, s_, d_, tn = P[-1], S[-1], D[-1], T[-1]; c['head'].matrix_world = Matrix(((s_[0], tn[0], -d_[0], p[0]), (s_[1], tn[1], -d_[1], p[1]), (s_[2], tn[2], -d_[2], p[2]), (0, 0, 0, 1)))
    bt = ((t * .23 + .4) % 1) / .23 - 3.9; bl = max(0, 1 - abs(bt) / .12); shut = max(lid, bl)
    for i, (lt, l) in enumerate(c['lids']): sg = -1 if i == 0 else 1; lt.rotation_euler = (0, sg * -.55 * angry, 0); l.rotation_euler = (math.radians(lerp_(48, -88, max(shut, .22 * max(0, angry)))), 0, 0)
    for l in c['low']: l.rotation_euler = (math.radians(lerp_(-58, 4, max(low, .55 * shut))), 0, 0)
    for e in c['eyes']: e.rotation_euler = (look[1] * .35, 0, -look[0] * .4)
    fl = (t * 1.1) % 1; k = math.sin(fl / .45 * math.pi) if (tongue and fl < .45) else 0; k = max(.001, k); c['tongue'].scale = (min(1, k * 2 + .001), k, 1)
    c['jaw'].rotation_euler = (-.75 * mouth, 0, 0); k = 1 if mouth > .08 else 0; c['mouth'].scale = (.135 * k, .2 * k, .02 * k)
    for f in c['fangs']: k = min(1, max(0, (mouth - .15) / .3)); f.scale = (k, k, k)
    def ring(u): i = min(NR - 1, int(u * (NR - 1))); return P[i], S[i], D[i], T[i], A[i], Bk[i]
    for i, tn_ in enumerate(c['thorns']):
        if i < len(thorns): p, S1, D1, T1, a, b = ring(thorns[i]); k = ((i * 37) % 5 - 2) * .22; d = -D1 * math.cos(k) + S1 * math.sin(k); tn_.location = p + d * (b + .1); tn_.rotation_euler = Vector(d).to_track_quat('Z', 'Y').to_euler(); tn_.scale = (1, 1, 1)
        else: tn_.scale = (0, 0, 0)
    for arr, us, leaf in ((c['bands'], bands, 0), (c['leaves'], leaves, 1)):
        for i, o in enumerate(arr):
            if i < len(us):
                p, S1, D1, T1, a, b = ring(us[i]); o.matrix_world = Matrix(((S1[0], T1[0], -D1[0], p[0]), (S1[1], T1[1], -D1[1], p[1]), (S1[2], T1[2], -D1[2], p[2]), (0, 0, 0, 1))) @ Matrix.Diagonal((a * (.8 if leaf else 1.13), .17 if leaf else .12, .03 if leaf else b * 1.13, 1))
                if leaf: o.location = Vector(p - D1 * (b + .02))
            else: o.scale = (0, 0, 0)
    u = (t * .8) % 1; s1 = -1 if (c['head'].matrix_world @ Vector((-1, 0, 0))).y < (c['head'].matrix_world @ Vector((1, 0, 0))).y else 1
    hp = c['head'].matrix_world @ Vector((s1 * .17, .12, .06)) - Vector((0, 0, u * .55)); c['tear'].location = hp; k = .036 * (1 - u * .4) if tear else 0; c['tear'].scale = (k, k, k * 1.4)
    return P
def coil(base, face, z0=0, turns=1.75, tail=2.2):
    """a flat spiral on the ground, outside to inside, its loops lying side by side; the inner end lifts into the neck."""
    out = []; n = int(turns * 16)
    for i in range(n + 1): th = (n - i) / 16 * 2 * math.pi; r = .27 + .044 * th; out.append((base[0] + math.cos(face + math.pi - th) * r, base[1] + math.sin(face + math.pi - th) * r * .95, z0 + R0 + .15 * math.exp(-th / .9)))
    return out
def neck(base, face, rise, sway=0, z0=0, reach=None):
    """the raised part: an S standing on the coil, the head level and looking along `face`; reach = (x, y, z, k) throws it at a point."""
    bx, by = base; fx, fy = math.cos(face), math.sin(face); top = z0 + .34; nk = [(-.2, .22, 0), (-.24, .55, .3), (-.12, .85, .8), (.05, .99, 1), (.24, 1.0, 1)]
    out = [np.array((bx + fx * f - fy * sway * s, by + fy * f + fx * sway * s, top + rise * u)) for f, u, s in nk]
    if reach is not None:
        T = np.array(reach[:3]); k = reach[3]; b0 = out[0]; mid = (b0 + T) / 2 + np.array((0, 0, .42))
        for j, u in enumerate((0, .3, .62, .88, 1)): out[j] = out[j] * (1 - k) + ((1 - u) ** 2 * b0 + 2 * u * (1 - u) * mid + u * u * T) * k
    return [tuple(p) for p in out]
def coiled(base, face, rise, sway=0, z0=0, reach=None): return coil(base, face, z0) + neck(base, face, rise, sway, z0, reach)
def leave(base, face, rise, k, dist, out, z0=0, rim=0, lift=0, amp=.17, L=7):
    """the cobra lowers its neck (k 0 to 1) and slides off its coil along direction `out`: returns (path, head_at)."""
    a = coil(base, face, z0); up = neck(base, face, rise, 0, z0); gx, gy = math.cos(out), math.sin(out)
    zg = lambda d: max(R0 + rim * math.exp(-((d - .88) / .3) ** 2), z0 + R0 + .27 if d < .5 else 0)
    dn = [(base[0] + gx * d, base[1] + gy * d, max(zg(d), h)) for d, h in (((.0, z0 + .36), (.3, z0 + .4), (.58, z0 + .39), (.86, z0 + .24), (1.12, R0)) if math.cos(out - face) > 0 else ((.4, z0 + .33), (.52, z0 + .39), (.66, z0 + .38), (.88, z0 + .22), (1.12, R0)))]; nk = [tuple(np.array(u) * (1 - k) + np.array(v) * k) for u, v in zip(up, dn)]
    _, l0 = dense(a + nk); tr = []
    for i in range(1, 60): x = i * L / 59; y = math.sin(x * 4.4) * amp * min(1, x / .6); d = 1.12 + x; tr.append((base[0] + gx * d - gy * y, base[1] + gy * d + gx * y, zg(d)))
    H = l0[-1] + dist
    if dist > 0:
        D1, d1 = dense(a + nk + tr, 2400); m = d1 <= H; D1 = D1[m].copy(); s = H - d1[m]; D1[:, 2] += lift * np.clip(1 - s / .7, 0, 1) ** 1.7; return [tuple(p) for p in D1[::12]] + [tuple(D1[-1])], None
    return a + nk, None
