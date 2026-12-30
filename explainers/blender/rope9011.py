"""The ropes of 9011: every scene that shows one is played once, and a heavy line of 48 points is simulated between the leg and the peg. Its length never changes from scene to scene."""
import sys, time
import numpy as np
import story9011 as s, nature
from mathutils import Vector as V
s.ROPE.clear(); FPS = s.FPS; SUB = 12; dt = 1 / FPS / SUB; N = 48; D = {}; G = s.G; T0 = time.time()
def ends(name, t): s.pose(t); a, b = s.LAST[name]; c = s.CA if s.scene_at(t) in (7, 8, 9, 10, 18) else s.AD; mw = s.Matrix.LocRotScale(c['root'].location, c['root'].rotation_euler, None); return np.array(a), None if b is None else np.array(b), [(*(mw @ c['M'][n].translation)[:2], (.235 + .10 * (name == 'again')) * c['q']['lr'], .5 * c['q']['leg']) for n in ('flf', 'hlf', 'hrf')]
PLAN = [('walk', 0, 'A'), ('still', 1, 'A'), ('step', 13, 'A'), ('pop', 14, 'A'), ('carrot', 15, 'A'), ('lift', 16, 'A'), ('hold', 17, 'A'), ('you', 19, 'A'), ('again', 21, 'A'), ('small', 7, 'C'), ('pull', 8, 'C'), ('stuck', 9, 'C'), ('stop', 10, 'C'), ('mem', 18, 'C')]
cu = s.CUTS + [s.END]; far = {'A': [], 'C': []}; E = {}
for name, i, k in PLAN:
    fs = range(round(cu[i] * FPS), round(cu[i + 1] * FPS) + 2) if name not in ('still', 'mem') else [round(cu[i] * FPS)]; E[name] = [ends(name, f / FPS) for f in fs]
    if E[name][0][1] is not None: d = [np.linalg.norm(a - b) for a, b, _ in E[name]]; far[k].append(max(d)); print(name, 'distance %.3f .. %.3f' % (min(d), max(d)), flush=True)
LEN = {'A': float(sys.argv[1]) if len(sys.argv) > 1 else 2.018, 'C': 1.186}; print('lengths', LEN)
prev = None
for name, i, k in PLAN:
    es = E[name]; a, b, _ = es[0]; l = LEN[k] / (N - 1)
    if prev is not None and name in ('pop', 'carrot'): x = prev.copy()
    else:
        if b is None: b = a + np.array(-s.fwd(s.YG)) * LEN[k] * .97; b[2] = G(b[0], b[1]) + .03
        u = np.linspace(0, 1, N)[:, None]; x = a + (b - a) * u; sl = max(0, LEN[k] ** 2 - np.linalg.norm(b - a) ** 2); sd = np.cross((b - a) / max(1e-6, np.linalg.norm(b - a)), (0, 0, 1.)); x += sd * (np.sin(np.pi * u) * .34 + np.sin(2 * np.pi * u) * .12) * np.sqrt(sl)
    c = nature.Line(x, r=.018, damp=1.4, bend=.35, endw=.12 if es[0][1] is None else 1.); c.L[:] = l
    for _ in range(FPS * SUB * (2 if name not in ('pop', 'carrot') else 0)): c.step(dt, es[0][0], es[0][1], G, posts=es[0][2])
    X = [c.x.copy()]
    for (a0, b0, o0), (a1, b1, o1) in zip(es[:-1], es[1:]):
        for j in range(SUB): q = (j + 1) / SUB; c.step(dt, a0 + (a1 - a0) * q, None if b0 is None else b0 + (b1 - b0) * q, G, mu=.7, it=60, posts=o1 if j * 2 > SUB else o0)
        X.append(c.x.copy())
    X = np.array(X, np.float32); D[name] = X; D[name + '_t'] = cu[i]; prev = c.x.copy(); st = np.linalg.norm(np.diff(X, axis=1), axis=2).sum(1); print(name, len(X), 'length %.3f .. %.3f of %.3f' % (st.min(), st.max(), LEN[k]), round(time.time() - T0), flush=True)
np.savez_compressed(s.RF, **D); print('saved')
