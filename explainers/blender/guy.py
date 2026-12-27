"""The page's presenter: a cool young guy, an original character. The anatomy (head, body, hands, expressions, skeleton) starts from MakeHuman's CC0 base mesh and is restyled here; the hair is combed
strand by strand, the clothes are ours. Front is -y, feet on z=0, about 3.3 tall. python3 explainers/blender/guy.py <out.jpg> <view> [pose or expression] [pct] [samples]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import teen
from teen import *
from scipy.spatial import cKDTree
Z_ = np.load(os.path.dirname(os.path.abspath(__file__)) + '/human.npz'); NM = {n: i for i, n in enumerate(Z_['names'])}; TI, TX, TP = Z_['I'], Z_['X'].astype(F), Z_['P']; FB = Z_['F_body']; BN = {n: i for i, n in enumerate(Z_['bones'])}; PAR = Z_['parent']; SC_ = .19
SKIN = (238, 176, 146); LIP = (214, 116, 104); HAIRC = (44, 27, 19)
def lr(d): return {k.replace('*', s): w for k, w in d.items() for s in ('lr' if '*' in k else 'l')}
SHAPE = lr({'m/caucasian-male-young': .82, 'm/caucasian-male-child': .18, 'm/universal-male-young-averagemuscle-averageweight': .80, 'm/universal-male-child-averagemuscle-averageweight': .20, 'head/head-age-decr': .30, 'head/head-oval': .10, 'head/head-square': .15, 'head/head-scale-horiz-decr': .25, 'chin/chin-width-incr': .10, 'chin/chin-prominent-incr': .35, 'chin/chin-bones-incr': .30, 'chin/chin-jaw-drop-decr': .1,
    'nose/nose-scale-horiz-decr': .25, 'nose/nose-scale-depth-decr': .30, 'nose/nose-hump-decr': .35, 'nose/nose-point-up': .25, 'nose/nose-width1-decr': .2, 'nose/nose-scale-vert-decr': .20, 'mouth/mouth-lowerlip-volume-incr': .15, 'mouth/mouth-scale-horiz-incr': .25, 'mouth/mouth-cupidsbow-incr': .2, 'cheek/*-cheek-bones-incr': .30,
    'eyes/*-eye-height2-incr': .75, 'eyes/*-eye-height1-incr': .3, 'eyes/*-eye-height3-incr': .4, 'eyes/*-eye-corner2-up': .2, 'eyes/*-eye-bag-decr': .5, 'forehead/forehead-scale-vert-decr': .35, 'ears/*-ear-wing-decr': .5, 'ears/*-ear-scale-decr': .2, 'neck/neck-scale-horiz-decr': .8, 'neck/neck-scale-depth-decr': .25})
LX, RX = 'left', 'right'
def ex(s, d): return {('x/' + k).replace('*', 'left' if s == 'l' else 'right'): w for k, w in d.items()}
def sym(d): return {**ex('l', d), **ex('r', d)}
FACE = {'calm': {}, 'cool': {**sym({'eye-*-opened-up': .3, 'mouth-corner-puller': .75, 'mouth-part-later': .0, 'eyebrows-*-up': .1}), 'x/eyebrows-left-extern-up': .5}, 'happy': sym({'mouth-corner-puller': .9, 'mouth-part-later': .35, 'eye-*-slit': .2, 'eyebrows-*-up': .3}), 'laugh': sym({'mouth-corner-puller': 1.1, 'mouth-open': .22, 'mouth-upward-retraction': .75, 'mouth-part-later': .4, 'eye-*-slit': .15, 'eyebrows-*-up': .35})}
def add(V_, d):
    for n, w in d.items(): i = NM[n]; a, b = TP[i], TP[i + 1]; np.add.at(V_, TI[a:b], TX[a:b] * w)
def rows(n): i = NM[n]; return TI[TP[i]:TP[i + 1]], TX[TP[i]:TP[i + 1]]
def bone(v, b, e): N = Z_['N' + e]; return v[Z_['J' + e][N[b]:N[b + 1]]].mean(0)
EYES = 1.38; HEAD = 1.20
def person(expr):
    """vertices of the base mesh, shaped, with the face of expr, before the pose; also the eyes"""
    v0 = Z_['V'].copy(); add(v0, SHAPE); v = v0.copy(); add(v, expr); eye = []
    for s in 'lr':
        i = np.unique(Z_[f'F_helper-{s}-eye']); c = (v0[i].min(0) + v0[i].max(0)) / 2; R = float(np.ptp(v0[i], 0).mean() / 2); eye.append([c, R])
    d = np.zeros_like(v)
    for c, R in eye: r = np.linalg.norm((v0 - c) * A(1, 1, .8), axis=1); d += (v - c) * A(1, 1.06, .75) * ((EYES - 1) * S01((.62 - r) / .42))[:, None]
    far = v0[:, 1] > 6; v = v + d * far[:, None]
    def big(p): y = p[..., 1]; w = S01((y - 5.55) / .75)[..., None]; c = A(0, 6.0, .25); return p + (p - c) * (HEAD - 1) * w
    f0 = v0[np.unique(FB)][:, 1].min(); cv = lambda p: np.stack([p[..., 0], -p[..., 2], p[..., 1] - f0], -1) * SC_
    return cv(big(v)), cv(big(v0)), [(cv(big(c[None]))[0], R * EYES * HEAD * SC_) for c, R in eye]
def smooth(v, f, lv, attrs):
    """the mesh after lv rounds of subdivision, with the attributes carried along"""
    o = mk('t', v, f, None); 
    for k, a in attrs.items(): q = o.data.attributes.new(k, 'FLOAT', 'POINT'); q.data.foreach_set('value', a.astype(F))
    s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = lv; bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); n = len(me.vertices); w = np.empty(n * 3, F); me.vertices.foreach_get('co', w); q = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', q); nr = np.empty(n * 3, F); me.vertices.foreach_get('normal', nr); out = {}
    for k in attrs: x = np.empty(n, F); me.attributes[k].data.foreach_get('value', x); out[k] = x
    e.to_mesh_clear(); bpy.data.objects.remove(o); us, q = np.unique(q, return_inverse=True); return w.reshape(-1, 3)[us], q.reshape(-1, 4), nr.reshape(-1, 3)[us], {k: x[us] for k, x in out.items()}      # only what belongs to the skin
def mask(*names):
    a = np.zeros(len(Z_['V']), F)
    for n in names: i, x = rows(n); a[i] = np.maximum(a[i], np.linalg.norm(x, axis=1) / np.linalg.norm(x, axis=1).max())
    return a
def scalp(u, eye):
    """u: points on the resting head. 0 to 1 how much hair, and how far up the barber's fade we are (0 skin, 1 long hair)"""
    ez = eye[0][0][2]; x, y, z = np.abs(u[:, 0]), u[:, 1], u[:, 2] - ez; yb = YE                                              # yb: the middle of the ear
    front = z - np.interp(x, (0, .06, .105, .125, .16), (.152, .156, .160, .150, .10)); side = y - (yb - .040 - np.interp(z, (-.04, .03, .09, .14), (0, .012, .075, .30))); low = z - np.interp(y - yb, (-.08, -.03, -.012, .03, .055, .10, .16, .3), (-.030, -.020, .012, .012, -.050, -.105, -.125, -.13))
    low = np.where(((x > .150) | (np.abs(y - yb + .002) < .036)) & (z < .010) | (y - yb > -.10) & (y - yb < .052) & (z < -.012) & (z > -.11), -1, low); return np.maximum(front, side), np.maximum(front, side), low             # nothing grows on the ears
YE = -.078
def eyes(eye, m, look=(0, 0), H=Matrix()):
    th, ph = np.meshgrid(np.linspace(0, math.pi, 90), np.linspace(0, math.tau, 140, endpoint=False), indexing='ij'); n = np.stack([np.sin(th) * np.cos(ph), -np.cos(th), np.sin(th) * np.sin(ph)], -1).reshape(-1, 3).astype(F); i, j = np.meshgrid(np.arange(89), np.arange(140), indexing='ij'); q = np.stack([i * 140 + j, i * 140 + (j + 1) % 140, (i + 1) * 140 + (j + 1) % 140, (i + 1) * 140 + j], -1).reshape(-1, 4)
    a = np.arccos(np.clip(-n[:, 1], -1, 1)); ring = np.arctan2(n[:, 2], n[:, 0]); IR = .62; ir = lin((120, 72, 36)) * (.70 + .75 * S01((a - .22) / .30))[:, None] * (1 + .15 * np.sin(ring * 31) * np.sin(ring * 13 + 1))[:, None] * (1 - .55 * n[:, 2:3] / .5); c = np.broadcast_to(lin((247, 244, 241)), n.shape).copy()
    for col, e, w in ((lin((44, 24, 16)), IR, .05), (ir, IR - .07, .09), (lin((9, 6, 8)), .24, .03)): k = S01((e - a) / w + .5)[:, None]; c = c * (1 - k) + col * k
    bul = 1 + .035 * S01((IR + .06 - a) / .3)
    for (C, R), s in zip(eye, (1, -1)):
        Rm = np.array(Matrix.Rotation(look[0] + s * .03, 3, 'Z') @ Matrix.Rotation(-look[1], 3, 'X'), F); mk('eye', ((n * bul[:, None]) @ Rm.T) * R * .985 + C, q, m['eye'], c, H)
        for dx, dz, r in ((-.20, .25, .115), (.20, -.20, .045)): g = A(dx, -math.sqrt(1 - dx * dx - dz * dz), dz); g = Rm @ g; mk('glint', n * A(r, r * .22, r) * R + g * R * 1.04 + C, q, m['glint'], None, H)
def face(v, v0, eye, m):
    lip = np.maximum(mask('mouth/mouth-upperlip-volume-incr'), mask('mouth/mouth-lowerlip-volume-incr')); w, q, nr, a = smooth(v, FB, 2, {'lip': lip, 'x0': v0[:, 0], 'y0': v0[:, 1], 'z0': v0[:, 2]}); u = np.stack([a['x0'], a['y0'], a['z0']], 1); return w, q, nr, u, a['lip']
def MY(u):
    """how deep the skin of the face can be at this place; what lies behind it is the inside of the mouth"""
    f = u[:, 1] < -.10; T = cKDTree(u[f][:, [0, 2]]); d, i = T.query(u[:, [0, 2]], k=40); return u[f][:, 1][i].min(1) + .035
def paint(u, lip, eye, nr):
    g = lambda c, s: np.exp(-(((u - A(*c)) / A(*s)) ** 2).sum(1)); C = eye[0][0]; ez = C[2]; ex_ = abs(C[0]); ey = C[1]; b = .22 * (g((ex_ * 1.4, ey, ez - .075), (.05, .1, .035)) + g((-ex_ * 1.4, ey, ez - .075), (.05, .1, .035))) + .30 * g((0, ey - .09, ez - .125), (.035, .05, .03)) + .35 * (g((.24, YE, ez - .02), (.03, .06, .08)) + g((-.24, YE, ez - .02), (.03, .06, .08)))
    b = np.clip(b, 0, .8)[:, None]; col = lin(SKIN) * (1 - b) + lin(BLUSH) * b; k = (S01((lip - .25) / .45) * .75 * (np.abs(u[:, 0]) < .13))[:, None]; col = col * (1 - k) + lin(LIP) * k
    for (C_, R_), s_ in zip(eye, (1, -1)):                                                                                   # a soft dark line along the edge of the upper lid
        q = u - C_; d = np.linalg.norm(q, axis=1) / R_; fi = np.arctan2(q[:, 0] * s_, -q[:, 1]); el = np.arcsin(np.clip(q[:, 2] / R_ / d, -1, 1)); up = (d < 1.35) & (q[:, 1] < 0) & (np.abs(fi) < 1.25); X = np.linspace(-1.1, 1.2, 47); H_ = np.linspace(.0, 1.2, 1); lo_ = np.full(47, np.nan)
        for n_, x in enumerate(X): z = el[up & (np.abs(fi - x) < .06) & (el > -.05)]; lo_[n_] = z.min() if len(z) else np.nan
        ok = ~np.isnan(lo_); e_ = np.interp(fi, X[ok], np.convolve(np.pad(np.interp(X, X[ok], lo_[ok]), 2, 'edge'), np.ones(5) / 5, 'valid')[ok]); k = (up * S01((.15 - (el - e_)) / .07) * S01((el - e_ + .12) / .04) * S01((1.1 - np.abs(fi)) / .2) * (el > .06) * S01((fi + .66) / .12) * .9)[:, None]; col = col * (1 - k) + lin((48, 25, 19)) * k
    k = ((np.abs(u[:, 0]) < .10) & (u[:, 2] < ez - .11) & (u[:, 2] > ez - .200) & (u[:, 1] < -.12) & (u[:, 1] > MY(u)))[:, None]; col = np.where(k, lin((92, 22, 24)), col)                                          # inside the mouth
    fr, sd, lo = scalp(u, eye); k = (.86 * S01(fr / .02 + .3) * S01(sd / .02 + .3) * (.12 + .88 * S01(lo / .14)) * S01(lo / .012 + .3) * (u[:, 2] > ez - .2))[:, None]; return col * (1 - k) + lin(HAIRC) * k
def hairmat(name, c, rough=.34):
    x = bpy.data.materials.new(name); x.use_nodes = True; nt = x.node_tree; b = nt.nodes.new('ShaderNodeBsdfHairPrincipled'); b.inputs['Color'].default_value = (*lin(c), 1); b.inputs['Roughness'].default_value = rough; b.inputs['Radial Roughness'].default_value = .4
    for k in ('Random Color', 'Random Roughness'):
        if k in b.inputs: b.inputs[k].default_value = .25
    nt.links.new(b.outputs[0], nt.nodes['Material Output'].inputs['Surface']); return x
def comb(u, nr, eye, HM, sway=0.):
    """short faded sides, and a long smooth top combed from a side part, up at the front and back over the other side"""
    r = np.random.default_rng(4); C = eye[0][0]; ez = C[2]; fr, sd, lo = scalp(u, eye); on = (fr > -.004) & (sd > -.004) & (lo > -.004) & (u[:, 2] > ez - .16); S, Ns = u[on], nr[on]; T = cKDTree(S); full = u[(u[:, 2] > ez - .2)]; Nf = nr[(u[:, 2] > ez - .2)]; TF = cKDTree(full)
    def snap(p): d, i = TF.query(p, k=8); w = 1 / (d + 2e-3) ** 2; w /= w.sum(1)[:, None]; n = (Nf[i] * w[..., None]).sum(1); n /= np.linalg.norm(n, axis=1)[:, None]; c = (full[i] * w[..., None]).sum(1); return p - n * ((p - c) * n).sum(1)[:, None], n
    lo_, hi_ = S.min(0) - .01, S.max(0) + .01
    def roots(n): q = r.uniform(lo_, hi_, (n, 3)).astype(F); d, i = T.query(q); q = q[d < .012]; return snap(q)
    def top(p): return np.minimum(S01((p[:, 2] - ez - .095 - .02 * S01((p[:, 1] + .02) / .15) + .022 * (r.random(len(p)) - .5)) / .055), 1)                     # 1 where the long hair grows
    p, n = roots(1500000); a = scalp(p, eye); ok = (a[0] > 0) & (a[1] > 0) & (a[2] > 0); e_ = p[:, 1] - YE; ok &= ~((p[:, 2] < ez - .008) & (p[:, 2] > ez - .11) & (e_ > -.10) & (e_ < .052)); p, n, a = p[ok], n[ok], [x[ok] for x in a]; t = top(p); k = np.clip(a[2] / .14, 0, 1)
    side = (r.random(len(p)) < .75 * (1 - t) * (.30 + .70 * k))  & (p[:, 1] > -.17); q, m_ = p[side], n[side]; L = (.005 + .015 * k[side] ** 1.4)[:, None] * r.uniform(.8, 1.15, (side.sum(), 1)); g = A(0, .55, -.8) - m_ * (m_ @ A(0, .55, -.8))[:, None]; g += r.normal(0, .12, g.shape); s_ = np.linspace(0, 1, 5); P = q[:, None] + (g * L)[:, None] * s_[None, :, None] + (m_ * (.0025 + .006 * k[side][:, None]))[:, None] * np.sin(s_ * 2.2)[None, :, None]; strands('sides', P, (np.array([1, 1, .9, .7, .3], F) * .00085)[None], hairmat('hs', HAIRC, .45), HM); print('side hairs', len(P))
    sel = r.random(len(p)) < .42 * t; q, m_ = p[sel], n[sel]; q = q - m_ * .002; PX = .078; rt = S01((PX - q[:, 0]) / .010); fz = S01((-.13 - q[:, 1]) / .12); bk = S01((q[:, 1] - .02) / .12); N = len(q); lump = np.sin(q[:, 0] * 41 + q[:, 1] * 23) * .5 + np.sin(q[:, 1] * 57 - q[:, 0] * 19 + 1) * .5; cl = np.round(q[:, 0] * 90 + q[:, 1] * 60); crnd = np.sin(cl * 12.9898) * .5
    d = np.stack([-.66 + .0 * fz + .30 * bk, .74 - .22 * fz + .25 * bk, np.zeros(N)], 1).astype(F); dl = np.stack([np.full(N, .55), np.full(N, .55), np.full(N, -.35)], 1); d = d * rt[:, None] + dl * (1 - rt)[:, None]; d += r.normal(0, .035, d.shape) + (lump * .10 + crnd * .05)[:, None] * A(.5, 1, 0)
    L = (.165 + .030 * fz - .055 * bk) * rt + .05 * (1 - rt); L = L * (1 - .62 * S01((-q[:, 0] - .02) / .10) * rt) * r.uniform(.86, 1.06, N) * (1 + .05 * lump); hgt = (.020 + .058 * fz + .016 * (1 - bk) - .006 * bk) * rt * (1 - .35 * S01((-q[:, 0] - .05) / .08)) + .006 * (1 - rt); hgt *= 1 + .10 * lump + .06 * crnd; lay = r.uniform(.25, 1.0, N) ** .7; K = 18; P = []; c, nn = q, m_
    for i in range(K):
        s_ = i / (K - 1); h = hgt * lay * (np.sin(np.minimum(s_ / .62, 1) * math.pi / 2) ** .8) * (1 - .40 * S01((s_ - .5) / .5)); P.append(c + nn * h[:, None]); tg = d - nn * (d * nn).sum(1)[:, None]; tg /= np.linalg.norm(tg, axis=1)[:, None] + 1e-6; c, nn = snap(c + tg * (L / (K - 1))[:, None])
    P = np.stack(P, 1); ker = np.array([1, 2, 3, 2, 1]) / 9; Q = P.copy(); Q[:, 2:-2] = sum(P[:, i:K - 4 + i] * ker[i] for i in range(5)); ok = ~((Q[:, 6:, 2] < ez + .150 - .9 * np.maximum(0, np.abs(Q[:, 6:, 0]) - .09)) & (Q[:, 6:, 1] < -.17)).any(1); Q = Q[ok]; strands('top', Q, (np.concatenate([np.full(K - 5, 1.), [.9, .8, .65, .45, .2]]) * .00125).astype(F)[None], hairmat('ht', HAIRC, .30), HM); print('top hairs', N)
def brows(u, w, nr, eye, m):
    r = np.random.default_rng(9); C = eye[0][0]; far = (u[:, 1] < -.15) & (np.abs(u[:, 2] - C[2]) < .16); T = cKDTree(u[far][:, [0, 2]]); W, Nn = w[far], nr[far]; Pp = []; Dd = []
    for s in (1, -1):
        n = 1500; t = r.random(n); t = np.where((t < .12) & (r.random(n) < .5), r.random(n), t); th = np.interp(t, (0, .15, .55, 1), (.0052, .0080, .0072, .0015)); o = r.uniform(-1, 1, n); f = lambda t: np.stack([.030 + .082 * t, .052 + .013 * np.sin(np.minimum(t / .66, 1) * math.pi / 2) - .020 * np.clip((t - .62) / .38, 0, 1) ** 1.5], 1); c = f(t); e = f(np.minimum(t + .02, 1.02)) - c; e /= np.linalg.norm(e, axis=1)[:, None]; g = np.stack([-e[:, 1], e[:, 0]], 1); c = c + g * (o * th)[:, None]; an = (.75 * (1 - t) ** 1.5 * (.6 - .4 * o) - o * .35 * t + r.normal(0, .10, n))[:, None]; dv = e * np.cos(an) + g * np.sin(an); L = (.017 * np.interp(t, (0, .3, 1), (.9, 1, .6)))[:, None]; pts = []
        for q in (0, .33, .66, 1): x = c + dv * L * q; _, i = T.query(np.stack([s * x[:, 0], C[2] + x[:, 1]], 1), k=4); pts.append(W[i].mean(1) + Nn[i].mean(1) * (.0008 + .0035 * math.sin(q * 2.4)))
        Pp.append(np.stack(pts, 1))
    P = np.concatenate(Pp).astype(F); strands('brow', P, np.array([[.0013, .0013, .0010, .0004]], F), hairmat('hb', HAIRC, .5), HI)
HI = Matrix()
def lashes(w, eye, m):
    r = np.random.default_rng(2)
    for (C, Rr), s in zip(eye, (1, -1)):
        q = w - C; d = np.linalg.norm(q, axis=1); q, d = q[(d < Rr * 1.5) & (q[:, 1] < 0)], d[(d < Rr * 1.5) & (q[:, 1] < 0)]; fi = np.arctan2(q[:, 0] * s, -q[:, 1]); el = np.arcsin(np.clip(q[:, 2] / d, -1, 1)); up = el > .12; F_ = np.linspace(-.80, .95, 40); E = np.array([(lambda z: z.min() if len(z) else np.nan)(el[up & (np.abs(fi - x) < .07) & (d < Rr * 1.22)]) for x in F_]); ok = ~np.isnan(E); E = np.interp(F_, F_[ok], E[ok]); E = np.convolve(np.pad(E, 4, 'edge'), np.ones(9) / 9, 'valid'); pt = np.stack([s * np.sin(F_) * np.cos(E), -np.cos(F_) * np.cos(E), np.sin(E)], 1) * Rr * 1.075 + C; rad = Rr * .045 * np.interp(F_, (-.8, -.4, .5, .95), (.3, .8, 1.1, .6)); strands('lid', pt[None].astype(F), rad[None].astype(F), m['brow'], HI)
        n = 70; t = np.sort(r.uniform(3, 39, n)); b = np.stack([np.interp(t, np.arange(40), pt[:, k]) for k in range(3)], 1); f_ = np.interp(t, np.arange(40), F_); o = np.stack([s * np.sin(f_ * 1.25), -np.cos(f_), np.full(n, .25)], 1); L = Rr * np.interp(f_, (-.8, 0, .95), (.16, .28, .40)); P = np.stack([b + o * (L * x)[:, None] + A(0, 0, 1) * (L * .55 * x * x)[:, None] for x in (0, .33, .66, 1)], 1); strands('lash', P.astype(F), np.array([[.0011, .0010, .0007, .0002]], F), m['brow'], HI)
# ------------------------------------------------------------------ from the anatomical body: the head on its neck, and the hands
NECK = A(0, .035, 0)
def headgear(p, m):
    e = p['expr']; v, v0, eye = person(FACE[e] if isinstance(e, str) else e); up = p.get('lift', .035); fw = p.get('fw', .085); sh = A(0, fw, up); v, v0 = v + sh, v0 + sh; eye = [(c + sh, r) for c, r in eye]; w, q, nr, u, lip = face(v, v0, eye, m); col = paint(u, lip, eye, nr); u0, _, n0, _ = smooth(v0, FB, 2, {}); ez = eye[0][0][2]; yaw, nod, tilt = p['head']; pv = V((0, .06 + fw * .5, ez - .30)); return v, w, q, nr, u, col, eye, u0, n0, ez, pv
def turn(P, H, pv, ez): k = S01((P[:, 2] - (ez - .42)) / .26)[:, None]; M = np.array(H, F); return P * (1 - k) + (P @ M[:3, :3].T + M[:3, 3]) * k
FN = {'rest': ((8, 18, 10), (12, 22, 12), (16, 26, 14), (20, 28, 14), (0, 8, 10), 0), 'open': ((-8, -4, -2), (-8, -4, -2), (-8, -4, -2), (-8, -4, -2), (0, 0, 0), .8), 'fist': ((78, 92, 52), (80, 94, 54), (82, 94, 54), (84, 92, 52), (34, 34, 46), 0), 'thumb': ((78, 92, 52), (80, 94, 54), (82, 94, 54), (84, 92, 52), (-22, -8, -6), 0), 'two': ((-8, -2, -2), (-6, -2, -2), (80, 98, 62), (80, 98, 66), (36, 44, 46), .9), 'point': ((-6, -2, -2), (80, 94, 54), (82, 94, 54), (84, 92, 52), (36, 40, 40), 0)}
def hands(p, m, big=1.10):
    v = Z_['V'].copy(); add(v, SHAPE); f0 = v[np.unique(FB)][:, 1].min(); v = np.stack([v[:, 0], -v[:, 2], v[:, 1] - f0], 1) * SC_
    for i, sd in enumerate('RL'):
        bn = lambda n, e='head': bone_(v, BN[f'{n}.{sd}'], e); wr = bn('wrist'); mid = bn('finger3-1'); ix, pk = bn('finger2-1'), bn('finger5-1'); d = mid - wr; d /= np.linalg.norm(d); lat = ix - pk; lat -= d * (lat @ d); lat /= np.linalg.norm(lat); nrm = np.cross(lat, d) * (1 if sd == 'L' else -1); el = bn('lowerarm01'); keep = {BN[f'{b}.{sd}'] for b in ['wrist', 'lowerarm02', 'metacarpal1', 'metacarpal2', 'metacarpal3', 'metacarpal4'] + [f'finger{a}-{b}' for a in range(1, 6) for b in (1, 2, 3)]}; pal = nrm
        tp = bone_(v, BN[f'finger1-2.{sd}'], 'head') - (ix + pk) / 2                                                         # which side the palm is on: the thumb leans to it
        if tp @ pal > 0: pal = -pal                                                                                             # pal: out of the back of the hand
        fp = FN[p['hands'][i]]; M_ = {}; ax = lat * (1 if np.cross(lat, d) @ pal < 0 else -1)                                      # turning about ax takes the fingers towards the palm
        for f in range(5):
            T_ = Matrix(); cur = fp[4] if f == 0 else fp[f - 1]; sp = 0 if f == 0 else (.17, .05, -.06, -.18)[f - 1] * fp[5] if cur[0] < 40 else (-.04, .04, .34, .85)[f - 1]
            for j in (1, 2, 3):
                b = BN[f'finger{f + 1}-{j}.{sd}']; h, t_ = bone_(v, b, 'head'), bone_(v, b, 'tail'); a_ = ax
                if f == 0: dd = (t_ - h) / np.linalg.norm(t_ - h); a_ = np.cross(dd, pk + (mid - pk) * .5 - pal * .02 - h); a_ /= np.linalg.norm(a_)
                Rq = Matrix.Rotation(math.radians(cur[j - 1]), 4, V(a_.tolist())); S_ = Matrix.Rotation(sp * (1 if np.cross(pal, d) @ lat > 0 else -1), 4, V(pal.tolist())); Rq = (Rq @ S_ if cur[0] >= 40 else S_ @ Rq) if j == 1 and sp else Rq; T_ = T_ @ Matrix.Translation(h.tolist()) @ Rq @ Matrix.Translation((-h).tolist()); M_[b] = np.array(T_, F)
        W = np.zeros((len(v), 1), F); acc = np.zeros_like(v); tot = np.zeros(len(v), F); kp = np.zeros(len(v), F)
        for b in range(len(BN)):
            a0, a1 = Z_['WP'][b], Z_['WP'][b + 1]; I_, X_ = Z_['WI'][a0:a1], Z_['WX'][a0:a1]
            if b in keep: M4 = M_.get(b, np.eye(4, dtype=F)); acc[I_] += (v[I_] @ M4[:3, :3].T + M4[:3, 3]) * X_[:, None]; tot[I_] += X_; kp[I_] += X_
        ok = kp > .5; w = np.where(tot[:, None] > 0, acc / np.maximum(tot, 1e-6)[:, None], v); fs = FB[ok[FB].all(1)]; sh, elb, wt = p['arms'][i]; D = p.get('dirs', (None, None))[i] or (wt - elb).normalized(); bk = p['backs'][i]; G = frame(wt + D * .015, D, bk); x3 = np.cross(d, pal); Q0 = np.stack([x3, d, pal], 1); w = ((w - wr) @ Q0) * big; fs = fs[(w[fs][..., 1] > -.075).all(1)]; o, q, nr, _ = smooth(w, fs, 2, {}); r = lin(SKIN); g_ = S01((o[:, 1] - .10) / .12)[:, None] * .22; g_ = g_ * np.clip(1 - nr[:, 2:3] * .3, 0, 1); mk('hand', o, q, m['skin'], r * (1 - g_) + lin(BLUSH) * g_, G)
def bone_(v, b, e): N = Z_['N' + e]; return v[Z_['J' + e][N[b]:N[b + 1]]].mean(0)
# ------------------------------------------------------------------ clothes: an oversized pair of jeans; the jacket and the shirt come from teen.body
teen.TEE = (2.715, .172, .01); teen.JACK = (31, 32, 38); teen.LINE = (240, 104, 34); teen.STRIPE = (31, 32, 38)
JEAN, JLIGHT, THREAD = (62, 92, 134), (126, 158, 194), (204, 138, 66)
def jeans(m, legs):
    def leg(P, s, hp, kn, ak):
        q = P; a = cap(q, hp, kn, .176, .164); b = cap(q, kn, ak - V((0, 0, .02)), .164, .172); d = smin(a, b, .09); z = P[..., 2] - ak.z; an = P[..., 0] * s; f = np.exp(-((z - .10) / .13) ** 2); d = d - .020 * np.exp(-((z - .05) / .06) ** 2) + .015 * np.sin(z * 52 + P[..., 0] * 13 * s + P[..., 1] * 10 + np.sin(P[..., 1] * 9) * 1.2) * f
        kz = P[..., 2] - kn.z; d = d + .009 * np.sin(kz * 44 + P[..., 1] * 16 + an * 6) * np.exp(-(kz / .13) ** 2) * S01((P[..., 1] + .02) / .1) + .007 * np.sin(kz * 17 + P[..., 0] * 21 + 1.3) * np.exp(-((kz + .25) / .22) ** 2); return smax(d, ak.z - .085 - P[..., 2], .012)
    def f(P):
        d = ell(P, (0, 0, 1.64), (.302, .222, .19)); L_ = [leg(P, s, *g) for s, g in zip((-1, 1), legs)]; d = smin(d, smin(L_[0], L_[1], .02), .06); cz = P[..., 2] - 1.42; d = d + .007 * np.sin(np.abs(P[..., 0]) * 40 + cz * 34) * np.exp(-(cz / .1) ** 2) * (P[..., 1] < 0) * np.exp(-(P[..., 0] / .16) ** 2) + wob(P * .8, 7, 1.0)
        return d
    L_ = np.array([list(p) for g in legs for p in g]); v, t = skin(f, L_.min(0) - .27, np.maximum(L_.max(0) + .28, (.42, .3, 1.86)), .0095); n = np.zeros(len(v), F); light = np.zeros(len(v), F); thr = np.zeros(len(v), F)
    for s, (hp, kn, ak) in zip((-1, 1), legs):
        c = lambda z, i: np.interp(z, (ak.z, kn.z, hp.z), (ak[i], kn[i], hp[i])); own = (v[:, 0] * s > 0) | (v[:, 2] > 1.5); x = v[:, 0] - c(v[:, 2], 0); y = v[:, 1] - c(v[:, 2], 1); an = np.arctan2(x * s, -y); fr = np.exp(-((an - .05) / .62) ** 2); light = np.maximum(light, own * fr * (.62 * np.exp(-((v[:, 2] - kn.z - .30) / .26) ** 2) + .50 * np.exp(-((v[:, 2] - kn.z + .10) / .20) ** 2))); sm = soft(np.minimum(np.abs(an - 1.55), 9) * .15 - .0022, .003) * own * (v[:, 2] < 1.60); thr = np.maximum(thr, sm); hz = ak.z - .085 + .045; thr = np.maximum(thr, soft(np.abs(v[:, 2] - hz) - .0022, .003) * own)
        pc = np.hypot((np.abs(v[:, 0]) - .30) / 1.15, v[:, 2] - 1.70) - .155; thr = np.maximum(thr, soft(np.abs(pc) - .0024, .003) * (v[:, 1] < -.02) * (v[:, 2] < 1.70))
    nz = np.sin(v[:, 0] * 71 + v[:, 2] * 33) * np.sin(v[:, 2] * 57 - v[:, 1] * 61); k = np.clip(light + .06 * nz + .05, 0, 1)[:, None]; col = lin(JEAN) * (1 - k) + lin(JLIGHT) * k; k = (thr * .85)[:, None]; col = col * (1 - k) + lin(THREAD) * k; mk('jeans', v, t, m['denim'], col)
def guy(p, m, clothes=True):
    v, w, q, nr, u, col, eye, u0, n0, ez, pv = headgear(p, m); yaw, nod, tilt = p['head']; H = Matrix.Translation(pv) @ (Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(nod, 4, 'X') @ Matrix.Rotation(tilt, 4, 'Y')) @ Matrix.Scale(p.get('size', 1.24), 4) @ Matrix.Translation(-pv); cut = w[:, 2] > ez - .52; near = (np.hypot(w[:, 0], (w[:, 1] - .05) * .72) < .150) | (w[:, 2] > ez - .285); ok = (cut & near)[q].all(1); mk('head', turn(w, H, pv, ez), q[ok], m['skin'], col); eyes(eye, m, p.get('look', (0, 0)), H); comb(u0, n0, eye, H); global HI; HI = H; brows(u, w, nr, eye, m)
    for k in ('helper-upper-teeth', 'helper-lower-teeth', 'helper-tongue'): mk('t', v, Z_['F_' + k], m['tongue' if 'ton' in k else 'white'], None, H).modifiers.new('s', 'SUBSURF').render_levels = 2
    if clothes: body(m, p['arms'], p['legs'], trousers=False); jeans(m, p['legs']); hands(p, m)
    for i, s in enumerate((-1, 1)): ak = p['legs'][i][2]; shoe(Matrix.Translation((ak.x, ak.y - .02, ak.z - .215)) @ Matrix.Rotation(p['feet'][i], 4, 'Z') @ Matrix.Scale(.86, 4), m, s)
    return ez
def looks(m):
    B_ = m['skin'].node_tree.nodes['Principled BSDF'].inputs; B_['Subsurface Scale'].default_value = .03; B_['Subsurface Weight'].default_value = .3; B_['Roughness'].default_value = .46
    n = m['nylon'].node_tree.nodes['Principled BSDF'].inputs; n['Roughness'].default_value = .52; n['Specular IOR Level'].default_value = .4; z = m['steel'].node_tree.nodes['Principled BSDF'].inputs; z['Base Color'].default_value = (.32, .33, .36, 1); z['Metallic'].default_value = 1; z['Roughness'].default_value = .3
if __name__ == '__main__':
    import time; t0 = time.time(); a = sys.argv[1:]; bpy.ops.wm.read_factory_settings(use_empty=True); m = materials(); looks(m); x = a[2]; p = dict(STAND); p.update(getattr(teen, x) if x.isupper() else {'expr': x}); p['expr'] = p['expr'] if p['expr'] in FACE else 'cool'; ez = guy(p, m); print('BUILD %.1f' % (time.time() - t0), ez)
    VIEWS.update(face=((0, -.1, 3.12), 1.1, 0, .0), face34=((0, -.1, 3.12), 1.1, .62, .03), faceside=((0, -.05, 3.12), 1.1, 1.45, .03), bust=((-.07, 0, 2.84), 1.85, .0, .02), bust34=((0, 0, 2.86), 1.75, .55, .03), bustw=((.13, 0, 2.80), 2.05, .0, .02), full=((0, 0, 1.80), 4.0, .0, .04), full34=((0, 0, 1.80), 4.0, .6, .04), legs=((0, 0, .9), 2.2, .35, .1)); az = VIEWS[a[1]][2]; studio(az=az if az > 1 else 0); [setattr(o.data, 'energy', 95) for o in bpy.data.objects if o.type == 'LIGHT' and abs(o.data.energy - 25) < 1]; shoot('/home/claude/sapir-kingdom/' + a[0], a[1], pct=int(a[3]), samples=int(a[4]))
