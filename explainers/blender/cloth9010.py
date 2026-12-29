"""The leaf blanket of 9010: laid over the fish by the monkey, falls, drapes over the body and the bed; and the heap it lies in after the turtle took it off. Writes 9010.cloth.npz."""
import sys, time
import numpy as np
import story9010 as s, drape, bpy
from mathutils import Vector as V
s.CLOTH = None; s.blanket = lambda t=None: None; D = lambda: (bpy.context.view_layer.update(), bpy.context.evaluated_depsgraph_get())[1]
bv = drape.bvh(s.BEDL + [s.PILLOW], D()); X0, Y0, H_ = s.KX - 2.0, -2.8, .02; GN = 200; Z = np.zeros((GN, GN))
for i in range(GN):
    for j in range(GN):
        x, y = X0 + i * H_, Y0 + j * H_; q = bv.ray_cast(V((x, y, 5)), V((0, 0, -1)))[0]; Z[i, j] = max(s.gz(x, y) + .02, q.z if q else -9)
def ground(x, y):
    a = np.clip((x - X0) / H_, 0, GN - 1.01); b = np.clip((y - Y0) / H_, 0, GN - 1.01); i, j = a.astype(int), b.astype(int); a -= i; b -= j; return (Z[i, j] * (1 - a) + Z[i + 1, j] * a) * (1 - b) + (Z[i, j + 1] * (1 - a) + Z[i + 1, j + 1] * a) * b
NU, NV = s.NU_, s.NV_; P = s.LP_; FPS = s.FPS; SUB = 14; dt = 1 / FPS / SUB; a = s.CUTS[10]; f0 = round(a * FPS); f1 = round(s.CUTS[13] * FPS) + 2; xc = (s.GX[0] + s.GX[1]) / 2
def body(t): s.fish_bed(t, False); dg = D(); return [drape.bvh([s.FS['skin']], dg)], [drape.bvh([s.FS['dors'], s.FS['anal'], s.FS['tail']] + s.FS['pec'], dg)]
hold = [(q, i * NV + j) for q, js in ((0, (8, 9, 10)), (1, (23, 24, 25))) for j in js for i in (0, 1)]; pre = .08; t = a - pre
g0 = s.grips(t); st = np.stack([xc + P[:, 0], g0[0][1] - P[:, 1] * .97, g0[0][2] + .10 * np.sin(np.minimum(P[:, 1] / 1.25, 1) * np.pi) - .02 * (P[:, 1] / 1.25) + .012 * np.sin(P[:, 0] * 16)], 1); off = {k: st[k] - np.array(g0[q]) for q, k in hold}
c = drape.Cloth(st, P, NU, NV); X = []; T0 = time.time(); sol, fin = body(t); N = int(pre * FPS + .5); worst = 9
for f in range(-N, f1 - f0 + 1):
    tt = (f0 + f) / FPS
    if a + .2 < tt < a + .7 or f == -N: sol, fin = body(tt)
    calm = tt > a + 3.2
    if not calm:
        for k in range(SUB):
            tk = tt + (k + 1) * dt; g = s.grips(tk); pins = {i: np.array(g[q]) + off[i] for q, i in hold} if tk < a + 1.02 else None
            c.damp = 1.6 if tt < a + 1.6 else 6; c.step(dt, sol, fin, ground, pins, selfd=.012)
    if f >= 0: X.append(c.x.astype(np.float32).copy())
    if f % 6 == 0: print(f, round(tt - a, 2), 'speed %.3f' % np.linalg.norm(c.v, axis=1).max(), 'gap to the body %.4f' % drape.deepest(c.x, sol), round(time.time() - T0), flush=True)
x = c.x; q = (abs(x[:, 0] - s.PAT_[0]) < .05) & (abs(x[:, 1] - s.PAT_[1]) < .05); print('cloth under the hand', x[q, 2].max() - s.bz, 'box', x.min(0) - (s.BX_, s.BY_, s.bz), x.max(0) - (s.BX_, s.BY_, s.bz)); r = np.random.default_rng(4); th = .5; px, py = P[:, 0], P[:, 1] - .62
w = np.stack([px * .9, py * .72, .17 + .085 * np.sin(py * 13 + px * 5) + .05 * np.sin(px * 15 + 1) + .10 * np.maximum(0, py) ** 1.5], 1); R = np.array(((np.cos(th), -np.sin(th), 0), (np.sin(th), np.cos(th), 0), (0, 0, 1))); w = w @ R.T; w += np.array((s.KX - .55, -1.74, s.gz(s.KX - .55, -1.74) + .06))
h = drape.Cloth(w, P, NU, NV, damp=2.5)
for k in range(24 * SUB * 2): h.step(dt, (), (), lambda x, y: ground(x, y) + .075, None, selfd=.016)
print('heap speed', np.linalg.norm(h.v, axis=1).max(), 'height', np.ptp(h.x[:, 2]))
def kids(e): return [q for c_ in e.children for q in ([c_] if c_.type == 'MESH' else []) + kids(c_)]
BALLS = [o for o in kids(s.MK['head']) + kids(s.MK['body']) if len(o.data.vertices) > 400 and abs(max(v.co.length for v in o.data.vertices) - 1) < .02]; print('balls', len(BALLS)); AP = np.zeros((int(s.END * FPS) + 1, 3), np.float32)
for sc, dr in ((6, (0, -1, 0)), (7, (0, -1, 0)), (8, (1, -.45, 0)), (9, (0, -1, 0))):                       # the fish in the monkey's arms: how far out each frame, exactly, then smoothed upwards
    dr = np.array(dr, float); dr /= np.linalg.norm(dr); F0, F1 = round(s.CUTS[sc] * FPS), round(s.CUTS[sc + 1] * FPS); need = []
    for f in range(F0, F1):
        s.pose(f / FPS); dg = D(); pts = []
        for o in (s.FS['skin'], s.FS['dors'], s.FS['tail']): e = o.evaluated_get(dg); me = e.to_mesh(); q = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', q); mw = np.array(e.matrix_world); pts.append(q.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]); e.to_mesh_clear()
        pts = np.concatenate(pts); out = 0.
        for o in BALLS:
            mw = o.evaluated_get(dg).matrix_world
            if abs(mw.determinant()) < 1e-9: continue
            mi = np.array(mw.inverted()); p_ = (pts @ mi[:3, :3].T + mi[:3, 3]) / 1.03; d_ = (mi[:3, :3] @ dr) / 1.03; a_ = d_ @ d_; b_ = p_ @ d_; k_ = (p_ ** 2).sum(1) - 1; ds = b_ ** 2 - a_ * k_; far = (-b_ + np.sqrt(np.maximum(ds, 0))) / a_; near = (-b_ - np.sqrt(np.maximum(ds, 0))) / a_; m_ = (ds > 0) & (far > 0) & (near < 0); out = max(out, far[m_].max() if m_.any() else 0)
        need.append(out)
    need = np.array(need); w_ = 4; up = np.array([need[max(0, i - w_):i + w_ + 1].max() for i in range(len(need))]); ke = np.hanning(2 * w_ + 3)[1:-1]; ke /= ke.sum(); sm = np.convolve(np.pad(up, w_, mode='edge'), ke, 'valid'); AP[F0:F1] = sm[:, None] * dr; print('scene', sc, 'need', need.round(2)[::4], 'max', sm.max().round(2), 'short of', (need - sm).max().round(3))
np.savez_compressed(s.CF_, apart=AP, f0=f0, X=np.array(X, np.float32).round(4), heap=h.x.astype(np.float32)); print('saved', len(X), time.time() - T0)
