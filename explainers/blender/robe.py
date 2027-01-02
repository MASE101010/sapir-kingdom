"""A tunic: a shirt that is belted at the waist and falls as a skirt over the legs (a skirt is one tube, it never follows each leg), and a belt that lies on it."""
from human import *
def belted(v, p, q, W, lp, long=.34, flare=.30, waist=.10, folds=9, rows=15, seed=1):
    """p, q, W: a shirt (before finer). draws it in at the waist and sews a skirt to its lowest edge. returns points, quads, weights, the height of the belt, slack per point"""
    b = S1 @ v; n = normals(b, Q1); pz = joint(v, 'pelvis.L')[2]; cy = float(joint(v, 'spine05')[1]); wz = pz + waist; T = cKDTree(b); p = p.astype(np.float64).copy(); d, i = T.query(p); arm = S01((np.abs(p[:, 0]) - joint(v, 'upperarm01.L')[0] * .92) / .03) * (p[:, 2] > wz + .12); k = np.exp(-((p[:, 2] - wz) / .040) ** 2) * (1 - arm); tight = b[i] + n[i] * .010; p = p + (tight - p) * k[:, None]; L = lap(q, len(p)); bd = np.zeros(len(p), bool); [bd.__setitem__(l, True) for l in lp]
    for _ in range(6): p = np.where(bd[:, None], p, p + (L @ p - p) * .5 * np.exp(-((p[:, 2] - wz) / .10) ** 2)[:, None])
    h = min(lp, key=lambda l: p[l, 2].mean()); h = np.array(h); r0 = p[h]; c = A(0, r0[:, 1].mean(), 0); rel = (r0 - c)[:, :2]; an = np.arctan2(rel[:, 1], rel[:, 0]); rr = np.linalg.norm(rel, axis=1)
    from scipy.spatial import ConvexHull
    H = rel[ConvexHull(rel).vertices]; ang = np.linspace(-math.pi, math.pi, 361); hull = np.array([(H @ A(math.cos(a), math.sin(a))[:2]).max() for a in ang]) if False else None; Hc = np.r_[H, H[:1]]
    def ray(a):
        u = np.array([math.cos(a), math.sin(a)]); best = 0
        for s, e in zip(Hc[:-1], Hc[1:]):
            m = np.stack([u, s - e], 1)
            if abs(np.linalg.det(m)) < 1e-9: continue
            t, w = np.linalg.solve(m, s)
            if t > 0 and -1e-6 <= w <= 1 + 1e-6: best = max(best, t)
        return best
    R = np.array([ray(a) for a in an]); z0 = r0[:, 2]; zb = pz - long; N = len(h); P, Ws, r = [], [], np.random.default_rng(seed); ph = r.uniform(0, 6.3, 3); W0 = W[h].toarray(); ul = [BN[f'upperleg01.{s}'] for s in 'LR']; Lg = np.zeros_like(W0); lf = S01(rel[:, 0] / .16 + .5); Lg[:, ul[0]], Lg[:, ul[1]] = lf, 1 - lf
    for j in range(1, rows + 1):
        t = j / rows; g = S01(t * 3); rad = rr * (1 - g) + np.maximum(R, rr) * g; rad = rad * (1 + flare * t) * (1 + .055 * t * (np.sin(folds * an + ph[0]) + .5 * np.sin((folds + 4) * an + ph[1]))); P.append(np.stack([c[0] + np.cos(an) * rad, c[1] + np.sin(an) * rad, z0 * (1 - t) + zb * t], 1)); Ws.append(W0 * (1 - .34 * t) + Lg * .34 * t)
    M = len(p); idx = np.vstack([h, M + np.arange(rows * N).reshape(rows, N)]); e = {(int(a), int(b_)) for f in q for a, b_ in zip(f, np.roll(f, -1))}; fw = (int(h[0]), int(h[1])) in e; Q = []
    for j in range(rows):
        a, b_ = idx[j], idx[j + 1]; nx = np.roll(np.arange(N), -1); f = np.stack([a[nx], a, b_, b_[nx]], 1) if fw else np.stack([a, a[nx], b_[nx], b_], 1); Q.append(f)
    return np.concatenate([p, *P]).astype(F), np.concatenate([q, *Q]), sp.vstack([W, sp.csr_matrix(np.concatenate(Ws))]).tocsr().astype(F), wz, zb
def belt(x, q, v0, wz, h=.020, out=.006):
    """a flat cord round the waist, made of the cloth it lies on"""
    k = np.abs(v0[:, 2] - wz) < h; k &= np.abs(v0[:, 0]) < .26; f = q[k[q].all(1)]; u, g = np.unique(f, return_inverse=True); g = g.reshape(f.shape); n = normals(x, q)[u]; t = (v0[u, 2] - wz) / h; return (x[u] + n * (out * np.sqrt(np.maximum(0, 1 - t ** 4)) + .001)[:, None]).astype(F), g
