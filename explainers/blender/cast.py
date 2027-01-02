"""The people of the fables, dressed and posed: an original cast on top of human.py. python3 explainers/blender/cast.py <out> renders the sheet."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from human import *
import teen, eyes, elder, robe
def clear_mat():
    m = bpy.data.materials.get('clear')
    if m: return m
    m = bpy.data.materials.new('clear'); m.use_nodes = True; nt = m.node_tree; o = nt.nodes['Material Output']; g = nt.nodes.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .03; t = nt.nodes.new('ShaderNodeBsdfTransparent'); f = nt.nodes.new('ShaderNodeFresnel'); f.inputs['IOR'].default_value = 1.38; x = nt.nodes.new('ShaderNodeMixShader'); h = nt.nodes.new('ShaderNodeMath'); h.operation = 'MULTIPLY'; h.inputs[1].default_value = .6; nt.links.new(f.outputs[0], h.inputs[0]); nt.links.new(h.outputs[0], x.inputs[0]); nt.links.new(t.outputs[0], x.inputs[1]); nt.links.new(g.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], o.inputs['Surface']); return m
EX = {'calm': {'x/mouth-corner-puller': .16}, 'smile': {'x/mouth-corner-puller': 1.0, 'mouth/mouth-angles-up': .45, 'cheek/l-cheek-trans-up': .35, 'cheek/r-cheek-trans-up': .35, 'x/eye-*-opened-up': .40, 'x/eyebrows-*-up': .25}, 'proud': {'x/mouth-corner-puller': .75, 'x/eye-*-slit': .3, 'x/eyebrows-*-up': .2}, 'worry': {'x/eyebrows-*-inner-up': .9, 'x/mouth-depression': .35, 'x/eye-*-opened-up': .5}, 'shock': {'x/eye-*-opened-up': 1.0, 'x/eyebrows-*-up': .9, 'x/mouth-open': .45, 'x/eyebrows-*-inner-up': .5}, 'grave': {'x/eyebrows-*-down': .45, 'x/eyebrows-*-inner-up': .25, 'x/mouth-depression': .30, 'x/eye-*-opened-up': .25}, 'sleep': {'x/eye-*-closure': 1.16, 'x/mouth-corner-puller': .25}}
A0 = both({'m/caucasian-male-young': 1, 'm/universal-male-young-averagemuscle-averageweight': .6, 'm/universal-male-young-maxmuscle-averageweight': .4, 'head/head-square': .30, 'head/head-rectangular': .12, 'chin/chin-width-incr': .5, 'chin/chin-prominent-incr': .4, 'chin/chin-bones-incr': .4, 'chin/chin-height-incr': .25, 'cheek/*-cheek-bones-incr': .25, 'nose/nose-scale-depth-incr': .15, 'nose/nose-point-width-incr': .2, 'eyebrows/eyebrows-trans-forward': .3, 'neck/neck-scale-horiz-incr': .45, 'mouth/mouth-scale-horiz-incr': .45, 'mouth/mouth-lowerlip-volume-incr': .4, 'mouth/mouth-upperlip-volume-incr': .2, 'eyes/*-eye-height2-incr': .6})
B0 = both({'m/caucasian-male-old': .72, 'm/caucasian-male-young': .28, 'm/universal-male-old-averagemuscle-averageweight': .5, 'm/universal-male-old-averagemuscle-maxweight': .5, 'head/head-round': .4, 'nose/nose-volume-incr': .5, 'nose/nose-scale-horiz-incr': .5, 'nose/nose-scale-depth-incr': .3, 'ears/*-ear-scale-incr': .4, 'cheek/*-cheek-volume-incr': .5, 'chin/chin-width-incr': .25, 'eyes/*-eye-bag-incr': .15, 'mouth/mouth-scale-horiz-incr': .3, 'eyes/*-eye-height2-incr': .5})
def quiff(H):
    r = np.random.default_rng(7); L = []
    for row, y0 in enumerate((4.6, 3.9, 3.2, 2.5, 1.85, 1.25, .65, .10, -.40)):
        for x in np.arange(-1.8, 1.81, .40) + (.2 if row % 2 else 0):
            if abs(x) > 2.0 or (y0 < .3 and abs(x) > 1.5): continue
            fz = S01((1.6 - y0) / 1.8); edge = S01((abs(x) - 1.2) / .7); root = (x + r.normal(0, .07), y0 + .20 * x * x * (y0 < 1.3) + r.normal(0, .12), 3.3 if y0 > .2 else 2.7); d = (-.55 + .25 * (x < -.6) - .10 * x + r.normal(0, .16), 1, .5 * fz); ln = (1.5 + 1.15 * fz) * r.uniform(.75, 1.15); up = (.22 + .62 * fz) * (1 - .45 * edge) * r.uniform(.8, 1.2)
            L.append(grow(H, root, d, ln, lambda s, up=up, fz=fz: .02 + up * math.sin(math.pi * min(1, s * .86 + .02 * fz)) ** .85 * (1 - .25 * s), r.uniform(.20, .36), .13 + .07 * fz * r.random(), r.uniform(0, 99), curl=r.normal(-.05, .10)))
    return joinl(L)
def crop(p):
    """a modern short cut: tapered sides, a longer top brushed back and to the side"""
    x, y, z = p.T; k = S01((z - 1.55 - .25 * S01((y - 3) / 2)) / .95); fz = S01((1.9 - y) / 2.0) * k; bk = S01((y - 3.6) / 1.2); side = np.stack([.05 * np.sign(x), .55 * (1 - bk) - .10 * bk, -.80 * np.ones(len(x))], 1); top = np.stack([-.55 - .10 * x, np.ones(len(x)), .35 * fz], 1); d = side * (1 - k)[:, None] + top * k[:, None]; low = S01((z + 2.3) / 3.2)
    return d, (.22 + .42 * low) * (1 - k) + (1.10 + .95 * fz) * k, (.05 + .07 * low) * (1 - k) + (.20 + .50 * fz) * k * (1 - .45 * S01((np.abs(x) - 1.0) / .9)), k
def moustache(H):
    """two full halves that hang over the upper lip"""
    L = []; f = (H.P[:, 1] < .6) & (H.P[:, 2] < -1.5) & (H.P[:, 2] > -2.6); T = cKDTree(H.P[f][:, [0, 2]])
    for s in (1, -1):
        for j, (z0, z1, x1, w, o) in enumerate(((-1.98, -2.62, 1.22, .22, .16), (-1.86, -2.36, 1.08, .20, .24), (-1.94, -2.50, .95, .16, .33))):
            t = np.linspace(0, 1, 16); x = -.10 + (x1 + .10) * t; z = z0 + (z1 - z0) * t ** 1.9; d, i = T.query(np.stack([s * x, z], 1), k=30); y = H.P[f][i][..., 1].min(1); y = np.polyval(np.polyfit(t, y, 3), t); p = np.stack([s * x, y - o, z], 1); n = nrm(np.stack([s * .75 * t, -np.ones(16), .25 * np.ones(16)], 1)); L.append(lock(H, p.astype(F), n.astype(F), w * np.interp(t, (0, .15, .6, 1), (.8, 1, .8, .08)), .20 * np.interp(t, (0, .2, .7, 1), (.8, 1, .75, .15)), 5 * j + s))
    return joinl(L)
C0 = both({'m/caucasian-male-young': 1, 'm/universal-male-young-averagemuscle-averageweight': 1, 'cheek/*-cheek-bones-decr': .40, 'cheek/*-cheek-volume-incr': .16, 'head/head-oval': .30, 'head/head-age-decr': .20, 'chin/chin-width-incr': .34, 'chin/chin-prominent-incr': .32, 'chin/chin-bones-incr': .10, 'chin/chin-height-incr': .12, 'forehead/forehead-temple-incr': .3, 'eyes/*-eye-scale-incr': .60, 'eyes/*-eye-height2-incr': .40, 'eyes/*-eye-bag-decr': .5, 'neck/neck-scale-horiz-incr': .35, 'mouth/mouth-lowerlip-volume-incr': .25, 'mouth/mouth-upperlip-volume-incr': .10, 'mouth/mouth-scale-horiz-incr': .15, 'nose/nose-scale-depth-decr': .10, 'torso/torso-muscle-pectoral-decr': .5, 'torso/torso-vshape-incr': .15})
MAN = dict(name='man', shape=C0, kw=dict(eyes=1.05, head=1.08, tall=1.80), skin=(214, 150, 116), warm=(196, 88, 64), blush=.16, lid=.12, stubble=.16, stub=(74, 66, 68), lip=(178, 100, 86), strand=(24, 21, 22), fine=(22, 18, 18), mottle=1., girths=(60, 42, 37), worn=.55, brow=dict(w=.125, n=330, z0=.57, z1=.67, z2=.52), hair=(20, 18, 19), hair_hi=(50, 46, 48), iris=(104, 72, 46), cut='fade', top=None, hairs=True, tee=((44, 92, 98), dict(neck=.026, hem=-.004, gap=.010, belly=.014, sleeve=.56)), pants=(58, 78, 112), shoes=dict(upper=(236, 234, 228), accent=(52, 92, 88), line=(120, 118, 114), sole=(244, 243, 238), lace=(250, 250, 247)))
VET = dict(name='vet', shape=B0, kw=dict(eyes=1.30, head=1.18, tall=1.70), skin=(222, 158, 130), warm=(204, 84, 66), hair=(150, 148, 146), hair_hi=(232, 230, 226), root=.35, iris=(74, 108, 128), hl=(0, 0, 1.55), top=moustache, brow=dict(w=.26, th=.17, z0=.80, z1=.98, z2=.74), tee=((150, 184, 208), dict(neck=.022, hem=-.03, gap=.009, belly=.012, sleeve=.5)), coat=(238, 238, 232), pants=(96, 78, 64), girths=(60, 44, 38), glasses=True, shoes=dict(upper=(92, 60, 42), accent=(74, 46, 32), line=(46, 28, 20), sole=(58, 44, 36), lace=(64, 44, 34)))
VET.update(old=dict(tash=.72), strand=(226, 224, 222), fine=(120, 112, 108), liner=(150, 84, 70), lid=.16, mottle=1., iris=(86, 120, 142), warm=(200, 92, 72))
SAGE = {**VET, 'name': 'sage', 'body': 'vet', 'old': dict(tash=.80, beard=2.5), 'iris': (98, 70, 48), 'glasses': False, 'skin': (206, 146, 112)}
SAGE.pop('coat'); SAGE.update(tee=((150, 120, 92), dict(neck=.020, hem=-.24, gap=.014, belly=.022, sleeve=.90)), pants=(92, 78, 64), lashc=(96, 84, 78), iris=(92, 66, 46)); VET['lashc'] = (92, 78, 72)
KF_ = both({'m/caucasian-male-child': .62, 'm/caucasian-male-young': .38, 'm/universal-male-child-averagemuscle-averageweight': .62, 'm/universal-male-young-averagemuscle-averageweight': .38, 'head/head-oval': .25, 'cheek/*-cheek-volume-incr': .15, 'eyes/*-eye-scale-incr': .35, 'eyes/*-eye-height2-incr': .35, 'mouth/mouth-lowerlip-volume-incr': .2, 'nose/nose-scale-horiz-decr': .1})
PUPIL = dict(name='pupil', body='pupil', shape=KF_, kw=dict(eyes=1.10, head=1.04, tall=1.58), skin=(206, 146, 112), warm=(198, 90, 66), blush=.24, lid=.12, mottle=.6, lip=(184, 104, 92), strand=(64, 38, 24), fine=(52, 32, 22), lashc=(34, 22, 18), iris=(92, 62, 38), hairs=True, smooth=True, curls=dict(ln=1.25), brow=dict(w=.095, n=230, z0=.60, z1=.72, z2=.56), hair=(64, 38, 24), hair_hi=(110, 72, 46), top=None, tee=((206, 184, 146), dict(neck=.022, hem=-.20, gap=.014, belly=.020, sleeve=.86)), pants=(104, 84, 64), girths=(50, 38, 34), shoes=dict(upper=(120, 82, 54), accent=(92, 60, 40), line=(64, 42, 28), sole=(74, 56, 42), lace=(84, 56, 38)))
import json
BODIES = {**json.load(open(HERE + '/bodies.json')), 'pupil': (KF_, PUPIL['kw'], KF_)}                                     # shapes found by measure.py from the measures of real men
def figure(c, face={}): d, k, f = BODIES[c.get('body', c['name'])]; return person(d, **{**k, **c.get('size', {})}, face={**f, **both(c.get('looks', {})), **sides(face)})
def membrane(p, L_, w, again=40):
    """the points with w > .5 are stretched like a drum between those around them (solved at once), then the rim is softened"""
    import scipy.sparse as sp_; from scipy.sparse.linalg import spsolve
    p = p.astype(np.float64).copy(); i = np.where(w > .5)[0]; o = np.where(w <= .5)[0]; A_ = (sp_.identity(len(p)) - L_.astype(np.float64)).tocsr()[i]; p[i] = spsolve(A_[:, i].tocsc(), -(A_[:, o] @ p[o]))
    for _ in range(again): p += (L_ @ p - p) * (.5 * np.minimum(1, 2 * w))[:, None]
    return p
def even(p, q, loops_, back):
    """the body's net is very dense at three small points of the front (chest, navel); a shirt made from it kept a point there that no ironing removed. the threads are spread evenly again"""
    p = p.astype(np.float64).copy(); L_ = lap(q, len(p)); e = np.concatenate([q[:, [i, (i + 1) % 4]] for i in range(4)]); d = np.linalg.norm(p[e[:, 0]] - p[e[:, 1]], axis=1); m = np.bincount(e.ravel(), np.repeat(d, 2), len(p)) / np.maximum(np.bincount(e.ravel(), minlength=len(p)), 1)
    lo, hi = p[:, 2].min() + .05, p[:, 2].max() - .14; k = np.where((m < .45 * np.median(m)) & (p[:, 1] < back) & (np.abs(p[:, 0]) < .17) & (p[:, 2] > lo) & (p[:, 2] < hi))[0]; C = []
    for i in k[np.argsort(m[k])]:
        if all(np.linalg.norm(p[i] - c) > .05 for c in C): C.append(p[i].copy())
    w = np.zeros(len(p)); [np.maximum(w, 1 - S01((np.linalg.norm(p - c, axis=1) - .035) / .03), out=w) for c in C]
    for l in loops_: w[l] = 0
    p = membrane(p, L_, w)
    print('even', np.round(C, 3).tolist()); return p.astype(F), [c.astype(F) for c in C]
class Person:
    def __init__(s, c, face='calm'):
        s.c = c; s.v, s.ey = figure(c); s.b1 = S1 @ s.v; v = s.v; z_ = s.b1[:, 2]; s_ = joint(v, 'upperarm01.L'); s.chest = (.6 * S01((s_[0] * .98 - np.abs(s.b1[:, 0])) / .03) * S01((s_[2] - .02 - z_) / .06) * S01((z_ - joint(v, 'pelvis.L')[2] - .17) / .08))[:, None].astype(F); s.set_face(face); s.G = []; pz = joint(v, 'pelvis.L')[2]; nz = joint(v, 'neck01')[2]
        import measure as ms; b_ = ms.body(v); t, g = trousers(v, leg=c.get('leg', .046), wide=.006); p, q, W, l = cut(v, t, g); p = tailor(v, p, q, l, c['girths'], b_['_cr'], b_['_kn']); p, q, W, l = finer(p, q, W); s.tt = t; s.G.append(['pants', p, q, W, l, Cloth(p, q, W, s.b1, Q1, loose=.016, bend=.30, across=.75, pin=S01((p[:, 2] - pz - .02) / .02), slack=.022 + .03 * S01((.30 - p[:, 2]) / .2)), (.016, .009, .009)]); s.shoes = {sd: shoe(v, sd, c['shoes']) for sd in 'LR'}; s.bare = False; s.legs = leg_map(v, s.G[0][1], b_['_cr'])
        for sd in 'LR':
            for n, p_, q_, _ in s.shoes[sd][:2]: s.G[0][5].also(p_, q_, .22)
        col, k = c['tee']; t, g = tee(v, **k); p, q, W, l = cut(v, t, g, loose=90); p, s.dots = even(p, q, l, joint(v, 'spine03')[1]); rb = c.get('robe'); p, q, W, s.wz, s.zb = robe.belted(v, p, q, W, l, **rb) if rb else (p, q, W, None, 0); p, q, W, l = finer(p, q, W); s.ts = t; s.G.append(['tee', p, q, W, l, Cloth(p, q, W, s.b1, Q1, loose=.035, bend=.10, across=1., gap=.006 + .011 * S01((pz + .17 - p[:, 2]) / .05), slack=(.004 + .045 * S01((nz - .05 - p[:, 2]) / .18)) * (1 - .8 * np.exp(-((p[:, 2] - (s.wz or 9)) / .035) ** 2)) + (.11 * S01((s.wz - .03 - p[:, 2]) / .25) if rb else 0)), (.009, .009, .007, .007)])
        s.tc = None
        if c.get('coat'):
            t0, g0 = tee(v, sleeve=1.86, neck=.026, hem=-.16, gap=.026, belly=.020); nk = joint(v, 'neck01')
            def tc(p): x, y, z = p.T; w = .030 + .05 * S01((nk[2] - .05 - z) / .5) + .25 * np.maximum(0, z - nk[2] + .07); return np.where(y < nk[1] - .01 + .09 * (z < pz + .01), np.minimum(t0(p), (np.abs(x) - w) * 1.), t0(p))
            p, q, W, l = cut(v, tc, g0, loose=60); 
            for sg, sd in ((1, 'L'), (-1, 'R')):                                                                     # a sleeve that narrows to the wrist
                e_, w_ = joint(v, 'lowerarm01.' + sd), joint(v, 'wrist.' + sd); d_ = w_ - e_; L2 = d_ @ d_; u_ = ((p - e_) @ d_) / L2; on = (p[:, 0] * sg > .25) & (u_ > -.1); ax_ = e_ + u_[:, None] * d_; r_ = np.linalg.norm(p - ax_, axis=1); lim = np.interp(u_, (-.1, .3, 1.), (.085, .066, .050)); k_ = np.where(on, np.minimum(1, lim / (r_ + 1e-9)), 1); p = (ax_ + (p - ax_) * k_[:, None]).astype(F)
            p, q, W, l = finer(p, q, W); s.tc = tc; s.G.append(['coat', p, q, W, l, Cloth(p, q, W, s.b1, Q1, loose=.03, bend=.16, gap=.021 - .012 * S01((np.abs(p[:, 0]) - .30) / .08), slack=(.004 + .05 * S01((nz - .05 - p[:, 2]) / .2)) * (1 - .62 * S01((np.abs(p[:, 0]) - .24) / .06))), (.006,) * 6])
    def set_face(s, face):
        f = EX[face] if isinstance(face, str) else face; s.shut = min(1, f.get('x/eye-*-closure', 0)); s.vf, s.ef = figure(s.c, f); s.H = Head(s.vf, [(c, r) for c, r in s.ey]); s.H0 = Head(s.v, s.ey)
    def mats(s):
        c = s.c; n = c['name']; s.m = dict(skin=skin_mat(n + 'skin'), eye=mat(n + 'eye', None, .32, coat=.25, spec=.35, sss=.06), corner=mat(n + 'corner', (196, 104, 96), .22, coat=.6, sss=.3), hair=hair_mat(n + 'hair', c['hair'], c['hair_hi']), tee=mat(n + 'tee', c['tee'][0], .85, sheen=.35, bump=(('n', 90, .25, .002), ('n', 900, .25, .0006))), pants=denim(n + 'pants', c['pants'], c.get('worn', 0.), stitched='worn' in c), teeth=mat(n + 'teeth', (232, 224, 210), .28, sss=.2), tongue=mat(n + 'tongue', (190, 84, 84), .4, sss=.3))
        if c.get('coat'): s.m['coat'] = mat(n + 'coat', c['coat'], .8, sheen=.2, bump=(('n', 700, .2, .0005),))
        if c.get('glasses'): s.m['frame'] = mat('frame', (44, 34, 32), .25, coat=.6)
        s.m['clear'] = clear_mat(); s.m['belt'] = mat(n + 'belt', c.get('belt', (96, 62, 38)), .8, sheen=.3, bump=(('n', 300, .4, .0008),)); s.m['sock'] = mat(n + 'sock', c.get('sock', (52, 54, 60)), .9, sheen=.3); s.m['lash'] = strand_mat(n + 'lash', c.get('lashc', c.get('fine', (46, 30, 22)))); s.m['fine'] = strand_mat(n + 'fine', c.get('fine', (46, 30, 22)), .4); s.m['strand'] = strand_mat(n + 'strand', c.get('strand', c['hair'])); s.m['shoe'] = mat(n + 'shoe', None, .42, coat=.12, spec=.45)
    def cloth(s, M):
        """one frame: the body is at M, the clothes follow"""
        s.M = M; B = skin_dq(s.b1, s.M, W1)
        if not hasattr(s, 'flat'):                                                                                    # a shirt lies on the chest, it does not show the points of it: they are taken off the body that the cloth feels
            b_ = s.b1; w_ = np.zeros(len(b_), F); f_ = b_.copy()
            for c_ in s.dots: w_ = np.maximum(w_, 1 - S01((np.linalg.norm(b_ - c_, axis=1) - .025) / .045))
            f_ = membrane(b_, L1, w_)
            s.flat = (f_ - b_).astype(F)
        B2 = (B + s.flat @ s.M[BN['spine02']][:3, :3].T.astype(F)).astype(F)
        for _ in range(30): B2 += (L1 @ B2 - B2) * s.chest
        sh = []
        for sd in 'LR':
            bn = BN[f'foot.{sd}']
            for n_, p_, q_, _ in s.shoes[sd][:2] if not s.bare else (): w_ = p_ @ s.M[bn][:3, :3].T + s.M[bn][:3, 3]; sh.append((w_.astype(np.float64), normals(w_, q_).astype(np.float64)))
        for g in s.G: g.append(None) if len(g) == 7 else 0; g[7] = g[5].step(B if g[0] == 'pants' else B2, skin_dq(g[1], s.M, g[3]), more=sh)
    def settle(s, turns, root=Matrix(), n=60, move=.6):
        """goes from the standing pose into turns and lets the clothes come to rest"""
        rq = Matrix(root).to_quaternion(); rt = Matrix(root).to_translation()
        for i in range(n):
            k = float(S01(i / (n * move))); T = {b: (tuple(x * k for x in q) if np.ndim(q) == 1 else np.array(Matrix(np.array(q).tolist()).to_quaternion().slerp((1, 0, 0, 0), 1 - k).to_matrix())) for b, q in turns.items()}; M = pose(s.v, T); R = np.array(Matrix.Translation(rt * k) @ Matrix((1, 0, 0, 0) and rq.slerp((1, 0, 0, 0), 1 - k).to_matrix()).to_4x4()); s.cloth(R @ M)
        return s
    def draw(s, look=(0, 0), barefoot=False):
        c, m, H = s.c, s.m, s.H; h = s.M[BN['head']]; hd = lambda p: (p @ h[:3, :3].T + h[:3, 3]).astype(F); w0 = s.H0.w; hide = (s.ts(w0) > .010) | (s.tt(w0) > .010) | (w0[:, 2] < (.30 if not barefoot else -1))
        if s.tc: hide |= s.tc(w0) > .012
        mk('body', skin_dq(H.w, s.M, WF), QF[~hide[QF].all(1)], m['skin'], paint(s.H0, c, s.shut), [('rest', w0)])
        if not barefoot:                                                                                            # socks: the ankle, a hair thinner than the skin so it never comes through the shoe
            f = QF[(w0[QF][:, :, 2] < .32).all(1) & (w0[QF][:, :, 2] > .085).all(1)]; mk('sock', skin_dq((H.w - normals(H.w, QF) * (.012 * (w0[:, 2] < .12) + .001)[:, None]).astype(F), s.M, WF), f, s.m['sock'])
        for p, q, k in eyes.eyeballs(s.H0, c, look): mk('eye', hd(p), q, m['eye'], k)
        if not s.shut: eyes.remember(s.H0, look, h)
        for p, q in eyes.corners(s.H0): mk('corner', hd(p), q, m['corner'])
        for p, q in cornea(s.H0, look): o = mk('cornea', hd(p), q, m['clear']); o.visible_shadow = False
        if not s.shut:
            for p, q in tears(H): o = mk('tear', hd(p), q, m['clear']); o.visible_shadow = False
        for n in ('helper-upper-teeth', 'helper-lower-teeth', 'helper-tongue'): f = Z['F_' + n].astype(np.int64); o = mk('teeth', hd(s.vf + (A(0, .006, -.0065) if 'upper' in n else A(0, .010, -.0125))), f, m['tongue' if 'ton' in n else 'teeth']); o.modifiers.new('s', 'SUBSURF').render_levels = 2
        if c.get('cut'):
            if not hasattr(s, 'hs'): s.hs = textured(s.H0)
            for S_, w_ in zip(s.hs, (.00017, .00013)): mk_hair('strands', hd(S_.reshape(-1, 3) * s.H0.E + s.H0.c).reshape(S_.shape), m['strand'], w_)
        if c.get('curls'):
            if not hasattr(s, 'cs'): s.cs = elder.curls(s.H0, **c['curls'])
            mk_hair('strands', hd(s.cs.reshape(-1, 3) * s.H0.E + s.H0.c).reshape(s.cs.shape), m['strand'], .00016)
        if c.get('hat'):
            if not hasattr(s, 'ht'): s.ht = elder.hat(s.H0, **(c['hat'][1] if len(c['hat']) > 1 else {})); s.m['hat'] = mat(c['name'] + 'hat', c['hat'][0], .9, sheen=.4, bump=(('n', 260, .4, .0008),))
            for p, q in s.ht: o = mk('hat', hd(p), q, m.get('hat', s.m['hat'])); d = o.modifiers.new('s', 'SUBSURF'); d.levels = d.render_levels = 1
        if c.get('old'):                                                                                             # white hair, brows, moustache and beard, hair by hair
            o_ = c['old']
            if not hasattr(s, 'os'): s.os = dict(ring=elder.ring(s.H0), brow=elder.bushy(s.H0, c), **({'tash': elder.tash(s.H0, ln=o_['tash'])} if o_.get('tash') else {}), **({'beard': elder.beard(s.H0, long=o_['beard'])} if o_.get('beard') else {}))
            for n_, S_ in s.os.items(): S_ = elder.carry(s.H0, s.H, S_); mk_hair('strands', hd(S_.reshape(-1, 3) * s.H0.E + s.H0.c).reshape(S_.shape), m['strand'], dict(ring=.00015, brow=.00014, tash=.00016, beard=.00017)[n_])
        if not s.shut or s.shut < .55:
            q_ = eyes.lashes(H, c)
            if len(q_): mk_hair('fine', hd(q_.reshape(-1, 3)).reshape(q_.shape), m['lash'], .00011)
        L = dict(**({} if c.get('cut') or c.get('old') or c.get('curls') else dict(cap=cap(s.H0, c), top=c['top'](H if c['top'] is moustache else s.H0))), **({} if c.get('hairs') or c.get('old') else dict(brow=brow(s.H0, c, H))))
        if c.get('hairs'):
            for q_, w_ in ((brow_hairs(s.H0, c, H), .00011), *([] if c.get('smooth') else [(stubble(s.H0, H), .000045)])): mk_hair('fine', hd(q_.reshape(-1, 3) * H.E + H.c).reshape(q_.shape), m['fine'], w_)
        for n, (p, q, t) in L.items(): mk(n, hd(p * H.E + H.c), q, m['hair'], None, [('comb', t)])
        if c.get('glasses') and not getattr(s, 'noglasses', False): s.glasses(hd if getattr(s, 'gx', None) is None else (lambda p: (p @ s.gx[:3, :3].T + s.gx[:3, 3]).astype(F)))
        X = {}
        for n, v0, q, W, l, cl, rims, x in s.G:                                                                      # small dents are ironed out of the soft garments, then what is under the coat stays under it
            if n in ('tee', 'coat'):
                x = x.copy(); L_ = lap(q, len(x)); free = np.ones(len(x), bool); [free.__setitem__(k_, False) for k_ in l]
                for _ in range(14 if n == 'coat' else 12): y_ = x + (L_ @ x - x) * .5; x[free] = y_[free]
                if n == 'tee':                                                                                  # no creases under the chest: that part is ironed longer
                    zc = joint(s.v, 'upperarm01.L')[2]; w_ = (S01((zc - .02 - v0[:, 2]) / .06) * S01((v0[:, 2] - zc + .40) / .10) * S01((.20 - np.abs(v0[:, 0])) / .04) * (v0[:, 1] < joint(s.v, 'spine03')[1]) * free)[:, None].astype(F)
                    for _ in range(90): x = x + (L_ @ x - x) * .5 * w_
                    wd_ = np.zeros(len(x), F)
                    for c_ in s.dots: wd_ = np.maximum(wd_, 1 - S01((np.linalg.norm(v0 - c_, axis=1) - .03) / .05))
                    x = membrane(x, L_, wd_ * free, 25).astype(F)                                           # the three dense spots of the net are stretched flat in the finished cloth too
            X[n] = x
        if 'pants' in X:                                                                                             # the waistband stays well under the shirt, also when a raised arm pulls the shirt up and in
            tx, tq = X['tee'], next(g[2] for g in s.G if g[0] == 'tee'); tn = normals(tx, tq); ed = np.zeros(len(tx), bool); [ed.__setitem__(k_, True) for k_ in next(g[4] for g in s.G if g[0] == 'tee')]; tr_ = cKDTree(tx)
            for _ in range(3): d_, i_ = tr_.query(X['pants']); s_ = ((X['pants'] - tx[i_]) * tn[i_]).sum(1); k_ = (d_ < .05) & (s_ > -.015) & ~ed[i_] & ((s.wz or -9) < tx[i_, 2] + 9) & (next(g[1] for g in s.G if g[0] == 'pants')[:, 2] > (s.wz - .06 if s.wz else -9)); X['pants'] = X['pants'] - (tn[i_] * (s_ + .0155)[:, None]) * k_[:, None]
        if 'coat' in X:
            cx, cq = X['coat'], next(g[2] for g in s.G if g[0] == 'coat'); cn = normals(cx, cq); d_, i_ = cKDTree(cx).query(X['tee']); s_ = ((X['tee'] - cx[i_]) * cn[i_]).sum(1); eg = np.ones(len(cx), bool); [eg.__setitem__(k_, False) for k_ in next(g[4] for g in s.G if g[0] == 'coat')]; k_ = (d_ < .07) & (s_ > -.011) & eg[i_]; X['tee'] = X['tee'] - (cn[i_] * (s_ + .011)[:, None]) * k_[:, None]
        for n, v0, q, W, l, cl, rims, x in s.G:
            x = X[n]
            if n == 'tee' and 'coat' in X: q = q[~(np.abs(v0[q][:, :, 0]) > .165).any(1)]; k_ = [abs(v0[lp][:, 0].mean()) < .08 for lp in l]; l, rims = [a_ for a_, b_ in zip(l, k_) if b_], [a_ for a_, b_ in zip(rims, k_) if b_]      # nobody sees the sleeves inside the sleeves
            if n == 'pants': hz = next(g[1] for g in s.G if g[0] == 'tee')[:, 2].min() + (.015 if s.wz else .07); q = q[~(v0[q][:, :, 2] > hz).all(1)]                     # what the shirt always covers is not there, so it cannot show through
            if n == 'coat':
                if not hasattr(s, 'lp'): lo_ = max(l, key=len); zt = v0[lo_][:, 2].max(); s.lp = lapels(v0, q, lo_, zt - .36, zt - .13)
                ix, w_, h_, f_ = s.lp; y_ = (x[ix] * w_[..., None]).sum(1) + nrm((normals(x, q)[ix] * w_[..., None]).sum(1)) * h_[:, None]; y_ = y_.reshape(220, -1, 3)
                for _ in range(8): y_[1:-1, :-3] += .5 * (.5 * (y_[:-2, :-3] + y_[2:, :-3]) - y_[1:-1, :-3])
                y_ = y_.reshape(-1, 3); o = mk('lapel', y_.astype(F), f_, m['coat']); d = o.modifiers.new('t', 'SOLIDIFY'); d.thickness = .0026; d.offset = 0; d = o.modifiers.new('s', 'SUBSURF'); d.levels = d.render_levels = 1
            o = mk(n, x, q, m[n], None, [('rest', v0)] + ([('leg', s.legs)] if n == 'pants' else [])); d = o.modifiers.new('t', 'SOLIDIFY'); d.thickness = .0022 if n != 'coat' else .0034; d.offset = -1 if n != 'coat' else 0; d = o.modifiers.new('s', 'SUBSURF'); d.levels = d.render_levels = 1
            for lp, wd in zip(l, rims): a, b, i = rim(x, q, lp, w=wd); mk(n + 'r', a, b, m[n], None, [('rest', v0[i])] + ([('leg', s.legs[i] * A(1, 1, 0) + A(.05, 0, .1))] if n == 'pants' else [])) if not (n == 'pants' and (lp is not l[0] or (s.wz and v0[lp][:, 2].mean() > s.zb))) else None
            if n == 'tee' and s.wz: a, b = robe.belt(x, q, v0, s.wz); o = mk('belt', a, b, m['belt']); d = o.modifiers.new('t', 'SOLIDIFY'); d.thickness = .006; d.offset = 1; d = o.modifiers.new('s', 'SUBSURF'); d.levels = d.render_levels = 1
        for sd in 'LR' if not barefoot else ():
            b = BN[f'foot.{sd}']; R, t = s.M[b][:3, :3], s.M[b][:3, 3]
            for n, p, q, k in s.shoes[sd]: o = mk(n, (p @ R.T + t).astype(F), q, m['shoe'], k)
    def glasses(s, hd):
        H = s.H0; E, C = H.E, H.c
        u = H.u; hw = np.abs(u[(np.abs(u[:, 2] - .05) < .15) & (u[:, 1] > .1) & (u[:, 1] < .85)][:, 0]).max() + .07
        for sg in (1, -1):
            a = np.linspace(0, math.tau, 48, endpoint=False); P = np.stack([sg * (1.02 + .74 * np.cos(a)), -1.42 + .10 * np.abs(np.cos(a)) * (np.cos(a) > 0), -.10 + .62 * np.sin(a)], 1); v, q = tube(P * E + C, .0021, .0021, N=np.tile(A(0, 1, 0), (48, 1)), closed=True); mk('gl', hd(v), q, s.m['frame'])
            P = np.array([[sg * 1.74, -1.36, .02], [sg * (.35 * 1.74 + .65 * hw), -1.08, .06], [sg * hw, .4, .05], [sg * (hw + .04), 1.9, .10], [sg * hw, 2.6, .0]]); P = np.stack([np.interp(np.linspace(0, 4, 30), range(5), P[:, k]) for k in range(3)], 1); v, q = tube(P * E + C, .0018, .0026); mk('gl', hd(v), q, s.m['frame'])
        t = np.linspace(-1, 1, 12); P = np.stack([t * .30, -1.46 - .05 * (1 - t * t), .02 + .10 * (1 - t * t)], 1); v, q = tube(P * E + C, .0020, .0020); mk('gl', hd(v), q, s.m['frame'])
def grip(v, curl=(12, 20, 12), more=4, thumb=24, close=.8):
    T = {}
    for s in 'LR':
        D = {k: (joint(v, f'finger{k}-2.{s}') - joint(v, f'finger{k}-1.{s}')) for k in range(1, 6)}; W_ = joint(v, f'finger5-1.{s}') - joint(v, f'finger2-1.{s}'); W_ = nrm(W_); pn = nrm(np.cross(D[3], W_)); fl = lambda d: V(nrm(d - pn * (d @ pn)).tolist()); near = {}
        for k in range(1, 6): q_ = fl(D[k]).rotation_difference(fl(D[3])); a_ = math.degrees(q_.angle); f_ = min(1, thumb / max(a_, 1e-3)) if k == 1 else close; near[k] = np.array(Matrix.Rotation(q_.angle * f_, 3, q_.axis)) if a_ > .1 else np.eye(3)
        T[f'finger1-1.{s}'] = near[1]
        ax = V((joint(v, f'finger5-1.{s}') - joint(v, f'finger2-1.{s}')).tolist()).normalized() * (1 if s == 'L' else -1)
        for k in range(2, 6):
            for j in (1, 2, 3): T[f'finger{k}-{j}.{s}'] = np.array(Matrix.Rotation(math.radians(curl[j - 1] + more * (k - 2)), 3, ax)) @ (near[k] if j == 1 else np.eye(3))
    return T
STAND = {'clavicle.L': (0, 7, 0), 'clavicle.R': (0, -7, 0), 'upperarm01.L': (0, 33, 0), 'upperarm01.R': (0, -33, 0), 'lowerarm01.L': (16, 2, 9), 'lowerarm01.R': (12, -2, -9), 'upperleg01.L': (0, 5, 0), 'upperleg01.R': (0, -4, 0), 'foot.L': (0, -5, 0), 'foot.R': (0, 4, 0)}
# ------------------------------------------------------------------ the python
class Python_:
    def __init__(s, length=3.0, r=.055, n=520, m=36): s.L, s.r, s.n, s.k = length, r, n, m
    def draw(s, path, up=None, look=0., lid=0.):
        """path: points from the tail to the nose"""
        P = np.asarray(path, float); 
        for _ in range(3): P = np.concatenate([P[:1], np.stack([.75 * P[:-1] + .25 * P[1:], .25 * P[:-1] + .75 * P[1:]], 1).reshape(-1, 3), P[-1:]])
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n, m, r = s.n, s.k, s.r; hl = .20; u = np.r_[np.linspace(0, d[-1] - hl, n - 110), d[-1] - hl + hl * np.linspace(0, 1, 111)[1:]]; C = np.stack([np.interp(u, d, P[:, i]) for i in range(3)], 1); q = d[-1] - u; t = nrm(np.gradient(C, axis=0)); U = np.tile(A(0, 0, 1), (n, 1)) if up is None else np.stack([np.interp(u / d[-1], np.linspace(0, 1, len(up)), np.asarray(up)[:, i]) for i in range(3)], 1); b = nrm(np.cross(t, U)); nn = np.cross(b, t)
        body = r * np.interp(u, (0, .25, .9, d[-1] * .55, d[-1] - .55, d[-1] - .22), (.10, .38, .78, 1.0, .82, .58)); hq = (0, .006, .02, .05, .085, .12, .15, .185, .22); w = np.interp(q, hq, (.0, .018, .027, .034, .044, .050, .046, .036, r * .58)); h = np.interp(q, hq, (.0, .012, .019, .026, .033, .035, .033, .031, r * .58)); hd = q < .22; w = np.where(hd, w, body); h = np.where(hd, h, body); k = np.ones(5) / 5; w[2:-2] = np.convolve(w, k, 'valid'); h[2:-2] = np.convolve(h, k, 'valid')
        a = np.linspace(0, math.tau, m, endpoint=False) - math.pi / 2; ca, sa = np.cos(a), np.sin(a); sq = np.where(sa < 0, .82, 1.); v = C[:, None] + b[:, None] * (np.sign(ca) * np.abs(ca) ** .9 * w[:, None])[..., None] + nn[:, None] * (sa * sq * h[:, None])[..., None]
        i, j = np.meshgrid(np.arange(n - 1), np.arange(m), indexing='ij'); f = np.stack([i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j], -1).reshape(-1, 4)
        uu = np.broadcast_to(u[:, None], (n, m)); qq = np.broadcast_to(q[:, None], (n, m)); sd = np.arctan2(np.abs(ca), sa)[None] * np.ones((n, 1)); top = 1 - sd / math.pi                                              # sd: 0 on the back, pi on the belly
        base, dark, edge, belly = (lin(x) for x in ((186, 146, 78), (84, 56, 34), (236, 212, 150), (240, 226, 190))); ph = uu / .19; cel = ph - np.floor(ph) - .5; wob = .10 * np.sin(np.floor(ph) * 2.4) + .05 * np.sin(uu * 60 + sd * 3); blot = np.hypot(cel * 1.15, sd * .52 + wob); sidep = np.hypot((ph + .5 - np.floor(ph + .5) - .5) * 1.5, (sd - 1.55) * .75); g = np.minimum(blot, sidep + .12); g = np.where(qq < .20, 1, g)
        col = np.where((g < .44)[..., None], 0, 1); k1 = S01((.46 - g) / .05)[..., None]; k2 = S01((.38 - g) / .05)[..., None]; c = base * (1 - k1) + edge * k1; c = c * (1 - k2) + dark * k2; kb = S01((sd - 2.15) / .3)[..., None]; c = c * (1 - kb) + belly * kb
        hs = ((qq < .20) & (np.abs(sd - 1.32) < .20 + .1 * (qq > .06)) & (qq > .02))[..., None]; c = np.where(hs, dark, c); hm = ((qq < .125) & (np.abs(sd - 1.86) < .035))[..., None]; c = np.where(hm, dark * .4, c)
        mk('python', v.reshape(-1, 3), f, s.mat, c.reshape(-1, 3), [('scl', np.stack([uu / .011, np.broadcast_to(a[None], (n, m)) * r / .011, 0 * uu], -1).reshape(-1, 3))]); s.head = (C[-1], t[-1], nn[-1], b[-1])
        i = int(np.argmin(np.abs(q - .062)))
        for sg in (1, -1):
            an = .62; o = C[i] + b[i] * sg * math.cos(an) * w[i] * .82 + nn[i] * math.sin(an) * h[i] * .86; out_ = nrm(b[i] * sg * .86 + nn[i] * .26 + t[i] * .30); th, ph_ = np.meshgrid(np.linspace(0, math.pi, 40), np.linspace(0, math.tau, 48, endpoint=False), indexing='ij'); e1 = nn[i]; e1 = nrm(e1 - out_ * (e1 @ out_)); e2 = np.cross(out_, e1); N = np.stack([np.cos(th), np.sin(th) * np.cos(ph_), np.sin(th) * np.sin(ph_)], -1).reshape(-1, 3); R = .0165
            pt = o + (N[:, :1] * out_ + N[:, 1:2] * e1 + N[:, 2:] * e2) * R; ang = np.arccos(np.clip(N[:, 0], -1, 1)); sl = np.abs(N[:, 2]) / .16 + np.abs(N[:, 1]) / .62; ce = np.where((sl < 1)[:, None], lin((10, 8, 8)), lin((236, 176, 52)) * (1.1 - .5 * ang[:, None])); ce = np.where((ang > .98)[:, None], lin((50, 36, 26)), ce); ii, jj = np.meshgrid(np.arange(39), np.arange(48), indexing='ij'); fe = np.stack([ii * 48 + jj, ii * 48 + (jj + 1) % 48, (ii + 1) * 48 + (jj + 1) % 48, (ii + 1) * 48 + jj], -1).reshape(-1, 4); mk('peye', pt, fe, s.eye, ce)
    def mats(s):
        s.eye = mat('peye', None, .06, coat=1); m = mat('python', None, .34, spec=.5, sss=.05, coat=.18); nt = m.node_tree; b = nt.nodes['Principled BSDF']; a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'scl'; v = nt.nodes.new('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Randomness'].default_value = .35; v.inputs['Scale'].default_value = 1; p = nt.nodes.new('ShaderNodeBump'); p.inputs['Strength'].default_value = .5; p.inputs['Distance'].default_value = .002; r = nt.nodes.new('ShaderNodeMapRange'); r.inputs['From Max'].default_value = .22; nt.links.new(a.outputs['Vector'], v.inputs['Vector']); nt.links.new(v.outputs[0], r.inputs['Value']); nt.links.new(r.outputs[0], p.inputs['Height']); nt.links.new(p.outputs[0], b.inputs['Normal']); s.mat = m; return s
def coil_up(c, R=.34, turns=2.3, r=.055, rise=.62, face=-1.2, n=90):
    """a coiled python with its head raised towards the angle face"""
    t = np.linspace(0, 1, n); an = face + math.pi - math.tau * turns * (1 - t); rad = R * (1 - .42 * t); z = r * (1.0 + 1.55 * np.maximum(0, t - 1 / turns * .9) * turns * .9); P = np.stack([c[0] + rad * np.cos(an), c[1] + rad * np.sin(an), c[2] + z], 1); e = P[-1]; fx, fy = math.cos(face), math.sin(face); k = np.linspace(0, 1, 26)[1:]; tan = nrm(P[-1] - P[-3]); up = []
    A_, B_, C_, D_ = e, e + tan * .22, A(c[0] - fx * .10, c[1] - fy * .10, c[2] + rise * .75), A(c[0] - fx * .02, c[1] - fy * .02, c[2] + rise); up = [(1 - q) ** 3 * A_ + 3 * (1 - q) ** 2 * q * B_ + 3 * (1 - q) * q * q * C_ + q ** 3 * D_ for q in k]; D2 = D_ + A(0, 0, .0); hd = [D2 + A(fx, fy, 0) * x + A(0, 0, 1) * y for x, y in ((.05, .055), (.12, .072), (.20, .068), (.29, .055))]; return np.concatenate([P, up, hd])

def poke(P):
    """how deep the trousers go into the shoes, in mm (0 is clean): checked on the points and on the middle of every face"""
    n, v0, q, W, l, cl, rm, x = P.G[0]; y = np.concatenate([x, x[q].mean(1)]); y = y[y[:, 2] < P.M[BN['foot.L']][2, 3] + .25]; worst = 0
    for sd in 'LR':
        b = BN[f'foot.{sd}']
        for nm, p, qq, _ in P.shoes[sd][:2]: w = p @ P.M[b][:3, :3].T + P.M[b][:3, 3]; nn = normals(w, qq); d, i = cKDTree(w).query(y); s = ((y - w[i]) * nn[i]).sum(1)[d < .03]; worst = max(worst, float(-s.min()) if len(s) else 0)
    return round(worst * 1000, 1)
