"""Touch between people (Michael, 1.1.2027: a hand went through a shoulder). A hand never enters another body, at any moment of its way:
the other person's skin of that very moment, plus the shirt, is a wall; the arm is solved again until the whole hand and forearm are outside it, then each finger closes by itself until it meets the surface."""
from cast import *
def parts(P, side):
    """the points of the lower arm and of each finger in the base mesh"""
    k = ('cp', side)
    D = P.__dict__.setdefault('_cp', {})
    if side in D: return D[side]
    W = W1.toarray() if hasattr(W1, 'toarray') else np.asarray(W1); own = W.argmax(1); nm = {b: n for n, b in BN.items()}; name = np.array([nm.get(i, '') for i in own]); use = np.zeros(len(own), bool); use[np.unique(Q1)] = True
    fg = {f: np.where(use & np.array([n.startswith(f'finger{f}-') and n.endswith('.' + side) for n in name]))[0] for f in range(1, 6)}; palm = np.where(use & np.array([n.endswith('.' + side) and n.split('.')[0].startswith(('wrist', 'metacarpal')) for n in name]))[0]; fore = np.where(use & np.array([n.endswith('.' + side) and n.split('.')[0].startswith('lowerarm') for n in name]))[0]
    D[side] = dict(palm=palm, fore=fore[::2], **{f'f{k}': v for k, v in fg.items()}); return D[side]
def sub(P, M, i):
    W = P.__dict__.setdefault('_ws', {}); k = id(i)
    if k not in W: W[k] = W1[i]
    return skin_dq(P.b1[i], M, W[k])
class Wall:
    """the outside of a person at one moment"""
    def __init__(s, P, M, gap=.0105):
        b = skin_dq(P.b1, M, W1); t = P.ts(P.b1) > -.01; s.p = b; s.n = normals(b, Q1); u = np.unique(Q1); arm = np.zeros(len(b), bool); s.g = np.where(t, gap, .0015)[u]; s.p, s.n = s.p[u], s.n[u]; s.T = cKDTree(s.p)
    def depth(s, x):
        """how deep each point is inside (metres, more than 0 is inside) and the way out"""
        d, i = s.T.query(x, k=4, distance_upper_bound=.16); ok = np.isfinite(d[:, 0]); i0 = np.where(np.isfinite(d), i, 0); w = np.where(np.isfinite(d), 1 / (d + 1e-3), 0); w /= np.maximum(w.sum(1), 1e-9)[:, None]; n = nrm((s.n[i0] * w[..., None]).sum(1) + 1e-12); p = (s.p[i0] * w[..., None]).sum(1); sd = ((x - p) * n).sum(1); return np.where(ok, s.g[i0[:, 0]] - sd, -1.), n
def clear(P, T, root, side, wall, touch=True, show=False, curl=(-14, 62)):
    """T: the turns of P with an arm near someone. returns them with the arm outside the wall, the fingers lying on it"""
    R = np.array(Matrix(root).to_4x4()); nm = ['upperarm01.' + side, 'lowerarm01.' + side, 'wrist.' + side]; pt = parts(P, side); rig = np.r_[pt['palm'], pt['fore'], pt['f1']]; P._ri = getattr(P, '_ri', {}); rig = P._ri.setdefault(side, rig)
    tup = lambda q: np.array(q if np.ndim(q) == 1 else [math.degrees(a) for a in Matrix(np.array(q).tolist()).to_euler()], float); x0 = np.concatenate([tup(T.get(n, (0, 0, 0))) for n in nm]); put_ = lambda x: {**T, **{n: tuple(x[3 * i:3 * i + 3]) for i, n in enumerate(nm)}}
    at = lambda x: sub(P, R @ pose(P.v, put_(x)), rig)
    def f(x): d, _ = wall.depth(at(x)); e = np.maximum(d, 0); k = np.argsort(-e)[:40]; return np.r_[e[k] * 220, (x - x0) * .035 * np.repeat((1, 1, 1.4), 3)]
    d0 = float(wall.depth(at(x0))[0].max()); x = x0
    if d0 > 0:
        lam = 1.; r = f(x); e = r @ r
        for _ in range(14):
            k0 = np.argsort(-np.maximum(wall.depth(at(x))[0], 0))[:40]; g = lambda y: np.r_[np.maximum(wall.depth(at(y)[k0])[0], 0) * 220, (y - x0) * .035 * np.repeat((1, 1, 1.4), 3)]; r0 = g(x); J = np.stack([(g(x + d) - r0) / .6 for d in np.eye(9) * .6], 1); dx = np.clip(np.linalg.solve(J.T @ J + lam * 1e-3 * np.eye(9), -J.T @ r0), -10, 10); r2 = f(x + dx); e2 = r2 @ r2
            if e2 < e: done = e - e2 < 1e-5; x, e, lam = x + dx, e2, lam * .4
            else: done = lam > 1e5; lam *= 6
            if done: break
    T = put_(x); near = float(wall.depth(at(x))[0].max())
    if touch and near > -.03:                                                                       # each finger closes until it meets the surface
        ax = V((joint(P.v, f'finger5-1.{side}') - joint(P.v, f'finger2-1.{side}')).tolist()).normalized() * (1 if side == 'L' else -1); base = {k: T.get(f'finger{k}-{j}.{side}') for k in range(1, 6) for j in (1,)}; G0 = grip(P.v, (0, 0, 0), 0)
        for k in range(2, 6):
            b0 = np.array(G0[f'finger{k}-1.{side}']); ro = lambda a: np.array(Matrix.Rotation(math.radians(a), 3, ax)); tr = lambda c: {**T, f'finger{k}-1.{side}': ro(c) @ b0, f'finger{k}-2.{side}': ro(max(c, 2) * .9), f'finger{k}-3.{side}': ro(max(c, 2) * .55)}; dp = lambda c: float(wall.depth(sub(P, R @ pose(P.v, tr(c)), pt[f'f{k}']))[0].max()); cs = np.linspace(*curl, 12); ds = [dp(c) for c in cs]; ok = [i for i, d in enumerate(ds) if d <= 0]
            if not ok: c = cs[int(np.argmin(ds))]
            else:
                i = ok[0]
                while i + 1 < len(cs) and ds[i + 1] <= 0: i += 1
                c = cs[i]
                if i + 1 < len(cs):
                    lo, hi = cs[i], cs[i + 1]
                    for _ in range(5): m_ = (lo + hi) / 2; lo, hi = (m_, hi) if dp(m_) <= 0 else (lo, m_)
                    c = lo
                else: c = 18 + 3 * (k - 2)                                                              # nothing to lie on: the finger stays relaxed
            T = tr(c)
    if show: print(f'contact {side}: {d0 * 1000:.0f} mm inside before, {near * 1000:.1f} after')
    return T
def deepest(P, Q, skip=()):
    """after both are dressed and drawn: how far any part of P's arms is inside Q's clothes or skin, in mm"""
    out = {}; X = [g[7] for g in Q.G if g[0] == ('coat' if Q.tc else 'tee')][0]; q = [g[2] for g in Q.G if g[0] == ('coat' if Q.tc else 'tee')][0]; n = normals(X, q); T = cKDTree(X)
    for s in 'LR':
        pt = parts(P, s); x = np.concatenate([sub(P, P.M, pt[k]) for k in ('palm', 'f1', 'f2', 'f3', 'f4', 'f5', 'fore')]); d, i = T.query(x); sd = ((x - X[i]) * n[i]).sum(1); out[s] = round(float(np.where(d < .05, -sd, -1).max()) * 1000, 1)
    return out

def way(P, reach, base, side, pts, palms, root, n=17, curl=(8, 12, 8)):
    """the hand travels through points in the room (the middle of the palm), each pose starting from the one before, so the elbow never flips. returns f(u 0..1) -> turns"""
    Q = np.array(pts, float); N_ = np.array(palms, float); t = np.linspace(0, 1, len(Q)); nm = ['upperarm01.' + side, 'lowerarm01.' + side, 'wrist.' + side]; K = []; st = None; G = {k: v for k, v in grip(P.v, curl, 2, 14).items() if k.endswith('.' + side)}
    def sp(A_, u):                                                                                    # a smooth curve through the points
        i = min(int(u * (len(A_) - 1)), len(A_) - 2); w = u * (len(A_) - 1) - i; a, b, c, d = (A_[max(0, min(len(A_) - 1, i + j))] for j in (-1, 0, 1, 2)); return .5 * ((2 * b) + (c - a) * w + (2 * a - 5 * b + 4 * c - d) * w * w + (3 * b - 3 * c + d - a) * w ** 3)
    for u in np.linspace(0, 1, n):                                                                    # solved from the resting arm on, so the elbow stays low as in life
        T = reach(P, base, side, sp(Q, u), nrm(sp(N_, u)), root, near=True, start=st if st is not None else np.concatenate([np.array(base.get(k, (0, 0, 0)), float) for k in nm])); st = np.concatenate([T[k] for k in nm]); K.append(st)
    K = np.array(K)
    def f(u): u = min(1, max(0, u)) * (n - 1); i = min(int(u), n - 2); w = u - i; x = K[i] * (1 - w) + K[i + 1] * w; return {**base, **G, **{k: tuple(x[3 * j:3 * j + 3]) for j, k in enumerate(nm)}}
    return f
def palm_at(P, T, root, side):
    """where the middle of the palm is now"""
    M = np.array(Matrix(root).to_4x4()) @ pose(P.v, T); wr, b_ = joint(P.v, 'wrist.' + side), joint(P.v, f'finger3-1.{side}'); m = M[BN['wrist.' + side]]; return m[:3, :3] @ (wr * .45 + b_ * .55) + m[:3, 3]
