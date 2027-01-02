"""An arm with the joints of a real arm (Michael, 2.1.2027: a hand on a shoulder was bent at the wrist as no hand can). The old solver turned three bones freely in every direction; this one has only the movements people have:
shoulder in every direction, collar bone up a little, elbow only a hinge (0 to 145), forearm turning (80 each way), wrist up and down (comfortable to 25, never over 55) and sideways (15), fingers closing one by one.
solve() finds the pose in which the palm and the fingers lie ON a surface, nothing is inside it, and every joint is comfortable."""
from contact import *
from scipy.optimize import least_squares
R_ = lambda a, ax: np.array(Matrix.Rotation(math.radians(a), 3, V([float(q) for q in ax])))
class Arm:
    #       shoulder (rotation vector, degrees)  collar elbow twist flex side | fingers 2..5: knuckle, middle joint | thumb in, thumb down
    LO = np.r_[[-130] * 3, 0, -44, -80, -55, -15, [-12, 0] * 4, -12, -12]; HI = np.r_[[130] * 3, 16, 99, 80, 55, 15, [62, 78] * 4, 30, 34]
    CM = np.r_[[.010] * 3, .05, .006, .018, .055, .11, [.020, .022] * 4, .03, .03]; MID = np.r_[0, 0, 0, 0, 20, 0, 0, 0, [14, 18] * 4, 4, 8]
    def __init__(s, P, side):
        s.P, s.side = P, side; j = lambda b, e='head': joint(P.v, f'{b}.{side}', e); s.j = j; sg = 1 if side == 'L' else -1; s.sg = sg; u = nrm(j('lowerarm01') - j('upperarm01')); s.f = nrm(j('wrist') - j('lowerarm01')); s.h = nrm(np.cross(u, s.f)); a = j('finger5-1') - j('finger2-1'); mid = (j('finger3-1') + j('finger4-1')) / 2; hd = nrm(mid - j('wrist')); n = nrm(np.cross(hd, a)) * (1 if side == 'R' else -1); s.n = n if n @ -s.h * 1 > -2 else n; s.hd = hd; s.w = nrm(np.cross(s.n, hd)); s.knu = nrm(a) * sg; s.G0 = grip(P.v, (0, 0, 0), 0)
        b = P.b1; nb = normals(b, Q1); pt = parts(P, side); pad = lambda k, th=.35: k[(nb[k] @ s.n) > th]; s.mid = j('wrist') * .35 + mid * .65; W = W1.toarray(); nm = {i: n_ for n_, i in BN.items()}; own = W.argmax(1); s.pads = []
        pm = pad(pt['palm']); y = (b[pm] - j('wrist')) @ hd; L = (mid - j('wrist')) @ hd; s.pads += [pm[(y > .30 * L) & (y < .70 * L)], pm[y >= .70 * L]]
        for k in range(2, 6):
            for q in (1, 2, 3): i = pt[f'f{k}'][own[pt[f'f{k}']] == BN[f'finger{k}-{q}.{side}']]; s.pads.append(pad(i, .2))
        i = pt['f1'][own[pt['f1']] == BN[f'finger1-3.{side}']]; s.pads.append(i); s.pw = np.r_[1.3, 1.5, [.6, .8, 1.] * 4, .7]; s.all = np.unique(np.r_[pt['palm'], pt['fore'], *[pt[f'f{k}'] for k in range(1, 6)], *s.pads]); ix = {v_: q for q, v_ in enumerate(s.all)}; s.pi = [np.array([ix[q] for q in p_]) for p_ in s.pads]; s.Wa = W1[s.all]; s.ba = b[s.all]; s.fo = np.array([ix[q] for q in pt['fore']])
    def turns(s, x, base):
        d = s.side; T = dict(base); rv = np.array(x[:3]); a = np.linalg.norm(rv); T[f'upperarm01.{d}'] = R_(a, rv / a) if a > 1e-6 else np.eye(3); cl = base.get(f'clavicle.{d}', (0, 0, 0)); T[f'clavicle.{d}'] = (cl[0], cl[1] + (-x[3] if d == 'L' else x[3]), cl[2]); T[f'lowerarm01.{d}'] = R_(x[4], s.h); T[f'lowerarm02.{d}'] = R_(x[5] * .55, s.f); T[f'wrist.{d}'] = R_(x[5] * .45, s.f) @ R_(x[6], s.w) @ R_(x[7], s.n)
        for k in range(2, 6): m, q = x[8 + 2 * (k - 2)], x[9 + 2 * (k - 2)]; T[f'finger{k}-1.{d}'] = R_(m, s.knu) @ np.array(s.G0[f'finger{k}-1.{d}']); T[f'finger{k}-2.{d}'] = R_(q, s.knu); T[f'finger{k}-3.{d}'] = R_(q * .62, s.knu)
        T[f'finger1-1.{d}'] = R_(x[16], s.hd * s.sg) @ R_(x[17], s.knu); T[f'finger1-2.{d}'] = R_(x[17] * .5, s.knu); T[f'finger1-3.{d}'] = R_(x[17] * .5, s.knu); return T
    def solve(s, base, root, x0=None, wall=None, at=None, palm=None, point=None, stay=0., wat=40., touch=0., elbow=1., it=40, show='', fing=None, tip=None):
        """at: a room point for the middle of the palm. palm: where its inside looks. point: where the fingers point. wall + touch: lie on that body"""
        R = np.array(Matrix(root).to_4x4()); x0 = s.MID.copy() if x0 is None else np.array(x0, float); hb, eb = BN['wrist.' + s.side], BN['lowerarm01.' + s.side]; el = s.j('lowerarm01'); sh = s.j('upperarm01'); wr = s.j('wrist'); cy = float(joint(s.P.v, 'spine03')[1]); ref = x0.copy(); MID = s.MID.copy()
        if fing is not None: MID[8:16] = np.tile(np.array(fing, float)[:2], 4); x0[8:16] = MID[8:16]
        tb = BN[f'finger3-3.{s.side}']; tl = s.j('finger3-3', 'tail')
        def f(x):
            M = pose(s.P.v, s.turns(x, base)); H = M[hb]; r = [(x - MID) * s.CM * (1. if fing is None else np.r_[np.ones(8), np.full(8, 6.), 1, 1]), (x - ref) * stay, np.maximum(np.abs(x[6]) - 25, 0)[None] * .10, np.maximum(np.abs(x[5]) - 50, 0)[None] * .05]
            e = M[eb][:3, :3] @ el + M[eb][:3, 3]; r.append(np.array([max(0, .20 - s.sg * e[0]) * 20, max(0, e[1] - cy - .06) * 20, max(0, e[2] - sh[2] + .05) * 12 * elbow])); w_ = H[:3, :3] @ wr + H[:3, 3]
            for u in (.35, .7, 1.): q = e * (1 - u) + w_ * u; r.append(np.array([max(0, 1 - math.hypot(q[0] / .21, (q[1] - cy) / .18)) * 14 * (q[2] < 1.42)]))
            if at is not None: r.append((R[:3, :3] @ (H[:3, :3] @ s.mid + H[:3, 3]) + R[:3, 3] - A(*at)) * wat)
            if tip is not None: r.append((R[:3, :3] @ (M[tb][:3, :3] @ tl + M[tb][:3, 3]) + R[:3, 3] - A(*tip)) * wat)
            if palm is not None: r.append((R[:3, :3] @ H[:3, :3] @ s.n - nrm(A(*palm))) * 1.1)
            if point is not None: r.append((R[:3, :3] @ H[:3, :3] @ s.hd - nrm(A(*point))) * .9)
            if wall is not None:
                p = skin_dq(s.ba, R @ M, s.Wa); d, _ = wall.depth(p); q = np.maximum(d, 0); r.append(np.sort(q)[::-1][:60] * 160)
                if touch: r.append(np.array([np.clip(np.sort(d[i])[-max(1, len(i) // 4):].mean() if len(i) else 0, -.12, .01) for i in s.pi]) * s.pw * 55 * touch)
            return np.concatenate(r)
        q = least_squares(f, np.clip(x0, s.LO + .01, s.HI - .01), bounds=(s.LO, s.HI), diff_step=None, x_scale=10., max_nfev=it, method='trf') if False else s._lm(f, np.clip(x0, s.LO, s.HI), it)
        if show:
            M = pose(s.P.v, s.turns(q, base)); H = M[hb]; d = wall.depth(skin_dq(s.ba, R @ M, s.Wa))[0] if wall is not None else np.zeros(1); print(show, 'elbow %.0f twist %.0f wrist %.0f side %.0f collar %.0f' % (46 + q[4], q[5], q[6], q[7], q[3]), 'fingers', np.round(q[8:16]).astype(int).tolist(), 'deepest %.1f mm' % (d.max() * 1000), 'pads mm', [int(round(-d[i].max() * 1000)) for i in s.pi] if wall is not None else '', 'miss cm', round(float(np.linalg.norm(R[:3, :3] @ (H[:3, :3] @ s.mid + H[:3, 3]) + R[:3, 3] - A(*at))) * 100, 1) if at is not None else '')
        return q
    def _lm(s, f, x, it):
        lam = 1.; r = f(x); e = r @ r; n = len(x)
        for _ in range(it):
            J = np.stack([(f(x + d) - r) / .5 for d in np.eye(n) * .5], 1); g = J.T @ r; A_ = J.T @ J
            for _ in range(7):
                dx = np.clip(np.linalg.solve(A_ + lam * (np.diag(np.diag(A_)) * .1 + .002 * np.eye(n)), -g), -14, 14); y = np.clip(x + dx, s.LO, s.HI); r2 = f(y); e2 = r2 @ r2
                if e2 < e: break
                lam *= 4
            else: break
            done = e - e2 < 2e-5 * e; x, r, e, lam = y, r2, e2, max(lam * .3, 1e-4)
            if done: break
        return x

    def lay_on(s, base, root, wall, spot, point, x0, show='', raise_=.10):
        """the hand comes to rest on the other body at the surface point nearest to spot. gives (just above it, lying on it)"""
        i = np.argsort(np.linalg.norm(wall.p - A(*spot), axis=1))[:14]; p = wall.p[i].mean(0); n = nrm(wall.n[i].mean(0)); pt = nrm(A(*point) - n * (A(*point) @ n)); up = s.solve(base, root, x0, at=p + n * (.02 + raise_), palm=-n, point=pt, wall=wall, it=40, show=show and show + ' above'); a = s.solve(base, root, up, at=p + n * .024, palm=-n, point=pt, wat=45., wall=wall, it=40, show=show and show + ' near'); on = s.solve(base, root, a, at=p + n * .018, palm=-n, point=pt, wat=12., wall=wall, touch=1.6, it=80, show=show and show + ' on'); return up, on
    def way(s, base, root, wall, xs, ts, steps=None):
        """plays through poses xs at times ts (0..1); near the other body every frame is solved again so nothing enters it"""
        def f(u):
            j = min(int(np.searchsorted(ts, u, 'right')) - 1, len(xs) - 2); w = float(S01((u - ts[j]) / (ts[j + 1] - ts[j]))); x = xs[j] * (1 - w) + xs[j + 1] * w; M = pose(s.P.v, s.turns(x, base)); R = np.array(Matrix(root).to_4x4()); d = wall.depth(skin_dq(s.ba, R @ M, s.Wa))[0].max()
            return x if d < .0015 else s.solve(base, root, x, wall=wall, stay=.10, it=5)
        return f
