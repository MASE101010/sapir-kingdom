"""Measures a person of cast.py with a tape, like a tailor, and compares with real men (ANSUR II means; jeans: size charts). python3 measure.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from human import *
from scipy.spatial import ConvexHull
MEN = dict(chest=(105.9, 8.7), waist=(94, 11), hip=(102, 7.7), thigh=(62.5, 5.8), knee=(40.9, 3.2), calf=(39.2, 3.0), ankle=(23, 1.6), neck=(39.8, 2.6), upperarm=(33.5, 3), forearm=(31, 2.2), wrist=(17.6, .9), shoulders=(51, 3.3), foot=(27.1, 1.3), head_h=(23.2, 1.1), head_w=(15.4, .55), heads=(7.6, .3))
JEANS = dict(j_thigh=(60, 3), j_knee=(41, 3), j_hem=(35, 2))
def ring(p, q, o, n, keep=None):
    """points where the net crosses the plane through o with normal n"""
    n = nrm(np.asarray(n, float)); d = (p - o) @ n; e = np.concatenate([q[:, [i, (i + 1) % 4]] for i in range(4)]); c = d[e[:, 0]] * d[e[:, 1]] < 0; a, b = e[c].T; t = (d[a] / (d[a] - d[b]))[:, None]; x = p[a] * (1 - t) + p[b] * t
    if keep is not None: x = x[keep(x)]
    u = nrm(np.cross(n, A(.3, 1, .2))); w = np.cross(n, u); return np.stack([(x - o) @ u, (x - o) @ w], 1), x
def girth(*a, **k):
    r, _ = ring(*a, **k)
    if len(r) < 4: return 0.
    h = ConvexHull(r); z = r[h.vertices]; return float(np.linalg.norm(z - np.roll(z, 1, 0), axis=1).sum() * 100)
def body(v, ey=None):
    b = S1 @ v; J = lambda n, e='head': joint(v, n, e); up = A(0, 0, 1); L = lambda x: x[:, 0] > 0; hp, kn, an = J('upperleg01.L'), J('lowerleg01.L'), J('foot.L'); sh, el, wr = J('upperarm01.L'), J('lowerarm01.L'), J('wrist.L'); m = {}; leg = lambda x: (x[:, 0] > 0) & (x[:, 0] < .32) & (x[:, 2] < hp[2] - .02)
    cr = b[(np.abs(b[:, 0]) < .006) & (b[:, 2] > kn[2]) & (b[:, 2] < hp[2] + .05)][:, 2].min(); tor = lambda x: np.abs(x[:, 0]) < sh[0] * 1.0; zs = lambda a, c, k=30: np.linspace(a, c, k)
    m['thigh'] = girth(b, Q1, A(hp[0], 0, cr - .015), up, keep=lambda x: (x[:, 0] > 0) & (x[:, 0] < .30)); m['knee'] = girth(b, Q1, A(kn[0], kn[1], kn[2] + .06), up, keep=leg); m['calf'] = max(girth(b, Q1, A(kn[0], kn[1], z), up, keep=leg) for z in zs(kn[2] - .05, an[2] + .15)); m['ankle'] = min(girth(b, Q1, A(an[0], an[1], z), up, keep=leg) for z in zs(an[2] + .02, an[2] + .14))
    m['waist'] = min(girth(b, Q1, A(0, 0, z), up, keep=tor) for z in zs(hp[2] + .10, hp[2] + .24)); m['hip'] = max(girth(b, Q1, A(0, 0, z), up, keep=lambda x: np.abs(x[:, 0]) < .26) for z in zs(cr + .02, hp[2] + .05)); m['chest'] = max(girth(b, Q1, A(0, 0, z), up, keep=tor) for z in zs(sh[2] - .20, sh[2] - .11)); nk, hd = J('neck01'), J('head'); m['neck'] = min(girth(b, Q1, nk + (hd - nk) * t, hd - nk, keep=lambda x: np.abs(x[:, 0]) < .1) for t in (.4, .55, .7, .85))
    near = lambda a, c: (lambda x: np.linalg.norm(x - (a + c) / 2, axis=1) < np.linalg.norm(c - a) * .5); m['upperarm'] = girth(b, Q1, sh + (el - sh) * .58, el - sh, keep=near(sh, el)); m['forearm'] = max(girth(b, Q1, el + (wr - el) * t, wr - el, keep=near(el, wr)) for t in (.15, .22, .3)); m['wrist'] = girth(b, Q1, el + (wr - el) * .96, wr - el, keep=lambda x: np.linalg.norm(x - wr, axis=1) < .07)
    st = {'upperarm01.L': (0, 40, 0), 'upperarm01.R': (0, -40, 0)}; bs = skin_dq(b, pose(v, st), W1); ar = bs[(bs[:, 2] < sh[2] + .02) & (bs[:, 2] > sh[2] - .14)]; m['shoulders'] = np.ptp(ar[:, 0]) * 100; f = b[(b[:, 0] > 0) & (b[:, 2] < .06)]; m['foot'] = np.ptp(f[:, 1]) * 100; hz = b[(np.abs(b[:, 0]) < .13) & (b[:, 2] > nk[2])]; chin = b[(np.abs(b[:, 0]) < .004) & (b[:, 1] < hd[1] - .06) & (b[:, 2] > hd[2] - .08)]; j = chin[np.argsort(chin[:, 1])]; 
    c = b[(np.abs(b[:, 0]) < .01) & (b[:, 1] < hd[1] - .055) & (b[:, 2] > nk[2])]; m['head_h'] = (hz[:, 2].max() - c[:, 2].min()) * 100; up_ = hz[hz[:, 2] > hz[:, 2].max() - .10]; m['head_w'] = np.ptp(up_[:, 0]) * 100; m['heads'] = b[:, 2].max() * 100 / m['head_h']; m['_cr'] = cr; m['_kn'] = kn[2]; return m
FACE = dict(eye_out=(2.89, .13), eye_in=(1.05, .09), nose_w=(1.11, .09), mouth_w=(1.73, .13), cheeks_w=(4.41, .17), jaw_w=(3.40, .19), chin_z=(-3.55, .2), mouth_z=(-2.13, .15), nose_z=(-1.45, .13), top_z=(3.75, .22))
def face(v, ey):
    """the face in units of half the distance between the pupils (3.15 cm in a real man)"""
    H = Head(v, ey); u = H.u; x, y, z = u.T; R = ey[0][1] / H.E; fr = y < 1.2; lip = SF @ np.maximum(mask('mouth/mouth-upperlip-volume-incr'), mask('mouth/mouth-lowerlip-volume-incr')); d = np.linalg.norm(u - A(1, 0, 0), axis=1) / R; lid = (d < 1.12) & (y < 0) ; nb = SF @ mask('nose/nose-nostrils-width-incr'); k = lip > .22; pin = pinna(H) > .35; mid = (np.abs(x) < .06) & fr
    b = SF @ v; zz = lambda a, c: fr & pin & (z > a) & (z < c); cz = pin & (y < 1.9); L = {}; L['eye_out'] = 2 * x[lid].max(); L['eye_in'] = 2 * x[lid].min(); L['nose_w'] = 2 * np.abs(x[(nb > .55) & (y < -.5) & (z > -1.7) & (z < -.7)]).max(); L['mouth_w'] = 2 * np.abs(x[k & (y > -1.2)]).max(); L['cheeks_w'] = 2 * np.abs(x[cz & (z > -1.3) & (z < -.2)]).max(); L['jaw_w'] = 2 * np.abs(x[cz & (np.abs(z + 2.35) < .06)]).max(); L['chin_z'] = z[mid & (y < .5)][np.argsort(z[mid & (y < .5)])[:3]].min() if 0 else z[mid & (y < -.35) & (z > -4.4)].min(); L['mouth_z'] = z[k & mid].mean(); L['nose_z'] = -1.45; L['top_z'] = z.max(); return L
KF = ['head/head-scale-horiz', 'chin/chin-bones', 'chin/chin-width', 'chin/chin-height', 'head/head-fat', 'cheek/*-cheek-bones', 'nose/nose-scale-horiz', 'nose/nose-nostrils-width', 'mouth/mouth-scale-horiz', 'mouth/mouth-trans', 'chin/chin-jaw-drop', 'forehead/forehead-temple']
def fit_face(shape, kw, ref, bodyshape, bodykw, rounds=7, stiff=.12):
    x = np.zeros(len(KF)); best = (1e9, x)
    def full(x):
        d = dict(shape)
        for k, a in zip(KF, x):
            for sd in ('lr' if '*' in k else 'l'): n = k.replace('*', sd); n += ('-up' if a >= 0 else '-down') if k.endswith('trans') else ('-incr' if a >= 0 else '-decr'); d[n] = d.get(n, 0) + abs(a)
        return d
    def res(x): v, ey = person(bodyshape, **bodykw, face=full(x)); m = face(v, ey); return np.array([(m[k] - a) / s for k, (a, s) in ref.items()]), m
    for r in range(rounds):
        e, m = res(x); c = float((e ** 2).mean()); best = min(best, (c, r, x), key=lambda t: t[0]); print(r, round(c ** .5, 2)); J = np.stack([(res(x + .1 * np.eye(len(x))[i])[0] - e) / .1 for i in range(len(x))], 1); dx = np.linalg.solve(J.T @ J + stiff * np.eye(len(x)), -(J.T @ e) - stiff * x); dx *= min(1, .35 / np.abs(dx).max()); x = np.clip(x + .8 * dx, -.9, .9)
    x = best[-1]; return {a: round(float(b), 3) for a, b in full(x).items() if abs(b) > .02}, res(x)[1]
def cloth_leg(p, q, m, v):
    kn, an = joint(v, 'lowerleg01.L'), joint(v, 'foot.L'); k = lambda x: x[:, 0] > 0; g = lambda z: girth(p, q, A(kn[0], 0, z), A(0, 0, 1), keep=k); z0 = p[:, 2].min(); return dict(j_thigh=g(m['_cr'] - .03), j_knee=g(m['_kn']), j_hem=g(z0 + .02))
def show(m, ref):
    for k, (a, s) in ref.items():
        if k in m: print(f'{k:10s} ours {m[k]:6.2f}  real {a:6.2f}  {(m[k] - a) / s:+.1f} sd')
KN = ['m/universal-male-young-maxmuscle-averageweight', 'm/universal-male-young-averagemuscle-maxweight', 'torso/torso-scale-horiz', 'torso/torso-scale-depth', 'hip/hip-scale-horiz', 'hip/hip-scale-depth', 'stomach/stomach-tone', 'neck/neck-scale-horiz', 'neck/neck-scale-depth'] + [f'armslegs/*-{a}-{b}' for a in ('upperarm', 'lowerarm', 'upperleg', 'lowerleg') for b in ('scale-horiz', 'scale-depth')] + ['armslegs/*-hand-scale', 'armslegs/*-foot-scale']
def fit(shape, kw, ref, rounds=5, stiff=.35):
    """finds the shape weights that bring the tape measures of this person to ref (cm). returns the extra weights and the head scale"""
    kn = [k for k in KN if any((k.replace('*', 'l') + e) in NM for e in ('', '-incr'))]; x = np.zeros(len(kn) + 1); keys = [k for k in ref if k not in ('heads',)]
    def full(x):
        d = dict(shape)
        for k, a in zip(kn, x):
            for sd in ('lr' if '*' in k else 'l'): n = k.replace('*', sd); n = n if n in NM else n + ('-incr' if a >= 0 else '-decr'); d[n] = d.get(n, 0) + (a if k[0] == 'm' else abs(a))
        return d, {**kw, 'head': kw['head'] * math.exp(x[-1] * .1)}
    def res(x): d, k = full(x); m = body(person(d, **k)[0]); return np.array([(m[q] - ref[q][0]) / ref[q][1] for q in keys]), m
    best = (1e9, tuple(x))
    for r in range(rounds):
        e, m = res(x); J = np.stack([(res(x + .12 * np.eye(len(x))[i])[0] - e) / .12 for i in range(len(x))], 1); dx = np.linalg.solve(J.T @ J + stiff * np.eye(len(x)) * .3, -(J.T @ e) - stiff * .3 * x * .5); dx *= min(1, .5 / np.abs(dx).max()); best = min(best, (float((e ** 2).mean()), tuple(x))); x = np.clip(x + .7 * dx, [0 if k[0] == 'm' else -1.4 for k in kn] + [-3], [1. if k[0] == 'm' else 1.4 for k in kn] + [1]); print(r, round(float((e ** 2).mean() ** .5), 2))
    e, m = res(x); x = x if (e ** 2).mean() < best[0] else np.array(best[1]); e, m = res(x); d, k = full(x); return {a: round(float(b), 3) for a, b in d.items() if abs(b) > .02}, {a: round(b, 4) for a, b in k.items()}, m
if __name__ == '__main__':
    import cast
    for c in (cast.MAN, cast.VET):
        P = cast.Person(c); m = body(P.v); m.update(cloth_leg(P.G[0][1], P.G[0][2], m, P.v)); print(c['name']); show(m, {**MEN, **JEANS})
