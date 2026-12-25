"""The page's boy, an original character, sculpted in code. Every soft part (face, hands, clothes) is a distance field turned into one smooth skin for each
pose, so lids, lips and fingers are part of the body and not stuck on. Front is -y, feet on z=0, about 3.2 tall.
python3 explainers/blender/kid.py <out.jpg> <view> [pose] [pct] [samples]"""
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
SKIN = (253, 188, 150); BLUSH = (240, 112, 92); HAIR = (74, 44, 34)
def materials():
    return dict(skin=mat('skin', None, .5, sss=.55, spec=.3, sheen=.12, bump=[(150, .03, .002)], scale=.075), eye=mat('eye', None, .12, coat=1, spec=.6), glint=mat('glint', (255, 255, 255), .3, emit=3), hair=mat('hair', None, .58, spec=.32, sheen=.25), brow=mat('brow', HAIR, .75), teeth=mat('teeth', None, .22, sss=.25, spec=.45, coat=.35, scale=.02), tongue=mat('tongue', (216, 92, 96), .4, sss=.4),
        frame=mat('frame', (36, 116, 132), .16, coat=1), wool=mat('wool', (222, 84, 62), .95, sheen=.9, bump=[(38, .35, .012), (190, .7, .006)], vary=120), fibre=mat('fibre', (243, 116, 90), .9, sheen=.4), sleeve=mat('sleeve', (244, 230, 206), .62, sheen=.35, bump=[(26, .16, .012), (260, .25, .003)]), rib=mat('rib', None, .9, sheen=.6, bump=[(240, .35, .003)]), tee=mat('tee', (250, 248, 244), .85, sheen=.3, bump=[(260, .25, .003)]),
        denim=mat('denim', None, .85, sheen=.35, bump=[(20, .15, .012), (320, .5, .003)], vary=210), shoe=mat('shoe', None, .5, bump=[(200, .12, .002)]), white=mat('white', (248, 246, 240), .45), gold=mat('gold', (250, 190, 60), .8, sheen=.6, bump=[(200, .5, .004)]), snap=mat('snap', (240, 226, 196), .22, metal=.55))
# ------------------------------------------------------------------ the head (its own space: the middle of the skull is 0)
EC = (.172, -.318, .035); ER = (.122, .122, .145)
def surface(f, x, z, y0=-.75, y1=0): 
    lo, hi = y0, y1
    for _ in range(26): m = (lo + hi) / 2; lo, hi = (m, hi) if f(A((x, m, z))[None] if False else np.array([[x, m, z]], F))[0] > 0 else (lo, m)
    return hi
def face0(P):
    d = smin(ell(P, (0, .035, .13), (.475, .465, .47)), ell(P, (0, -.02, -.15), (.425, .395, .37)), .22); Q = P.copy(); Q[..., 0] = np.abs(Q[..., 0]); d = smin(d, ell(Q, (.2, -.255, -.14), (.17, .15, .14)), .12); return smin(d, ell(P, (0, -.27, -.40), (.13, .11, .09)), .12)
def head_fn(e):
    w, o, sm, sk = e.get('w', .13), e.get('open', 0), e.get('smile', .5), e.get('skew', 0); up, lo = e.get('up', (52, 52)), e.get('low', (-46, -46)); puff = e.get('puff', .3 * max(0, sm))
    def cav(P):
        x = P[..., 0] - sk; z = P[..., 2] + .245 - sm * .055 * ((x / max(w, .05)) ** 2 - .35); s = 1 + .35 * np.clip(-z / .1, -1, 1) * 0; oo = max(.0085, o)
        if o < .02: k = np.sqrt(1 + (2 * sm * .055 * x / max(w, .05) ** 2) ** 2); return np.maximum(np.hypot(np.maximum(np.abs(x) - w * .93, 0), z / k) - .0075 * np.sqrt(np.clip(1.05 - (x / w) ** 2, .15, 1)), np.abs(P[..., 1] + .40) - .17)
        q = np.stack([x, P[..., 1] + .40, np.where(z > 0, z * (1.0 if o < .02 else 2.1 if sm > 0 else 1.0), z * (1 if sm > 0 or o < .02 else 1.0))], -1); return ell(q, (0, 0, 0), (w, .17, oo))
    def f(P, parts=False):
        Q = P.copy(); Q[..., 0] = np.abs(Q[..., 0]); L_ = P[..., 0] < 0; d = face0(P); d = smin(d, ell(Q, (.225, -.3 , -.115 + .02 * puff), (.105, .09, .085 + .01 * puff)), .1) if puff else d
        d = smin(d, ell(P, (0, -.482, -.118), (.078, .085, .068)), .03)                                                        # nose
        ear = smax(ell(Q, (.50, .03, -.03), (.075, .115, .155)), -ell(Q, (.565, -.015, -.02), (.05, .072, .108)), .035); ear = smin(ear, ell(Q, (.525, .03, -.05), (.022, .03, .05)), .03); d = smin(d, ear, .035)
        d = smin(d, cap(P, (0, .07, -.3), (0, .09, -.85), .155, .165), .09)
        d = smin(d, cap(P, (-.05 + sk, -.375, -.325 - o * .8), (.05 + sk, -.375, -.325 - o * .8), .03, .03), .06)                  # under the lower lip
        q = Q - A(*EC); eb = ell(q, (0, 0, 0), ER); d = smax(d, -(eb - .004), .02); sh = np.maximum(ell(q, (0, 0, 0), tuple(r + .021 for r in ER)), -(eb - .003)); lids = None
        for side in (0, 1):
            m = L_ if side == 0 else ~L_; tu, tl = math.radians(up[side]), math.radians(lo[side]); tilt = q[..., 0] * e.get('slant', 0); su = (q[..., 2] - tilt) * math.cos(tu) + q[..., 1] * math.sin(tu); sl = -(q[..., 2] * math.cos(tl) + q[..., 1] * math.sin(tl)); x = np.minimum(smax(sh, -su, .012), smax(sh, -sl, .012)); lids = np.where(m, x, 9) if lids is None else np.minimum(lids, np.where(m, x, 9))
        d = smin(d, lids, .022); c = cav(P); lip = np.abs(c) - .022; d = smin(d, smax(lip, np.maximum(d - .012, -d - .05), .02), .02) if o > .02 else d; return smax(d, -c, .014)
    f.cav = cav; return f
def teeth(H, e, m):
    w, o, sm, sk = e.get('w', .13), e['open'], e.get('smile', .5), e.get('skew', 0); up = o / 2.1 if sm > 0 else o; bow = lambda x: sm * .055 * (x / max(w, .05)) ** 2; mid = -.245 - sm * .055 * .35 + up; show = min(.036, .2 + o * .42) if o > .06 else o * .5; low = mid - show; Wd = [.036, .031, .029, .027, .025]; xs = []; x = 0
    for q in Wd: c_ = math.cos(math.atan(11 * (x + q * .4))); xs.append(x + q * c_ / 2 + .0002); x += q * c_ + .0004
    T = [(sg * x, q, k) for k, (x, q) in enumerate(zip(xs, Wd)) for sg in (-1, 1)]
    def ft(P):
        d = None
        for x, q, k in T:
            yc = -.372 + 5.5 * x * x; an = -math.atan(11 * x); X = P[..., 0] - sk - x; Y = P[..., 1] - yc; u = X * math.cos(an) - Y * math.sin(an); t = X * math.sin(an) + Y * math.cos(an); zb = low + bow(x) * .75 + (.0035 if k == 1 else .0015 if k else 0); h = .045; z = P[..., 2] - (zb + h); tp = 1 + .10 * np.clip(-z / h, -1, 1); a = np.stack([np.abs(u) / tp - (q / 2 - .009), np.abs(t + .06 * z) - .007, np.abs(z) - (h - .009)], -1); g = np.linalg.norm(np.maximum(a, 0), axis=-1) + np.minimum(a.max(-1), 0) - .009; d = g if d is None else smin(d, g, .0035)
        return smax(d, cv(P) - .012, .006)
    cv = head_fn(e).cav; vv, tt = skin(ft, (sk - .17, -.42, low - .02), (sk + .17, -.2, mid + .1), .0034); k = S01((vv[:, 2] - low) / .05)[:, None] * .5; mk('teeth', vv, tt, m['teeth'], lin((253, 250, 243)) * (1 - k) + lin((246, 222, 204)) * k, H)
def head(H, e, m, res=.0056):
    f = head_fn(e); v, t = skin(f, (-.62, -.62, -.72), (.62, .62, .66), res); g = lambda c, s: np.exp(-(((v - A(*c)) / A(*s)) ** 2).sum(1)); b = .46 * (g((.27, -.33, -.13), (.12, .2, .085)) + g((-.27, -.33, -.13), (.12, .2, .085))) +   .55 * g((0, -.54, -.115), (.075, .1, .07)) + .75 * (g((.53, .03, -.03), (.07, .09, .11)) + g((-.53, .03, -.03), (.07, .09, .11))) + .18 * g((0, -.42, -.36), (.12, .2, .06)); b += e.get('red', 0) * (g((.2, -.4, -.05), (.2, .3, .16)) + g((-.2, -.4, -.05), (.2, .3, .16)))
    b = np.clip(b, 0, .9)[:, None]; col = lin(SKIN) * (1 - b) + lin(BLUSH) * b; c = f.cav(v); lp = np.clip(1 - np.abs(c) / .02, 0, 1)[:, None] * (v[:, 1:2] < -.33) * .55; col = col * (1 - lp) + lin((190, 84, 74)) * lp; ins = ((c < (.004 if e.get('open', 0) > .02 else .0015)) & (v[:, 1] > -.415 + .03 * 0) & (v[:, 1] > face0(v) * 0 - .402))[:, None]; kk = (S01((-face0(v) - .010) / .022) * S01((.010 - c) / .008) * (v[:, 1] < -.1) * (v[:, 1] > -.6))[:, None] if e.get('open', 0) > .02 else ins; col = col * (1 - kk) + lin((74, 20, 24) if e.get('open', 0) > .02 else (112, 40, 36)) * kk
    for x, z in ((.2, -.1), (.255, -.125), (.3, -.095), (.235, -.165), (.285, -.155)):
        for s in (-1, 1): r = np.hypot(v[:, 0] - s * x, v[:, 2] - z - .008 * s); k = (np.clip(1 - r / .011, 0, 1) ** .6 * (v[:, 1] < -.2) * .5)[:, None]; col = col * (1 - k) + lin((168, 92, 62)) * k
    mk('head', v, t, m['skin'], col, H)
    for s in (-1, 1):                                                                                                        # the line of lashes, along the edge of the lid
        tu = math.radians(e.get('up', (52, 52))[0 if s < 0 else 1]); fi = np.linspace(-1.12, 1.12, 26); dr = np.stack([np.sin(fi), -np.cos(fi) * math.cos(tu), np.cos(fi) * math.sin(tu)], 1); RR = A(*ER) + .021; pt = dr / np.linalg.norm(dr / RR, axis=1)[:, None] + A(s * EC[0], EC[1], EC[2]); rd = .0068 * np.clip(np.cos(fi * 1.3), .02, 1) ** .6 * np.where(fi * s > 0, 1.15, .8); vv, qq, _ = tuft(pt, rd, n=6, groove=0, flat=1); mk('lash', vv, qq, m['brow'], None, H)
    look = e.get('look', (0, 0))                                                                                            # eyes
    th, ph = np.meshgrid(np.linspace(0, math.pi, 72), np.linspace(0, math.tau, 120, endpoint=False), indexing='ij'); n = np.stack([np.sin(th) * np.cos(ph), -np.cos(th), np.sin(th) * np.sin(ph)], -1).reshape(-1, 3).astype(F); i, j = np.meshgrid(np.arange(71), np.arange(120), indexing='ij'); q = np.stack([i * 120 + j, i * 120 + (j + 1) % 120, (i + 1) * 120 + (j + 1) % 120, (i + 1) * 120 + j], -1).reshape(-1, 4)
    for s in (-1, 1):
        yaw, pit = look[0] - s * e.get('cross', .05), look[1]; R = np.array(Matrix.Rotation(yaw, 3, 'Z') @ Matrix.Rotation(-pit, 3, 'X'), F); a = np.arccos(np.clip(-n[:, 1], -1, 1)); ring = np.arctan2(n[:, 2], n[:, 0]); ir = lin((112, 66, 34)) * (.75 + .5 * S01((a - .2) / .28))[:, None] * (1 + .16 * np.sin(ring * 26) * np.sin(ring * 11 + 1))[:, None] * (1 - .35 * n[:, 2:3] / .45); pu = e.get('pupil', .25)
        c = np.broadcast_to(lin((250, 249, 247)), n.shape).copy(); k = S01((.545 - a) / .03)[:, None]; c = c * (1 - k) + lin((52, 28, 18)) * k; k = S01((.50 - a) / .05)[:, None]; c = c * (1 - k) + ir * k; k = S01((pu + .02 - a) / .03)[:, None]; c = c * (1 - k) + lin((12, 8, 10)) * k; vv = (n @ R.T) * A(*ER) + A(s * EC[0], EC[1], EC[2]); i_ = 0 if s < 0 else 1; shut = e.get('up', (52, 52))[i_] < e.get('low', (-46, -46))[i_] + 5; c = np.broadcast_to(lin(BLUSH) * .8, c.shape) if shut else c; mk('eye', vv, q, m['skin'] if shut else m['eye'], c, H)
        if shut: continue
        for dx, dz, r in ((-.2, .22, .021), (.17, -.16, .010)): g_ = A(dx, -1, dz); g_ = g_ / np.linalg.norm(g_); g_ = R @ g_; p = g_ * A(*ER) * 1.0 + A(s * EC[0], EC[1], EC[2]); u = (n * A(r, r * .35, r)) + p; mk('glint', u, q, m['glint'], None, H)
    b0, bt = e.get('brow', (0, 0)), e.get('btilt', (0, 0))                                                                       # brows
    for s in (-1, 1):
        i = 0 if s < 0 else 1; pts = []
        for u in np.linspace(0, 1, 9): x = s * (.085 + .185 * u); z = .235 + .055 * b0[i] + .03 * math.sin(math.pi * (u * .85 + .12)) - .03 * u + bt[i] * .05 * (1 - 2 * u); pts.append((x, surface(face0, x, z) - .012, z))
        fb = lambda P: U(*[cap(P, pts[k], pts[k + 1], r0, r1) for k, (r0, r1) in enumerate(zip(BR[:-1], BR[1:]))], k=.02); BR = [.018, .025, .028, .028, .027, .024, .020, .015, .008]; pa = np.array(pts); vv, tt = skin(fb, pa.min(0) - .06, pa.max(0) + .06, .006); d_ = np.sin(vv[:, 0] * 260 + vv[:, 2] * 190) * .0011; vv[:, 1] += d_; mk('brow', vv, tt, m['brow'], None, H)
    if e.get('open', 0) > .02:                                                                                                # teeth and tongue
        teeth(H, e, m); w, o = e.get('w', .13), e['open']
        if o > .05: fg = lambda P: ell(P, (e.get('skew', 0), -.27, -.262 - o * .82), (w * .72, .12, o * .42)); vv, tt = skin(fg, (-.3, -.45, -.5), (.3, -.1, -.2), .007); mk('tongue', vv, tt, m['tongue'], None, H)
# ------------------------------------------------------------------ curls: each one a grooved tuft that winds round its own axis
SCALP = lambda P: ell(P, (0, .045, .145), (.492, .485, .485))
def tuft(path, rad, n=20, groove=.2, flat=1.45, gr=None):
    path = np.asarray(path, F); m = len(path); T = np.gradient(path, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; N = np.zeros_like(T); a = np.cross(T[0], A(.3, .2, .9)); N[0] = a / np.linalg.norm(a)
    for i in range(1, m): x = N[i - 1] - T[i] * (N[i - 1] @ T[i]); N[i] = x / (np.linalg.norm(x) + 1e-9)
    B = np.cross(T, N); k = np.arange(n * 2) * math.pi / n; amp = np.repeat(gr if gr is not None else np.ones(n), 2); big = np.sin(k * 5 + (gr[0] * 9 if gr is not None else 0)) * .5 + np.sin(k * 9 + (gr[1] * 9 if gr is not None else 0)) * .35 if groove else 0 * k; u_ = np.linspace(0, 1, m); fade = S01(np.minimum(u_, 1 - u_) / .3)[:, None]; r = 1 + groove * fade * (np.where(np.arange(n * 2) % 2 == 0, 1, -1) * .5 * amp + big * .9)[None]; tw = np.linspace(0, 1.1, m)[:, None]; an = k[None] + tw; ring = (np.cos(an) * r * flat)[..., None] * N[:, None] + (np.sin(an) * r * .8)[..., None] * B[:, None]; v = path[:, None] + ring * np.asarray(rad, F)[:, None, None]; i, j = np.meshgrid(np.arange(m - 1), np.arange(n * 2), indexing='ij'); q = np.stack([i * n * 2 + j, i * n * 2 + (j + 1) % (n * 2), (i + 1) * n * 2 + (j + 1) % (n * 2), (i + 1) * n * 2 + j], -1).reshape(-1, 4); s = np.tile(np.where(np.arange(n * 2) % 2 == 0, 1.3, .5), m); return v.reshape(-1, 3), q, s
def hair(H, m, sway=(0, 0)):
    r = np.random.default_rng(11); vs, qs, cs = [], [], []; off = 0; pts = []
    for i in range(2200):                                                                                                    # even points on the skull, kept behind the hairline
        a = i * 2.39996; z = 1 - (i + .5) / 2200 * 2; q = math.sqrt(1 - z * z); n = A(q * math.cos(a), q * math.sin(a), z); p = n * A(.492, .485, .485) + A(0, .045, .145); fr = S01((-p[1] + .02) / .3); lim = (.43 - .10 * abs(p[0]) / .3) * fr + (1 - fr) * (.10 - .42 * S01((p[1] - .05) / .25)); 
        if abs(p[0]) > .36 and -.2 < p[1] < .16: lim = max(lim, .17)
        if p[2] > lim and all(np.linalg.norm(p - o[0]) > .080 for o in pts): pts.append((p, n, p[2] - lim))
    for p, n, edge in pts:
        top = S01((p[2] - .25) / .3); front = S01(-p[1] / .4); flow = A(.45 * front + .25 * math.sin(p[0] * 9 + p[1] * 5) + p[0] * .9, -.75 * front + .55 * S01(p[1] / .3), -.75 * (1 - top) + .15 * top); cr = S01((.24 - math.hypot(p[0], p[1] - .06)) / .14); a_ = r.uniform(0, 6.28); flow = flow * (1 - cr) + A(math.cos(a_), math.sin(a_), 0) * cr; flow -= n * (flow @ n); flow /= np.linalg.norm(flow) + 1e-6; L = r.uniform(.27, .35) * (1 - .34 * (edge < .09)) * (1 - .12 * front); R0 = r.uniform(.050, .064) * (.8 + .35 * top); tn = r.uniform(1.0, 1.35) * r.choice([-1, 1]); ph = r.uniform(0, 6.28); s = np.sort(np.concatenate([1 - (1 - np.linspace(0, 1, 46)) ** 1.25, (.004, .012, .022)])); lift = r.uniform(.045, .08) * (.75 + .5 * top)
        ax = p + n * (-.05 + .062 * S01(s / .16)[:, None] + lift * np.sin(s * math.pi * .72)[:, None]) + flow * (L * s)[:, None]; side = np.cross(flow, n); rr = R0 * np.sin(np.clip(s * 1.15 + .12, 0, 1) * math.pi * .62) * (1 - .25 * s) * (.35 + .65 * S01(s / .25)); an = ph + s * tn * math.tau; path = ax + side * (np.cos(an) * rr)[:, None] + n * (np.sin(an) * rr * .8 + rr * .3)[:, None]
        sg_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]); sg_ /= sg_[-1]; s = np.linspace(0, 1, 52); path = np.stack([np.interp(s, sg_, path[:, i]) for i in range(3)], 1); kr = np.exp(-(np.arange(-9, 10) / 3.6) ** 2 / 2); kr /= kr.sum(); path = np.stack([np.convolve(np.concatenate([2 * path[0, i] - path[9:0:-1, i], path[:, i], 2 * path[-1, i] - path[-2:-11:-1, i]]), kr, 'valid') for i in range(3)], 1); path[:, 0] += sway[0] * s * .05; path[:, 1] += sway[1] * s * .05; rad = r.uniform(.057, .071) * np.minimum(1, s / .14) ** .5 * np.clip(1 - s, 0, 1) ** .62; g_ = r.uniform(.2, 1.7, 40); d1 = np.gradient(path, axis=0); sp = np.linalg.norm(d1, axis=1) + 1e-9; cu = np.linalg.norm(np.gradient(d1 / sp[:, None], axis=0), axis=1) / sp; cl = np.minimum(rad,   .56 / (cu + 1e-6)); cl = np.array([cl[max(0, i - 3):i + 4].min() for i in range(len(cl))]); rad = np.minimum(rad, np.convolve(np.pad(cl, 3, 'edge'), np.ones(7) / 7, 'valid')); v, q, c = tuft(path, np.maximum(rad, 0), n=40, groove=.075, gr=g_); vs.append(v); qs.append(q + off); off += len(v); tone = r.uniform(.85, 1.25); st = np.tile(np.repeat(r.uniform(.72, 1.35, 40), 2), len(s)); cs.append(lin(HAIR) * tone * ((.55 + .45 * c) * st * (.75 + .6 * np.repeat(s, 80)))[:, None] * A(1.12, 1, .95))
    mk('hair', np.concatenate(vs), np.concatenate(qs), m['hair'], np.concatenate(cs), H)
    f = lambda P: smax(SCALP(P) - .012 - .05 * S01((P[..., 2] - .42) / .15), -(P[..., 2] - np.where(P[..., 1] < 0, .43 - .1 * np.abs(P[..., 0]), .06 - .32 * S01((P[..., 1] - .05) / .25))), .03); v, t = skin(f, (-.6, -.6, -.35), (.6, .62, .7), .016); mk('scalp', v, t, m['hair'], np.broadcast_to(lin((46, 27, 21)), v.shape), H)
def glasses(H, m):
    f = lambda P: U(*[np.hypot(np.hypot(P[..., 0] - s * .183, (P[..., 2] - .035) * .97) - .166, (P[..., 1] + .515 - (np.abs(P[..., 0]) - .18) * .32)) - .0125 for s in (-1, 1)], cap(P, (-.028, -.572, .07), (.028, -.572, .07), .014, .014), *[cap(P, (s * .346, -.455, .06), (s * .492, -.17, .075), .013, .013) for s in (-1, 1)], *[cap(P, (s * .492, -.17, .075), (s * .515, .08, .075), .013, .012) for s in (-1, 1)], k=.012); v, t = skin(f, (-.56, -.62, -.18), (.56, .12, .24), .0065); mk('frame', v, t, m['frame'], None, H)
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
    al = np.array([list(p) for js in J for p in js] + [list(p) for p in T]); v, tr = skin(f, np.minimum(al.min(0), (-.12, -.13, -.09)) - .055, np.maximum(al.max(0), (.12, .1, .07)) + .055, res); col = np.broadcast_to(lin(SKIN), v.shape).copy()
    tips = [js[3] for js in J] + [T[3]] + [js[1] for js in J]
    for n, p in enumerate(tips): k = ((.38 if n < 5 else .2) * np.exp(-(((v - A(*p)) / .034) ** 2).sum(1)))[:, None]; col = col * (1 - k) + lin(BLUSH) * k
    S4 = np.diag(A(side, 1, 1, 1)); W = np.array(M4, F) @ S4; mk('hand', v, tr[:, ::-1] if side < 0 else tr, m['skin'], col, W)
    th_, ph = np.meshgrid(np.linspace(0, math.pi, 14), np.linspace(0, math.tau, 24, endpoint=False), indexing='ij'); n0 = np.stack([np.sin(th_) * np.cos(ph), np.sin(th_) * np.sin(ph), np.cos(th_)], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(13), np.arange(24), indexing='ij'); q = np.stack([i * 24 + j, i * 24 + (j + 1) % 24, (i + 1) * 24 + (j + 1) % 24, (i + 1) * 24 + j], -1).reshape(-1, 4)
    for p, d, nm, r in nails: x = d.cross(nm); B = np.array([list(x), list(d), list(nm)], F); u = (np.sign(n0) * np.abs(n0) ** .8 * A(r, r * 1.15, r * .3)) @ B + A(*p); mk('nail', u, q, m['skin'], np.broadcast_to(lin((255, 206, 178)), u.shape), W)
# ------------------------------------------------------------------ clothes
def wob(P, s, a=1.0): x, y, z = P[..., 0], P[..., 1], P[..., 2]; return (np.sin(x * 11 + z * 17 + s) * np.sin(z * 23 - y * 9 + s * 2) + .6 * np.sin(z * 41 + x * 19 + s * 3) * np.sin(y * 27 + s)) * .006 * a
def prof(z, keys): zs, vs = zip(*keys); return np.interp(z, zs, vs).astype(F)
def torso(P, grow=0): z = P[..., 2]; a = prof(z, ((1.02, .35), (1.1, .405), (1.2, .422), (1.45, .408), (1.68, .375), (1.84, .27), (1.95, .19))) + grow; b = prof(z, ((1.02, .27), (1.1, .33), (1.2, .345), (1.45, .32), (1.68, .28), (1.84, .22), (1.95, .18))) + grow; r = np.sqrt((P[..., 0] / a) ** 2 + (P[..., 1] / b) ** 2) + 1e-6; return (r - 1) * b
def fuzz(f, m, n=260000, L=.0068):
    """short fibres standing on the jacket; every fibre keeps its place from frame to frame"""
    r = np.random.default_rng(3); th = r.uniform(0, math.tau, n); z = r.uniform(1.09, 1.9, n); P = np.stack([prof(z, ((1.02, .35), (1.2, .422), (1.45, .41), (1.68, .40), (1.9, .27))) * np.sin(th) * 1.06, -.30 * np.cos(th), z], -1).astype(F)
    k = np.arange(n) % 5 == 0; u = r.normal(size=(n, 3)); u /= np.linalg.norm(u, axis=1)[:, None]; sd = np.where(u[:, 0] > 0, 1, -1); q = np.stack([sd * r.uniform(.2, .37, n), 0 * th, 1.74 - 0 * th], -1) + u * .165; P = np.where(k[:, None], q, P).astype(F)
    def grad(P, h=.004): return np.stack([f(P + A(*(h if i == k else 0 for i in range(3)))) - f(P - A(*(h if i == k else 0 for i in range(3)))) for k in range(3)], -1) / (2 * h)
    for _ in range(5): d = f(P); g = grad(P); P = P - (np.clip(d, -.06, .06) / np.maximum((g * g).sum(-1), .3))[:, None] * g
    g = grad(P); g /= np.linalg.norm(g, axis=1)[:, None] + 1e-6; k = np.abs(f(P)) < .003; lean = r.normal(0, .55, (n, 3)) + A(0, 0, -.35); P, g, lean = P[k], g[k], lean[k]; n = len(P); l = (L * r.uniform(.6, 1.35, len(k)))[k][:, None]; d1 = g + lean * .45; d2 = g * .7 + lean * .9; Q = np.stack([P - g * .002, P + d1 * l * .5, P + d1 * l * .5 + d2 * l * .5], 1)
    c = bpy.data.hair_curves.new('fuzz'); c.add_curves([3] * n); c.points.foreach_set('position', Q.reshape(-1).astype(F)); ra = c.attributes.get('radius') or c.attributes.new('radius', 'FLOAT', 'POINT'); ra.data.foreach_set('value', np.tile(A(.0011, .0008, .0003), n)); c.materials.append(m['fibre']); o = bpy.data.objects.new('fuzz', c); bpy.context.scene.collection.objects.link(o)
def body(m, arms, legs):
    f = lambda P: smax(smax(torso(P) + wob(P, .4, .9), P[..., 2] - 1.93, .06), 1.075 - P[..., 2], .05) - np.where(True, .0, 0)
    def fb(P):
        d = f(P)
        for q, a in zip((-1, 1), arms): dr = (a[1] - a[0]).normalized(); d = smin(d, smax(cap(P, (q * .2, 0, 1.74), a[0] + dr * .1, .165, .166), (P - A(*(a[0] + dr * .035))) @ A(*dr), .02), .06)
        g = np.exp(-(P[..., 0] / .008) ** 2) * (P[..., 1] < 0) * .007; pk = sum(np.exp(-((np.abs((P[..., 0] - q * (.24 + (P[..., 2] - 1.28) * .28)) / .008)) ** 2)) * (np.abs(P[..., 2] - 1.28) < .085) for q in (-1, 1)) * (P[..., 1] < 0) * .014; return smax(smax(d + g + pk, P[..., 2] - 1.93, .05), cutn(P), .03)
    cutn = lambda P: np.where(P[..., 1] < .02, (P[..., 2] - 1.80) * .75 - np.abs(P[..., 0]) * .9 + .02, -9)                                      # the V at the neck
    v, t = skin(fb, (-.72, -.5, .98), (.72, .5, 2.0), .0125); mk('wool', v, t, m['wool'])
    fuzz(fb, m)
    an = lambda P: np.arctan2(P[..., 1], P[..., 0])
    def hem(P): z = P[..., 2]; bul = .018 * np.sqrt(np.clip(1 - ((z - 1.045) / .075) ** 2, 0, 1)); return smax(torso(np.stack([P[..., 0], P[..., 1], np.full_like(z, 1.06)], -1), -.012) - bul + .0045 * np.sin(an(P) * 74), np.abs(z - 1.045) - .068, .03)
    v, t = skin(hem, (-.55, -.45, .94), (.55, .45, 1.15), .0085); mk('hem', v, t, m['rib'], mix(soft(np.minimum(np.abs(v[:, 2] - 1.065), np.abs(v[:, 2] - 1.03)) - .011), (246, 236, 214), (34, 48, 84)))
    def col(P): q = P - A(0, .03, 1.885); q = q @ np.array(Matrix.Rotation(-.30, 3, 'X'), F).T if False else q; zz = q[..., 2] + q[..., 1] * .42; an_ = np.arctan2(q[..., 0], -q[..., 1]); R = np.hypot(q[..., 0] / 1.08, q[..., 1]); zz = zz + .085 * np.exp(-(an_ / .5) ** 2); d = np.hypot((R - .222) * 1.25, zz * .62) - .042; return smax(d + .0035 * np.sin(an_ * 60), .03 - np.abs(an_), .03)
    v, t = skin(col, (-.36, -.36, 1.68), (.36, .36, 2.16), .0075); q = v - A(0, .03, 1.885); zz = q[:, 2] + q[:, 1] * .42 + .085 * np.exp(-(np.arctan2(q[:, 0], -q[:, 1]) / .5) ** 2); mk('collar', v, t, m['rib'], mix(soft(np.abs(np.abs(zz) - .018) - .009), (246, 236, 214), (34, 48, 84)))
    ft = lambda P: smin(smax(np.hypot(P[..., 0] / 1.12, P[..., 1] - .015) - .205, np.abs(P[..., 2] - 1.79) - .1, .03), np.hypot(np.hypot(P[..., 0] / 1.06, P[..., 1] - .03) - .178, P[..., 2] - 1.895 - (P[..., 1]) * .3) - .022, .02); v, t = skin(ft, (-.32, -.3, 1.62), (.32, .32, 2.02), .009); mk('tee', v, t, m['tee'])
    for z in (1.17, 1.33, 1.49, 1.65): y = surface(lambda P: f(P), 0.0, z); th, ph = np.meshgrid(np.linspace(0, math.pi, 16), np.linspace(0, math.tau, 28, endpoint=False), indexing='ij'); n0 = np.stack([np.sin(th) * np.cos(ph), np.cos(th), np.sin(th) * np.sin(ph)], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(15), np.arange(28), indexing='ij'); q = np.stack([i * 28 + j, i * 28 + (j + 1) % 28, (i + 1) * 28 + (j + 1) % 28, (i + 1) * 28 + j], -1).reshape(-1, 4); mk('snap', n0 * A(.03, .014, .03) + A(0.034, y - .004, z), q, m['snap'])
    def star(P): x, z = P[..., 0] - .205, P[..., 2] - 1.56; a = np.arctan2(x, z); r = np.hypot(x, z); k = math.tau / 5; a = np.abs((a + k / 2) % k - k / 2); px, pz = r * np.sin(a), r * np.cos(a); R1, R2 = .098, .05; e = A(math.sin(k / 2) * R2, math.cos(k / 2) * R2 - R1); nx = -e[1], e[0]; ln = math.hypot(*nx); d2 = (px * nx[0] + (pz - R1) * nx[1]) / ln; return smax(np.abs(fb(P) - .004) - .013, d2 - .008, .014)
    v, t = skin(star, (.06, -.5, 1.42), (.35, -.1, 1.7), .0065); mk('star', v, t, m['gold'])
    for s, (sh, el, wr) in zip((-1, 1), arms):                                                                               # sleeves and cuffs
        d1, d2 = (el - sh).normalized(), (wr - el).normalized(); l2 = (wr - el).length; we = wr - d2 * .055
        def fs(P):
            a = cap(P, sh + d1 * .02, el, .168, .150); b = cap(P, el, we, .150, .128); u = np.clip((P - A(*el)) @ A(*d2) / l2, 0, 1); d = smin(a, b, .07) + wob(P * .6, s * 2 + 3, 1.3); w = (P - A(*we)) @ A(*d2); d = d - .02 * np.exp(-((w + .07) / .06) ** 2); fo = (P - A(*el)) @ A(*(d1 + d2).normalized()); d = d + .009 * np.sin(fo * 62) * np.exp(-(fo / .13) ** 2); d = smax(d, w, .05); return smax(d, -((P - A(*(sh + d1 * .03))) @ A(*d1)), .03)
        pts = np.array([list(sh), list(el), list(wr)]); v, t = skin(fs, pts.min(0) - .24, pts.max(0) + .24, .0105); mk('sleeve', v, t, m['sleeve'])
        x = d2.orthogonal().normalized(); y = d2.cross(x)
        def fc(P): q = P - A(*wr); w = q @ A(*d2); a = np.arctan2(q @ A(*y), q @ A(*x)); r = np.hypot(q @ A(*x), q @ A(*y)); return smax(smax(r - .098 - .014 * np.sqrt(np.clip(1 - (w / .07) ** 2, 0, 1)) + .004 * np.sin(a * 34), np.abs(w) - .066, .03), -(r - .062), .02)
        v, t = skin(fc, np.array(wr) - .17, np.array(wr) + .17, .0065); w = (v - A(*wr)) @ A(*d2); mk('cuff', v, t, m['rib'], mix(soft(np.abs(w - .012) - .014), (246, 236, 214), (34, 48, 84)))
    def fl(P):                                                                                                              # trousers
        d = ell(P, (0, 0, 1.03), (.345, .25, .17))
        for s, (hp, kn, ak) in zip((-1, 1), legs): a = cap(P, hp, kn, .185, .162); b = cap(P, kn, ak + V((0, 0, .05)), .162, .152); z = P[..., 2] - ak.z; c = smin(a, b, .06); c = c + .010 * np.sin(z * 58 + P[..., 0] * 9 * s + P[..., 1] * 14) * (np.exp(-((z - .12) / .13) ** 2) + .55 * np.exp(-((P[..., 2] - kn.z) / .1) ** 2)); d = smin(d, c, .045)
        d = d + wob(P, 7, .9); d = d + .006 * np.exp(-((np.abs(np.abs(P[..., 0]) - .345) - .0) / .006) ** 2) * 0
        for (hp, kn, ak) in legs: d = np.where((np.abs(P[..., 0] - ak.x) < .26) & (np.abs(P[..., 1] - ak.y) < .3), smax(d, ak.z + .03 - P[..., 2], .03), d)
        return d
    L_ = np.array([list(p) for g in legs for p in g]); v, t = skin(fl, L_.min(0) - .3, np.maximum(L_.max(0) + .3, (.5, .4, 1.2)), .0125); mk('trousers', v, t, m['denim'], np.broadcast_to(lin((62, 92, 146)), v.shape))
    for s, (hp, kn, ak) in zip((-1, 1), legs):                                                                             # turned-up ends
        c = ak + V((0, 0, .075)); fk = lambda P: smax(np.abs(np.hypot(P[..., 0] - c.x, (P[..., 1] - c.y)) - .166 + wob(P, 2, .7)) - .017, np.abs(P[..., 2] - c.z) - .058, .02); v, t = skin(fk, np.array(c) - .24, np.array(c) + .24, .0085); st = np.abs(np.abs(v[:, 2] - c.z) - .038) < .004; mk('turnup', v, t, m['denim'], np.where(st[:, None], lin((240, 190, 110)), lin((150, 178, 214))))
def shoe(M4, m, side):
    W = np.array(M4, F)
    foot = lambda P, g=0: smin(ell(P, (.012, -.17, .1), (.142 + g, .2 + g, .125 + g)), ell(P, (0, .06, .12), (.118 + g, .15 + g, .15 + g)), .12)
    out = lambda P: np.minimum(np.hypot((P[..., 0] - .012 * S01(-P[..., 1] / .2)) / .160, (P[..., 1] + .165) / .225), np.hypot(P[..., 0] / .134, (P[..., 1] - .05) / .185)) - 1; fo = lambda P: smin(np.hypot((P[..., 0] - .012) / .160, (P[..., 1] + .165) / .225) - 1, np.hypot(P[..., 0] / .134, (P[..., 1] - .05) / .185) - 1, .55) * .15
    sole = lambda P: smax(fo(P) + .004 * np.clip(np.sin(np.arctan2(P[..., 1] + .06, P[..., 0]) * 46), -.3, .3) * (P[..., 2] < .045), np.abs(P[..., 2] - .045) - .045, .03); v, t = skin(sole, (-.22, -.46, -.03), (.23, .3, .13), .0075); mk('sole', v, t, m['shoe'], mix(soft(np.abs(v[:, 2] - .066) - .008), (226, 84, 58), (250, 247, 240)), W)
    up = lambda P: smax(smax(smin(foot(P), cap(P, (0, .055, .12), (0, .07, .245), .122, .118), .07), .06 - P[..., 2], .02), P[..., 2] - .27, .03)
    f = lambda P: smax(up(P), -cap(P, (0, .07, .2), (0, .075, .4), .088, .095), .02); v, t = skin(f, (-.22, -.46, .02), (.23, .3, .32), .0075); ht = soft(np.minimum(v[:, 1] + .27 - 7.2 * (v[:, 0] - .012) ** 2, np.maximum(.12 - v[:, 1], v[:, 2] - .2)), .005); tg = soft(np.maximum(np.maximum(np.abs(v[:, 0]) - .052, v[:, 1] - .02), .13 - v[:, 2]), .005); c = mix(tg, (255, 226, 150), (246, 186, 58)); c = c * (1 - ht[:, None]) + lin((250, 247, 240)) * ht[:, None]; mk('upper', v, t, m['shoe'], c, W)
    g = lambda y, x: next((z for z in np.linspace(.34, .05, 150) if up(np.array([[x, y, z]], F))[0] < 0), .2); fl = None; segs = []
    for k, y in enumerate((-.2, -.15, -.10, -.055)): pts = [(x, y + .012 * (1 if k % 2 else -1) * x / .05, g(y, x) + .009) for x in np.linspace(-.066, .066, 7)]; segs += list(zip(pts[:-1], pts[1:]))
    yb = -.042; z = g(yb, 0) + .02
    for s in (-1, 1): lp = [(s * (.012 + .062 * math.sin(a) * (1.0)), yb - .012 - .03 * math.sin(a), z + .028 * math.sin(a * 1.0) - .03 * (a / 3.14) * 0 + .018 * math.cos(a)) for a in np.linspace(.0, math.pi, 9)]; segs += list(zip(lp[:-1], lp[1:]))
    v, t = skin(lambda P: U(*[cap(P, a, b, .0125, .0125) for a, b in segs], k=.004), (-.12, -.26, .1), (.12, .02, .36), .006); mk('laces', v, t, m['white'], None, W)
# ------------------------------------------------------------------ the whole boy
EXPR = {'happy': dict(w=.115, smile=.8, up=(60, 60), low=(-50, -50), brow=(.25, .25), look=(0, -.02)), 'laugh': dict(w=.135, open=.105, smile=1, up=(54, 54), low=(-34, -34), brow=(.8, .8), puff=.6), 'wow': dict(w=.055, open=.075, smile=-.05, up=(66, 66), low=(-56, -56), brow=(1.2, 1.2), pupil=.2), 'shut': dict(w=.1, smile=.9, up=(-16, -16), low=(-18, -18), brow=(.1, .1), puff=.5), 'doubt': dict(w=.085, smile=-.35, skew=.03, up=(24, 46), low=(-34, -40), brow=(-.5, 1.0), btilt=(-.3, .1), look=(.35, .08)), 'sad': dict(w=.085, smile=-1, up=(34, 34), low=(-40, -40), brow=(.45, .45), btilt=(.95, .95), look=(0, -.18), red=.12), 'cheeky': dict(w=.12, open=.05, smile=1, up=(50, -14), low=(-38, -12), brow=(.7, 0), puff=.55)}
Z = V((0, 0, 1))
def frame(o, d, back): d = d.normalized(); b = (back - d * back.dot(d)).normalized(); x = d.cross(b); return Matrix.LocRotScale(o, Matrix((x, d, b)).transposed(), None)
STAND = dict(expr='happy', head=(0, 0, 0), arms=((V((-.355, 0, 1.70)), V((-.53, .03, 1.42)), V((-.585, -.09, 1.17))), (V((.355, 0, 1.70)), V((.53, .03, 1.42)), V((.585, -.09, 1.17)))), backs=(V((-1, -.15, 0)), V((1, -.15, 0))), hands=('rest', 'rest'), legs=((V((-.165, 0, 1.0)), V((-.18, -.02, .62)), V((-.185, .02, .27))), (V((.165, 0, 1.0)), V((.18, -.02, .62)), V((.185, .02, .27)))), feet=(-.22, .22))
def boy(p, m, res=1):
    e = p['expr']; e = EXPR[e] if isinstance(e, str) else e; yaw, nod, tilt = p['head']; H = Matrix.Translation((0, .0, 2.585)) @ Matrix.Translation((0, .05, -.38)) @ (Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(nod, 4, 'X') @ Matrix.Rotation(tilt, 4, 'Y')) @ Matrix.Translation((0, -.05, .38)); head(H, e, m); hair(H, m); glasses(H, m) if p.get('glasses', True) else None
    body(m, p['arms'], p['legs'])
    for i, s in enumerate((-1, 1)): sh, el, wr = p['arms'][i]; d = p.get('dirs', (None, None))[i] or (wr - el).normalized(); W = frame(wr + d * .045, d, p['backs'][i]); hand(W, p['hands'][i], m, p.get('thumbs', (-1, 1))[i])
    for i, s in enumerate((-1, 1)): ak = p['legs'][i][2]; shoe(Matrix.Translation((ak.x, ak.y - .02, ak.z - .27)) @ Matrix.Rotation(p['feet'][i], 4, 'Z'), m, s)
def studio(bg=(140, 200, 226), az=0):
    Rz = Matrix.Rotation(az, 3, 'Z')
    S = bpy.context.scene; W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (1, .95, .9, 1); W.node_tree.nodes['Background'].inputs[1].default_value = .5
    y = np.concatenate([np.linspace(-9, 3, 10), 3 + 2.5 * np.sin(np.linspace(.05, math.pi / 2, 16)), [5.5]]); z = np.concatenate([np.zeros(10), 2.5 - 2.5 * np.cos(np.linspace(.05, math.pi / 2, 16)), [14]]); n = len(y); v = np.concatenate([np.stack([np.full(n, x), y, z], 1) for x in (-14, 14)]); q = np.array([(i, i + n, i + n + 1, i + 1) for i in range(n - 1)]); mk('wall', v @ np.array(Rz).T, q, mat('wall', bg, .9))
    def ar(loc, to, e, size, c=(1, 1, 1)): l = bpy.data.lights.new('a', 'AREA'); l.energy = e; l.size = size; l.color = c; o = bpy.data.objects.new('a', l); loc = Rz @ V(loc); o.location = loc; o.rotation_euler = (V(to) - loc).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o)
    ar((-3.2, -4.8, 4.8), (0, 0, 2), 350, 3.6, (1, .965, .92)); ar((4.2, -3.8, 2.6), (0, 0, 1.9), 95, 4.5, (.93, .95, 1)); ar((0, -5, .6), (0, 0, 2), 25, 3, (1, .93, .9)); ar((2.6, 3.4, 4.6), (0, 0, 2.3), 190, 2.2, (1, .92, .82)); ar((-3.0, 2.8, 3.4), (0, 0, 2.2), 150, 1.6, (.9, .94, 1))
VIEWS = {'face': ((0, 0, 2.60), 1.85, 0, .02), 'face34': ((0, 0, 2.60), 1.85, .62, .03), 'bust': ((0, 0, 2.17), 2.75, .0, .02), 'full': ((0, 0, 1.62), 3.9, .0, .05), 'full34': ((0, 0, 1.62), 3.9, .6, .05), 'side': ((0, 0, 1.62), 3.9, 1.57, .04), 'back': ((0, 0, 1.62), 3.9, 2.75, .05), 'hl': ((-.38, -.5, 1.72), .75, -.25, .05), 'hp': ((-.62, -.3, 2.0), .75, 0, .05), 'hw': ((.77, -.25, 2.12), .75, 0, .05), 'hr': ((.6, -.12, 1.08), .75, .35, .05), 'feet': ((0, 0, .4), 1.3, .45, .22)}
def camera(view, W, Hh):
    c, w, az, el = VIEWS[view] if isinstance(view, str) else view; S = bpy.context.scene; cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); S.collection.objects.link(cam); S.camera = cam; cd.sensor_fit = 'VERTICAL'; cd.lens = 70; d = w * 70 / 24; c = V(c); cam.location = c + V((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * d; cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler(); return cam
def shoot(out, view, W=1080, Hh=1350, pct=50, samples=24):
    S = bpy.context.scene; camera(view, W, Hh); S.render.engine = 'CYCLES'; S.cycles.samples = samples; S.cycles.use_denoising = True; S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = W, Hh, pct; S.view_settings.view_transform = 'Khronos PBR Neutral'; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 94; S.render.filepath = out; bpy.ops.render.render(write_still=True)
A0 = STAND['arms']
WAVE = dict(expr='laugh', head=(.06, 0, .10), arms=(A0[0], (V((.355, 0, 1.72)), V((.66, -.10, 1.60)), V((.76, -.24, 1.98)))), backs=(V((-1, -.15, 0)), V((0, 1, 0))), hands=('rest', 'open'), thumbs=(-1, 1), dirs=(None, V((.05, -.05, 1))))
THUMB = dict(expr='cheeky', head=(-.05, 0, -.08), arms=((V((-.355, 0, 1.70)), V((-.56, -.16, 1.46)), V((-.40, -.47, 1.66))), A0[1]), backs=(V((-.85, -.5, 0)), V((1, -.15, 0))), hands=('thumb', 'rest'), thumbs=(-1, 1), dirs=(V((.55, -.80, .08)), None))
POINT = dict(expr='happy', head=(.12, -.04, -.06), arms=((V((-.355, 0, 1.70)), V((-.60, -.14, 1.50)), V((-.62, -.30, 1.86))), A0[1]), backs=(V((0, 1, 0)), V((1, -.15, 0))), hands=('point', 'rest'), thumbs=(-1, 1), dirs=(V((-.03, -.05, 1)), None))
THINK = dict(expr='doubt', head=(-.1, .02, .1), arms=(A0[0], (V((.355, 0, 1.68)), V((.50, -.22, 1.36)), V((.26, -.50, 1.72)))), backs=(V((-1, -.15, 0)), V((.55, -.8, 0))), hands=('rest', 'fist'), thumbs=(-1, 1), dirs=(None, V((-.35, -.02, .95))))
OPEN = dict(expr='wow', arms=((V((-.355, 0, 1.72)), V((-.64, -.08, 1.55)), V((-.80, -.30, 1.82))), (V((.355, 0, 1.72)), V((.64, -.08, 1.55)), V((.80, -.30, 1.82)))), backs=(V((0, 1, 0)), V((0, 1, 0))), hands=('open', 'open'), thumbs=(-1, 1), dirs=(V((-.18, -.05, 1)), V((.18, -.05, 1))))
if __name__ == '__main__':
    import time; a = sys.argv[1:]; bpy.ops.wm.read_factory_settings(use_empty=True); t0 = time.time(); m = materials(); x = a[2] if len(a) > 2 else 'happy'; p = dict(STAND); p.update(globals()[x] if x.isupper() else {'expr': x}); boy(p, m); print('BUILD %.1f' % (time.time() - t0)); az = VIEWS[a[1]][2] if a[1] in VIEWS else 0; studio(az=az if abs(az) > 1 else 0)
    shoot(a[0] if a[0].startswith('/') else '/home/claude/sapir-kingdom/' + a[0], a[1], pct=int(a[3]) if len(a) > 3 else 45, samples=int(a[4]) if len(a) > 4 else 16); print('ALL %.1f' % (time.time() - t0))
