"""The savanna of 9011. One height function for everything: whatever stands here is planted a little into this ground, grows from it or lies on it, and the same wind passes over it all.
Three depths: things near the lens, the stage, and hills that fade into the air."""
import math, random
import numpy as np
import bpy
from mathutils import Vector as V
import rig, nature
from rig import M, ball, cyl, empty, add, lin
S = bpy.context.scene; R_ = random.Random(3); PEG = (1.55, -.55); RING = 2.35                                   # the peg, and how far the rope lets him walk: the grass there is trodden to dust
def ground(x, y): d = math.hypot(x - PEG[0], y - PEG[1]); w = min(1, max(0, (d - 2.2) / 2.5)); return .05 * math.sin(x * .55 + 1) * math.cos(y * .43) + w * (.10 * math.sin(x * .31 + y * .22) + .05 * math.sin(x * .9 - y * .7)) + .020 * max(0, y - 12) - .05 * math.exp(-(d / 2.0) ** 4)
def dust(x, y): d = math.hypot(x - PEG[0], y - PEG[1]); a = math.atan2(y - PEG[1], x - PEG[0]); e = RING + .30 * math.sin(a * 3 + 1) + .16 * math.sin(a * 7) + .08 * math.sin(a * 13 + 2); return min(1, max(0, (e + .35 - d) / .7))
def _obj(name, vs, fs, mat, col=None, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.polygons.foreach_set('use_smooth', [smooth] * len(me.polygons)); me.materials.append(mat)
    if col is not None: a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[col, np.ones(len(col))].astype(np.float32).ravel())
    return add(bpy.data.objects.new(name, me))
def vmat(name, rough=.95, bump=.5, scale=6, dist=.03):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough; a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'Col'; nt.links.new(a.outputs['Color'], b.inputs['Base Color']); tc = nt.nodes.new('ShaderNodeTexCoord'); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 6; nt.links.new(tc.outputs['Object'], n.inputs['Vector']); q = nt.nodes.new('ShaderNodeBump'); q.inputs['Strength'].default_value = bump; q.inputs['Distance'].default_value = dist; nt.links.new(n.outputs['Fac'], q.inputs['Height']); nt.links.new(q.outputs[0], b.inputs['Normal']); return m
def grass(name, pts, L, cols, r=.008, seed=4, bend=.8):
    g = np.random.default_rng(seed); P0 = np.array(pts, np.float32); n = len(P0); d = g.normal(0, .30, (n, 3)); d[:, 2] = 1; l = (np.array(L) * g.uniform(.55, 1.35, n))[:, None]; w = np.array([[nature.wind(p[0], 2.0) * .35, .05, 0] for p in P0]); P = np.stack([P0 + d * l * u + (w + np.stack([d[:, 0], d[:, 1], -.35 * np.ones(n)], 1)) * l * u * u * bend for u in (0, .4, .7, 1)], 1); cu = bpy.data.hair_curves.new(name); cu.add_curves([4] * n); cu.attributes['position'].data.foreach_set('vector', P.astype(np.float32).ravel()); a = cu.attributes.get('radius') or cu.attributes.new('radius', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.tile(np.array([1, .9, .6, .1], np.float32) * r, n))
    c = np.array([lin(x) for x in cols])[g.integers(0, len(cols), n)] * g.uniform(.8, 1.15, (n, 1)); at = cu.attributes.new('Col', 'FLOAT_COLOR', 'POINT'); K = np.ones((n, 4, 4), np.float32); K[:, :, :3] = c[:, None] * np.array([.62, .85, 1, 1.12])[None, :, None]; at.data.foreach_set('color', K.ravel()); m = vmat(name + 'm', .7, 0); m.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value = .2; m.node_tree.nodes['Principled BSDF'].inputs['Subsurface Scale'].default_value = .02; cu.materials.append(m); return add(bpy.data.objects.new(name, cu))
def rock(x, y, s, mat, seed):                                           # one stone: a lump worn by the weather, a third of it under the ground
    import bmesh; g = np.random.default_rng(seed); me = bpy.data.meshes.new('rock'); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1); D = g.normal(size=(9, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; H = g.uniform(.62, .9, 9)
    for v in bm.verts:
        p = np.array(v.co)
        for d, h in zip(D, H): k = p @ d; p = p - d * max(0, k - h) * .85
        v.co = p * np.array((1.25, 1, .8))
    bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(mat); o = add(bpy.data.objects.new('rock', me)); o.scale = (s,) * 3; o.rotation_euler = (0, 0, g.uniform(0, 6)); o.location = (x, y, ground(x, y) + s * .28); return o
def acacia(x, y, h, seed, bark, leaf):                                  # the umbrella tree: the trunk splits, branches thin by the rule r^2 = a^2 + b^2, flat clouds of leaves on their ends
    from monkey import spline; g = random.Random(seed); z0 = ground(x, y) - .25; ends = []; r0 = h * .050
    def limb(p, d, l, r, k):
        q = [p]; 
        for i in range(4): d = (d + V((g.uniform(-.22, .22), g.uniform(-.22, .22), .05 if k else .1))).normalized(); q.append(q[-1] + d * l / 4)
        spline([tuple(v) for v in q], [r * (1 - .10 * i) * (1.6 if k == 0 and i == 0 else 1) for i in range(5)], bark); e = q[-1]
        if k == 2: ends.append(e); return
        a0 = g.uniform(0, 6)
        for j in range(3 if k == 0 else 2): a = a0 + j * math.tau / (3 if k == 0 else 2); limb(e, (d * .55 + V((math.cos(a), math.sin(a), .42)) * .8).normalized(), l * (.62 if k == 0 else .72), r * .9 * (.60 if k == 0 else .70), k + 1)
    limb(V((x, y, z0)), V((.12, 0, 1)), h * .52, r0, 0); c = sum(ends, V()) / len(ends); top = max(e.z for e in ends)
    pts = []; 
    for e in ends:
        for _ in range(520): a, q = g.uniform(0, math.tau), math.sqrt(g.random()); pts.append((e.x + math.cos(a) * q * h * .20, e.y + math.sin(a) * q * h * .20, top * .5 + e.z * .5 + h * .05 * (1 - q * q) * g.uniform(-.3, 1.2)))
    return pts
def build():
    gm = vmat('soil', .97, .55, 5, .04); n1, n2 = 170, 150; xs = np.sign(np.linspace(-1, 1, n1)) * np.abs(np.linspace(-1, 1, n1)) ** 2.0 * 90; ys = -9 + np.linspace(0, 1, n2) ** 2.2 * 130; vs = [(x, y, ground(x, y)) for x in xs for y in ys]; so, gr, far = [np.array(lin(c)) for c in ((206, 156, 100), (150, 146, 66), (178, 172, 92))]; cl = []
    for x, y, _ in vs: k = dust(x, y); q = min(1, max(0, y / 40)); c = gr * (1 - q) + far * q; c = c * (.92 + .10 * math.sin(x * .8 + y * .5)); cl.append(c * (1 - k) + so * k)
    _obj('soil', vs, [(i * n2 + j, (i + 1) * n2 + j, (i + 1) * n2 + j + 1, i * n2 + j + 1) for i in range(n1 - 1) for j in range(n2 - 1)], gm, np.array(cl))
    pts, L = [], []
    while len(pts) < 116000:
        y = -9.0 + 38 * R_.random() ** 1.7; x = R_.uniform(-1, 1) * (max(2.6, 4.5 + y * .55) + 1.8); k = dust(x, y); clump = .5 + .5 * math.sin(x * 2.1 + math.sin(y * 1.7) * 2) * math.cos(y * 1.9 + x)
        if R_.random() < k * 1.15 or R_.random() > .35 + .75 * clump: continue
        pts.append((x, y, ground(x, y) - .015)); L.append((.10 + .20 * clump) * (1 - .6 * k) * (1 if y > -2 else .75))
    grass('grass', pts, L, ((176, 168, 70), (140, 152, 62), (206, 184, 96), (112, 138, 58)))
    q2 = random.Random(8); p2 = []                                          # the near left corner, seen when the camera stands there
    while len(p2) < 26000: x, y = q2.uniform(-11, -3.2), q2.uniform(-12, -3.4); p2.append((x, y, ground(x, y) - .015)) if abs(x) > max(2.6, 4.5 + y * .55) + 1.2 else None
    grass('grass2', p2, [.10 + .20 * (.5 + .5 * math.sin(p[0] * 2.1 + math.sin(p[1] * 1.7) * 2) * math.cos(p[1] * 1.9 + p[0])) for p in p2], ((176, 168, 70), (140, 152, 62), (206, 184, 96), (112, 138, 58)), seed=9)
    ST = M('stone', (150, 134, 118), .9); [rock(x, y, s, ST, i) for i, (x, y, s) in enumerate(((-2.9, 1.9, .42), (-3.3, 2.4, .25), (4.6, 2.6, .55), (5.2, 3.3, .32), (-1.9, -2.6, .12), (3.3, -2.2, .16), (3.6, -2.3, .09), (-6.5, 7, .9), (-.4, 1.9, .10), (2.8, 1.0, .08), (.2, -2.2, .06)))]
    bark = M('bark', (112, 84, 64), .95); leafp = []
    for i, (x, y, h) in enumerate(((-4.2, 9, 6.4), (6.2, 15, 7.0), (-9, 22, 7.5), (1.2, 32, 8), (13, 30, 8), (-17, 38, 9), (22, 46, 9), (-5, 52, 9))): leafp += acacia(x, y, h, i + 2, bark, None)
    g = np.random.default_rng(1); LP = np.array(leafp); n = len(LP); a = g.uniform(0, math.tau, n); u = np.stack([np.cos(a), np.sin(a), g.uniform(-.3, .3, n)], 1); w = np.stack([-np.sin(a), np.cos(a), g.uniform(-.3, .3, n)], 1); s = (.10 + LP[:, 1] * .004)[:, None]; vs = np.stack([LP - u * s, LP + w * s * .5, LP + u * s, LP - w * s * .5], 1).reshape(-1, 3); c = np.array([lin(q) for q in ((104, 136, 58), (84, 118, 52), (132, 156, 70))])[g.integers(0, 3, n)]; _obj('leaves', vs.tolist(), [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(n)], vmat('leaf', .7, 0), np.repeat(c, 4, 0))
    for y, h, col, sd in ((95, 12, (122, 142, 128), 1), (112, 21, (134, 162, 186), 2)):                              # the hills: each one further, lighter and bluer
        q = [(x, y, ground(x, y) - 2 + h * (.35 + .35 * math.sin(x * .035 + sd) + .22 * math.sin(x * .081 + sd * 2) + .06 * math.sin(x * .23))) for x in range(-150, 151, 3)]; hm = M('hill%d' % sd, col, 1, emit=.12); _obj('hill', q + [(x, y, -20) for x, _, _ in q], [(i, i + 1, len(q) + i + 1, len(q) + i) for i in range(len(q) - 1)], hm)
def sky(top=(96, 168, 226), low=(252, 226, 184), strength=.85):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); rp = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs[2], rp.inputs[0]); e = rp.color_ramp.elements; e[0].position = .0; e[0].color = (*lin(low), 1); e[1].position = .42; e[1].color = (*lin(top), 1); q = e.new(.14); q.color = (*lin(tuple((a * .45 + b * .55) for a, b in zip(top, low))), 1); nt.links.new(rp.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = strength
def sun(rot=(58, 6, -52), energy=4.2, color=(1, .86, .66), angle=.035): l = bpy.data.lights.new('sun', 'SUN'); l.energy = energy; l.color = color; l.angle = angle; o = bpy.data.objects.new('sun', l); o.rotation_euler = [math.radians(a) for a in rot]; return add(o)
def ring(c, bone, z, gap=.014, n=40):                                     # a closed line that lies on the skin at the height z round one leg: a rope sits on the body, it does not float round it
    X = c['skin'].X; mw = c['root'].matrix_world; ax = c['M'][bone].translation; m = (np.abs(X[:, 2] - z) < .05) & (np.hypot(X[:, 0] - ax.x, X[:, 1] - ax.y) < .42 * c['q']['lr']); Q = X[m]; ce = Q.mean(0); a = np.arctan2(Q[:, 1] - ce[1], Q[:, 0] - ce[0]); r = np.hypot(Q[:, 1] - ce[1], Q[:, 0] - ce[0]); out = []
    for th in np.linspace(0, math.tau, n): d = np.abs((a - th + math.pi) % math.tau - math.pi); w = np.exp(-(d / .16) ** 2); R = (w * r).sum() / w.sum() + gap; out.append(tuple(mw @ V((ce[0] + math.cos(th) * R, ce[1] + math.sin(th) * R, z))))
    return out
MOUND = []
def cone_(p, r, h, m, e): return rig.cone(p, r, h, m, e, rot=(math.pi, 0, 0))
def peg():                                                            # the peg with the knot of the rope on it, and round it the earth it sits in
    e = empty((PEG[0], PEG[1], ground(*PEG))); e.rotation_euler = (.05, .20, 0); w = M('pegw', (150, 100, 60), .85); nt = w.node_tree; tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (30, 30, 3); no = nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Detail'].default_value = 4; bu = nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .9; bu.inputs['Distance'].default_value = .008; nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], no.inputs['Vector']); nt.links.new(no.outputs['Fac'], bu.inputs['Height']); nt.links.new(bu.outputs[0], nt.nodes['Principled BSDF'].inputs['Normal']); w2 = M('pegt', (214, 170, 116), .8); from monkey import spline; spline([(0, 0, -.28), (0, 0, -.1), (.004, 0, .1), (0, 0, .24), (0, 0, .30)], [.053, .056, .059, .060, .062], w, e); ball((0, 0, .305), (.066, .066, .014), w2, e, seg=24); cone_((0, 0, -.365), .053, .18, w, e); kn = Rope(6, parent=e); kn.lay([(math.cos(a) * .068, math.sin(a) * .068, .185 + .034 * a / math.tau) for a in np.linspace(0, math.tau * 2, 20)]); b = M('mound', (188, 138, 88), .98)
    g = random.Random(2); MOUND[:] = [ball((PEG[0] + math.cos(a) * r, PEG[1] + math.sin(a) * r, ground(*PEG) + .005), (s, s, s * .6), b, seg=12) for a, r, s in [(g.uniform(0, 6.28), g.uniform(.05, .17), g.uniform(.02, .05)) for _ in range(34)]]; return e
def rope_mat():                                                          # twisted strands
    m = M('ropem', (206, 170, 112), .95); nt = m.node_tree; b = nt.nodes['Principled BSDF']; a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'tw'; q = nt.nodes.new('ShaderNodeTexWave'); q.inputs['Scale'].default_value = 1.6; nt.links.new(a.outputs['Vector'], q.inputs['Vector']); return m
class Rope:
    """a rope as it really is: three strands twisted round each other along a line of points"""
    def __init__(s, n, r=.016, parent=None): from monkey import spline; s.n, s.r = n, r; m = rope_mat(); s.st = [spline([(0, 0, .01 * i) for i in range(n * 3)], [r * .62] * (n * 3), m, parent) for _ in range(3)]
    def lay(s, P):
        P = np.array(P, float); k = np.linspace(0, len(P) - 1, s.n * 3); i = np.minimum(k.astype(int), len(P) - 2); f = (k - i)[:, None]; Q = P[i] * (1 - f) + P[i + 1] * f; T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; A = np.cross(T, (0, .3, 1)); A /= np.linalg.norm(A, axis=1)[:, None] + 1e-9; B = np.cross(T, A); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
        for j, o in enumerate(s.st):
            a = d / (s.r * 7.5) * math.tau / 1.0 * .5 + j * math.tau / 3; X = Q + (A * np.cos(a)[:, None] + B * np.sin(a)[:, None]) * s.r * .55
            for p, x in zip(o.data.splines[0].points, X): p.co = (*x, 1)
