"""Eyes that hold a close-up (Michael, 1.1.2027): a sunken, concave iris with real fibres, a soft dark rim, a soft pupil, a warm white that goes pink in the corners, a clear cornea, the pink corner of the eye and a window of light in every pupil."""
from human import *
def _grid(th, m): i, j = np.meshgrid(np.arange(len(th) - 1), np.arange(m), indexing='ij'); return np.stack([i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j], -1).reshape(-1, 4)
_B = {}
def _ball(I, rp, iris, seed=3):
    """one eye looking at -y, radius 1: points, quads, colours"""
    k = (I, rp, tuple(iris), seed)
    if k in _B: return _B[k]
    r = np.random.default_rng(seed); th = np.r_[np.linspace(0, I + .10, 120), np.linspace(I + .12, math.pi, 56)]; m = 288; T, P = np.meshgrid(th, np.linspace(0, math.tau, m, endpoint=False), indexing='ij'); a, an = T.ravel(), P.ravel(); n = np.stack([np.sin(a) * np.cos(an), -np.cos(a), np.sin(a) * np.sin(an)], 1); u = np.clip(a / I, 0, 1)
    p = n.copy(); deep = math.cos(I) * (1 - .018) - .075 * (1 - u) ** 1.0; w = S01((I + .012 - a) / .035); p[:, 1] = -(np.cos(a) * (1 - w) + deep * w)                                 # the coloured disc lies behind the clear dome and is a shallow bowl, so it lights up on the side away from the lamp
    fib = lambda ks, tw: np.mean([np.cos(q * (an + tw * r.normal() * u) + r.uniform(0, 6.3)) for q in ks], 0) * len(ks) ** .5
    f1, f2, f3 = fib(r.integers(28, 70, 9), .10), fib(r.integers(70, 140, 9), .05), fib(r.integers(5, 14, 5), .25); wav = .06 * fib(r.integers(4, 11, 4), 0); v = (u - rp) / (1 - rp); col_ = lin(iris); warm = col_ * A(1.55, 1.15, .75) + A(.02, .012, .004); ring = np.exp(-((v - .26 - wav) / .10) ** 2)
    c = col_ * (1.05 + .34 * f1 * (.4 + .6 * v) + .22 * f2 + .16 * f3)[:, None]; c = c * (1 - .55 * ring)[:, None] + warm * (1.35 + .25 * f2)[:, None] * (.55 * ring)[:, None]; c *= (1 - .30 * np.exp(-((v - .42 - wav) / .05) ** 2) * (f3 > .2))[:, None]; c = np.maximum(c, col_ * .25)
    c = c * (1 - .72 * S01((u - .78 + .03 * f1) / .22))[:, None]; pu = S01((rp - u) / .07 + .5)[:, None]; c = c * (1 - pu) + lin((7, 6, 8)) * pu
    s = np.tile(lin((233, 226, 221)), (len(a), 1)); side = np.abs(np.cos(an)) ** 2 * S01((a - .62) / .55); s = s * (1 - .30 * side[:, None]) + lin((214, 140, 128)) * (.30 * side)[:, None]; vein = np.zeros(len(a))
    for _ in range(26): a0 = r.choice([0, math.pi]) + r.normal(0, .42); d = (an - a0 - .10 * np.sin(a * r.uniform(7, 13) + r.uniform(0, 6)) - .04 * np.sin(a * 31 + r.uniform(0, 6)) + math.pi) % math.tau - math.pi; vein = np.maximum(vein, np.exp(-(d * np.sin(a) / .010) ** 2) * S01((a - r.uniform(.72, 1.0)) / .25) * r.uniform(.3, 1))
    s = s * (1 - .20 * vein[:, None]) + lin((190, 70, 62)) * (.20 * vein)[:, None]; k_ = S01((I + .055 - a) / .085)[:, None]; c = s * (1 - k_) + c * k_ if False else np.where((a < I - .03)[:, None], c, s * (1 - k_) + (col_ * .22 + lin((70, 66, 70)) * .25) * k_)
    _B[k] = (p.astype(F), _grid(th, m), np.clip(c, 0, 1).astype(F)); return _B[k]
def turn(look, s): return np.array(Matrix.Rotation(look[0] + s * .02, 3, 'Z') @ Matrix.Rotation(-look[1], 3, 'X'), F)
def eyeballs(H, c, look=(0, 0)):
    p, q, k = _ball(c.get('iris_r', .50), c.get('pupil', .40), c['iris']); return [(p @ turn(look, s).T * R * .965 + C, q, k) for (C, R), s in zip(H.ey, (1, -1))]
def corners(H):
    """the small pink flesh in the inner corner"""
    out = []
    for (C, R), s in zip(H.ey, (1, -1)):
        d = H.w - C; r = np.linalg.norm(d, axis=1) / R; n = d / (r * R)[:, None]; k = (r < 1.12) & (n[:, 1] < -.1) & (np.abs(n[:, 2]) < .35); fi = np.arctan2(n[:, 0] * s, -n[:, 1]); j = np.where(k & (fi < -.5))[0]
        if not len(j): continue
        up = n[:, 2] > np.median(n[j, 2]); best = None
        for a in np.linspace(-1.25, -.55, 24):
            u_, l_ = j[(np.abs(fi[j] - a) < .05) & up[j]], j[(np.abs(fi[j] - a) < .05) & ~up[j]]
            if len(u_) and len(l_): g = n[u_, 2].min() - n[l_, 2].max(); best = (a, (n[u_, 2].min() + n[l_, 2].max()) / 2) if best is None or g > .05 and best[0] < a - .9 else best
        a, z = best if best else (-.95, -.05); a += .10; c_ = A(math.sin(a) * s, -math.cos(a), z); c_ = C + nrm(c_) * R * .955; i = np.linspace(0, math.pi, 12); T, P = np.meshgrid(i, np.linspace(0, math.tau, 20, endpoint=False), indexing='ij'); v = np.stack([np.sin(T) * np.cos(P) * .14, np.sin(T) * np.sin(P) * .10, np.cos(T) * .11], -1).reshape(-1, 3) * R; out.append(((v + c_).astype(F), _grid(i, 20)))
    return out
GL = []                                                                          # the eyes drawn in this frame: (centre, radius, where it looks)
def remember(H, look, h): GL.extend((h[:3, :3] @ C + h[:3, 3], float(R), h[:3, :3] @ turn(look, s) @ A(0, -1, 0)) for (C, R), s in zip(H.ey, (1, -1)))
def glint_mat():
    m = bpy.data.materials.get('glint')
    if m: return m
    m = bpy.data.materials.new('glint'); m.use_nodes = True; nt = m.node_tree; o = nt.nodes['Material Output']; e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, .97, .93, 1); e.inputs[1].default_value = 2.6; t = nt.nodes.new('ShaderNodeBsdfTransparent'); x = nt.nodes.new('ShaderNodeMixShader'); k = nt.nodes.new('ShaderNodeAttribute'); k.attribute_name = 'soft'; nt.links.new(k.outputs['Fac'], x.inputs[0]); nt.links.new(t.outputs[0], x.inputs[1]); nt.links.new(e.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], o.inputs['Surface']); return m
def glints(mk_=None):
    """a soft window above the lens, mirrored in every cornea at the place where a real one would be. call after the camera is set"""
    cm = bpy.context.scene.camera.matrix_world; cp = np.array(cm.translation); rt, up = np.array(cm.col[0][:3]), np.array(cm.col[1][:3])
    for C, R, ax in GL:
        vw = nrm(cp - C)
        if vw @ ax < .15: continue
        for (sx, sz, ha, hb, st) in ((-.52, .40, .12, .145, 1.), (.55, -.60, .07, .05, .12)):
            h = nrm(vw + nrm(vw + rt * sx + up * sz)); g = math.acos(np.clip(h @ ax, -1, 1)); lim = .36 if st == 1 else .40
            if g > lim: h = nrm(ax * math.sin(g - lim) + h * math.sin(lim)) if g < 1.2 else None
            if h is None: continue
            e1 = nrm(np.cross(up, h)); e2 = np.cross(h, e1); N = 15; gx, gz = np.meshgrid(np.linspace(-1, 1, N), np.linspace(-1, 1, N), indexing='ij'); d = h + (gx[..., None] * ha * e1 + gz[..., None] * hb * e2); d = nrm(d.reshape(-1, 3)); al = np.arccos(np.clip(d @ ax, -1, 1)); f = 1.004 + .085 * S01((.62 - al) / .5) + .004; v = C + d * (f * R * .965)[:, None]; sd = (np.abs(gx) ** 4 + np.abs(gz) ** 4).ravel() ** .25; so = S01((1 - sd) / .30) * st; i, j = np.meshgrid(np.arange(N - 1), np.arange(N - 1), indexing='ij'); q = np.stack([i * N + j, (i + 1) * N + j, (i + 1) * N + j + 1, i * N + j + 1], -1).reshape(-1, 4)
            o = mk('glint', v.astype(F), q, glint_mat()); at = o.data.attributes.new('soft', 'FLOAT', 'POINT'); at.data.foreach_set('value', so.astype(F)); o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False
    GL.clear()
