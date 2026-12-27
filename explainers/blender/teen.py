"""The page's presenter, an original character: a cool teenager with a textured fade, sculpted in code. Every soft part (face, hands, clothes) is a distance field turned into one smooth skin for each
pose, so lids, lips and fingers are part of the body and not stuck on. Front is -y, feet on z=0, about 3.2 tall.
python3 explainers/blender/teen.py <out.jpg> <view> [pose] [pct] [samples]"""
import bpy, math, sys, numpy as np
from mathutils import Vector as V, Matrix
from skimage.measure import marching_cubes
F = np.float32; rng = np.random.default_rng(5)
# ------------------------------------------------------------------ distance fields
def A(*v): return np.array(v, F)
def ell(P, c, r): q = P - A(*c); r = A(*(r if hasattr(r, '__len__') else (r,) * 3)); k0 = np.linalg.norm(q / r, axis=-1) + 1e-6; return k0 * (k0 - 1) / (np.linalg.norm(q / (r * r), axis=-1) + 1e-6)
def cap(P, a, b, ra, rb): a, b = A(*a), A(*b); pa, ba = P - a, b - a; h = np.clip((pa @ ba) / (ba @ ba), 0, 1); return np.linalg.norm(pa - h[..., None] * ba, axis=-1) - (ra + (rb - ra) * h)
def smin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
def smax(a, b, k): return -smin(-a, -b, k)
def U(*d, k=.02): r = d[0]; [r := smin(r, x, k) for x in d[1:]]; return r
def tor(P, c, R, r, ax=2): q = P - A(*c); o = [i for i in range(3) if i != ax]; return np.hypot(np.hypot(q[..., o[0]], q[..., o[1]]) - R, q[..., ax]) - r
def S01(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def skin(f, lo, hi, h):
    """the surface of f inside a box, as (verts, faces); f is only worked out near the surface"""
    n = [int(math.ceil((b - a) / h)) + 1 for a, b in zip(lo, hi)]; ax = [np.arange(m, dtype=F) * h + a for m, a in zip(n, lo)]; s = 4; c = np.stack(np.meshgrid(*[a[::s] for a in ax], indexing='ij'), -1); d0 = f(c.reshape(-1, 3)).reshape(c.shape[:3]); D = np.repeat(np.repeat(np.repeat(d0, s, 0), s, 1), s, 2)[:n[0], :n[1], :n[2]].astype(F)
    near = np.abs(D) < s * h * 2.2; idx = np.argwhere(near); P = np.stack([ax[i][idx[:, i]] for i in range(3)], -1); D[near] = f(P); v, t, _, _ = marching_cubes(D, 0, spacing=(h,) * 3); return v + A(*lo), t[:, ::-1]
# ------------------------------------------------------------------ meshes and materials
def lin(c): c = np.asarray(c, F) / 255; return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def mk(name, v, t, mat, col=None, M4=None, smooth=True):
    me = bpy.data.meshes.new(name); v = np.asarray(v, F); t = np.asarray(t, np.int32); k = t.shape[1]
    if M4 is not None: M4 = np.array(M4, F); v = v @ M4[:3, :3].T + M4[:3, 3]
    me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); me.loops.add(t.size); me.loops.foreach_set('vertex_index', t.ravel()); me.polygons.add(len(t)); me.polygons.foreach_set('loop_start', np.arange(len(t), dtype=np.int32) * k)
    if smooth: me.polygons.foreach_set('use_smooth', np.ones(len(t), bool))
    if col is not None: a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([col, np.ones((len(v), 1), F)], 1).astype(F).ravel())
    me.materials.append(mat); me.update(); me.validate(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def mat(name, col=None, rough=.5, sss=0, sheen=0, coat=0, bump=None, spec=.5, metal=0, emit=0, sssr=(1, .35, .2), vary=0, scale=.05):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = spec; b.inputs['Metallic'].default_value = metal
    src = None
    if col is None: a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'Col'; src = a.outputs['Color']
    else: b.inputs['Base Color'].default_value = (*lin(col), 1)
    if vary:
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = vary; n.inputs['Detail'].default_value = 5; r = nt.nodes.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = .3; r.inputs['From Max'].default_value = .7; r.inputs['To Min'].default_value = .78; r.inputs['To Max'].default_value = 1.12; nt.links.new(n.outputs['Fac'], r.inputs['Value']); x = nt.nodes.new('ShaderNodeVectorMath'); x.operation = 'SCALE'
        if src: nt.links.new(src, x.inputs[0])
        else: x.inputs[0].default_value = lin(col)
        nt.links.new(r.outputs[0], x.inputs['Scale']); src = x.outputs[0]
    if src: nt.links.new(src, b.inputs['Base Color'])
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = sssr; b.inputs['Subsurface Scale'].default_value = scale
    if sheen: b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Sheen Roughness'].default_value = .45
    if coat: b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .04
    if emit: b.inputs['Emission Strength'].default_value = emit; b.inputs['Emission Color'].default_value = (1, 1, 1, 1)
    if bump:
        prev = None
        for sc, st, di in bump: n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = 3; p = nt.nodes.new('ShaderNodeBump'); p.inputs['Strength'].default_value = st; p.inputs['Distance'].default_value = di; nt.links.new(n.outputs['Fac'], p.inputs['Height']); prev and nt.links.new(prev.outputs[0], p.inputs['Normal']); prev = p
        nt.links.new(prev.outputs[0], b.inputs['Normal'])
    return m
def mix(k, a, b): k = np.clip(k, 0, 1)[:, None]; return (lin(a) * k + lin(b) * (1 - k)).astype(F)
def soft(d, w=.0045): return S01(.5 - d / (2 * w))                       # 1 inside, 0 outside, with a clean edge
SKIN = (243, 176, 142); BLUSH = (226, 104, 86); HAIR = (52, 33, 27)
JACK = (38, 44, 62); LINE = (246, 120, 48); STRIPE = LINE; PANT = (200, 182, 150)
def materials():
    return dict(skin=mat('skin', None, .5, sss=.55, spec=.3, sheen=.12, bump=[(150, .03, .002)], scale=.075), eye=mat('eye', None, .12, coat=1, spec=.6), glint=mat('glint', (255, 255, 255), .3, emit=3), hair=mat('hair', None, .58, spec=.32, sheen=.25), brow=mat('brow', HAIR, .75), teeth=mat('teeth', None, .22, sss=.25, spec=.45, coat=.35, scale=.02), tongue=mat('tongue', (216, 92, 96), .4, sss=.4),
        frame=mat('frame', (36, 116, 132), .16, coat=1), nylon=mat('nylon', None, .56, spec=.38, sheen=.25, bump=[(9, .22, .02), (30, .12, .008)]), strand=mat('strand', tuple(int(c * 1.05) for c in HAIR), .42, spec=.45), nail=mat('nail', (250, 196, 170), .5, spec=.25), steel=mat('steel', (206, 209, 216), .38, metal=.8), wool=mat('wool', (222, 84, 62), .95, sheen=.9, bump=[(38, .35, .012), (190, .7, .006)], vary=120), fibre=mat('fibre', (243, 116, 90), .9, sheen=.4), sleeve=mat('sleeve', (244, 230, 206), .62, sheen=.35, bump=[(26, .16, .012), (260, .25, .003)]), rib=mat('rib', None, .9, sheen=.6, bump=[(240, .35, .003)]), tee=mat('tee', (250, 248, 244), .85, sheen=.3, bump=[(260, .25, .003)]),
        denim=mat('denim', None, .85, sheen=.35, bump=[(20, .15, .012), (320, .5, .003)], vary=210), shoe=mat('shoe', None, .5, bump=[(200, .12, .002)]), white=mat('white', (248, 246, 240), .45), gold=mat('gold', (250, 190, 60), .8, sheen=.6, bump=[(200, .5, .004)]), snap=mat('snap', (240, 226, 196), .22, metal=.55))
# ------------------------------------------------------------------ the head (its own space: the middle of the skull is 0)
EC = (.162, -.276, .0); ER = (.118, .116, .124); MZ = .318
def surface(f, x, z, y0=-.75, y1=0): 
    lo, hi = y0, y1
    for _ in range(26): m = (lo + hi) / 2; lo, hi = (m, hi) if f(A((x, m, z))[None] if False else np.array([[x, m, z]], F))[0] > 0 else (lo, m)
    return hi
CRAN = lambda P, g=0: ell(P, (0, .05, .15), (.418 + g, .462 + g, .445 + g))
def face0(P):
    Q = P.copy(); Q[..., 0] = np.abs(Q[..., 0]); d = smin(CRAN(P), ell(P, (0, -.065, -.17), (.330, .325, .330)), .20); d = smin(d, ell(Q, (.175, .0, -.285), (.095, .14, .10)), .16)      # skull, face, corners of the jaw
    d = smin(d, ell(P, (0, -.275, -.445), (.105, .095, .080)), .19); d = smin(d, ell(Q, (.215, -.225, -.095), (.115, .115, .080)), .16); return smin(d, ell(Q, (.14, -.325, .140), (.15, .05, .040)), .14)     # chin, cheekbones, the ridge of the brow
def head_fn(e):
    w, o, sm, sk = e.get('w', .13), e.get('open', 0), e.get('smile', .5), e.get('skew', 0); up, lo = e.get('up', (52, 52)), e.get('low', (-46, -46)); puff = e.get('puff', .3 * max(0, sm))
    def cav(P):
        x = P[..., 0] - sk; z = P[..., 2] + MZ + e.get('tilt', 0) * x - sm * .055 * ((x / max(w, .05)) ** 2 - .35); s = 1 + .35 * np.clip(-z / .1, -1, 1) * 0; oo = max(.0085, o)
        if o < .02: k = np.sqrt(1 + (2 * sm * .055 * x / max(w, .05) ** 2) ** 2); return np.maximum(np.hypot(np.maximum(np.abs(x) - w * .93, 0), z / k) - .0075 * np.sqrt(np.clip(1.05 - (x / w) ** 2, .15, 1)), np.abs(P[..., 1] + .39) - .17)
        q = np.stack([x, P[..., 1] + .40, np.where(z > 0, z * (1.0 if o < .02 else 2.1 if sm > 0 else 1.0), z * (1 if sm > 0 or o < .02 else 1.0))], -1); return ell(q, (0, 0, 0), (w, .17, oo))
    def f(P, parts=False):
        Q = P.copy(); Q[..., 0] = np.abs(Q[..., 0]); L_ = P[..., 0] < 0; d = face0(P); d = smin(d, ell(Q, (.215, -.275 , -.15 + .02 * puff), (.10, .075, .075)), .1) if puff else d
        d = smin(d, cap(P, (0, -.375, .03), (0, -.466, -.138), .024, .041), .05); d = smin(d, ell(Q, (.042, -.420, -.152), (.030, .044, .027)), .04); d = smax(d, -ell(Q, (.026, -.445, -.186), (.014, .022, .012)), .012)                                                        # nose
        ear = smax(ell(Q, (.425, .06, -.05), (.052, .092, .135)), -ell(Q, (.468, .015, -.035), (.040, .058, .094)), .022); ear = smin(ear, ell(Q, (.44, .055, -.07), (.018, .026, .042)), .025); d = smin(d, ear, .035)
        d = smin(d, cap(P, (0, .09, -.3), (0, .10, -1.05), .205, .215), .07)
        d = smin(d, cap(P, (-.05 + sk, -.350, -.085 - MZ - o * .8), (.05 + sk, -.350, -.085 - MZ - o * .8), .024, .024), .05)                  # under the lower lip
        q = Q - A(*EC); eb = ell(q, (0, 0, 0), ER); d = smax(d, -(eb - .004), .02); sh = np.maximum(ell(q, (0, 0, 0), tuple(r + .015 for r in ER)), -(eb - .003)); lids = None
        for side in (0, 1):
            m = L_ if side == 0 else ~L_; tu, tl = math.radians(up[side]), math.radians(lo[side]); tilt = q[..., 0] * e.get('slant', 0); su = (q[..., 2] - tilt) * math.cos(tu) + q[..., 1] * math.sin(tu); sl = -(q[..., 2] * math.cos(tl) + q[..., 1] * math.sin(tl)); x = np.minimum(smax(sh, -su, .012), smax(sh, -sl, .012)); lids = np.where(m, x, 9) if lids is None else np.minimum(lids, np.where(m, x, 9))
        d = smin(d, lids, .022); c = cav(P); lip = np.abs(c) - .022; d = smin(d, smax(lip, np.maximum(d - .012, -d - .05), .02), .02) if o > .02 else d; return smax(d, -c, .014)
    f.cav = cav; return f
def teeth(H, e, m):
    w, o, sm, sk = e.get('w', .13), e['open'], e.get('smile', .5), e.get('skew', 0); up = o / 2.1 if sm > 0 else o; bow = lambda x: sm * .055 * (x / max(w, .05)) ** 2; mid = -MZ - sm * .055 * .35 + up; show = min(.036, .2 + o * .42) if o > .06 else o * .5; low = mid - show; Wd = [.036, .031, .029, .027, .025]; xs = []; x = 0
    for q in Wd: c_ = math.cos(math.atan(11 * (x + q * .4))); xs.append(x + q * c_ / 2 + .0002); x += q * c_ + .0004
    T = [(sg * x, q, k) for k, (x, q) in enumerate(zip(xs, Wd)) for sg in (-1, 1)]
    def ft(P):
        d = None
        for x, q, k in T:
            yc = -.350 + 5.5 * x * x; an = -math.atan(11 * x); X = P[..., 0] - sk - x; Y = P[..., 1] - yc; u = X * math.cos(an) - Y * math.sin(an); t = X * math.sin(an) + Y * math.cos(an); zb = low + bow(x) * .75 + (.0035 if k == 1 else .0015 if k else 0); h = .045; z = P[..., 2] - (zb + h); tp = 1 + .10 * np.clip(-z / h, -1, 1); a = np.stack([np.abs(u) / tp - (q / 2 - .009), np.abs(t + .06 * z) - .007, np.abs(z) - (h - .009)], -1); g = np.linalg.norm(np.maximum(a, 0), axis=-1) + np.minimum(a.max(-1), 0) - .009; d = g if d is None else smin(d, g, .0035)
        return smax(d, cv(P) - .012, .006)
    cv = head_fn(e).cav; vv, tt = skin(ft, (sk - .17, -.41, low - .02), (sk + .17, -.2, mid + .1), .0034); k = S01((vv[:, 2] - low) / .05)[:, None] * .5; mk('teeth', vv, tt, m['teeth'], lin((253, 250, 243)) * (1 - k) + lin((246, 222, 204)) * k, H)
def head(H, e, m, res=.0056):
    f = head_fn(e); v, t = skin(f, (-.55, -.56, -.98), (.55, .58, .64), res); g = lambda c, s: np.exp(-(((v - A(*c)) / A(*s)) ** 2).sum(1)); b = .30 * (g((.24, -.30, -.14), (.10, .2, .075)) + g((-.24, -.30, -.14), (.10, .2, .075))) + .14 * g((0, -.36, -.47), (.14, .14, .10)) + .30 * g((0, -.50, -.145), (.06, .07, .05)) + .5 * (g((.45, .06, -.05), (.05, .09, .11)) + g((-.45, .06, -.05), (.05, .09, .11))); b += e.get('red', 0) * (g((.2, -.4, -.05), (.2, .3, .16)) + g((-.2, -.4, -.05), (.2, .3, .16)))
    b = np.clip(b, 0, .9)[:, None]; col = lin(SKIN) * (1 - b) + lin(BLUSH) * b; c = f.cav(v); lp = np.clip(1 - np.abs(c) / .034, 0, 1)[:, None] ** .7 * (v[:, 1:2] < -.31) * .62; col = col * (1 - lp) + lin((206, 104, 92)) * lp; ins = ((c < (.004 if e.get('open', 0) > .02 else .0015)) & (v[:, 1] > -.415 + .03 * 0) & (v[:, 1] > face0(v) * 0 - .402))[:, None]; kk = (S01((-face0(v) - .010) / .022) * S01((.010 - c) / .008) * (v[:, 1] < -.1) * (v[:, 1] > -.6))[:, None] if e.get('open', 0) > .02 else ins; col = col * (1 - kk) + lin((74, 20, 24) if e.get('open', 0) > .02 else (112, 40, 36)) * kk
    fk = (fade(v) * (CRAN(v) < .014))[:, None]; col = col * (1 - fk) + lin(HAIR) * .9 * fk                                            # the shaved sides
    mk('head', v, t, m['skin'], col, H)
    for s in (-1, 1):                                                                                                        # the line of lashes, along the edge of the lid
        u0, l0 = e.get('up', (52, 52))[0 if s < 0 else 1], e.get('low', (-46, -46))[0 if s < 0 else 1]; fi = np.linspace(-1.0, 1.0, 30)
        if u0 < l0 + 12: tu = math.radians(u0); dr = np.stack([np.sin(fi), -np.cos(fi) * math.cos(tu), np.cos(fi) * math.sin(tu)], 1); RR = A(*ER) + .020; pt = dr / np.linalg.norm(dr / RR, axis=1)[:, None] + A(s * EC[0], EC[1], EC[2])
        else:                                                                                                                # where the skin meets the eyeball, looked for from the pupil upwards
            el = np.linspace(math.radians((u0 + l0) / 2), 1.5, 90); FI, EL = np.meshgrid(fi, el, indexing='ij'); dr = np.stack([np.sin(FI) * np.cos(EL), -np.cos(FI) * np.cos(EL), np.sin(EL)], -1); q_ = dr * A(*ER) * 1.012 + A(s * EC[0], EC[1], EC[2]); cov = f(q_.reshape(-1, 3).astype(F)).reshape(FI.shape) < 0; k0 = np.where(cov.any(1), cov.argmax(1), 0); ok = k0 > 1; fi, k0 = fi[ok], k0[ok]
            if len(fi) < 8: continue
            E_ = np.convolve(np.pad(el[k0], 3, 'edge'), np.ones(7) / 7, 'valid'); dr = np.stack([np.sin(fi) * np.cos(E_), -np.cos(fi) * np.cos(E_), np.sin(E_)], 1); pt = dr * (A(*ER) * 1.05 + .004) + A(s * EC[0], EC[1], EC[2]); fi = np.linspace(-1, 1, len(fi))
        rd = .0095 * np.clip(np.cos(fi * 1.45), .05, 1) ** .6 * np.where(fi * s > 0, 1.15, .8); vv, qq, _ = tuft(pt, rd, n=6, groove=0, flat=1); mk('lash', vv, qq, m['brow'], None, H)
    look = e.get('look', (0, 0))                                                                                            # eyes
    th, ph = np.meshgrid(np.linspace(0, math.pi, 72), np.linspace(0, math.tau, 120, endpoint=False), indexing='ij'); n = np.stack([np.sin(th) * np.cos(ph), -np.cos(th), np.sin(th) * np.sin(ph)], -1).reshape(-1, 3).astype(F); i, j = np.meshgrid(np.arange(71), np.arange(120), indexing='ij'); q = np.stack([i * 120 + j, i * 120 + (j + 1) % 120, (i + 1) * 120 + (j + 1) % 120, (i + 1) * 120 + j], -1).reshape(-1, 4)
    for s in (-1, 1):
        yaw, pit = look[0] - s * e.get('cross', -.17), look[1]; R = np.array(Matrix.Rotation(yaw, 3, 'Z') @ Matrix.Rotation(-pit, 3, 'X'), F); a = np.arccos(np.clip(-n[:, 1], -1, 1)); ring = np.arctan2(n[:, 2], n[:, 0]); ir = lin((112, 66, 34)) * (.75 + .5 * S01((a - .2) / .28))[:, None] * (1 + .16 * np.sin(ring * 26) * np.sin(ring * 11 + 1))[:, None] * (1 - .35 * n[:, 2:3] / .45); pu = e.get('pupil', .25)
        c = np.broadcast_to(lin((250, 249, 247)), n.shape).copy(); k = S01((.545 - a) / .03)[:, None]; c = c * (1 - k) + lin((52, 28, 18)) * k; k = S01((.50 - a) / .05)[:, None]; c = c * (1 - k) + ir * k; k = S01((pu + .02 - a) / .03)[:, None]; c = c * (1 - k) + lin((12, 8, 10)) * k; vv = (n @ R.T) * A(*ER) + A(s * EC[0], EC[1], EC[2]); i_ = 0 if s < 0 else 1; shut = e.get('up', (52, 52))[i_] < e.get('low', (-46, -46))[i_] + 5; c = np.broadcast_to(lin(BLUSH) * .8, c.shape) if shut else c; mk('eye', vv, q, m['skin'] if shut else m['eye'], c, H)
        if shut: continue
        for dx, dz, r in ((-.13, .17, .0155), (.13, -.17, .006)): g_ = A(dx, -1, dz); g_ = g_ / np.linalg.norm(g_); g_ = R @ g_; p = g_ * A(*ER) * 1.0 + A(s * EC[0], EC[1], EC[2]); u = (n * A(r, r * .35, r)) + p; mk('glint', u, q, m['glint'], None, H)
    b0, bt = e.get('brow', (0, 0)), e.get('btilt', (0, 0))                                                                       # brows
    for s in (-1, 1):
        i = 0 if s < 0 else 1; pts = []
        for u in np.linspace(0, 1, 9): x = s * (.062 + .195 * u); z = .162 + .05 * b0[i] + .030 * math.sin(math.pi * (u * .62 + .12)) - .035 * u * u + bt[i] * .05 * (1 - 2 * u); pts.append((x, surface(face0, x, z) - .012, z))
        fb = lambda P: U(*[cap(P, pts[k], pts[k + 1], r0, r1) for k, (r0, r1) in enumerate(zip(BR[:-1], BR[1:]))], k=.02); BR = [.012, .018, .020, .0205, .020, .0175, .0145, .010, .005]; pa = np.array(pts); vv, tt = skin(fb, pa.min(0) - .06, pa.max(0) + .06, .006); d_ = np.sin(vv[:, 0] * 260 + vv[:, 2] * 190) * .0011; vv[:, 1] += d_; mk('brow', vv, tt, m['brow'], None, H)
    if e.get('open', 0) > .02:                                                                                                # teeth and tongue
        teeth(H, e, m); w, o = e.get('w', .13), e['open']
        if o > .05: fg = lambda P: ell(P, (e.get('skew', 0), -.27, -.017 - MZ - o * .82), (w * .72, .12, o * .42)); vv, tt = skin(fg, (-.3, -.45, -.62), (.3, -.1, -.28), .007); mk('tongue', vv, tt, m['tongue'], None, H)
# ------------------------------------------------------------------ curls: each one a grooved tuft that winds round its own axis
SCALP = lambda P: ell(P, (0, .045, .145), (.492, .485, .485))
def tuft(path, rad, n=20, groove=.2, flat=1.45, gr=None):
    path = np.asarray(path, F); m = len(path); T = np.gradient(path, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; N = np.zeros_like(T); a = np.cross(T[0], A(.3, .2, .9)); N[0] = a / np.linalg.norm(a)
    for i in range(1, m): x = N[i - 1] - T[i] * (N[i - 1] @ T[i]); N[i] = x / (np.linalg.norm(x) + 1e-9)
    B = np.cross(T, N); k = np.arange(n * 2) * math.pi / n; amp = np.repeat(gr if gr is not None else np.ones(n), 2); big = np.sin(k * 5 + (gr[0] * 9 if gr is not None else 0)) * .5 + np.sin(k * 9 + (gr[1] * 9 if gr is not None else 0)) * .35 if groove else 0 * k; u_ = np.linspace(0, 1, m); fade = S01(np.minimum(u_, 1 - u_) / .3)[:, None]; r = 1 + groove * fade * (np.where(np.arange(n * 2) % 2 == 0, 1, -1) * .5 * amp + big * .9)[None]; tw = np.linspace(0, 1.1, m)[:, None]; an = k[None] + tw; ring = (np.cos(an) * r * flat)[..., None] * N[:, None] + (np.sin(an) * r * .8)[..., None] * B[:, None]; v = path[:, None] + ring * np.asarray(rad, F)[:, None, None]; i, j = np.meshgrid(np.arange(m - 1), np.arange(n * 2), indexing='ij'); q = np.stack([i * n * 2 + j, i * n * 2 + (j + 1) % (n * 2), (i + 1) * n * 2 + (j + 1) % (n * 2), (i + 1) * n * 2 + j], -1).reshape(-1, 4); s = np.tile(np.where(np.arange(n * 2) % 2 == 0, 1.3, .5), m); return v.reshape(-1, 3), q, s
def fade(P):
    """0 to 1: how much short hair grows here. A sharp line at the temple, and a barber's fade up from the ear and the nape"""
    x, y, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]; yf = -.095 - .62 * np.clip(z - .06, 0, .4); z0 = -.12 - .27 * S01((y - .10) / .22); return S01((y - yf) / .022) * S01((z - z0) / .40) ** 1.25 * .93
def strands(name, P, R, m, H, M4=None):
    n, k = P.shape[:2]; M4 = np.array(H, F); Q = P.reshape(-1, 3) @ M4[:3, :3].T + M4[:3, 3]; c = bpy.data.hair_curves.new(name); c.add_curves([k] * n); c.points.foreach_set('position', Q.astype(F).ravel()); ra = c.attributes.get('radius') or c.attributes.new('radius', 'FLOAT', 'POINT'); ra.data.foreach_set('value', np.broadcast_to(R, (n, k)).astype(F).ravel()); c.materials.append(m); o = bpy.data.objects.new(name, c); bpy.context.scene.collection.objects.link(o)
def hair(H, m, sway=(0, 0)):
    """a textured crop: long locks on top, swept forward and to one side, over short shaved sides"""
    r = np.random.default_rng(8); hs = float(np.linalg.norm(np.array(H)[:3, 0])); vs, qs, cs, st = [], [], [], []; off = 0; pts = []; Rk = A(.424, .468, .451); Ck = A(0, .05, .15)
    for i in range(2600):
        a = i * 2.39996; z = 1 - (i + .5) / 2600 * 1.2; q = math.sqrt(max(0, 1 - z * z)); n = A(q * math.cos(a), q * math.sin(a), z); p = n * Rk + Ck; edge = p[2] - (.385 + .10 * S01((p[1] - .1) / .3) - .05 * S01((-p[1] - .1) / .2))
        if edge > 0 and all(np.linalg.norm(p - o[0]) > .061 for o in pts): pts.append((p, n / np.linalg.norm(n), edge))
    pts.sort(key=lambda o: -o[0][1])                                                                                          # from the back to the front, the front lies on top
    for p, n, edge in pts:
        fr = float(S01((-p[1] + .05) / .32)); bk = float(S01((p[1] - .12) / .25)); yaw = r.normal(0, .30); base = A(.42, -.66, .16) * (1 - bk) + A(.10, .50, -.70) * bk; base = base * (1 - fr) + A(.30, -.50, .62) * fr; base = base * A(1 - .75 * float(S01((p[0] - .05) / .3)), 1, 1); flow = np.array(Matrix.Rotation(yaw, 3, 'Z') @ V(base.tolist()), F); flow -= n * (flow @ n) * (.75 - .45 * fr); flow /= np.linalg.norm(flow)
        L = r.uniform(.26, .36) * (1 + .12 * fr - .15 * bk); s = np.linspace(0, 1, 34); lift = r.uniform(.07, .12) * (1 + .7 * fr - .55 * bk) * (1 - .5 * float(S01((abs(p[0]) - .2) / .15))); dr = (.09 + .10 * fr) * r.uniform(.7, 1.3); path = p + n * (-.04 + .05 * S01(s / .15)[:, None] + lift * np.sin(s * math.pi * .62)[:, None]) + flow * (L * s)[:, None]; path[:, 2] -= dr * s ** 2.4; side = np.cross(flow, n); path = path + side * (r.normal(0, .045) * np.sin(s * math.pi * r.uniform(.8, 1.4)))[:, None]; path[:, 0] += sway[0] * s ** 2 * .05; path[:, 1] += sway[1] * s ** 2 * .05
        rad = r.uniform(.044, .060) * np.minimum(1, .35 + s / .22) * np.clip(1 - s ** 2.1, 0, 1) ** .8 + .001; g_ = r.uniform(.2, 1.7, 40); v, q, c = tuft(path, rad, n=40, groove=.10, flat=1.5, gr=g_); vs.append(v); qs.append(q + off); off += len(v); tone = r.uniform(.85, 1.2); sl = np.tile(np.repeat(r.uniform(.7, 1.35, 40), 2), len(s)); cs.append(lin(HAIR) * tone * ((.5 + .5 * c) * sl * (.70 + 1.1 * np.repeat(s, 80) ** 1.5))[:, None] * A(1.10, 1, .94))
        ring = v.reshape(len(s), 80, 3)[::3]; pick = r.integers(0, 80, 26); w = path[::3][:, None] + (ring[:, pick] - path[::3][:, None]) * r.uniform(.98, 1.16, 26)[None, :, None]; st.append(np.moveaxis(w, 0, 1))
    mk('hair', np.concatenate(vs), np.concatenate(qs), m['hair'], np.concatenate(cs), H); S_ = np.concatenate(st); strands('strands', S_, np.linspace(1, .25, S_.shape[1])[None] * .0026 * hs, m['strand'], H)
    n = 60000; u = r.normal(size=(n, 3)).astype(F); u /= np.linalg.norm(u, axis=1)[:, None]; p = u * A(.418, .462, .445) + Ck; k = fade(p); ok = (r.random(n) < k) & (p[:, 2] < .56) & (p[:, 1] > -.42); p, u, k = p[ok], u[ok], k[ok]; l = (.006 + .034 * k ** 2)[:, None]; d = u * .55 + A(0, .25, -.75) + r.normal(0, .18, p.shape); strands('fade', np.stack([p, p + d * l * .5, p + d * l], 1), np.array([.0022, .0019, .0008], F)[None] * hs, m['strand'], H)
    f = lambda P: smax(CRAN(P, .008), -(P[..., 2] - np.where(P[..., 1] < 0, .40 - .02 * np.abs(P[..., 0]), .40 + .06 * S01(P[..., 1] / .3))), .02); v, t = skin(f, (-.5, -.5, .30), (.5, .6, .66), .014); mk('scalp', v, t, m['hair'], np.broadcast_to(lin(HAIR) * .7, v.shape), H)
# ------------------------------------------------------------------ hands
FX = (.074, .026, -.0235, -.071); FL = (.142, .158, .147, .116); FR = (.0325, .0335, .0325, .029)
POSES = {'rest': ((14, 22, 14), (18, 26, 16), (22, 30, 18), (26, 32, 18), (28, 30, 20, 18), .3), 'open': ((2, 5, 3), (0, 4, 3), (2, 5, 3), (4, 7, 4), (56, 12, 4, 4), 1.15), 'fist': ((82, 96, 60), (84, 98, 60), (86, 98, 60), (88, 98, 60), (18, 62, 38, 42), 0), 'thumb': ((82, 98, 62), (84, 100, 62), (86, 100, 62), (88, 100, 62), (72, -22, -6, -8), 0), 'point': ((3, 5, 3), (82, 98, 60), (86, 100, 60), (88, 100, 60), (20, 60, 36, 40), 0), 'two': ((2, 4, 3), (0, 4, 3), (86, 100, 60), (88, 100, 60), (18, 66, 40, 44), .9)}
def hand(M4, pose, m, side, res=.0062):
    """wrist at 0, fingers along +y, back of the hand +z, thumb at +x; side mirrors it"""
    pz = POSES[pose] if isinstance(pose, str) else pose; J = []; nails = []
    for i in range(4):
        p = V((FX[i], .165 - .012 * abs(i - 1.2) ** 1.4, .004)); sp = math.radians((10, 2.5, -5, -13)[i]) * pz[5]; a = 0; js = [p.copy()]
        for c, l in zip(pz[i], (.46, .30, .24)): a += math.radians(c); d = Matrix.Rotation(-sp, 3, 'Z') @ V((0, math.cos(a), -math.sin(a))); p = p + d * FL[i] * l; js.append(p.copy())
        J.append(js); nm = Matrix.Rotation(-sp, 3, 'Z') @ V((0, math.sin(a), math.cos(a))); nails.append((js[3] + nm * FR[i] * .62 + d * .004, d, nm, FR[i] * .62))
    t = pz[4]; out, tw = math.radians(t[0]), math.radians(t[1]); p = V((.05, .038, -.012)); d = V((math.sin(out) * math.cos(tw), math.cos(out), -math.sin(tw) * (.45 + .55 * math.sin(out)))).normalized(); ax = d.cross(V((-.55, 0, -.85))).normalized(); T = [p.copy()]; p = p + d * .075; T.append(p.copy())
    for c, l in ((t[2], .068), (t[3], .05)): d = Matrix.Rotation(math.radians(c), 3, ax) @ d; p = p + d * l; T.append(p.copy())
    bn = ax.cross(d).normalized() * -1; nails.append((T[3] + bn * .036 * .6, d, bn, .024))
    def f(P):
        palm = U(*[cap(P, (FX[i] * .55, .03, 0), tuple(J[i][0]), .046, .0385 - .002 * i) for i in range(4)], k=.05); palm = U(palm, ell(P, (.047, .07, -.022), (.04, .055, .034)), ell(P, (-.045, .07, -.018), (.034, .058, .03)), k=.04); palm = smin(palm, cap(P, (0, -.14, 0), (0, .04, 0), .056, .055), .04); g = None
        for i in range(4): r = FR[i]; x = U(cap(P, J[i][0], J[i][1], r * 1.06, r), cap(P, J[i][1], J[i][2], r, r * .95), cap(P, J[i][2], J[i][3], r * .95, r * .86), k=.012); g = x if g is None else smin(g, x, .007)
        th = U(cap(P, T[0], T[1], .045, .038), cap(P, T[1], T[2], .036, .034), cap(P, T[2], T[3], .034, .029), k=.014); return smin(smin(palm, g, .026), th, .02)
    al = np.array([list(p) for js in J for p in js] + [list(p) for p in T]); v, tr = skin(f, np.minimum(al.min(0), (-.12, -.13, -.09)) - .055, np.maximum(al.max(0), (.12, .1, .07)) + .055, res); col = np.broadcast_to(lin(SKIN) * .84 + lin(BLUSH) * .16, v.shape).copy()
    tips = [js[3] for js in J] + [T[3]] + [js[1] for js in J]
    for n, p in enumerate(tips): k = ((.38 if n < 5 else .2) * np.exp(-(((v - A(*p)) / .034) ** 2).sum(1)))[:, None]; col = col * (1 - k) + lin(BLUSH) * k
    S4 = np.diag(A(side, 1, 1, 1)); W = np.array(M4, F) @ S4; mk('hand', v, tr[:, ::-1] if side < 0 else tr, m['skin'], col, W)
    th_, ph = np.meshgrid(np.linspace(0, math.pi, 14), np.linspace(0, math.tau, 24, endpoint=False), indexing='ij'); n0 = np.stack([np.sin(th_) * np.cos(ph), np.sin(th_) * np.sin(ph), np.cos(th_)], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(13), np.arange(24), indexing='ij'); q = np.stack([i * 24 + j, i * 24 + (j + 1) % 24, (i + 1) * 24 + (j + 1) % 24, (i + 1) * 24 + j], -1).reshape(-1, 4)
    for p, d, nm, r in nails: x = d.cross(nm); B = np.array([list(x), list(d), list(nm)], F); u = (np.sign(n0) * np.abs(n0) ** .8 * A(r, r * 1.15, r * .3)) @ B + A(*p); mk('nail', u, q, m['nail'], None, W)
# ------------------------------------------------------------------ clothes
def wob(P, s, a=1.0): x, y, z = P[..., 0], P[..., 1], P[..., 2]; return (np.sin(x * 11 + z * 17 + s) * np.sin(z * 23 - y * 9 + s * 2) + .6 * np.sin(z * 41 + x * 19 + s * 3) * np.sin(y * 27 + s)) * .006 * a
def prof(z, keys): zs, vs = zip(*keys); return np.interp(z, zs, vs).astype(F)
KA = ((1.60, .285), (1.80, .290), (2.05, .300), (2.30, .345), (2.50, .350), (2.60, .300), (2.70, .20), (2.80, .135)); KB = ((1.60, .195), (1.80, .195), (2.05, .195), (2.30, .218), (2.50, .215), (2.62, .185), (2.70, .15), (2.80, .125))
def torso(P, grow=0): z = P[..., 2]; a = prof(z, KA) + grow; b = prof(z, KB) + grow; r = (np.abs(P[..., 0] / a) ** 2.3 + np.abs(P[..., 1] / b) ** 2.3) ** (1 / 2.3) + 1e-6; return (r - 1) * b
OPENW = lambda z: .085 + .075 * S01((2.72 - z) / .35) + .035 * S01((2.35 - z) / .5)                                               # half the gap of the open jacket
def tube(pts, r, mt, col=None, k=.004): pa = np.array([list(p) for p in pts], F); v, t = skin(lambda P: U(*[cap(P, a, b, r, r) for a, b in zip(pa[:-1], pa[1:])], k=k), pa.min(0) - r * 3, pa.max(0) + r * 3, max(.0035, r * .42)); mk('tube', v, t, mt, col)
TEE = (2.775, .142, 0)
def body(m, arms, legs, trousers=True):
    tee = lambda P: smax(smax(torso(P) + wob(P * .7, .4, 1.1) + .004 * np.sin(P[..., 2] * 34 + P[..., 0] * 9) * S01((2.0 - P[..., 2]) / .3), P[..., 2] - TEE[0], .03), 1.615 - P[..., 2], .02); v, t = skin(tee, (-.42, -.32, 1.55), (.42, .32, 2.84), .0105); mk('tee', v, t, m['tee'])
    ring = lambda P: np.hypot((np.hypot(P[..., 0] / 1.04, P[..., 1] - .035 - TEE[2]) - TEE[1]), (P[..., 2] - (TEE[0] - .007) - (P[..., 1]) * .38) * .62) - .0155; v, t = skin(ring, (-.24, -.2, 2.62), (.24, .26, 2.92), .006); mk('neck', v, t, m['tee'])
    def outer(P):
        d = torso(P, .055) + wob(P * .6, 1.7, 1.6)
        z = P[..., 2]; d = d - .020 * np.exp(-((z - 1.96) / .07) ** 2) + .010 * np.sin(z * 46 + P[..., 0] * 6) * np.exp(-((z - 2.0) / .10) ** 2); return smax(d, z - 2.735, .03)
    gap = lambda P: np.where(P[..., 1] < .0, OPENW(P[..., 2]) - np.abs(P[..., 0]), -9)
    def sleeve(P, s, sh, el, wr):
        d1, d2 = (el - sh).normalized(), (wr - el).normalized(); l2 = (wr - el).length; we = wr - d2 * .05; st = V((s * .27, 0, 2.560)); a = U(cap(P, st, sh + d1 * .10, .118, .131), cap(P, sh + d1 * .10, el, .131, .112), k=.05); b = cap(P, el, we, .112, .098); d = smin(a, b, .06) + wob(P * .6, s * 2 + 3, 1.7); w = (P - A(*we)) @ A(*d2); far = np.linalg.norm(P - A(*we), axis=-1) < .3; d = d - (.022 * np.exp(-((w + .07) / .055) ** 2) - .009 * np.sin(w * 60 + 1) * np.exp(-((w + .12) / .11) ** 2)) * far
        fo = (P - A(*el)) @ A(*(d1 + d2).normalized()); d = d + .009 * np.sin(fo * 66) * np.exp(-(fo / .13) ** 2) * (np.linalg.norm(P - A(*el), axis=-1) < .3); return np.where(far, smax(d, w, .04), d)
    SL = lambda P: np.minimum(sleeve(P, -1, *arms[0]), sleeve(P, 1, *arms[1]))
    def jac(P): d = outer(P); return smin(smax(smax(smax(d, -(d + .030), .012), 1.885 - P[..., 2], .01), gap(P), .016), SL(P), .07)
    al = np.array([list(p) for a_ in arms for p in a_]); v, t = skin(jac, np.minimum(al.min(0) - .19, (-.5, -.42, 1.84)), np.maximum(al.max(0) + .19, (.5, .42, 2.80)), .0092); inn = (soft(outer(v) + .017, .005) * (SL(v) > .02))[:, None]; mk('jacket', v, t, m['nylon'], lin(JACK) * (1 - inn) + lin(LINE) * inn)
    ang = lambda P: np.arctan2(P[..., 1], P[..., 0])
    def hem(P): z = P[..., 2]; q = P.copy(); q[..., 2] = 1.88; d = torso(q, .040) - .012 * np.sqrt(np.clip(1 - ((z - 1.845) / .07) ** 2, 0, 1)) + .0035 * np.sin(ang(P) * 92); return smax(smax(smax(d, -(d + .034), .01), np.abs(z - 1.845) - .058, .02), gap(P), .012)
    v, t = skin(hem, (-.45, -.34, 1.76), (.45, .34, 1.93), .0075); st = soft(np.abs(v[:, 2] - 1.845) - .010)[:, None]; mk('hem', v, t, m['rib'], lin(JACK) * (1 - st) + lin(STRIPE) * st)
    def col(P): q = P - A(0, .035, 2.755); zz = q[..., 2] - q[..., 1] * .30; an = np.arctan2(q[..., 0], -q[..., 1]); R_ = np.hypot(q[..., 0] / 1.08, q[..., 1]) - .035 * np.clip(-zz / .06, -1, 1); d = np.hypot(np.maximum(np.abs(R_ - .188) - .008, 0), np.maximum(np.abs(zz) - .045, 0)) - .012; return smax(d + .0028 * np.sin(an * 84), .10 - np.abs(q[..., 0]) - 9 * (q[..., 1] > 0), .02)
    v, t = skin(col, (-.32, -.3, 2.62), (.32, .34, 2.92), .0065); q = v - A(0, .035, 2.755); zz = q[:, 2] - q[:, 1] * .30; st = soft(np.abs(zz - .018) - .008)[:, None]; mk('collar', v, t, m['rib'], lin(JACK) * (1 - st) + lin(STRIPE) * st)
    for s in (-1, 1):
        zs = np.linspace(1.80, 2.705, 46); ys = np.array([surface(lambda P: outer(P), s * (OPENW(z) + .03), max(z, 1.90), -.6) for z in zs]); ker = np.ones(9) / 9; ys = np.convolve(np.pad(ys, 4, 'edge'), ker, 'valid'); strands('zip', np.array([[(s * (OPENW(z) + .002), y + .004, z) for y, z in zip(ys, zs)]], F), .0095, m['steel'], Matrix())
    ch = []
    for a in np.linspace(-1.25, 1.25, 34): x = .150 * math.sin(a); z = 2.755 - .115 * max(0, math.cos(a)) ** 1.5; ch.append((x, surface(lambda P: tee(P), x, z, -.5) - .008, z))
    strands('chain', np.array([ch], F), .0075, m['steel'], Matrix()); c = ch[17]
    if trousers: v, t = skin(lambda P: smax(np.hypot(P[..., 0] - c[0], P[..., 2] - c[2] + .030) - .026, np.abs(P[..., 1] - c[1] + .002) - .005, .006), np.array(c) - A(.05, .03, .08), np.array(c) + A(.05, .03, .04), .0035); mk('disc', v, t, m['steel'])
    for s, (sh, el, wr) in zip((-1, 1), arms):                                                                               # sleeves and cuffs
        d1, d2 = (el - sh).normalized(), (wr - el).normalized(); l2 = (wr - el).length; we = wr - d2 * .05
        x = d2.orthogonal().normalized(); y = d2.cross(x)
        def fc(P): q = P - A(*wr); w = q @ A(*d2); a = np.arctan2(q @ A(*y), q @ A(*x)); r = np.hypot(q @ A(*x), q @ A(*y)); return smax(smax(r - .073 - .010 * np.sqrt(np.clip(1 - (w / .06) ** 2, 0, 1)) + .003 * np.sin(a * 32), np.abs(w) - .055, .02), -(r - .050), .015)
        v, t = skin(fc, np.array(wr) - .14, np.array(wr) + .14, .0055); w = (v - A(*wr)) @ A(*d2); st = soft(np.abs(w) - .010)[:, None]; mk('cuff', v, t, m['rib'], lin(JACK) * (1 - st) + lin(STRIPE) * st)
    if not trousers: return
    def fl(P):                                                                                                              # cargo trousers, tapered
        d = ell(P, (0, 0, 1.64), (.292, .208, .17))
        for s, (hp, kn, ak) in zip((-1, 1), legs): a = cap(P, hp, kn, .158, .128); b = cap(P, kn, ak, .128, .102); z = P[..., 2] - ak.z; c = smin(a, b, .06); c = c - .022 * np.exp(-((z - .11) / .07) ** 2) + .009 * np.sin(z * 62 + P[..., 0] * 9 * s + P[..., 1] * 14) * (np.exp(-((z - .16) / .14) ** 2) + .6 * np.exp(-((P[..., 2] - kn.z) / .1) ** 2)); d = smin(d, c, .04)
        d = d + wob(P * .7, 7, 1.2)
        for s, (hp, kn, ak) in zip((-1, 1), legs): u = hp.lerp(kn, .60); q = P - A(u.x + s * .125, u.y, u.z); bx = np.stack([np.abs(q[..., 0]) - .022, np.abs(q[..., 1]) - .085, np.abs(q[..., 2]) - .105], -1); bd = np.linalg.norm(np.maximum(bx, 0), axis=-1) + np.minimum(bx.max(-1), 0) - .014; fp = np.stack([np.abs(q[..., 0]) - .032, np.abs(q[..., 1]) - .090, np.abs(q[..., 2] - .085) - .028], -1); d = smin(d, smin(bd, np.linalg.norm(np.maximum(fp, 0), axis=-1) - .010, .006), .012)
        for (hp, kn, ak) in legs: d = np.where((np.abs(P[..., 0] - ak.x) < .2) & (np.abs(P[..., 1] - ak.y) < .25), smax(d, ak.z + .02 - P[..., 2], .02), d)
        return d
    L_ = np.array([list(p) for g in legs for p in g]); v, t = skin(fl, L_.min(0) - .22, np.maximum(L_.max(0) + .24, (.4, .3, 1.84)), .0105); mk('trousers', v, t, m['denim'], np.broadcast_to(lin(PANT), v.shape))
    for s, (hp, kn, ak) in zip((-1, 1), legs):
        c = ak + V((0, 0, .035)); fk = lambda P: smax(np.hypot(P[..., 0] - c.x, P[..., 1] - c.y) - .088 - .010 * np.sqrt(np.clip(1 - ((P[..., 2] - c.z) / .06) ** 2, 0, 1)) + .003 * np.sin(np.arctan2(P[..., 1] - c.y, P[..., 0] - c.x) * 36), np.abs(P[..., 2] - c.z) - .05, .015); v, t = skin(fk, np.array(c) - .16, np.array(c) + .16, .0065); mk('ankle', v, t, m['rib'], np.broadcast_to(lin(PANT) * .82, v.shape))
def shoe(M4, m, side):
    W = np.array(M4, F)
    foot = lambda P, g=0: smin(ell(P, (.012, -.17, .1), (.142 + g, .2 + g, .125 + g)), ell(P, (0, .06, .12), (.118 + g, .15 + g, .15 + g)), .12)
    out = lambda P: np.minimum(np.hypot((P[..., 0] - .012 * S01(-P[..., 1] / .2)) / .160, (P[..., 1] + .165) / .225), np.hypot(P[..., 0] / .134, (P[..., 1] - .05) / .185)) - 1; fo = lambda P: smin(np.hypot((P[..., 0] - .012) / .160, (P[..., 1] + .165) / .225) - 1, np.hypot(P[..., 0] / .134, (P[..., 1] - .05) / .185) - 1, .55) * .15
    sole = lambda P: smax(fo(P) + .004 * np.clip(np.sin(np.arctan2(P[..., 1] + .06, P[..., 0]) * 46), -.3, .3) * (P[..., 2] < .045), np.abs(P[..., 2] - .045) - .045, .03); v, t = skin(sole, (-.22, -.46, -.03), (.23, .3, .13), .0075); mk('sole', v, t, m['shoe'], mix(soft(np.abs(v[:, 2] - .060) - .010), LINE, (250, 249, 246)), W)
    up = lambda P: smax(smax(smin(foot(P), cap(P, (0, .055, .12), (0, .07, .245), .122, .118), .07), .06 - P[..., 2], .02), P[..., 2] - .27, .03)
    f = lambda P: smax(up(P), -cap(P, (0, .07, .2), (0, .075, .4), .088, .095), .02); v, t = skin(f, (-.22, -.46, .02), (.23, .3, .32), .0075); ht = soft(np.minimum(v[:, 1] + .27 - 7.2 * (v[:, 0] - .012) ** 2, np.maximum(.12 - v[:, 1], v[:, 2] - .2)), .005); tg = soft(np.maximum(np.maximum(np.abs(v[:, 0]) - .052, v[:, 1] - .02), .13 - v[:, 2]), .005); c = mix(tg, (225, 228, 234), (250, 249, 247)); c = c * (1 - ht[:, None]) + lin((46, 52, 70)) * ht[:, None]; mk('upper', v, t, m['shoe'], c, W)
    g = lambda y, x: next((z for z in np.linspace(.34, .05, 150) if up(np.array([[x, y, z]], F))[0] < 0), .2); fl = None; segs = []
    for k, y in enumerate((-.2, -.15, -.10, -.055)): pts = [(x, y + .012 * (1 if k % 2 else -1) * x / .05, g(y, x) + .009) for x in np.linspace(-.066, .066, 7)]; segs += list(zip(pts[:-1], pts[1:]))
    yb = -.042; z = g(yb, 0) + .02
    for s in (-1, 1): lp = [(s * (.012 + .062 * math.sin(a) * (1.0)), yb - .012 - .03 * math.sin(a), z + .028 * math.sin(a * 1.0) - .03 * (a / 3.14) * 0 + .018 * math.cos(a)) for a in np.linspace(.0, math.pi, 9)]; segs += list(zip(lp[:-1], lp[1:]))
    v, t = skin(lambda P: U(*[cap(P, a, b, .0125, .0125) for a, b in segs], k=.004), (-.12, -.26, .1), (.12, .02, .36), .006); mk('laces', v, t, m['white'], None, W)
# ------------------------------------------------------------------ the whole boy
EXPR = {'happy': dict(w=.120, smile=.75, up=(46, 46), low=(-42, -42), brow=(.2, .2), look=(0, -.01)), 'cool': dict(w=.105, smile=.6, tilt=.15, skew=.008, up=(40, 40), low=(-40, -40), brow=(-.1, .6), look=(0, 0), puff=.25), 'laugh': dict(w=.135, open=.085, smile=1, up=(44, 44), low=(-28, -28), brow=(.6, .6), puff=.6), 'wow': dict(w=.055, open=.07, smile=-.05, up=(60, 60), low=(-54, -54), brow=(1.2, 1.2), pupil=.2), 'talk': dict(w=.10, open=.045, smile=.5, up=(46, 46), low=(-40, -40), brow=(.4, .4), puff=.2), 'shut': dict(w=.115, smile=.9, up=(-16, -16), low=(-18, -18), brow=(.1, .1), puff=.5), 'doubt': dict(w=.09, smile=-.3, tilt=-.1, up=(24, 44), low=(-34, -40), brow=(-.6, 1.1), look=(.30, .06)), 'cheeky': dict(w=.118, open=.04, smile=1, up=(44, -14), low=(-34, -12), brow=(.6, 0), puff=.55)}
Z = V((0, 0, 1))
def frame(o, d, back): d = d.normalized(); b = (back - d * back.dot(d)).normalized(); x = d.cross(b); return Matrix.LocRotScale(o, Matrix((x, d, b)).transposed(), None)
HS, HZ, HD = .585, 3.17, .90
AR = (V((-.375, 0, 2.55)), V((-.485, .05, 2.13)), V((-.505, -.06, 1.73))); AL = (V((.375, 0, 2.55)), V((.485, .05, 2.13)), V((.505, -.06, 1.73)))
STAND = dict(expr='cool', head=(.05, 0, .05), arms=(AR, AL), backs=(V((-1, -.25, 0)), V((1, -.25, 0))), hands=('rest', 'rest'), legs=((V((-.140, 0, 1.58)), V((-.175, -.03, .92)), V((-.205, .02, .215))), (V((.140, 0, 1.58)), V((.165, -.05, .92)), V((.180, -.02, .215)))), feet=(-.30, .16))
def boy(p, m, res=1):
    e = p['expr']; e = EXPR[e] if isinstance(e, str) else e; yaw, nod, tilt = p['head']; H = Matrix.Translation((0, -.015, HZ)) @ Matrix.Translation((0, .05, -.22)) @ (Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(nod, 4, 'X') @ Matrix.Rotation(tilt, 4, 'Y')) @ Matrix.Translation((0, -.05, .22)) @ Matrix.Scale(HS, 4); head(H, e, m); hair(H, m)
    body(m, p['arms'], p['legs'])
    for i, s in enumerate((-1, 1)): sh, el, wr = p['arms'][i]; d = p.get('dirs', (None, None))[i] or (wr - el).normalized(); W = frame(wr + d * .035, d, p['backs'][i]) @ Matrix.Scale(HD, 4); hand(W, p['hands'][i], m, p.get('thumbs', (-1, 1))[i])
    for i, s in enumerate((-1, 1)): ak = p['legs'][i][2]; shoe(Matrix.Translation((ak.x, ak.y - .02, ak.z - .215)) @ Matrix.Rotation(p['feet'][i], 4, 'Z') @ Matrix.Scale(.80, 4), m, s)
def studio(bg=(140, 200, 226), az=0):
    Rz = Matrix.Rotation(az, 3, 'Z')
    S = bpy.context.scene; W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (1, .95, .9, 1); W.node_tree.nodes['Background'].inputs[1].default_value = .5
    y = np.concatenate([np.linspace(-9, 3, 10), 3 + 2.5 * np.sin(np.linspace(.05, math.pi / 2, 16)), [5.5]]); z = np.concatenate([np.zeros(10), 2.5 - 2.5 * np.cos(np.linspace(.05, math.pi / 2, 16)), [14]]); n = len(y); v = np.concatenate([np.stack([np.full(n, x), y, z], 1) for x in (-14, 14)]); q = np.array([(i, i + n, i + n + 1, i + 1) for i in range(n - 1)]); mk('wall', v @ np.array(Rz).T, q, mat('wall', bg, .9))
    def ar(loc, to, e, size, c=(1, 1, 1)): l = bpy.data.lights.new('a', 'AREA'); l.energy = e; l.shape = 'DISK'; l.size = size * 1.15; l.color = c; o = bpy.data.objects.new('a', l); loc = Rz @ V(loc); o.location = loc; o.rotation_euler = (V(to) - loc).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o)
    ar((-3.2, -4.8, 5.6), (0, 0, 2.6), 380, 3.4, (1, .965, .92)); ar((4.2, -3.8, 2.6), (0, 0, 1.9), 95, 4.5, (.93, .95, 1)); ar((0, -5, .6), (0, 0, 2), 25, 3, (1, .93, .9)); ar((2.6, 3.4, 4.6), (0, 0, 2.3), 190, 2.2, (1, .92, .82)); ar((-3.0, 2.8, 3.4), (0, 0, 2.2), 150, 1.6, (.9, .94, 1))
VIEWS = {'face': ((0, 0, 3.17), 1.25, 0, .0), 'face34': ((0, 0, 3.17), 1.25, .62, .03), 'faceside': ((0, 0, 3.17), 1.25, 1.45, .03), 'bust': ((0, 0, 2.72), 2.0, .0, .02), 'bustw': ((.12, 0, 2.72), 2.45, .0, .02), 'bust34': ((0, 0, 2.72), 2.0, .55, .03), 'full': ((0, 0, 1.80), 4.0, .0, .04), 'full34': ((0, 0, 1.80), 4.0, .6, .04), 'side': ((0, 0, 1.80), 4.0, 1.57, .04), 'back': ((0, 0, 1.80), 4.0, 2.75, .05), 'feet': ((0, 0, .4), 1.3, .45, .22)}
def camera(view, W, Hh):
    c, w, az, el = VIEWS[view] if isinstance(view, str) else view; S = bpy.context.scene; cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); S.collection.objects.link(cam); S.camera = cam; cd.sensor_fit = 'VERTICAL'; cd.lens = 70; d = w * 70 / 24; c = V(c); cam.location = c + V((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * d; cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler(); return cam
def shoot(out, view, W=1080, Hh=1350, pct=50, samples=24):
    S = bpy.context.scene; camera(view, W, Hh); S.render.engine = 'CYCLES'; S.cycles.samples = samples; S.cycles.use_denoising = True; S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = W, Hh, pct; S.view_settings.view_transform = 'Khronos PBR Neutral'; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 94; S.render.filepath = out; bpy.ops.render.render(write_still=True)
A0 = STAND['arms']; UPL, UPR = V((1, -.25, 0)), V((-1, -.25, 0))
WAVE = dict(expr='laugh', head=(.06, 0, .08), arms=(AR, (V((.375, 0, 2.57)), V((.66, -.12, 2.36)), V((.72, -.26, 2.76)))), backs=(UPR, V((0, 1, 0))), hands=('rest', 'open'), thumbs=(-1, 1), dirs=(None, V((.05, -.05, 1))))
THUMB = dict(expr='cheeky', head=(-.05, 0, -.06), arms=((V((-.375, 0, 2.55)), V((-.55, -.14, 2.18)), V((-.40, -.46, 2.38))), AL), backs=(V((-.85, -.5, 0)), UPL), hands=('thumb', 'rest'), thumbs=(-1, 1), dirs=(V((.55, -.80, .08)), None))
PEACE = dict(expr='cool', head=(.05, 0, .09), arms=((V((-.375, 0, 2.55)), V((-.62, -.14, 2.26)), V((-.52, -.36, 2.62))), AL), backs=(V((0, 1, 0)), UPL), hands=('two', 'rest'), thumbs=(-1, 1), dirs=(V((.02, -.05, 1)), None))
POINT = dict(expr='talk', head=(.10, 0, -.05), arms=((V((-.375, 0, 2.55)), V((-.62, -.12, 2.30)), V((-.62, -.28, 2.68))), AL), backs=(V((0, 1, 0)), UPL), hands=('point', 'rest'), thumbs=(-1, 1), dirs=(V((-.03, -.05, 1)), None))
OPEN = dict(expr='wow', arms=((V((-.375, 0, 2.55)), V((-.62, -.08, 2.26)), V((-.80, -.32, 2.50))), (V((.375, 0, 2.55)), V((.62, -.08, 2.26)), V((.80, -.32, 2.50)))), backs=(V((0, 1, 0)), V((0, 1, 0))), hands=('open', 'open'), thumbs=(-1, 1), dirs=(V((-.18, -.05, 1)), V((.18, -.05, 1))))
if __name__ == '__main__':
    import time; a = sys.argv[1:]; bpy.ops.wm.read_factory_settings(use_empty=True); t0 = time.time(); m = materials(); x = a[2] if len(a) > 2 else 'cool'; p = dict(STAND); p.update(globals()[x] if x.isupper() else {'expr': x}); boy(p, m); print('BUILD %.1f' % (time.time() - t0)); az = VIEWS[a[1]][2] if a[1] in VIEWS else 0; studio(az=az if abs(az) > 1 else 0)
    shoot(a[0] if a[0].startswith('/') else '/home/claude/sapir-kingdom/' + a[0], a[1], pct=int(a[3]) if len(a) > 3 else 45, samples=int(a[4]) if len(a) > 4 else 16); print('ALL %.1f' % (time.time() - t0))
