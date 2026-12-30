"""One living skin instead of balls stuck together. Shapes on bones melt into one body (a smooth union), the body becomes an even net of quads, every point knows
which bones it belongs to, and it bends with dual quaternions, so a joint never pinches or loses its volume. Built once and kept in <name>.skin.npz, the same on every machine."""
import os, math
import numpy as np
import bpy
from mathutils import Matrix, Vector as V, Euler
HERE = os.path.dirname(os.path.abspath(__file__))
def cap(p, a, b, ra, rb, sq=(1, 1, 1)):                              # the distance to a round cone between a and b
    a, b, sq = np.array(a, float), np.array(b, float), np.array(sq, float); q, d = (p - a) / sq, (b - a) / sq; k = np.clip((q @ d) / max(d @ d, 1e-9), 0, 1); return (np.linalg.norm(q - k[:, None] * d, axis=1) - (ra + (rb - ra) * k)) * sq.min()
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def build(name, shapes, bones, cell=.035, floor=None, relax=6, reach=.10, force=False):
    """shapes: (bone, a, b, ra, rb, blend, squash). bones: {name: (parent, place)}. floor: the soles are cut flat there."""
    f = os.path.join(HERE, name + '.skin.npz')
    if os.path.exists(f) and not force: z = np.load(f); return dict(z)
    from skimage import measure
    pts = np.array([q for s in shapes for q in (np.array(s[1]) - max(s[3], s[4]) * np.array(s[6]).max(), np.array(s[1]) + max(s[3], s[4]) * np.array(s[6]).max(), np.array(s[2]) - max(s[3], s[4]) * np.array(s[6]).max(), np.array(s[2]) + max(s[3], s[4]) * np.array(s[6]).max())]); lo, hi = pts.min(0) - .12, pts.max(0) + .12
    ax = [np.arange(lo[i], hi[i], cell) for i in range(3)]; X = np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3)
    def field(p):
        d = None
        for s in shapes: q = cap(p, *s[1:5], s[6]); d = q if d is None else smin(q, d, s[5])
        if floor is not None: d = -smin(-d, p[:, 2] - floor, .03)
        return d
    F = field(X).reshape([len(a) for a in ax]); v, fc, _, _ = measure.marching_cubes(F, 0, spacing=(cell,) * 3); v = v + lo
    me = bpy.data.meshes.new('t'); me.from_pydata(v.tolist(), [], fc.tolist()); o = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = cell; bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); q = e.to_mesh()
    P = np.array([p.co[:] for p in q.vertices]); Q = [list(p.vertices) for p in q.polygons]; e.to_mesh_clear(); bpy.data.objects.remove(o); Q = [c if len(c) == 4 else c + [c[-1]] for c in Q]; Q = np.array(Q)
    E = np.unique(np.sort(np.concatenate([Q[:, [i, (i + 1) % 4]] for i in range(4)]), axis=1), axis=0); E = E[E[:, 0] != E[:, 1]]; deg = np.bincount(E.ravel(), minlength=len(P)).astype(float)
    def lap(A): S = np.zeros_like(A); np.add.at(S, E[:, 0], A[E[:, 1]]); np.add.at(S, E[:, 1], A[E[:, 0]]); return S / deg.reshape(-1, *[1] * (A.ndim - 1))
    for _ in range(relax):                                           # even the net, and put it back on the shape
        P = P + .5 * (lap(P) - P); h = 1e-3; d = field(P); g = np.stack([field(P + h * np.eye(3)[i]) - field(P - h * np.eye(3)[i]) for i in range(3)], 1); g /= np.linalg.norm(g, axis=1)[:, None] + 1e-9; P = P - g * d[:, None]
    B = list(bones); D = np.full((len(P), len(B)), 9.)
    for s in shapes: i = B.index(s[0]); D[:, i] = np.minimum(D[:, i], cap(P, *s[1:5], s[6]))
    W = np.exp(-np.maximum(D - D.min(1)[:, None], 0) / (reach * .35))
    for _ in range(10): W = .5 * W + .5 * lap(W)
    keep = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, keep, 1); w /= w.sum(1)[:, None]
    n_ = np.zeros_like(P); a, b, c = P[Q[:, 0]], P[Q[:, 1]], P[Q[:, 2]]; fn = np.cross(b - a, c - a); [np.add.at(n_, Q[:, i], fn) for i in range(4)]; n_ /= np.linalg.norm(n_, axis=1)[:, None] + 1e-9; cav = ((lap(P) - P) * n_).sum(1)
    for _ in range(3): cav = .5 * cav + .5 * lap(cav)
    z = dict(P=P.astype(np.float32), Q=Q.astype(np.int32), J=keep.astype(np.int16), W=w.astype(np.float32), cav=(cav / max(1e-9, np.percentile(np.abs(cav), 98))).astype(np.float32)); np.savez_compressed(f, **z); print(name, 'skin', len(P), 'points', len(Q), 'faces'); return z
def dq(M):                                                           # matrices -> dual quaternions
    R = []; 
    for m in M: q = m.to_quaternion(); t = m.to_translation(); a = np.array((q.w, q.x, q.y, q.z)); w, x, y, z = a; tx, ty, tz = t; R.append(np.r_[a, .5 * np.array((-tx * x - ty * y - tz * z, tx * w + ty * z - tz * y, -tx * z + ty * w + tz * x, tx * y - ty * x + tz * w))])
    return np.array(R)
class Skin:
    def __init__(s, name, z, bones, mat, col=None, levels=1):
        s.z = z; s.bones = bones; s.names = list(bones); Q = z['Q']; me = bpy.data.meshes.new(name); me.from_pydata(z['P'].tolist(), [], [list(dict.fromkeys(q)) for q in Q.tolist()]); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(mat)
        if col is not None: a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[col, np.ones(len(col))].astype(np.float32).ravel())
        r = me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); r.data.foreach_set('vector', z['P'].astype(np.float32).ravel())           # the texture sticks to the skin when it bends
        s.o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(s.o)
        if levels: m = s.o.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = levels
        s.M = {}
    def fk(s, rot, shift={}):
        """the matrix of every bone in the space of the body. rot: {bone: Euler/Matrix in the frame of its parent}"""
        M = {}
        for n in s.names:
            pa, at = s.bones[n]; at = V(at); r = rot.get(n); r = r if isinstance(r, Matrix) else Euler(r).to_matrix().to_4x4() if r is not None else Matrix(); of = at - (V(s.bones[pa][1]) if pa else V()); M[n] = (M[pa] if pa else Matrix()) @ Matrix.Translation(of + V(shift.get(n, (0, 0, 0)))) @ r
        return M
    def pose(s, rot, shift={}):
        s.M = s.fk(rot, shift); T = [s.M[n] @ Matrix.Translation(-V(s.bones[n][1])) for n in s.names]
        D = dq(T); J, W, P = s.z['J'], s.z['W'], s.z['P'].astype(float); q = D[J]; sg = np.sign((q[:, :, :4] * q[:, :1, :4]).sum(2)); sg[sg == 0] = 1; q = (q * (W * sg)[..., None]).sum(1); q /= np.linalg.norm(q[:, :4], axis=1)[:, None]; w, v = q[:, :1], q[:, 1:4]; dw, dv = q[:, 4:5], q[:, 5:8]
        X = P + 2 * np.cross(v, np.cross(v, P) + w * P) + 2 * (w * dv - dw * v + np.cross(v, dv)); s.X = X; s.o.data.vertices.foreach_set('co', X.astype(np.float32).ravel()); s.o.data.update(); return s.M
def two_bone(hip, foot, l1, l2, fwd):
    """a leg of two bones to a point: where the knee is (it bends to fwd), and the foot as far as the leg really reaches"""
    hip, foot, fwd = V(hip), V(foot), V(fwd); d = foot - hip; L = min(max(d.length, abs(l1 - l2) + .01), (l1 + l2) * .999); u = d.normalized(); a = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(0, l1 * l1 - a * a)); n = fwd - u * fwd.dot(u); n.normalize(); return hip + u * a + n * h, hip + u * L
def turn(a, b): return V(a).rotation_difference(V(b)).to_matrix().to_4x4()     # the smallest turn that brings a onto b
