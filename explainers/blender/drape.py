"""Soft things: a cloth of small polygons, simulated here once (position based, 384 steps a second) against the real meshes under it, saved per frame, and played by the film.
It never enters what it lies on: every point is pushed out to the thickness of the cloth, and slides with friction. The frames of the film stay a function of the time."""
import math
import numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

def leaf_grid(length, width, nu=56, nv=34):                          # a broad leaf lying on xy: its rib along y from 0 to length, its tip at the far end. returns points, faces, uv
    P = []; UV = []
    for i in range(nu):
        u = i / (nu - 1); w = width * .5 * max(.05, math.sin(math.pi * min(1, .10 + .90 * u) ** .80) ** .52)
        for j in range(nv): s = -1 + 2 * j / (nv - 1); P.append((w * s, u * length + .05 * length * (abs(s) ** 2) * (-1 if u < .2 else 0), 0)); UV.append((.5 + .5 * s * w / (width * .5), u))
    F = [(i * nv + j, i * nv + j + 1, (i + 1) * nv + j + 1, (i + 1) * nv + j) for i in range(nu - 1) for j in range(nv - 1)]; return np.array(P, float), F, UV

def leaf_mat(name, main=(142, 200, 84), light=(206, 232, 140), dark=(110, 168, 62)):   # a leaf with its rib and side veins, colour and relief
    import bpy, rig
    n = 768; u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, n)); s = np.abs(u - .5) * 2; q = (v - s * .20) * 11; e = np.abs(q - np.round(q)) / 11
    rib = np.clip(1 - s / (.050 * (1.15 - v)), 0, 1) ** .7; side = np.clip(1 - e / (.0085 * (1.15 - .8 * s)), 0, 1) * (s < .93); k = np.maximum(rib, side * .75); sh = .5 + .5 * np.cos((q - np.round(q)) * math.tau)
    c = [np.array(rig.lin(x)) for x in (main, light, dark)]; C = c[0] * (1 - .45 * sh[..., None]) + c[2] * .45 * sh[..., None]; C = C * (1 - k[..., None]) + c[1] * k[..., None]
    def img(nm, a): im = bpy.data.images.new(nm, n, n, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(np.concatenate([a, np.ones((n, n, 1))], 2).astype(np.float32).ravel()); im.pack(); return im
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .48; b.inputs['Subsurface Weight'].default_value = .25; b.inputs['Subsurface Radius'].default_value = (.1, .14, .04); b.inputs['Subsurface Scale'].default_value = .05
    t1 = nt.nodes.new('ShaderNodeTexImage'); t1.image = img(name + 'c', C); nt.links.new(t1.outputs[0], b.inputs['Base Color']); t2 = nt.nodes.new('ShaderNodeTexImage'); t2.image = img(name + 'h', np.repeat((.65 * k + .35 * (1 - sh))[..., None], 3, 2)); bm = nt.nodes.new('ShaderNodeBump'); bm.inputs['Distance'].default_value = .010; bm.inputs['Strength'].default_value = .8; nt.links.new(t2.outputs[0], bm.inputs['Height']); nt.links.new(bm.outputs[0], b.inputs['Normal']); return m
def cloth_mesh(name, P, F, UV, mat, thick=.008):
    import bpy
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in P], [], F); uv = me.uv_layers.new(); [setattr(uv.data[l], 'uv', UV[me.loops[l].vertex_index]) for l in range(len(me.loops))]; me.materials.append(mat); [setattr(p, 'use_smooth', True) for p in me.polygons]
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = 1; m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = thick; m.offset = 0; return o

class Cloth:
    def __init__(s, P, rest, nu, nv, th=.013, stiff=0.0, shear=2e-6, bend=6e-5, damp=1.2, g=-7.5):
        s.x = P.copy(); s.v = np.zeros_like(P); s.nu, s.nv = nu, nv; s.th = th; s.damp = damp; s.g = g; s.G = []; I = np.arange(nu * nv).reshape(nu, nv)
        def add(a, b, c):
            a, b = a.ravel(), b.ravel(); s.G.append((a, b, np.linalg.norm(rest[a] - rest[b], axis=1), c))
        for q in (0, 1): add(I[:, q:-1:2], I[:, q + 1::2], stiff); add(I[q:-1:2], I[q + 1::2], stiff)
        for q in (0, 1): add(I[q:-1:2, :-1], I[q + 1::2, 1:], shear); add(I[q:-1:2, 1:], I[q + 1::2, :-1], shear)
        for k, c in ((2, bend), (4, bend * 3)):
            for q in range(2 * k):
                r = [i for i in range(nv - k) if i % (2 * k) < k and i % k == q % k and (i // k) % 2 == 0] if q < k else [i for i in range(nv - k) if (i // k) % 2 == 1 and i % k == q % k]
                if r: add(I[:, r], I[:, [i + k for i in r]], c)
                r = [i for i in range(nu - k) if (i // k) % 2 == (q >= k) and i % k == q % k]
                if r: add(I[r], I[[i + k for i in r]], c)
        s.rest = rest; s.w = np.ones(nu * nv)
    def step(s, dt, solids=(), fins=(), ground=None, pins=None, mu=.35, mug=.8, selfd=0, vmax=4.0):
        """solids: closed meshes (BVH, outward normals). fins: thin sheets (BVH). ground(x, y): height. pins: {index: point}."""
        x0 = s.x.copy(); s.v[:, 2] += s.g * dt; s.v *= math.exp(-s.damp * dt); n = np.linalg.norm(s.v, axis=1); s.v *= np.minimum(1, vmax / np.maximum(n, 1e-9))[:, None]; x = s.x + s.v * dt; w = s.w.copy()
        if pins:
            k = np.fromiter(pins, int); w[k] = 0; x[k] = np.array([pins[i] for i in k])
        for a, b, L, c in s.G:
            d = x[a] - x[b]; l = np.linalg.norm(d, axis=1); W = w[a] + w[b]; q = np.where(W > 0, (l - L) / np.maximum(W + c / dt ** 2 , 1e-9), 0) / np.maximum(l, 1e-9); x[a] -= (w[a] * q)[:, None] * d; x[b] += (w[b] * q)[:, None] * d
        if selfd:
            from scipy.spatial import cKDTree
            pr = cKDTree(x).query_pairs(selfd, output_type='ndarray')
            if len(pr):
                a, b = pr[:, 0], pr[:, 1]; r = np.linalg.norm(s.rest[a] - s.rest[b], axis=1); m = r > selfd * 1.6; a, b = a[m], b[m]; d = x[a] - x[b]; l = np.maximum(np.linalg.norm(d, axis=1), 1e-6); q = (.5 * .5 * (selfd - l) / l)[:, None] * d; np.add.at(x, a, q); np.add.at(x, b, -q)
        def fric(i, nr, depth, m):
            mv = x[i] - x0[i]; tn = mv - nr * mv.dot(nr); L = np.linalg.norm(tn)
            if L > 1e-9: x[i] -= tn * min(1, m * depth / L)
        free = np.nonzero(w > 0)[0]
        for bv in fins:
            for i in free:
                lo, nr, _, d = bv.find_nearest(V(x[i]), s.th * 1.2)
                if lo is not None and d < s.th:
                    r = np.array(V(x0[i]) - lo); L = np.linalg.norm(r); r = r / L if L > 1e-6 else np.array(nr); x[i] = np.array(lo) + r * s.th; fric(i, r, s.th - d, mu)
        for bv in solids:
            for i in free:
                lo, nr, _, d = bv.find_nearest(V(x[i]), .12)
                if lo is None: continue
                h = (V(x[i]) - lo).dot(nr)
                if h < s.th: nr = np.array(nr); x[i] += nr * (s.th - h); fric(i, nr, s.th - h, mu)
        if ground is not None:
            z = ground(x[:, 0], x[:, 1]) + s.th; m = np.nonzero((x[:, 2] < z) & (w > 0))[0]
            for i in m: h = z[i] - x[i, 2]; x[i, 2] = z[i]; fric(i, np.array((0, 0, 1.)), h + .0004, mug)
        s.v = (x - x0) / dt; s.x = x

def bvh(objs, deps, tri=None):                                       # the world-space meshes as they are posed now
    vs, fs = [], []
    for o in objs:
        e = o.evaluated_get(deps); me = e.to_mesh(); k = len(vs); mw = e.matrix_world; q = [mw @ v.co for v in me.vertices]; g = [list(p.vertices) for p in me.polygons]; o_ = sum(q, V()) / len(q); vol = sum((q[p[0]] - o_).cross(q[p[1]] - o_).dot(q[p[2]] - o_) for p in g); g = [p[::-1] for p in g] if vol < 0 else g; vs += q; fs += [[k + i for i in p] for p in g]; e.to_mesh_clear()        # normals always point out
    return BVHTree.FromPolygons(vs, fs)
def deepest(x, solids):                                              # how far the cloth is inside a body (positive = outside, metres)
    out = 9
    for bv in solids:
        for p in x:
            lo, nr, _, d = bv.find_nearest(V(p), .2)
            if lo is not None: out = min(out, (V(p) - lo).dot(nr))
    return out
