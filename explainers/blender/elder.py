"""Old people's hair, all of it real strands (1.1.2027): a ring of hair round a bald head, a moustache, a full beard, bushy brows. Points in E, made on the head at rest and carried by the face."""
from human import *
Q_ = lambda n: np.linspace(0, 1, n)
def carry(H0, H1, S):
    """the face moves, the hairs go with the skin under their roots"""
    if H1 is H0: return S
    d, i = cKDTree(H0.u).query(S[:, 0], k=6); w = 1 / (d + .01); w /= w.sum(1)[:, None]; return (S + ((H1.u[i] - H0.u[i]) * w[..., None]).sum(1)[:, None]).astype(F)
def clump(S, d, r, pull=.72, p0=1.1):
    """neighbours lean together towards their tips"""
    c = centres(S[:, 0], d, r); o = cKDTree(S[c, 0]).query(S[:, 0])[1]; q = Q_(S.shape[1])[None, :, None]; k = pull * q ** p0; off = (S[:, 0] - S[c, 0][o])[:, None]; return S * (1 - k) + (S[c][o] + off * (1 - .75 * q)) * k
def outside(H, S, off=.03):
    for j in range(1, S.shape[1]): d, i = H.T.query(S[:, j]); s_ = ((S[:, j] - H.P[i]) * H.N[i]).sum(1); S[:, j] += H.N[i] * np.maximum(off - s_, 0)[:, None] * (d < 1.2)[:, None]
    return S
def ring(H, seed=5, n=52000, steps=11, ln=(.55, 1.15)):
    """short white hair on the sides and the back, thin where the bald top begins"""
    r = np.random.default_rng(seed); x, y, z = np.abs(H.u[:, 0]), H.u[:, 1], H.u[:, 2]; top = np.interp(y, (1.2, 2.0, 3.2, 4.4, 5.4), (.95, 1.25, 1.45, 1.35, 1.1)) + .10 * np.sin(x * 9) + .06 * np.sin(y * 13); f = np.minimum(haircut(H, 2.9, 0), top - z); f = np.where(y < 1.25, -1, f); p, e = scatter(H, f, n, r); k = r.random(len(p)) < S01(e / .55 + .06); p, e = p[k], e[k]; _, nn = H.snap(p); bk = S01((p[:, 1] - 3.4) / 1.3); d = np.stack([0 * bk, .75 * (1 - bk) - .05, -.62 - .3 * bk], 1) + r.normal(0, .16, (len(p), 3)); d = nrm(d - nn * (d * nn).sum(1)[:, None]); L = np.interp(S01(e / .9), (0, 1), ln) * r.uniform(.75, 1.15, len(p)); q = Q_(steps)[None, :, None]; lift = r.uniform(.26, .42, len(p))
    S = p[:, None] + (d[:, None] * q + nn[:, None] * (lift[:, None, None] * np.sin(np.pi * np.minimum(1, q * .62 + .04)))) * L[:, None, None]; S = clump(S, .22, r); S += r.normal(0, .018, (len(p), 1, 3)) * q; return outside(H, S).astype(F)
def beard(H, seed=8, n=60000, steps=13, long=2.3, wide=1.):
    """a full beard: short on the cheeks, long on the chin, it hangs and narrows to a soft point"""
    r = np.random.default_rng(seed); u = H.u; x, y, z = np.abs(u[:, 0]), u[:, 1], u[:, 2]; line = np.interp(x, (0, .55, .95, 1.4, 1.9, 2.3, 2.6), (-1.45, -1.55, -1.95, -1.90, -1.35, -.55, .0)); f = np.minimum(line - z, z + 4.0 + .4 * S01((y - .6) / 1.2)); f = np.minimum(f, (2.05 - y) * .9); lip = SF @ np.maximum(mask('mouth/mouth-upperlip-volume-incr'), mask('mouth/mouth-lowerlip-volume-incr')); f = np.where((lip > .10) & (x < 1.05), -1, f); f = np.where((x < .95) & (z < -1.7) & (z > -2.9) & (y > -.35), -1, f); f = np.where((x < .75) & (z > -2.45), -1, f); f = np.where(H.n[:, 1] > .75, -1, f)
    p, e = scatter(H, f, n, r); p = p[r.random(len(p)) < S01(e / .30 + .10)]; _, nn = H.snap(p); X = np.abs(p[:, 0]); low = S01((-p[:, 2] - 1.6) / 1.5); ch = S01((1.75 - X) / 1.3) * low; L = (.42 + .65 * low * (1 - ch) + (long - .1) * ch) * r.uniform(.72, 1.08, len(p)); q = Q_(steps)[None, :, None]; down = np.stack([p[:, 0] * (-.16 * ch), -.10 - .16 * ch, -np.ones(len(p))], 1) + r.normal(0, .07, (len(p), 3)); out = nn * A(1, 1, .3) * (.34 + .16 * ch)[:, None]
    S = p[:, None] + (down[:, None] * q ** 1.25 + out[:, None] * np.sin(np.pi * np.minimum(1, q * .75))) * L[:, None, None]; wv = np.sin(q * 5.5 + (p[:, 0] * 2.1 + p[:, 2] * 1.3)[:, None, None]) * q * .10; S = S + wv * np.stack([np.ones(len(p)), .5 * np.ones(len(p)), 0 * X], 1)[:, None] * L[:, None, None] * .6; S = clump(S, .42, r, .62); S = clump(S, .15, r, .55); S += r.normal(0, .022, (len(p), 1, 3)) * q; return outside(H, S).astype(F)
def tash(H, seed=4, n=15000, steps=10, ln=1.05):
    """a moustache: combed from the middle to the sides, over the upper lip"""
    r = np.random.default_rng(seed); u = H.u; x, y, z = np.abs(u[:, 0]), u[:, 1], u[:, 2]; lip = SF @ mask('mouth/mouth-upperlip-volume-incr'); f = np.minimum(np.minimum(np.interp(x, (0, .4, .9, 1.25), (-1.62, -1.58, -1.72, -2.05)) - z, 1.15 - x), z + 2.5); f = np.where((lip > .30) | (y > .6) | (H.n[:, 2] < -.72), -1, f); f = np.where((x < .95) & (z < -1.95) & (y > -.35), -1, f); p, e = scatter(H, f, n, r); p = p[r.random(len(p)) < S01(e / .14 + .15)]; _, nn = H.snap(p); X = np.abs(p[:, 0]); sg = np.sign(p[:, 0] + 1e-4); d = np.stack([sg * (.30 + .85 * S01(X / .5)), -.16 + 0 * X, -.80 + .25 * S01(X / .6)], 1) + r.normal(0, .10, (len(p), 3)); L = ln * (.55 + .45 * S01(X / .5)) * r.uniform(.75, 1.1, len(p)); q = Q_(steps)[None, :, None]
    S = p[:, None] + (nrm(d)[:, None] * q + nn[:, None] * (.30 * np.sin(np.pi * np.minimum(1, q * .8))) + A(0, 0, -.30) * q * q) * L[:, None, None]; S = clump(S, .16, r, .6); return outside(H, S, .05).astype(F)
def bushy(H, c):
    """an old man's brows: longer hairs that do not all obey"""
    S = brow_hairs(H, {**c, 'brow': {**dict(z0=.62, z1=.84, z2=.58, w=.17, x0=.40, x1=1.78, n=900), **c.get('bushy', {})}}).astype(float); r = np.random.default_rng(3); q = Q_(S.shape[1])[None, :, None]; S = S[:, :1] + (S - S[:, :1]) * r.uniform(1.2, 2.1, (len(S), 1, 1)); S += A(0, -1, -.15) * (q * q) * r.uniform(.03, .16, (len(S), 1, 1)) + r.normal(0, .035, (len(S), 1, 3)) * q; return S.astype(F)

def curls(H, seed=11, n=46000, steps=22, ln=1.25, rad=.13, lump=.34, front=2.15):
    """a head of soft curls: locks that spring out of the scalp, turn round themselves and fall, every lock a bunch of hairs"""
    r = np.random.default_rng(seed); f = haircut(H, front, .12); p, e = scatter(H, f, n, r); p = p[r.random(len(p)) < S01(e / .16 + .2)]; c = centres(p, lump, r); o = cKDTree(p[c]).query(p)[1]; C = p[c]; _, nn = H.snap(C); m = len(c); q = Q_(steps); x, y, z = C.T; top = S01((z - 1.2) / 1.2); L = ln * (.55 + .55 * top) * r.uniform(.75, 1.2, m); gr = A(0, 0, -1)[None] * (.55 + .35 * (1 - top))[:, None] + np.stack([.25 * np.sign(x) * (1 - top), -.25 * S01((2.0 - y) / 1.5) * top, 0 * x], 1) + r.normal(0, .18, (m, 3))
    ax = nn[:, None] * (q * (1 - .35 * q))[None, :, None] * (.95 + .25 * top)[:, None, None] + gr[:, None] * (q ** 1.8)[None, :, None] * .75; G = C[:, None] + ax * L[:, None, None]; t = nrm(np.gradient(G, axis=1).reshape(-1, 3)).reshape(G.shape); e1 = nrm(np.cross(t.reshape(-1, 3), A(.3, .2, 1))).reshape(G.shape); e2 = np.cross(t, e1); ph = r.uniform(0, 6.3, m); tw = r.uniform(1.5, 2.6, m) * r.choice([-1, 1], m); an = ph[:, None] + tw[:, None] * math.tau * q[None]; rr = rad * r.uniform(.75, 1.3, m)[:, None] * S01(q / .30)[None]; G = G + (e1 * np.cos(an)[..., None] + e2 * np.sin(an)[..., None]) * rr[..., None]
    off = (p - C[o])[:, None]; k = (.35 + .65 * np.exp(-3.2 * q))[None, :, None]; S = G[o] + off * k * .9 + r.normal(0, .020, (len(p), 1, 3)) * q[None, :, None] + r.normal(0, .035, (len(p), 1, 3)) * q[None, :, None] * np.cos(q * 9)[None, :, None]; S[:, 0] = p; return outside(H, S, .04).astype(F)

def hat(H, low=.55, out=.16, seed=2):
    """a soft cloth cap with a rolled edge, pulled over the crown"""
    u = H.u; x, y, z = np.abs(u[:, 0]), u[:, 1], u[:, 2]; line = np.interp(y, (-.4, 1.2, 2.6, 4.2, 5.2), (1.95, 1.60, 1.05, low, low - .1)); k = z - line; f = QF[(k[QF] > 0).sum(1) >= 3]; f = f[H.n[f].mean(1)[:, 2] > -.6]; i, g = np.unique(f, return_inverse=True); g = g.reshape(f.shape); p = u[i].astype(np.float64); n = H.n[i].astype(np.float64); lp = max(loops(g), key=len); L = lap(g, len(i)); bd = np.zeros(len(i), bool); bd[lp] = True; t = line[i]; p[lp, 2] = t[lp]; w = S01(k[i] / .8)[:, None]; r = np.random.default_rng(seed); v = p + n * out * (.55 + .65 * w) + A(0, .10, .30) * S01((k[i] - .6) / 1.5)[:, None]
    for _ in range(60): v = np.where(bd[:, None], v, v + (L @ v - v) * .5)
    d, j = H.T.query(v); s_ = ((v - H.P[j]) * H.N[j]).sum(1); v += H.N[j] * np.maximum(.10 - s_, 0)[:, None]; v += n * (.035 * np.sin(p[:, 0] * 5 + p[:, 2] * 7) * w[:, 0])[:, None]; c = v[lp]
    for _ in range(12): c = .5 * c + .25 * (np.roll(c, 1, 0) + np.roll(c, -1, 0))
    a, b = tube(np.r_[c, c[:1]], .13, .20, m=12) if False else tube(np.r_[c, c[:1]], .15, .15, m=12); return [((v * H.E + H.c).astype(F), g), ((a * H.E + H.c).astype(F), b)]
