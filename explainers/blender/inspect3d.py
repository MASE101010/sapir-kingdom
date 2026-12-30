"""The gate before a render: measures a story instead of trusting the eye. A story gives  pose(t), CUTS (scene starts, then the end)  and
BODIES = {name: function -> [mesh objects]}   whole bodies that must not enter each other;   TOUCH = {(a, b): metres they may press into each other}
FEET = function -> {name: (world point of the sole, is it on the ground?)}        GROUND = function (x, y) -> height        SKINS = [skin.Skin]        FACE = function -> [world points that must be seen]
   python3 explainers/blender/inspect3d.py story9011 [step seconds]"""
import sys, os, importlib, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
LIM = dict(enter=.012, sink=.02, float=.02, slide=.012, jump=2.6, volume=.07, left=.05, top=.06, bottom=.60)
def volume(X, Q): a, b, c, d = (X[Q[:, i]] for i in range(4)); f = lambda p, q, r: (p * np.cross(q, r)).sum(1).sum() / 6; return f(a, b, c) + f(a, c, d)
def inside(P, bv):                                                    # how deep the deepest of the points is inside a closed mesh, and where
    from mathutils import Vector as V
    best = (0., None); dirs = (V((.31, .22, .92)).normalized(), V((-.72, .41, .55)).normalized(), V((.1, -.93, .35)).normalized())
    for p in P:
        p = V(p); lo, n, _, d = bv.find_nearest(p, .6)
        if lo is None or (p - lo).dot(n) > 0 or d <= best[0]: continue
        odd = 0
        for r in dirs:                                                # truly inside: a ray leaves the body an odd number of times
            q, k = p, 0
            while k < 40:
                h = bv.ray_cast(q, r)
                if h[0] is None: break
                q = h[0] + r * 1e-4; k += 1
            odd += k % 2
        if odd >= 2: best = (d, tuple(round(v, 2) for v in p))
    return best
def run(st, step=.25, log=print):
    import bpy, drape
    from bpy_extras.object_utils import world_to_camera_view as cam2
    bad = []; say = lambda t, k, *a: (bad.append((round(t, 2), k, *a)), log('  %6.2f  %s  %s' % (t, k, ' '.join(str(x) for x in a)))); cuts = list(st.CUTS); dt = 1 / 24; V0 = {}; sc = lambda t: max(i for i, c in enumerate(cuts) if c <= t + 1e-6)
    B, F, G = getattr(st, 'BODIES', {}), getattr(st, 'FEET', None), getattr(st, 'GROUND', None); T = getattr(st, 'TOUCH', {})
    def upd(t): st.pose(t); bpy.context.view_layer.update()
    for t in np.arange(cuts[0] + .02, cuts[-1] - dt * 2, step):
        t = round(t * 24) / 24; upd(t); dg = bpy.context.evaluated_depsgraph_get(); bv, pt = {}, {}
        for n, f in B.items():
            ob = [o for o in f() if not o.hide_render and abs(o.matrix_world.determinant()) > 1e-9]
            if ob:
                bv[n] = [drape.bvh([o], dg) for o in ob]; q = []
                for o in ob: e = o.evaluated_get(dg); me = e.to_mesh(); a = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', a); mw = np.array(e.matrix_world); q.append(a.reshape(-1, 3)[::max(1, len(me.vertices) // 1500)] @ mw[:3, :3].T + mw[:3, 3]); e.to_mesh_clear()
                pt[n] = np.concatenate(q)
        ns = list(bv)
        for i, a in enumerate(ns):
            for b in ns[i + 1:]:
                lo = np.maximum(pt[a].min(0), pt[b].min(0)); hi = np.minimum(pt[a].max(0), pt[b].max(0))
                if (lo > hi).any(): continue
                d = max([inside(pt[a][((pt[a] >= lo) & (pt[a] <= hi)).all(1)], q) for q in bv[b]] + [inside(pt[b][((pt[b] >= lo) & (pt[b] <= hi)).all(1)], q) for q in bv[a]], key=lambda q: q[0])
                if d[0] > T.get((a, b), T.get((b, a), LIM['enter'])): say(t, 'ENTERS', a, b, '%.3f m' % d[0], d[1])
        for s in getattr(st, 'SKINS', []):
            if getattr(s, 'X', None) is None or s.o.hide_render: continue
            v = volume(s.X, s.z['Q']); r = V0.setdefault(s.o.name, volume(s.z['P'].astype(float), s.z['Q'])); 
            if abs(v / r - 1) > LIM['volume']: say(t, 'VOLUME', s.o.name, '%+.0f%%' % (100 * (v / r - 1)))
        if hasattr(st, 'FACE'):
            for n, p in st.FACE().items():
                c = cam2(bpy.context.scene, bpy.context.scene.camera, p)
                if c.z < 0 or not (LIM['left'] < c.x < 1 - LIM['left'] and 1 - LIM['bottom'] < c.y < 1 - LIM['top']): say(t, 'FRAME', n, '%.2f %.2f' % (c.x, 1 - c.y))
        if F:
            f0 = {n: (np.array(p), g) for n, (p, g) in F().items()}
            for n, (p, g) in f0.items():
                h = p[2] - G(p[0], p[1])
                if h < -LIM['sink']: say(t, 'SINKS', n, '%.3f m' % -h)
                if g and h > LIM['float']: say(t, 'FLOATS', n, '%.3f m' % h)
            if sc(t) == sc(t + dt):
                upd(t + dt)
                for n, (p, g) in F().items():
                    if g and n in f0 and f0[n][1] and np.linalg.norm(np.array(p)[:2] - f0[n][0][:2]) > LIM['slide']: say(t, 'SLIDES', n, '%.3f m a frame' % np.linalg.norm(np.array(p)[:2] - f0[n][0][:2]))
    log('inspected %.1f s: %s' % (cuts[-1], 'clean' if not bad else '%d findings' % len(bad))); return bad
if __name__ == '__main__':
    n = sys.argv[1]; k = float(sys.argv[2]) if len(sys.argv) > 2 else .25; sys.argv = [n + '.py']; sys.exit(1 if run(importlib.import_module(n), k) else 0)
