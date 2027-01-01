"""People for the fables: every character is an original design built on MakeHuman's CC0 anatomical mesh (human.npz: 19k points, 572 shape targets, 163 bones with weights).
One skin, real joints; clothes are cut from the same net so they fit and bend with the body; the hair is sculpted in locks. Metres, front is -y, feet on z=0.
The shape goes base -> shape -> face -> pose (skinning) -> Catmull-Clark, all linear numpy, so a frame costs a fraction of a second."""
import bpy, math, os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Matrix, Vector as V
from scipy import sparse as sp
from scipy.spatial import cKDTree
F = np.float32; HERE = os.path.dirname(os.path.abspath(__file__)); Z = np.load(HERE + '/human.npz'); NM = {str(n): i for i, n in enumerate(Z['names'])}; TI, TX, TP = Z['I'], Z['X'].astype(F), Z['P']
FB = Z['F_body'].astype(np.int64); BONES = [str(b) for b in Z['bones']]; BN = {b: i for i, b in enumerate(BONES)}; PAR = Z['parent']; NV = len(Z['V'])
WT = sp.csr_matrix((Z['WX'], (Z['WI'], np.repeat(np.arange(len(BONES)), np.diff(Z['WP'])))), (NV, len(BONES))); WT = sp.diags(1 / np.maximum(np.asarray(WT.sum(1)).ravel(), 1e-9)) @ WT; WT = WT.tocsr()
def A(*v): return np.array(v, F)
def S01(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def lin(c): c = np.asarray(c, F) / 255; return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4).astype(F)
def nrm(x): return x / (np.linalg.norm(x, axis=-1, keepdims=True) + 1e-9)
def both(d): return {k.replace('*', s): w for k, w in d.items() for s in ('lr' if '*' in k else 'l')}
def sides(d): return {k.replace('*', s): w for k, w in d.items() for s in (('left', 'right') if '*' in k else ('',))}
def add(v, d):
    for n, w in d.items(): i = NM[n]; a, b = TP[i], TP[i + 1]; v[TI[a:b]] += TX[a:b] * w
def rows(n): i = NM[n]; return TI[TP[i]:TP[i + 1]], TX[TP[i]:TP[i + 1]]
def mask(*names):
    a = np.zeros(NV, F)
    for n in names: i, x = rows(n); l = np.linalg.norm(x, axis=1); a[i] = np.maximum(a[i], l / l.max())
    return a
# ------------------------------------------------------------------ Catmull-Clark as one sparse matrix
def cc(f, nv):
    """one round of subdivision of quads f over nv points: (new points from old, new quads)"""
    nf = len(f); e = np.stack([f, np.roll(f, -1, 1)], -1).reshape(-1, 2); es = np.sort(e, 1); ue, inv, cnt = np.unique(es, axis=0, return_inverse=True, return_counts=True); inv = inv.ravel(); ne = len(ue); I = np.repeat(np.arange(nf), 4)
    Pf = sp.csr_matrix((np.full(nf * 4, .25), (I, f.ravel())), (nf, nv)); Ef = sp.csr_matrix((np.ones(nf * 4), (inv, I)), (ne, nf)); mid = sp.csr_matrix((np.full(ne * 2, .5), (np.repeat(np.arange(ne), 2), ue.ravel())), (ne, nv)); inn = cnt == 2
    Pe = sp.diags(np.where(inn, .5, 1)) @ mid + sp.diags(np.where(inn, .25, 0)) @ (Ef @ Pf); bnd = ~inn; bv = np.zeros(nv, bool); bv[ue[bnd].ravel()] = True; val = np.bincount(ue.ravel(), minlength=nv).astype(float); used = val > 0; n = np.maximum(val, 1)
    Vf = sp.csr_matrix((np.ones(nf * 4), (f.ravel(), I)), (nv, nf)); nfv = np.maximum(np.asarray(Vf.sum(1)).ravel(), 1); Ve = sp.csr_matrix((np.ones(ne * 2), (ue.ravel(), np.repeat(np.arange(ne), 2))), (nv, ne)); i_ = used & ~bv
    Pv = sp.diags(np.where(i_, 1 / n / nfv, 0)) @ (Vf @ Pf) + sp.diags(np.where(i_, 2 / n / n, 0)) @ (Ve @ mid) + sp.diags(np.where(i_, (n - 3) / n, 0)); vb = sp.csr_matrix((np.ones(bnd.sum() * 2), (ue[bnd].ravel(), np.repeat(np.where(bnd)[0], 2))), (nv, ne))
    Pv = Pv + sp.diags(np.where(bv, .25, 0)) @ (vb @ mid) + sp.diags(np.where(bv, .5, 0)) + sp.diags(np.where(used, 0, 1.)); S = sp.vstack([Pv, Pe, Pf]).tocsr(); en = inv.reshape(-1, 4) + nv; fi = np.arange(nf) + nv + ne
    return S, np.concatenate([np.stack([f[:, k], en[:, k], fi, en[:, k - 1]], 1) for k in range(4)])
def net(f, lv=2, nv=NV):
    """the subdivided net of faces f: S (fine points from the base points) and its quads, with only the points in use"""
    u, g = np.unique(f, return_inverse=True); g = g.reshape(f.shape); S = sp.csr_matrix((np.ones(len(u)), (np.arange(len(u)), u)), (len(u), nv))
    for _ in range(lv): s, g = cc(g, S.shape[0]); S = s @ S
    return S.tocsr().astype(F), g
def normals(v, f): n = np.cross(v[f[:, 2]] - v[f[:, 0]], v[f[:, 3]] - v[f[:, 1]]); o = np.zeros_like(v); [np.add.at(o, f[:, k], n) for k in range(4)]; return nrm(o)
def lap(f, nv):
    e = np.concatenate([f[:, [i, (i + 1) % 4]] for i in range(4)]); a = sp.csr_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (nv, nv)); a = ((a + a.T) > 0).astype(F); return sp.diags(1 / np.maximum(np.asarray(a.sum(1)).ravel(), 1)) @ a
# ------------------------------------------------------------------ meshes and materials
def mk(name, v, f, mat, col=None, attrs=(), parent=None):
    me = bpy.data.meshes.new(name); v = np.asarray(v, F); f = np.asarray(f, np.int32); k = f.shape[1]; me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(len(f), dtype=np.int32) * k); me.polygons.foreach_set('use_smooth', np.ones(len(f), bool))
    if col is not None: a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([col, np.ones((len(v), 1), F)], 1).astype(F).ravel())
    for n, x in attrs: t = 'FLOAT_VECTOR' if np.ndim(x) == 2 else 'FLOAT'; a = me.attributes.new(n, t, 'POINT'); a.data.foreach_set('vector' if t[-1] == 'R' else 'value', np.asarray(x, F).ravel())
    if mat: me.materials.append(mat)
    me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = parent; return o
def mat(name, color=None, rough=.5, sss=0, radius=(1, .32, .18), scale=.012, sheen=0, coat=0, spec=.5, metal=0, emit=0, bump=(), aniso=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; q = lambda k, x: b.inputs[k].__setattr__('default_value', x); q('Roughness', rough); q('Specular IOR Level', spec); q('Metallic', metal)
    if color is None: a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'Col'; nt.links.new(a.outputs['Color'], b.inputs['Base Color'])
    else: q('Base Color', (*lin(color).tolist(), 1))
    if sss: q('Subsurface Weight', sss); q('Subsurface Radius', radius); q('Subsurface Scale', scale)
    if sheen: q('Sheen Weight', sheen); q('Sheen Roughness', .5)
    if coat: q('Coat Weight', coat); q('Coat Roughness', .05)
    if emit: q('Emission Strength', emit); q('Emission Color', (1, 1, 1, 1))
    prev = None
    if bump: r = nt.nodes.new('ShaderNodeAttribute'); r.attribute_name = 'rest'
    for kind, sc, st, di in bump:
        n = nt.nodes.new('ShaderNodeTexNoise' if kind == 'n' else 'ShaderNodeTexVoronoi'); n.inputs['Scale'].default_value = sc; nt.links.new(r.outputs['Vector'], n.inputs['Vector']); p = nt.nodes.new('ShaderNodeBump'); p.inputs['Strength'].default_value = st; p.inputs['Distance'].default_value = di; nt.links.new(n.outputs[0], p.inputs['Height'])
        if prev: nt.links.new(prev.outputs[0], p.inputs['Normal'])
        prev = p
    if prev: nt.links.new(prev.outputs[0], b.inputs['Normal'])
    return m
# ------------------------------------------------------------------ the shape of a person
def person(shape, eyes=1.16, head=1.08, tall=1.80, face=None):
    """the base points in metres, z up, and the eyeballs (centre, radius)"""
    v = Z['V'].copy(); add(v, shape); ey = []
    if face is not None:                                                                       # the head has its own shape, whatever the body weighs
        f = Z['V'].copy(); add(f, face); N = Z['Nhead']; b_ = BN['neck03'] if 'neck03' in BN else BN['neck02']; j_ = Z['Jhead'][N[b_]:N[b_ + 1]]; f = f + v[j_].mean(0) - f[j_].mean(0); c_ = v[j_].mean(0)[1]; v = v + (f - v) * S01((v[:, 1] - (c_ - .35)) / .75)[:, None] * S01((1.7 - np.abs(v[:, 0])) / .4)[:, None]
    for s in 'lr': i = np.unique(Z[f'F_helper-{s}-eye']); ey.append(((v[i].min(0) + v[i].max(0)) / 2, float(np.ptp(v[i], 0).mean() / 2)))
    d = np.zeros_like(v)
    for c, R in ey: r = np.linalg.norm((v - c) * A(1, 1, .8), axis=1); d += (v - c) * A(1, 1.05, .8) * ((eyes - 1) * S01((.62 - r) / .42))[:, None]
    v = v + d; top = v[FB][:, :, 1].max(); c = A(0, top - 2.3, .25)
    def big(p): w = S01((p[..., 1] - (top - 2.75)) / .75)[..., None]; return p + (p - c) * (head - 1) * w
    f0 = v[np.unique(FB)][:, 1].min(); v2 = big(v); k = tall / (v2[np.unique(FB)][:, 1].max() - f0); cv = lambda p: np.stack([p[..., 0], -p[..., 2], p[..., 1] - f0], -1) * k
    return cv(v2).astype(F), [(cv(big(c_[None]))[0], R * eyes * head * k) for c_, R in ey]
def joint(v, b, e='head'): b = BN[b] if isinstance(b, str) else b; N = Z['N' + e]; return v[Z['J' + e][N[b]:N[b + 1]]].mean(0)
def skeleton(v): return np.stack([joint(v, i) for i in range(len(BONES))]), np.stack([joint(v, i, 'tail') for i in range(len(BONES))])
_SK = {}
def bones_of(v):
    k = (len(v), float(v[0, 0]), float(v[3000, 2]), float(v[9000, 1]), float(v[12000, 2]), float(v[6000, 0]))
    if k not in _SK: _SK[k] = skeleton(v)[0]
    return _SK[k]
def pose(v, turns):
    """turns: {bone: 3x3 or (x, y, z) degrees, about world axes at rest, about the bone's head}; children follow. gives 4x4 for every bone"""
    H = bones_of(v); M = np.zeros((len(BONES), 4, 4)); E4 = np.eye(4)
    for i, b in enumerate(BONES):
        q = turns.get(b); pa = M[PAR[i]] if PAR[i] >= 0 else E4
        if q is None: M[i] = pa; continue
        L = np.eye(4)
        if q is not None: R = np.array(q) if np.ndim(q) == 2 else np.array(Matrix.Rotation(math.radians(q[2]), 3, 'Z') @ Matrix.Rotation(math.radians(q[1]), 3, 'Y') @ Matrix.Rotation(math.radians(q[0]), 3, 'X')); L[:3, :3] = R; L[:3, 3] = H[i] - R @ H[i]
        M[i] = pa @ L
    return M
def skinned(v, M):
    """dual quaternion skinning: joints keep their volume"""
    Q = np.array([Matrix(m[:3, :3].tolist()).to_quaternion() for m in M]); 
    for i in range(1, len(Q)):
        if PAR[i] >= 0 and Q[i] @ Q[PAR[i]] < 0: Q[i] *= -1
    t = M[:, :3, 3]; w, x, y, z = Q.T; tx, ty, tz = t.T; D = .5 * np.stack([-tx * x - ty * y - tz * z, tx * w + ty * z - tz * y, -tx * z + ty * w + tz * x, tx * y - ty * x + tz * w], 1); q = WT @ Q; d = WT @ D; n = np.linalg.norm(q, axis=1, keepdims=True); n[n < 1e-6] = 1; q /= n; d /= n
    r, u = q[:, :1], q[:, 1:]; dr, du = d[:, :1], d[:, 1:]; return (v + 2 * np.cross(u, np.cross(u, v) + r * v) + 2 * (r * du - dr * u + np.cross(u, du))).astype(F)
def skin_dq(v, M, W):
    """the same for any net that carries its own weights W (clothes)"""
    global WT; keep = WT; WT = W
    try: return skinned(v, M)
    finally: WT = keep
# ------------------------------------------------------------------ the head: skin, eyes, brows, hair. Lengths are in E, half the distance between the eyes
SF, QF = net(FB, 2)
class Head:
    def __init__(s, v, ey):
        s.v, s.ey = v, ey; s.w = SF @ v; s.n = normals(s.w, QF); s.E = float(abs(ey[0][0][0])); s.c = A(0, (ey[0][0][1] + ey[1][0][1]) / 2, ey[0][0][2]); s.u = (s.w - s.c) / s.E
        on = (s.u[:, 2] > -5) & (np.abs(s.u[:, 0]) < 4); top = on & ~s.ears(s.u); s.T = cKDTree(s.u[top]); s.P, s.N = s.u[top], s.n[top]
    def ears(s, u): return (np.abs(u[:, 0]) > 2.28) & (u[:, 1] > 1.6) & (u[:, 1] < 4.2) & (u[:, 2] < 1.15) & (u[:, 2] > -2.2)
    def snap(s, p): d, i = s.T.query(p, k=10); w = 1 / (d + .03) ** 2; w /= w.sum(1)[:, None]; n = nrm((s.N[i] * w[..., None]).sum(1)); c = (s.P[i] * w[..., None]).sum(1); return p - n * ((p - c) * n).sum(1)[:, None], n
def hairline(u, back=0., temple=0., crown=99.):
    """>0 where hair grows; about the distance from the edge, in E"""
    x, y, z = np.abs(u[:, 0]), u[:, 1], u[:, 2]; top = z - np.interp(x, (0, .8, 1.35, 1.8, 2.2), (2.42 + back, 2.42 + back, 2.50 + back + temple, 2.30 + temple, 1.9)) + .05 * np.sin(x * 7) * (x < 1.5)
    side = y - np.interp(z, (-1.0, -.6, .3, .9, 1.5, 2.0, 2.5, 3.2), (2.02, 1.98, 1.82, 1.42, 1.12, .86, .30, -1)); a = np.where(x < 1.55, top, np.minimum(np.maximum(top, side - .0), side + .0)); a = np.where(x < 1.55, a, np.where(z > 2.45, np.maximum(a, top), side))
    a = np.where(y > 1.6 + .5 * (x < 1.55), 3., a); low = z - np.interp(y, (1.9, 2.15, 2.35, 2.75, 3.3, 3.62, 3.85, 4.3, 5.0, 7), (-1.0, -.85, .72, 1.02, .90, .0, -1.0, -1.9, -2.15, -2.15)); return np.minimum(np.minimum(a, low), crown + .12 * y - z)
def pinna(H):
    """the ear itself (not the skull beside it), and how far every point of the skin is from it, in E"""
    if not hasattr(H, 'pd'):
        x, y, z = np.abs(H.u[:, 0]), H.u[:, 1], H.u[:, 2]; m = SF @ np.maximum(mask('ears/l-ear-flap-incr'), mask('ears/r-ear-flap-incr')); H.pin = (m > .10) | ((x > 2.42) & (y > 2.1) & (y < 3.45) & (z > -1.75) & (z < .12)); H.pd = cKDTree(H.u[H.pin]).query(H.u)[0]
    return H.pd
def haircut(H, front=2.36, recess=.22):
    """a man's natural hairline, measured from his own ear: >0 where hair grows, about the distance from the edge in E"""
    x, y, z = np.abs(H.u[:, 0]), H.u[:, 1], H.u[:, 2]; top = z - (front - .10 * S01(x / .5) * 0 + recess * S01((x - .7) / .7)); side = y - np.interp(z, (-1.0, .0, .5, 1.0, 1.5, 1.95, 2.35, 2.8), (1.72, 1.66, 1.52, 1.24, .94, .62, .10, -.9)); k = S01((x - 1.25) / .5); a = top * (1 - k) + side * k; a = np.where(y > 1.75, 3., a)
    low = z - np.interp(y, (1.6, 2.1, 2.2, 3.15, 3.35, 3.8, 4.3, 5.0, 7), (-.80, -.72, .05, .05, -1.05, -1.75, -2.25, -2.45, -2.45)); return np.minimum(np.minimum(a, low), np.where(y > 1.5, (pinna(H) - .07) * 1.2, 9))
def lock(H, P, N, w, th, seed, across=9, ridge=.10):
    """one sculpted lock along the points P (k,3) with surface normals N, widths w and thickness th: a lens with combed grooves. returns points, quads, (across, along, id)"""
    k = len(P); t = nrm(np.gradient(P, axis=0)); b = nrm(np.cross(t, N)); n = np.cross(b, t); a = np.linspace(0, math.tau, across * 2, endpoint=False); ca, sa = np.cos(a), np.sin(a); prof = np.sign(sa) * np.abs(sa) ** .75; prof = np.where(prof < 0, prof * .55, prof * (1 + ridge * np.sin(ca * 7.5 + seed)))
    v = P[:, None] + b[:, None] * (ca * w[:, None])[..., None] + n[:, None] * (prof * th[:, None])[..., None]; m = across * 2; i, j = np.meshgrid(np.arange(k - 1), np.arange(m), indexing='ij'); q = np.stack([i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j], -1).reshape(-1, 4)
    at = np.stack([np.broadcast_to(ca * w[:, None] * 9, (k, m)), np.broadcast_to(np.linspace(0, 1, k)[:, None], (k, m)), np.full((k, m), seed * 3.7)], -1); return v.reshape(-1, 3), q, at.reshape(-1, 3)
def hair_mat(name, c, light, rough=.42):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = .45; b.inputs['Sheen Weight'].default_value = .15
    a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'comb'; k = nt.nodes.new('ShaderNodeVectorMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = (7, 1.3, 1); nt.links.new(a.outputs['Vector'], k.inputs[0]); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.2; n.inputs['Detail'].default_value = 4; nt.links.new(k.outputs[0], n.inputs['Vector'])
    r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .30; r.color_ramp.elements[1].position = .72; r.color_ramp.elements[0].color = (*lin(c).tolist(), 1); r.color_ramp.elements[1].color = (*lin(light).tolist(), 1); nt.links.new(n.outputs['Fac'], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Base Color'])
    p = nt.nodes.new('ShaderNodeBump'); p.inputs['Strength'].default_value = .55; p.inputs['Distance'].default_value = .0016; nt.links.new(n.outputs['Fac'], p.inputs['Height']); nt.links.new(p.outputs[0], b.inputs['Normal']); return m
def joinl(L): o = 0; V_, Q_, T_ = [], [], []; [(V_.append(v), Q_.append(q + sum(len(x) for x in V_[:-1])), T_.append(t)) for v, q, t in L]; return np.concatenate(V_), np.concatenate(Q_), np.concatenate(T_)
def grow(H, root, d0, L, lift, w, th, seed, steps=16, curl=0., side=0.):
    """a lock that starts at root on the scalp, runs in direction d0 along the head and stands off it by lift(s)"""
    c = np.array(root, F)[None]; d = np.array(d0, F)[None]; P, N = [], []; c, n = H.snap(c)
    for i in range(steps):
        s = i / (steps - 1); P.append(c[0] + n[0] * lift(s)); N.append(n[0]); t = nrm(d - n * (d * n).sum(1)[:, None]); x = np.cross(n, t); t = nrm(t + x * curl * s); d = nrm(t + A(side, 0, 0) * .0); c, n = H.snap(c + t * L / (steps - 1))
    P = np.array(P, F); N = nrm(np.array(N, F)); s = np.linspace(0, 1, steps); e = np.interp(s, (0, .10, .35, .75, 1), (.62, .85, 1, .72, .06)); return lock(H, P, N, w * e, th * np.interp(s, (0, .2, .6, 1), (.7, 1, .9, .08)), seed)

def tube(P, r1, r2, N=None, m=14, closed=False):
    P = np.asarray(P, F); t = np.roll(P, -1, 0) - np.roll(P, 1, 0) if closed else np.gradient(P, axis=0); t = nrm(t); N = np.broadcast_to(A(0, 0, 1), P.shape) if N is None else N; b = nrm(np.cross(t, N)); n = np.cross(b, t); a = np.linspace(0, math.tau, m, endpoint=False); r1, r2 = (np.broadcast_to(x, (len(P),)) for x in (r1, r2))
    v = P[:, None] + b[:, None] * (np.cos(a) * r1[:, None])[..., None] + n[:, None] * (np.sin(a) * r2[:, None])[..., None]; k = len(P); i, j = np.meshgrid(np.arange(k if closed else k - 1), np.arange(m), indexing='ij'); q = np.stack([i * m + j, i * m + (j + 1) % m, (i + 1) % k * m + (j + 1) % m, (i + 1) % k * m + j], -1).reshape(-1, 4); return v.reshape(-1, 3), q
def paint(H, c, shut=0.):
    u = H.u; x, y, z = u.T; ax = np.abs(x); g = lambda p, s: np.exp(-(((np.stack([ax, y, z], 1) - A(*p)) / A(*s)) ** 2).sum(1)); face = y < 2.2; col = np.tile(lin(c['skin']), (len(u), 1)); warm = lin(c.get('warm', (206, 92, 70)))
    def over(k, q): nonlocal col; k = np.clip(k, 0, 1)[:, None]; col = col * (1 - k) + q * k
    B_ = c.get('blush', .34); over(B_ * g((1.55, -.4, -1.05), (.75, 1.2, .55)) + min(.34, B_ * 1.6) * g((0, -1.6, -1.05), (.45, .9, .38)) + .10 * g((0, -.8, -3.0), (.7, 1, .4)), warm); e = H.ears(u) | ((ax > 2.45) & (y > .9) & (y < 4.2) & (z > -1.8) & (z < 1.7)); over(.26 * e, warm); over(.10 * g((0, -.6, 2.0), (1.6, 1, .6)), lin((250, 214, 170)))
    if c.get('stubble'): k = c['stubble'] * S01((-z - 1.35 + .35 * S01((ax - 1.2) / .6) + 1.1 * S01((ax - 1.7) / .5)) / .5) * S01((z + 3.9) / .5) * S01((2.7 - y) / 1.1) * (1 - .8 * g((1.0, -.6, -1.5), (.5, 1, .35))); over(k, lin(c.get('stub', (92, 84, 86))))
    lip = SF @ np.maximum(mask('mouth/mouth-upperlip-volume-incr'), mask('mouth/mouth-lowerlip-volume-incr')); over(.62 * S01((lip - .22) / .4) * (ax < .95) * face, lin(c.get('lip', (186, 98, 88))))
    for (C, R), s in zip(H.ey, (1, -1)):                                                       # the lids: a warm crease and a dark edge along the upper lid
        q = H.w - C; d = np.linalg.norm(q, axis=1) / R; n_ = q / (d * R)[:, None]; fr = n_[:, 1] < -.2; near = (d < 1.30) & fr; over(c.get('lid', .28) * (d < 1.6) * fr * S01((1.6 - d) / .4), warm * .8); edge = np.zeros(len(u)); up = near & (n_[:, 2] > -.02)
        fi = np.arctan2(n_[:, 0] * s, -n_[:, 1]); X = np.linspace(-1.15, 1.25, 40); lo = np.array([n_[up & (np.abs(fi - a) < .07), 2].min() if (up & (np.abs(fi - a) < .07)).any() else np.nan for a in X]); ok = ~np.isnan(lo)
        if ok.sum() > 5: el = np.interp(fi, X[ok], lo[ok]); edge = up * S01((.15 - .115 * shut - (n_[:, 2] - el)) / (.06 - .04 * shut)) * S01((1.15 - np.abs(fi)) / .2); over(c.get('lidline', .30) * edge * S01((.98 - np.abs(fi)) / .25), lin(c.get('liner', (96, 52, 42))))
    if c.get('mottle'):                                                                       # living skin is never one colour: blood, freckles, the bluish jaw and temples
        from mathutils import noise as N_; r3 = np.random.default_rng(2); q3 = r3.uniform(-9, 9, (6, 3)); s3 = lambda f, k: np.mean([np.sin((u @ nrm(r3.normal(size=3))) * f * r3.uniform(.7, 1.4) + r3.uniform(0, 6)) for _ in range(k)], 0) * k ** .5; a3 = s3(2.6, 7); b3 = s3(7.5, 9); col = col * (1 + c['mottle'] * (.030 * a3 + .022 * b3))[:, None]; over(np.clip(.05 * c['mottle'] * b3, 0, .12), warm); over(.07 * g((2.1, .6, 1.2), (.5, .8, .7)), lin((150, 140, 150)))
    inside = (ax < .95) & (z < -1.7) & (z > -2.9) & face & (y > -.25); over(inside * 1., lin((84, 24, 26))); 
    if c.get('cut') == 'fade': h = fade_line(H); over(S01((h + .03) / .10) * (.40 + .48 * fade_amount(u)) * ~H.pin, lin(c['hair'])); return col
    if c.get('cut'): h = haircut(H, *c['cut']); over(.88 * S01((h + .10) / .26) * ~H.pin, lin(c['hair'])); return col
    h = hairline(u, *c.get('hl', (0, 0))); over(c.get('root', .8) * S01((h + .10) / .28) * (z > -2.4) * (np.arange(len(u)) >= 0) * ~(e & (z < 1.2) & (ax > 2.6)), lin(c['hair'])); return col
def eyeballs(H, c, look=(0, 0)):
    th, ph = np.meshgrid(np.linspace(0, math.pi, 100), np.linspace(0, math.tau, 128, endpoint=False), indexing='ij'); n = np.stack([np.sin(th) * np.cos(ph), -np.cos(th), np.sin(th) * np.sin(ph)], -1).reshape(-1, 3).astype(F); i, j = np.meshgrid(np.arange(99), np.arange(128), indexing='ij'); q = np.stack([i * 128 + j, i * 128 + (j + 1) % 128, (i + 1) * 128 + (j + 1) % 128, (i + 1) * 128 + j], -1).reshape(-1, 4)
    a = np.arccos(np.clip(-n[:, 1], -1, 1)); an = np.arctan2(n[:, 2], n[:, 0]); I = c.get('iris_r', .50); ir = lin(c['iris']) * (.55 + 1.0 * S01((a - .18) / .26))[:, None] * (1 + .22 * np.sin(an * 37) * np.sin(an * 17 + 1))[:, None] * (1 - .5 * n[:, 2:3] / I); col = np.tile(lin((244, 238, 232)), (len(n), 1)) * (1 - .22 * S01((a - .7) / .6))[:, None]
    for q_, e, w in ((lin((34, 24, 22)), I, .06), (ir, I - .055, .06), (lin((8, 6, 7)), .20, .03)): k = S01((e - a) / w + .5)[:, None]; col = col * (1 - k) + q_ * k
    bul = 1 + .05 * S01((I + .05 - a) / .3); out = []
    for (C, R), s in zip(H.ey, (1, -1)): Rm = np.array(Matrix.Rotation(look[0] + s * .02, 3, 'Z') @ Matrix.Rotation(-look[1], 3, 'X'), F); out.append(((n * bul[:, None]) @ Rm.T * R * .965 + C, q, col))
    return out
def brow(H, c, H1=None):
    L = []; b = dict(dict(z0=.78, z1=1.02, z2=.80, w=.20, th=.10, x0=.42, x1=1.78), **c.get('brow', {}))
    for s in (1, -1):
        for j, (dz, sc, sh) in enumerate(((0, 1, 0), (.05, .8, .12), (-.03, .7, -.1))):
            t = np.linspace(0, 1, 18); x = b['x0'] + (b['x1'] - b['x0']) * t + sh * (1 - t); z = np.where(t < .62, b['z0'] + (b['z1'] - b['z0']) * S01(t / .62), b['z1'] + (b['z2'] - b['z1']) * S01((t - .62) / .38) * 1.) + dz * (1 - t); p = np.stack([s * x, np.full(18, -1.2), z], 1).astype(F); f = H.P[:, 1] < 1; T = cKDTree(H.P[f][:, [0, 2]]); _, i = T.query(p[:, [0, 2]], k=6); y = H.P[f][i]; p = y.mean(1); p[:, 0], p[:, 2] = s * x, z; n = nrm(H.N[f][i].mean(1))
            if H1 is not None: _, i1 = cKDTree(H.u).query(p, k=12); dl = (H1.u[i1] - H.u[i1]).mean(1); p = p + dl * A(1, 1, 1.5)
            w = b['w'] * sc * np.interp(t, (0, .08, .3, .65, 1), (.45, .85, 1, .72, .10)); L.append(lock(H, p + n * .015 * j, n, w, b['th'] * np.interp(t, (0, .1, .6, 1), (.5, 1, .8, .2)), 3 * j + s, 7, .12))
    return joinl(L)
def cornea(H, look=(0, 0)):
    """the clear dome in front of the iris: a thin bulging shell round the eyeball"""
    th, ph = np.meshgrid(np.linspace(0, 1.25, 40), np.linspace(0, math.tau, 72, endpoint=False), indexing='ij'); n = np.stack([np.sin(th) * np.cos(ph), -np.cos(th), np.sin(th) * np.sin(ph)], -1).reshape(-1, 3); a = np.arccos(np.clip(-n[:, 1], -1, 1)); i, j = np.meshgrid(np.arange(39), np.arange(72), indexing='ij'); q = np.stack([i * 72 + j, (i + 1) * 72 + j, (i + 1) * 72 + (j + 1) % 72, i * 72 + (j + 1) % 72], -1).reshape(-1, 4); f = 1.004 + .085 * S01((.62 - a) / .5); out = []
    for (C, R), s in zip(H.ey, (1, -1)): Rm = np.array(Matrix.Rotation(look[0] + s * .02, 3, 'Z') @ Matrix.Rotation(-look[1], 3, 'X'), F); out.append(((n * f[:, None]) @ Rm.T * R * .965 + C, q))
    return out
def tears(H):
    """the wet line where the lower lid meets the eye"""
    out = []
    for (C, R), s in zip(H.ey, (1, -1)):
        d = H.w - C; r = np.linalg.norm(d, axis=1) / R; n = d / (r * R)[:, None]; lo = (r < 1.12) & (n[:, 1] < -.15) & (n[:, 2] < .02); fi = np.arctan2(n[:, 0] * s, -n[:, 1]); P = []
        for a in np.linspace(-.82, .95, 26):
            k = np.where(lo & (np.abs(fi - a) < .06))[0]
            if len(k): j = k[np.argmax(n[k, 2])]; P.append(C + n[j] * R * 1.0)
        if len(P) > 6: P = np.array(P); [P.__setitem__(slice(1, -1), .5 * P[1:-1] + .25 * (P[:-2] + P[2:])) for _ in range(3)]; w = np.interp(np.linspace(0, 1, len(P)), (0, .15, .85, 1), (.2, 1, 1, .2)); out.append(tube(P, .00042 * w, .00042 * w, m=8))
    return out
def stubble(H, H1, n=21000, seed=9):
    """a short beard: jaw, chin, lip and cheeks up to a clean line, thinner at its edge"""
    r = np.random.default_rng(seed); u = H.u; x, y, z = np.abs(u[:, 0]), u[:, 1], u[:, 2]; line = np.interp(x, (0, .55, .95, 1.4, 1.9, 2.3), (-1.45, -1.55, -1.95, -1.98, -1.55, -.9)); f = np.minimum(line - z, z + 3.95 + .5 * S01((y - .6) / 1.2)); f = np.minimum(f, (2.05 - y) * .8); lip = SF @ np.maximum(mask('mouth/mouth-upperlip-volume-incr'), mask('mouth/mouth-lowerlip-volume-incr')); f = np.where((lip > .14) & (x < 1.0), -1, f); f = np.where((x < .95) & (z < -1.7) & (z > -2.9) & (y > -.35), -1, f); f = np.where(H.n[:, 1] > .75, -1, f)
    p, e = scatter(H, f, n, r); k = r.random(len(p)) < (.12 + .88 * S01(e / .55)) * (1 - .45 * ((p[:, 2] > -2.0) & (np.abs(p[:, 0]) > .9))); p = p[k]; d, i = cKDTree(H.u).query(p, k=4); w = 1 / (d + .005); w /= w.sum(1)[:, None]; p1 = (H1.u[i] * w[..., None]).sum(1); nn = nrm((H1.n[i] * w[..., None]).sum(1)); t = nrm(np.stack([p[:, 0] * .15, .15 + 0 * p[:, 1], -np.ones(len(p))], 1) + r.normal(0, .28, (len(p), 3))); t = nrm(t - nn * (t * nn).sum(1)[:, None]); L = r.uniform(.028, .062, len(p))[:, None, None]; q = np.linspace(0, 1, 3)[None, :, None]; return (p1[:, None] + (nn[:, None] * (.62 * q) + t[:, None] * q * .75) * L).astype(F)
def brow_hairs(H, c, H1=None):
    """an eyebrow of real hairs: low and soft at the nose, denser in the middle, a thin tail"""
    r = np.random.default_rng(5); L = []; f = H.P[:, 1] < 1; T = cKDTree(H.P[f][:, [0, 2]]); b = dict(dict(z0=.62, z1=.80, z2=.62, w=.115, x0=.48, x1=1.74, n=420), **c.get('brow', {})); T1 = cKDTree(H.u)
    for s in (1, -1):
        for i in range(b['n']):
            t = r.random() ** .9; w = b['w'] * np.interp(t, (0, .12, .45, .75, 1), (.75, 1, .95, .6, .22)); o = r.uniform(-1, 1); x = b['x0'] + (b['x1'] - b['x0']) * t; zc = lambda q: np.interp(q, (0, .25, .62, 1), (b['z0'], b['z0'] + .6 * (b['z1'] - b['z0']), b['z1'], b['z2'])); an = np.interp(t, (0, .15, .5, 1), (1.25, .75, .25, -.18)) - .30 * o; ln = np.interp(t, (0, .3, 1), (.17, .25, .20)) * r.uniform(.7, 1.1); q = np.linspace(0, 1, 6)
            X = x + np.cos(an) * ln * q; Y = zc(t) + o * w + (np.sin(an) * q - .22 * q * q) * ln; _, ii = T.query(np.stack([s * X, Y], 1), k=8); p = H.P[f][ii].mean(1); p[:, 0], p[:, 2] = s * X, Y; n = nrm(H.N[f][ii].mean(1)); p = p + n * (.004 + .035 * np.sin(q * 2.2)[:, None])
            if H1 is not None: _, i1 = T1.query(p[2:3], k=12); p = p + (H1.u[i1[0]] - H.u[i1[0]]).mean(0) * A(1, 1, 1.25)
            L.append(p)
    return np.array(L, F)
def lashes(H0, H1, c):
    """eyelashes on the edge of the upper lid (found when the eye is open), carried by the lid when it moves"""
    r = np.random.default_rng(8); L = []
    for (C, R), s in zip(H0.ey, (1, -1)):
        q = H0.w - C; d = np.linalg.norm(q, axis=1) / R; n = q / (d * R)[:, None]; up = (d < 1.25) & (n[:, 1] < -.15) & (n[:, 2] > -.05); fi = np.arctan2(n[:, 0] * s, -n[:, 1])
        for a in r.uniform(-.95, 1.10, 95):
            k = np.where(up & (np.abs(fi - a) < .06))[0]
            if len(k) == 0: continue
            j = k[np.argmin(n[k, 2])]; o = H1.u[j]; dr = nrm(A(s * (math.sin(a) * .9 + .15) + r.normal(0, .08), -math.cos(a) * 1.0, .10)); ln = (.13 + .06 * S01((a + .3) / 1.0)) * r.uniform(.7, 1.1); t = np.linspace(0, 1, 6)[:, None]; L.append(o + dr * ln * t + A(0, 0, 1) * ln * .75 * t * t)
    return np.array(L, F)
def cap(H, c, flow=(0, .60, -.80), thick=.17):
    """short hair on the sides and back: the scalp itself, a little thicker, combed"""
    if c.get('cut'):
        h = haircut(H, *c['cut']) - .03; ok = (h > 0) & ~H.pin; f = QF[ok[QF].all(1)]; k, g = np.unique(f, return_inverse=True); g = g.reshape(f.shape); u, n, h = H.u[k], H.n[k], h[k]; fl = A(*flow); pr = np.cross(fl, A(1, 0, 0)); ac = u @ pr + .05 * np.sin(u @ fl * 5); t = .12 * S01(h / .35 + .05) * (.55 + .45 * S01((u[:, 2] + 1.5) / 2.5)); return u + n * t[:, None], g, np.stack([ac * 3, u @ fl * .5, 0 * ac], 1)
    h = hairline(H.u, *c.get('hl', (0, 0))) - .06; e = H.ears(H.u) & (np.abs(H.u[:, 0]) > 2.62) & (H.u[:, 2] < 1.25); ok = (h > 0) & ~e; f = QF[ok[QF].all(1)]; k, g = np.unique(f, return_inverse=True); g = g.reshape(f.shape); u, n = H.u[k], H.n[k]; h = h[k]; fl = A(*flow); fade = .35 + .65 * S01((u[:, 2] + .6) / 2.0); pr = np.cross(fl, A(1, 0, 0)); ac = u @ pr + .06 * np.sin(u @ fl * 5)
    t = thick * S01(h / .45 + .08) * fade; v = u + n * (t * (1 + .16 * np.sin(ac * 34) + .10 * np.sin(ac * 71 + 1)))[:, None]; return v, g, np.stack([ac * 3, u @ fl * .5, 0 * ac], 1)
# ------------------------------------------------------------------ clothes, cut from the body
S1, Q1 = net(FB, 1); W1 = (S1 @ WT).tocsr(); WF = (SF @ WT).tocsr(); L1 = lap(Q1, S1.shape[0])
def loops(f):
    e = np.concatenate([f[:, [i, (i + 1) % 4]] for i in range(4)]); s = np.sort(e, 1); u, i, c = np.unique(s, axis=0, return_index=True, return_counts=True); e = e[i[c == 1]]; nx = dict(map(tuple, e)); out = []
    while nx:
        a, b = nx.popitem(); L = [a]
        while b in nx: L.append(b); b = nx.pop(b)
        out.append(np.array(L))
    return sorted(out, key=len, reverse=True)
def cut(v, field, gap, loose=30, step=.5, hang=None):
    """a piece of cloth over the part of the body v (base points) where field(points)>0. gap(points): how far it stands off. returns points, quads, weights"""
    b = S1 @ v; n = normals(b, Q1); g = field(b); f = Q1[(g[Q1] > 0).sum(1) >= 2]; k, q = np.unique(f, return_inverse=True); q = q.reshape(f.shape); p = b[k].copy(); 
    lp = loops(q); 
    for l in lp:
        for _ in range(6):                                                               # the edge slides along the skin to the line of the cut
            x = p[l]; f0 = field(x); G = np.stack([(field(x + d) - field(x - d)) / .004 for d in np.eye(3, dtype=F) * .002], 1); p[l] = x - G * (f0 / np.maximum((G * G).sum(1), .05))[:, None] * .8
        for _ in range(3): p[l] = .5 * p[l] + .25 * (np.roll(p[l], 1, 0) + np.roll(p[l], -1, 0))
    nn = n[k]; T = cKDTree(b); gp = gap(b[k]); v_ = p + nn * gp[:, None]; L = lap(q, len(k)); bd = np.zeros(len(k), bool); [bd.__setitem__(l, True) for l in lp]; base = v_.copy()
    for i in range(loose):
        x = v_ + (L @ v_ - v_) * step; x[bd] = v_[bd]
        if hang is not None: x = x + hang(b[k])
        d, j = T.query(x); s = ((x - b[j]) * n[j]).sum(1); x = x + n[j] * np.maximum(gp - s, 0)[:, None] * .9; x[bd] = base[bd]; v_ = x
    return v_.astype(F), q, W1[k], lp
def arm_t(v, s):
    """how far along the arm (0 shoulder, 1 elbow, 2 wrist) a point is, for side s"""
    a, b, c = (joint(v, f'{n}.{s}') for n in ('upperarm01', 'lowerarm01', 'wrist')); 
    def f(p): d1, d2 = b - a, c - b; t1 = ((p - a) @ d1) / (d1 @ d1); t2 = ((p - b) @ d2) / (d2 @ d2); return np.where(t1 < 1, t1, 1 + np.maximum(t2, 0))
    return f, a, b, c
def tee(v, sleeve=.62, neck=0., hem=-.075, gap=.010, belly=.012):
    """field and gap of a shirt"""
    fl, sl, el, _ = arm_t(v, 'L'); fr, sr, er, _ = arm_t(v, 'R'); nk = joint(v, 'neck01'); pz = joint(v, 'pelvis.L')[2]; W = float(sl[0])
    def field(p):
        x, y, z = p.T; col = (nk[2] + .012 - neck) + .52 * (y - nk[1]) - z + .6 * np.maximum(0, np.abs(x) - .03); arm = np.where(x > 0, fl(p), fr(p)); out = S01((np.abs(x) - W * .85) / .02); s = (sleeve - arm) * .28; return np.minimum(np.minimum(col, z - (pz + hem)), np.where(np.abs(x) > W * .9, s, 1))
    def gp(p): x, y, z = p.T; arm = np.where(x > 0, fl(p), fr(p)); low = S01((sl[2] - .16 - z) / .25) * (np.abs(x) < W * 1.15); return gap + belly * low + .014 * S01(arm / sleeve) * (np.abs(x) > W * .9)
    return field, gp
def trousers(v, rise=.055, leg=.035, wide=.012):
    pz = joint(v, 'pelvis.L')[2]; az = joint(v, 'foot.L')[2]; kz = joint(v, 'lowerleg01.L')[2]
    def field(p): x, y, z = p.T; return np.minimum(np.minimum(pz + rise - z, z - (az - .045 + leg)), .30 - np.abs(x))
    def gp(p): z = p[:, 2]; return .007 + wide * S01((pz - z) / .25) + .010 * S01((kz + .05 - z) / .30)
    return field, gp
def tailor(v, p, q, lp, cms, crotch, knee):
    """gives each leg of the trousers p its own girth (cm at the thigh, the knee and the hem), a straight line between them, never tighter than the leg itself"""
    p = p.copy(); b = S1 @ v; top = crotch + .06; hem = p[:, 2].min(); L = lap(q, len(p))
    for sg in (1, -1):
        k = np.where((p[:, 0] * sg > .002) & (p[:, 2] < top))[0]; lb = b[(b[:, 0] * sg > .002) & (b[:, 2] < crotch) & (np.abs(b[:, 0]) < .3)]; zz = np.linspace(.10, crotch, 24); ax = []; 
        for z in zz: m = lb[np.abs(lb[:, 2] - z) < .02]; ax.append((m[:, :2].min(0) + m[:, :2].max(0)) / 2)
        ax = np.array(ax); ax[:4] = ax[4] + (ax[4] - ax[9]) / 5 * np.arange(4, 0, -1)[:, None] * .6; c = np.stack([np.interp(p[k, 2], zz, ax[:, i]) for i in (0, 1)], 1); d = p[k, :2] - c; r = np.linalg.norm(d, axis=1); u = d / r[:, None]; g = np.interp(p[k, 2], (hem, knee, crotch), (cms[2], cms[1], cms[0])) / 100 / math.tau
        an = np.arctan2(u[:, 1], u[:, 0]); ell = g * (1 + .07 * np.cos(2 * (an - math.pi / 2))); tr = cKDTree(np.c_[lb[:, :2] * 1.0, lb[:, 2]]); _, i = tr.query(p[k]); rb = np.linalg.norm(lb[i][:, :2] - c, axis=1) + .004; rb = np.where(p[k, 2] < .13, 0, rb); w = S01((top - p[k, 2]) / .10); rn = np.maximum(ell, rb); p[k, :2] = c + u * (r * (1 - w) + rn * w)[:, None]
    for _ in range(6): x = p + (L @ p - p) * .5; bd = np.zeros(len(p), bool); [bd.__setitem__(l, True) for l in lp]; p[~bd] = x[~bd]
    return p.astype(F)
def leg_map(v, p, crotch):
    """for the seams: (forward of the leg's middle, outwards from it, height above the hem) for every point of the trousers, metres"""
    b = S1 @ v; out = np.zeros((len(p), 3), F); hem = p[:, 2].min()
    for sg in (1, -1):
        k = p[:, 0] * sg > 0; lb = b[(b[:, 0] * sg > .002) & (b[:, 2] < crotch) & (np.abs(b[:, 0]) < .3)]; zz = np.linspace(.12, crotch, 20); ax = np.array([(lambda m: (m[:, :2].min(0) + m[:, :2].max(0)) / 2)(lb[np.abs(lb[:, 2] - z) < .02]) for z in zz]); c = np.stack([np.interp(p[k, 2], zz, ax[:, i]) for i in (0, 1)], 1); out[k] = np.stack([p[k, 1] - c[:, 1], (p[k, 0] - c[:, 0]) * sg, p[k, 2] - hem], 1)
    return out
def denim(name, color, worn=.5, thread=(196, 134, 70), stitched=True):
    """twill with flat seams, a turned hem, dashed stitches and wear on the thighs. reads the attribute 'leg' of leg_map"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .88; b.inputs['Specular IOR Level'].default_value = .2; b.inputs['Sheen Weight'].default_value = .18; at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'leg'; se = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(at.outputs['Vector'], se.inputs[0]); X, Y, H = se.outputs
    def M(op, a, b_=0., c=0.):
        n = nt.nodes.new('ShaderNodeMath'); n.operation = op
        for i, q in enumerate((a, b_, c)): nt.links.new(q, n.inputs[i]) if hasattr(q, 'links') else n.inputs[i].__setattr__('default_value', q)
        return n.outputs[0]
    band = lambda d, w: M('SUBTRACT', 1., M('MINIMUM', M('DIVIDE', M('ABSOLUTE', d), w), 1.)); mul = lambda a, c: M('MULTIPLY', a, c); mx = lambda a, c: M('MAXIMUM', a, c)
    seam = band(X, .0022); dash = M('GREATER_THAN', M('FRACT', mul(H, 260.)), .32); st = mul(mx(M('LESS_THAN', M('ABSOLUTE', M('SUBTRACT', X, .0050)), .0006), M('LESS_THAN', M('ABSOLUTE', M('SUBTRACT', X, .0085)), .0006)), mul(dash, M('GREATER_THAN', Y, 0.))); hemd = M('GREATER_THAN', M('FRACT', mul(M('ADD', X, Y), 230.)), .32); hs = mul(M('LESS_THAN', M('ABSOLUTE', M('SUBTRACT', H, .0145)), .0007), hemd); hl = band(M('SUBTRACT', H, .0165), .002); stitch = mx(st, hs) if stitched else M('MULTIPLY', H, 0.)
    r = nt.nodes.new('ShaderNodeAttribute'); r.attribute_name = 'rest'; n1 = nt.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 9; n1.inputs['Detail'].default_value = 6; nt.links.new(r.outputs['Vector'], n1.inputs['Vector']); w = nt.nodes.new('ShaderNodeTexWave'); w.wave_type = 'BANDS'; w.bands_direction = 'DIAGONAL'; w.inputs['Scale'].default_value = 420; w.inputs['Distortion'].default_value = 1.2; nt.links.new(r.outputs['Vector'], w.inputs['Vector'])
    front = M('SMOOTHSTEP' if 0 else 'MAXIMUM', mul(X, -14.), 0.); hi = M('SUBTRACT', 1., M('MINIMUM', M('DIVIDE', M('ABSOLUTE', M('SUBTRACT', H, .58)), .26), 1.)); wear = M('MINIMUM', M('ADD', mul(mul(front, hi), worn * 1.3), mul(M('SUBTRACT', n1.outputs[0], .42), worn * .5)), .8); wear = M('MAXIMUM', wear, 0.)
    def mix(f, a, c):
        n = nt.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; nt.links.new(f, n.inputs[0])
        for i, q in ((6, a), (7, c)): nt.links.new(q, n.inputs[i]) if hasattr(q, 'links') else n.inputs[i].__setattr__('default_value', (*lin(q).tolist(), 1))
        return n.outputs[2]
    light = tuple(int(c + (205 - c) * .42) for c in color); dark = tuple(int(c * .52) for c in color); c1 = mix(wear, color, light); c1 = mix(mul(w.outputs[0], .07), c1, light); c1 = mix(mul(mx(seam, hl), .8), c1, dark); c1 = mix(stitch, c1, thread); nt.links.new(c1, b.inputs['Base Color'])
    h = M('ADD', M('ADD', mul(w.outputs[0], .04), mul(mx(seam, hl), -1.)), mul(stitch, .5)); p = nt.nodes.new('ShaderNodeBump'); p.inputs['Strength'].default_value = .7; p.inputs['Distance'].default_value = .0012; nt.links.new(h, p.inputs['Height']); nt.links.new(p.outputs[0], b.inputs['Normal']); return m
def rim(v, q, loop, out=.0035, w=.0085, th=.0032, W=None):
    """a sewn band along an open edge"""
    P = v[loop].astype(float); k = len(P); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[P, P[:1]], axis=0), axis=1))]; ev = np.linspace(0, d[-1], 256, endpoint=False); P = np.stack([np.interp(ev, d, np.r_[P[:, i], P[:1, i]]) for i in range(3)], 1); fq = np.fft.rfft(P, axis=0); fq *= np.exp(-(np.arange(len(fq)) / 16.) ** 4)[:, None]; P = np.fft.irfft(fq, 256, axis=0).astype(F); near = cKDTree(v[loop]).query(P)[1]; loop = loop[near]; k = 256
    n = normals(v, q)[loop]
    for _ in range(12): n = nrm(n + np.roll(n, 1, 0) + np.roll(n, -1, 0))
    t = nrm(np.roll(P, -1, 0) - np.roll(P, 1, 0)); b = np.cross(t, n); a = np.linspace(0, math.tau, 14, endpoint=False); vv = P[:, None] + n[:, None] * (np.sin(a) * th + out * 0)[None, :, None] + b[:, None] * (np.cos(a) * w)[None, :, None]
    i, j = np.meshgrid(np.arange(k), np.arange(14), indexing='ij'); f = np.stack([i * 14 + j, i * 14 + (j + 1) % 14, (i + 1) % k * 14 + (j + 1) % 14, (i + 1) % k * 14 + j], -1).reshape(-1, 4); return vv.reshape(-1, 3), f, np.repeat(loop, 14)
def lapels(v0, q, loop, low, notch):
    """the collar and lapels of a coat, folded back over its front. on the coat at rest: returns (for every point: 6 coat points and their weights, how high it stands), quads. low, notch: heights in metres"""
    P = v0[loop].astype(float); n = normals(v0, q)[loop]; k = len(P)
    for _ in range(14): P = .5 * P + .25 * (np.roll(P, 1, 0) + np.roll(P, -1, 0)); n = nrm(n + np.roll(n, 1, 0) + np.roll(n, -1, 0))
    b = np.cross(nrm(np.roll(P, -1, 0) - np.roll(P, 1, 0)), n)
    for _ in range(20): b = nrm(b + np.roll(b, 1, 0) + np.roll(b, -1, 0))
    c = v0[q].mean(1); T = cKDTree(c); b = b * (1 if T.query(P + b * .03)[0].mean() < T.query(P - b * .03)[0].mean() else -1); up = P[:, 2] > low; i0 = next(i for i in range(k) if up[i] and not up[i - 1]); ii = [(i0 + j) % k for j in range(int(up.sum()))]; P, b = P[ii], b[ii]; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; e = np.linspace(0, d[-1], 220); P, b = (np.stack([np.interp(e, d, x[:, i]) for i in range(3)], 1) for x in (P, b))
    for _ in range(60): P[1:-1] += .5 * (.5 * (P[:-2] + P[2:]) - P[1:-1]); b[1:-1] += .5 * (.5 * (b[:-2] + b[2:]) - b[1:-1])
    b = nrm(b); z = P[:, 2]; fr = P[:, 1] < np.median(P[:, 1]) + .02
    lap_ = .078 * np.clip((z - low) / (notch - low), 0, 1) ** .8; col = np.interp(z, (notch, notch + .012, notch + .05, z.max()), (.050, .054, .050, .046)); w = np.where(z < notch, lap_, col); w = w * (1 - .55 * np.exp(-((z - notch) / .0035) ** 2)); m = 12; t = np.linspace(-.04, 1, m); G = P[:, None] + b[:, None] * (w[:, None] * t[None])[..., None]; dd, ix = cKDTree(v0).query(G.reshape(-1, 3), k=14); W = 1 / (dd + .006) ** 2; W /= W.sum(1)[:, None]; h = np.broadcast_to(np.interp(t, (-.04, .0, .12, .9, 1), (.0, .0045, .0085, .0060, .0035))[None], (220, m)).reshape(-1)
    i, j = np.meshgrid(np.arange(219), np.arange(m - 1), indexing='ij'); return ix, W.astype(F), h.astype(F), np.stack([i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j], -1).reshape(-1, 4)
def finer(v, q, W):
    """one more round of subdivision for a garment, before it is simulated"""
    S, g = cc(q, len(v)); return (S @ v).astype(F), g, (S @ W).tocsr(), loops(g)
import numba as nb
@nb.njit(cache=True, fastmath=True)
def _relax(x, e, r, k, col, cs, w):
    """length constraints, one colour after another (no two edges of a colour share a point)"""
    for c in range(len(cs) - 1):
        for q in range(cs[c], cs[c + 1]):
            i, j = e[q]; dx, dy, dz = x[i, 0] - x[j, 0], x[i, 1] - x[j, 1], x[i, 2] - x[j, 2]; l = math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9; W = w[i] + w[j]
            if W == 0: continue
            d = l - r[q]; s = (k[q] if d > 0 else k[q] * col[q]) * d / l / W; a, b = s * w[i], s * w[j]; x[i, 0] -= dx * a; x[i, 1] -= dy * a; x[i, 2] -= dz * a; x[j, 0] += dx * b; x[j, 1] += dy * b; x[j, 2] += dz * b
@nb.njit(cache=True, fastmath=True, parallel=True)
def _touch(x, p, bv, bn, near, nbr, gap, fr, w):
    """keeps the cloth outside the body: near[i] is the closest body point, followed along the net from step to step; fr: friction"""
    for i in nb.prange(len(x)):
        j = near[i]
        for _ in range(4):
            best = ((x[i] - bv[j]) ** 2).sum(); m = j
            for h in nbr[j]:
                if h >= 0:
                    d = ((x[i] - bv[h]) ** 2).sum()
                    if d < best: best = d; m = h
            if m == j: break
            j = m
        near[i] = j
        if w[i] == 0: continue
        s = (x[i, 0] - bv[j, 0]) * bn[j, 0] + (x[i, 1] - bv[j, 1]) * bn[j, 1] + (x[i, 2] - bv[j, 2]) * bn[j, 2]
        if s < gap[i]:
            q = gap[i] - s
            for a in range(3): x[i, a] += bn[j, a] * q
            for a in range(3): x[i, a] += (p[i, a] - x[i, a]) * fr * min(1., q * 400)
def _colours(e, n):
    """edges sorted into groups that share no point"""
    used = np.zeros((n, 64), bool); c = np.zeros(len(e), np.int64)
    @nb.njit
    def go(e, used, c):
        for q in range(len(e)):
            i, j = e[q]; k = 0
            while used[i, k] or used[j, k]: k += 1
            used[i, k] = used[j, k] = True; c[q] = k
    go(e, used, c); o = np.argsort(c, kind='stable'); return o, np.r_[0, np.cumsum(np.bincount(c))]
class Cloth:
    """a garment as a net of threads: they do not stretch, they fold easily, they rub on the skin and hang by gravity"""
    def __init__(s, v, q, W, bv, bq, loose=.03, bend=.10, gap=.004, pin=None, slack=.03, across=.0):
        s.slack = np.broadcast_to(np.asarray(slack, float), (len(v),)); s.v, s.q, s.W = v, q, W; E = np.unique(np.sort(np.concatenate([q[:, [i, (i + 1) % 4]] for i in range(4)]), 1), axis=0); D = np.concatenate([q[:, [0, 2]], q[:, [1, 3]]]); n = len(v)
        a = sp.csr_matrix((np.ones(len(E) * 2), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), (n, n)); b = sp.triu(a @ a, 1).tocoo(); far = np.stack([b.row, b.col], 1); far = far[b.data == 1]                                     # two threads on, straight: resistance to folding
        e = np.concatenate([E, D, far]).astype(np.int64); r = np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1); ed = np.zeros(n); [ed.__setitem__(l, 1) for l in loops(q)]; La = lap(q, n); ed = np.maximum(ed, 3 * (La @ ed)); ed = np.clip(np.maximum(ed, 2 * (La @ ed)), 0, 1); lo = loose * (1 - ed); hz = 1 - across * np.abs(v[e[:, 0], 2] - v[e[:, 1], 2]) / (r + 1e-9); r *= 1 + hz * (lo[e[:, 0]] + lo[e[:, 1]]) / 2; k = np.r_[np.full(len(E), 1.), np.full(len(D), .35), np.full(len(far), bend)]; cl = np.r_[np.full(len(E), .9), np.full(len(D), .6), np.full(len(far), 1.)]
        o, s.cs = _colours(e, n); s.e, s.r, s.k, s.col = e[o], r[o].astype(np.float64), k[o], cl[o]; s.w = np.ones(n) if pin is None else 1 - np.asarray(pin, float); s.w[s.w < .02] = 0
        s.near = cKDTree(bv).query(v)[1].astype(np.int64); L = lap(bq, len(bv)).tocsr(); mx = 8; s.nbr = np.full((len(bv), mx), -1, np.int64); 
        for i in range(len(bv)): c = L.indices[L.indptr[i]:L.indptr[i + 1]][:mx]; s.nbr[i, :len(c)] = c
        d = ((v - bv[s.near]) * normals(bv, bq)[s.near]).sum(1); s.gap = np.minimum(gap, np.maximum(d * .8, .0015)); s.bq = bq; s.x = s.y = None; s.more = []
    def also(s, p, q, near_z):
        """another body the cloth rests on (a shoe): points at rest and quads. only cloth below near_z looks at it"""
        L = lap(q, len(p)).tocsr(); nbr = np.full((len(p), 8), -1, np.int64)
        for i in range(len(p)): c = L.indices[L.indptr[i]:L.indptr[i + 1]][:8]; nbr[i, :len(c)] = c
        k = np.where(s.v[:, 2] < near_z)[0]; s.more.append(dict(q=q, nbr=nbr, k=k, near=cKDTree(p).query(s.v[k])[1].astype(np.int64)))
    def step(s, bv, target, dt=1 / 48, sub=4, it=12, g=5., damp=.10, follow=.0, more=()):
        """one moment: the body is now bv, target is where the garment would be if it were painted on (only pinned points use it)"""
        bn = normals(bv, s.bq).astype(np.float64); bv = bv.astype(np.float64)
        target = target.astype(np.float64)
        if s.x is None: s.x = target.copy(); s.y = s.x.copy(); s.b0 = bv; s.t0 = target
        for q in range(sub):
            tg = s.t0 + (target - s.t0) * (q + 1) / sub
            B = s.b0 + (bv - s.b0) * (q + 1) / sub; h = dt / sub; vel = (s.x - s.y) * (1 - damp); vm = np.linalg.norm(vel, axis=1, keepdims=True); vel *= np.minimum(1, .010 / (vm + 1e-9)); p = s.x.copy(); x = s.x + vel; x[:, 2] -= g * h * h; pin = s.w == 0; x[pin] = tg[pin]
            for _ in range(it):
                _relax(x, s.e, s.r, s.k, s.col, s.cs, s.w); d = x - tg; l = np.linalg.norm(d, axis=1); x = tg + d * np.minimum(1, s.slack / (l + 1e-9))[:, None]; _touch(x, p, B, bn, s.near, s.nbr, s.gap, .35, s.w)
                for M_, mv in zip(s.more, more):
                    k_ = M_['k']; xk, pk = x[k_], p[k_]; _touch(xk, pk, mv[0], mv[1], M_['near'], M_['nbr'], np.full(len(k_), .0035), .5, s.w[k_]); x[k_] = xk
            s.y = p; s.x = x
        s.b0 = bv; s.t0 = target; return s.x.astype(F)

# ------------------------------------------------------------------ real hair: tens of thousands of strands, combed by a direction field and gathered in clumps
def strands(H, field, style, n=42000, steps=9, clump=.20, seed=4):
    """field: >0 where hair grows (per fine point). style(roots) -> direction, length, lift, looseness for each root. returns points (n, steps, 3) in E"""
    r = np.random.default_rng(seed); ok = field > 0; f = QF[ok[QF].all(1)]; a = np.linalg.norm(np.cross(H.u[f[:, 2]] - H.u[f[:, 0]], H.u[f[:, 3]] - H.u[f[:, 1]]), axis=1); i = r.choice(len(f), n, p=a / a.sum()); x, y = r.random((2, n, 1)); g = f[i]; root = (H.u[g[:, 0]] * (1 - x) + H.u[g[:, 1]] * x) * (1 - y) + (H.u[g[:, 3]] * (1 - x) + H.u[g[:, 2]] * x) * y; edge = (field[g].mean(1))
    keep = r.random(n) < S01(edge / .16 + .12); root, edge = root[keep], edge[keep]; T = cKDTree(root); left = np.ones(len(root), bool); cen = []
    for j in r.permutation(len(root)):
        if left[j]: cen.append(j); left[T.query_ball_point(root[j], clump * r.uniform(.6, 1.3))] = False
    cen = np.array(cen); own = cKDTree(root[cen]).query(root)[1]
    def walk(p, d, L, lift, bend):
        c, nn = H.snap(p); out = []; d = nrm(d)
        for q in range(steps):
            s_ = q / (steps - 1); out.append(c + nn * (lift * np.sin(math.pi * np.minimum(1, s_ * .86 + .03)) ** .9 * (1 - .2 * s_) + .015)[:, None]); t = nrm(d - nn * (d * nn).sum(1)[:, None]); t = nrm(t + np.cross(nn, t) * (bend * s_)[:, None]); d = t; c, nn = H.snap(c + t * (L / (steps - 1))[:, None])
        return np.stack(out, 1)
    d, L, lift, lo = style(root[cen]); m = len(cen); d = d + r.normal(0, .13, (m, 3)); G = walk(root[cen], d, L * r.uniform(.85, 1.12, m), lift * r.uniform(.8, 1.2, m), r.normal(0, .16, m)); d, L, lift, lo = style(root); k = len(root); S = walk(root, d + r.normal(0, .07, (k, 3)), L * r.uniform(.78, 1.05, k), lift * r.uniform(.8, 1.12, k), r.normal(0, .10, k))
    q = np.linspace(0, 1, steps)[None, :, None]; pull = .74 * q ** 1.3; off = (root - root[cen][own])[:, None]; S = S * (1 - pull) + (G[own] + off * (1 - .72 * q)) * pull; w = r.normal(0, .012, (k, 1, 3)) * q + .010 * np.sin(q * 7 + r.uniform(0, 6, (k, 1, 1))) * r.normal(0, 1, (k, 1, 3)); return (S + w).astype(F)
def fade_line(H):
    """the sharp line of a barber: straight across, a clean corner at the temple, down to a neat sideburn, close round the ear, a tapered nape"""
    x, y, z = np.abs(H.u[:, 0]), H.u[:, 1], H.u[:, 2]; xs = H.u[:, 0]; top = z - (2.30 + .06 * np.cos(x * 5) * (x < 1.2) + .055 * np.sin(xs * 7.3 + 1) + .035 * np.sin(xs * 17 + .4) + .02 * np.sin(xs * 31) + .10 * np.exp(-((x - 1.35) / .3) ** 2)); side = y - np.interp(z, (-1.0, -.4, .2, .7, 1.05, 1.45, 1.9, 2.3), (1.80, 1.74, 1.58, 1.30, .98, .78, .62, .42)); k = S01((x - 1.52) / .22); a = np.where(y > 1.9, 3., top * (1 - k) + side * k)
    low = z - np.interp(y, (1.6, 2.1, 2.2, 3.15, 3.35, 3.8, 4.3, 5.0, 7), (-.72, -.66, .05, .05, -1.05, -1.75, -2.25, -2.45, -2.45)); return np.minimum(np.minimum(a, low), np.where(y > 1.5, (pinna(H) - .07) * 1.2, 9))
def fade_amount(u):
    """how much hair the clippers left: 0 skin, 1 full. grows upwards from the ear and the nape"""
    y, z = u[:, 1], u[:, 2]; return S01((z - np.interp(y, (1.4, 2.4, 3.4, 4.4, 5.2), (-1.35, -.95, -1.15, -2.45, -2.6))) / np.interp(y, (1.4, 3.0, 4.5), (1.7, 1.7, 2.3)))
def top_line(u): return u[:, 2] - np.interp(u[:, 1], (-1, .6, 1.6, 3.0, 4.2, 5.2), (1.6, 1.66, 1.78, 1.92, 1.80, 1.45))
def scatter(H, w, n, r):
    f = QF[w[QF].min(1) > 0]; a = np.linalg.norm(np.cross(H.u[f[:, 2]] - H.u[f[:, 0]], H.u[f[:, 3]] - H.u[f[:, 1]]), axis=1); i = r.choice(len(f), n, p=a / a.sum()); x, y = r.random((2, n, 1)); g = f[i]; return (H.u[g[:, 0]] * (1 - x) + H.u[g[:, 1]] * x) * (1 - y) + (H.u[g[:, 3]] * (1 - x) + H.u[g[:, 2]] * x) * y, w[g].mean(1)
def centres(p, d, r):
    T = cKDTree(p); left = np.ones(len(p), bool); c = []
    for j in r.permutation(len(p)):
        if left[j]: c.append(j); left[T.query_ball_point(p[j], d * r.uniform(.65, 1.35))] = False
    return np.array(c)
def textured(H, seed=6, n_top=46000, n_side=40000, steps=10):
    """a textured fade: clipped sides, a long top that stands up in loose pointed pieces and leans forward and to one side. two sets of strands (n, k, 3) in E"""
    r = np.random.default_rng(seed); L = fade_line(H); tl = top_line(H.u); q = np.linspace(0, 1, steps)
    p, e = scatter(H, np.minimum(L + .02, tl + .10), n_top, r); keep = r.random(len(p)) < S01(e / .22 + .10); p = p[keep]
    def comb(p, big):
        _, n = H.snap(p); x, y, z = p.T; m = len(p); fr = S01((2.2 - y) / 2.4); ed = S01((np.abs(x) - 1.0) / 1.0); cr = S01((y - 3.0) / 1.5); up = nrm(n * .45 + A(0, 0, 1) * (.9 - .35 * cr)[:, None] + A(0, .30, 0) * fr[:, None]); lean = np.stack([.58 - .42 * S01((x + .1) / 1.4), -.72 + .74 * fr + .20 * cr, -.12 * np.ones(m) - .30 * cr], 1); up = nrm(up - np.stack([.20 * S01((x - .6) / 1.0), 0 * x, 0 * x], 1)); ln = (1.12 + .62 * fr) * (1 - .16 * ed) * (1 - .14 * cr); lo_ = 1 - S01(top_line(p) / .75); lo_ = lo_ * S01((y + .2) / .9); ln = ln * (1 - .70 * lo_); up = nrm(up * (1 - .62 * lo_)[:, None] + n * (.30 * lo_)[:, None]); lean = lean * (1 - .5 * lo_)[:, None] + np.stack([0 * x, .30 * lo_, -.40 * lo_], 1)      # where the top meets the clipped side it lies down and gets short, so there is no shelf
        if big: up = nrm(up + r.normal(0, .12, (m, 3))); lean = lean + r.normal(0, .20, (m, 3)); ln = ln * r.uniform(.78, 1.16, m)
        return up, lean, ln
    def shape(p, up, lean, ln, bend): return p[:, None] + (up[:, None] * (q * (1 - .30 * q))[None, :, None] + lean[:, None] * (q ** 1.7)[None, :, None] * bend[:, None, None]) * ln[:, None, None]
    c1 = centres(p, .52, r); G1 = shape(p[c1], *comb(p[c1], True), r.uniform(.9, 1.35, len(c1))); c2 = centres(p, .17, r); o1 = cKDTree(p[c1]).query(p[c2])[1]; k1 = (.80 * q ** .9)[None, :, None]; S2 = shape(p[c2], *comb(p[c2], True), r.uniform(.9, 1.3, len(c2))); of = (p[c2] - p[c1][o1])[:, None]; G2 = S2 * (1 - k1) + (G1[o1] + of * (1 - .72 * q[None, :, None])) * k1
    o2 = cKDTree(p[c2]).query(p)[1]; u_, l_, n_ = comb(p, False); S = shape(p, u_, l_, n_ * r.uniform(.80, 1.05, len(p)), r.uniform(.8, 1.1, len(p))); of = (p - p[c2][o2])[:, None]; k2 = (.88 * q ** .75)[None, :, None]; T = S * (1 - k2) + (G2[o2] + of * (1 - .80 * q[None, :, None] ** 1.4)) * k2; m = len(p); cut_ = r.uniform(.84, 1.0, m); fly = r.random(m) < .035; T = p[:, None] + (T - p[:, None]) * cut_[:, None, None]; T = T + r.normal(0, .010, (m, 1, 3)) * q[None, :, None] + (fly[:, None, None] * r.normal(0, .16, (m, 1, 3))) * (q ** 2)[None, :, None]
    for j in range(1, steps):                                                                                       # nothing goes into the scalp
        d, i = H.T.query(T[:, j]); s_ = ((T[:, j] - H.P[i]) * H.N[i]).sum(1); T[:, j] += H.N[i] * np.maximum(.03 + .02 * j / steps - s_, 0)[:, None]
    p, e = scatter(H, np.minimum(L + .02, -tl + .50), n_side, r); fa = fade_amount(p); keep = r.random(len(p)) < (.42 + .58 * fa) * S01(e / .08 + .35); p, fa = p[keep], fa[keep]; _, n = H.snap(p); bk = S01((p[:, 1] - 3.6) / 1.2); d = np.stack([0 * bk, .55 * (1 - bk), -.85 + 0 * bk], 1) + r.normal(0, .14, (len(p), 3)); d = nrm(d - n * (d * n).sum(1)[:, None]); ln = (.13 + .36 * fa ** 1.2) * (1 - .15 * S01((top_line(p) + .75) / .75)) * r.uniform(.75, 1.15, len(p)); q5 = np.linspace(0, 1, 5)[None, :, None]; B = p[:, None] + (n[:, None] * (.62 * q5 * (1 - .35 * q5)) + d[:, None] * q5 * .85) * ln[:, None, None]
    return T.astype(F), B.astype(F)
def skin_mat(name):
    """pores, fine grain and a shine that is never even: all measured on the skin at rest (metres), so nothing swims when he moves"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; N = nt.nodes.new; K = nt.links.new; c = N('ShaderNodeAttribute'); c.attribute_name = 'Col'; r = N('ShaderNodeAttribute'); r.attribute_name = 'rest'; b.inputs['Specular IOR Level'].default_value = .40; b.inputs['Subsurface Weight'].default_value = .26; b.inputs['Subsurface Radius'].default_value = (1, .34, .18); b.inputs['Subsurface Scale'].default_value = .009
    def noise(sc, det=3): n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = det; K(r.outputs['Vector'], n.inputs['Vector']); return n.outputs[0]
    v = N('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 720; K(r.outputs['Vector'], v.inputs['Vector']); mr = N('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .3; mr.inputs['From Max'].default_value = .7; mr.inputs['To Min'].default_value = .40; mr.inputs['To Max'].default_value = .62; K(noise(70, 5), mr.inputs['Value']); K(mr.outputs[0], b.inputs['Roughness'])
    cv = N('ShaderNodeMapRange'); cv.inputs['From Min'].default_value = .3; cv.inputs['From Max'].default_value = .7; cv.inputs['To Min'].default_value = .93; cv.inputs['To Max'].default_value = 1.06; K(noise(330, 4), cv.inputs['Value']); x = N('ShaderNodeVectorMath'); x.operation = 'SCALE'; K(c.outputs['Color'], x.inputs[0]); K(cv.outputs[0], x.inputs['Scale']); K(x.outputs[0], b.inputs['Base Color']); prev = None
    for h, st, di in ((noise(110), .30, .0009), (v.outputs['Distance'], .32, .00035), (noise(1500), .25, .0002)): p = N('ShaderNodeBump'); p.inputs['Strength'].default_value = st; p.inputs['Distance'].default_value = di; K(h, p.inputs['Height']); prev and K(prev, p.inputs['Normal']); prev = p.outputs[0]
    K(prev, b.inputs['Normal']); return m
def strand_mat(name, c, rough=.34):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; o = nt.nodes['Material Output']; h = nt.nodes.new('ShaderNodeBsdfHairPrincipled'); h.parametrization = 'COLOR'; h.inputs['Color'].default_value = (*lin(c).tolist(), 1); h.inputs['Roughness'].default_value = rough; h.inputs['Radial Roughness'].default_value = .45; h.inputs['Random Roughness'].default_value = .25; h.inputs['Coat'].default_value = .0
    i = nt.nodes.new('ShaderNodeHairInfo'); v = nt.nodes.new('ShaderNodeHueSaturation'); r = nt.nodes.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value = .70; r.inputs['To Max'].default_value = 1.45; v.inputs['Color'].default_value = (*lin(c).tolist(), 1); nt.links.new(i.outputs['Random'], r.inputs['Value']); nt.links.new(r.outputs[0], v.inputs['Value']); nt.links.new(v.outputs[0], h.inputs['Color']); b.inputs['Roughness'].default_value = .34; b.inputs['Specular IOR Level'].default_value = .55; nt.links.new(v.outputs[0], b.inputs['Base Color']); x = nt.nodes.new('ShaderNodeMixShader'); x.inputs[0].default_value = .05; nt.links.new(b.outputs[0], x.inputs[1]); nt.links.new(h.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], o.inputs['Surface']); return m
def mk_hair(name, P, mat_, r0=.00016):
    n, k = P.shape[:2]; c = bpy.data.hair_curves.new(name); c.add_curves([k] * n); c.position_data.foreach_set('vector', P.astype(F).ravel()); a = c.attributes.get('radius') or c.attributes.new('radius', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.tile(r0 * np.interp(np.linspace(0, 1, k), (0, .6, 1), (1, .9, .25)), n).astype(F)); c.materials.append(mat_); o = bpy.data.objects.new(name, c); bpy.context.scene.collection.objects.link(o); return o
# ------------------------------------------------------------------ shoes, built round the person's own foot
def shoe(v, s, c):
    """a low sneaker round foot s: sole, upper, laces. c: colours. [(name, points, quads, colours)] at rest"""
    b = SF @ v; sg = 1 if s == 'L' else -1; k = (b[:, 2] < .10) & (b[:, 0] * sg > 0); p = b[k]; y0, y1 = p[p[:, 2] < .06][:, 1].min(), p[p[:, 2] < .06][:, 1].max(); L = y1 - y0; ya, yb = y0 - .013, y1 + .007; n = 72; t = (1 - np.cos(np.linspace(0, math.pi, n))) / 2; Y = ya + (yb - ya) * t; q = p[p[:, 2] < .05]; tt = np.linspace(.02, .98, 26); lo, hi = [], []
    for a in tt: m = np.abs(q[:, 1] - (y0 + L * a)) < L * .035; lo.append(q[m, 0].min()); hi.append(q[m, 0].max())
    sm = lambda a: np.convolve(np.pad(a, 3, 'edge'), np.array([1, 2, 3, 4, 3, 2, 1]) / 16, 'valid'); lo, hi = sm(np.array(lo)) - .0065, sm(np.array(hi)) + .0065; yt = (Y - y0) / L; l, h = np.interp(yt, tt, lo), np.interp(yt, tt, hi); C = (l + h) / 2; W = (h - l) / 2; end = lambda d, r: np.sqrt(np.clip(1 - (1 - np.clip(d / r, 0, 1)) ** 2, 0, 1)); W = W * end(Y - ya, .050) ** .85 * end(yb - Y, .030) ** .9; T = (Y - ya) / (yb - ya)
    top = np.interp(T, (0, .06, .16, .28, .40, .52, .64, .76, .88, 1), (.030, .046, .054, .061, .073, .088, .098, .098, .092, .080)); ft = np.array([p[(np.abs(p[:, 1] - y) < .008), 2].max() if (np.abs(p[:, 1] - y) < .008).any() else 0 for y in Y]); top = np.where(T < .5, np.maximum(top, sm(ft) + .007), top); lift = .010 * np.clip(1 - T / .22, 0, 1) ** 2; out = []
    def grid(m, closed=True): i, j = np.meshgrid(np.arange(n - 1), np.arange(m if closed else m - 1), indexing='ij'); return np.stack([i * m + j, (i + 1) * m + j, (i + 1) * m + (j + 1) % m, i * m + (j + 1) % m], -1).reshape(-1, 4)
    a = np.linspace(0, math.pi, 41); ca, sa = np.cos(a), np.sin(a); X = C[:, None] + W[:, None] * np.sign(ca) * np.abs(ca) ** np.interp(T, (0, .5, 1), (.78, .92, .80))[:, None]; Zt = .016 + lift[:, None] + (top - .016)[:, None] * np.abs(sa) ** np.interp(T, (0, .35, .6, 1), (.72, .80, .62, .60))[:, None]; up = np.stack([X, np.broadcast_to(Y[:, None], X.shape), Zt], -1)
    U = np.broadcast_to(T[:, None], X.shape); S = np.broadcast_to(np.abs(a - math.pi / 2)[None], X.shape) / (math.pi / 2); base, acc, dark = lin(c['upper']), lin(c['accent']), lin(c['line']); col = np.tile(base, (*X.shape, 1)); ln = lambda d, w: S01(1 - np.abs(d) / w)[..., None]
    stay = (U > .25) & (U < .56) & (S < .30 + .10 * (U - .25)); col = np.where(((U > .27) & (U < .60) & (S < .13))[..., None], base * .86, col); heel = (U > .86) & (S < .9); col = np.where(heel[..., None], acc, col)
    for d, w in ((U - (.235 + .05 * S * S), .006), (np.where((U > .235) & (U < .60), S - (.34 + .12 * (U - .25)), 9), .022), (np.where(S > .33, U - (.60 - .12 * (S - .33)), 9), .016), (U - .86, .005)): col = col * (1 - .42 * ln(d, w)) + dark * .42 * ln(d, w)
    out.append(('upper', up.reshape(-1, 3), grid(41, False), col.reshape(-1, 3)))
    pr = np.array([(0, .0), (.93, .0), (1.0, .004), (1.02, .012), (1.015, .022), (.985, .0265), (.90, .0265), (0, .0265)]); m = len(pr) * 2 - 2; ring = np.concatenate([pr, pr[-2:0:-1] * [-1, 1]]); G = W + .0035 * np.minimum(1, W / .01); sx = C[:, None] + G[:, None] * ring[None, :, 0]; so = np.stack([sx, np.broadcast_to(Y[:, None] + (.0035 * np.sign(T - .5) * np.clip((np.abs(T - .5) - .46) / .04, 0, 1))[:, None], sx.shape), ring[None, :, 1] * (1 + .12 * T[:, None]) + lift[:, None]], -1); sc = np.tile(lin(c['sole']), (n, m, 1)); out.append(('sole', so.reshape(-1, 3), grid(m), sc.reshape(-1, 3)))
    for i, u in enumerate(np.linspace(.30, .55, 6)):                                                                 # laces lie on the upper, crossing the opening
        j = int(np.argmin(np.abs(T - u))); w = .27 + .03 * i / 5; aa = np.linspace(-w, w, 14); cc_ = np.sin(aa); P = np.stack([C[j] + W[j] * np.sign(cc_) * np.abs(cc_) ** .9, Y[j] + .006 * aa / w * (1 if i % 2 else -1), .016 + lift[j] + (top[j] - .016) * np.abs(np.cos(aa)) ** .75 + .0022], 1); a_, f_ = tube(P, .0034, .0016, m=10); out.append(('lace', a_, f_, np.tile(lin(c['lace']), (len(a_), 1))))
    return out
