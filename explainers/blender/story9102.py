"""9102: a square root is the side of a square of chocolate. python3 explainers/blender/story9102.py -- --list 10,200 --out out/x --pct 40 --samples 8"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
sky((255, 170, 44), (255, 196, 92)); S.view_settings.exposure = .25
area((-6, -7, 11), (0, 0, 0), 1050, 4, (1, .96, .9)); area((8, -6, 6), (0, 0, 0), 260, 5, (.9, .95, 1)); area((2, 9, 7), (0, 0, 0), 330, 5, (1, .9, .78)); sl = bpy.data.lights.new('sun', 'SUN'); sl.energy = 1.5; sl.angle = .5; so = bpy.data.objects.new('sun', sl); COL.objects.link(so); so.rotation_euler = (.62, -.42, 0)
DIG = bpy.data.fonts.load(HERE + '/fonts/Rubik900.ttf')
CHOC = mat('choc', (96, 47, 24), .38, sss=.12, coat=.25, bump=.10, scale=7); PINK = mat('pink', (246, 84, 128), .36, sss=.2, coat=.25, bump=.10, scale=7); TEAL = mat('teal', (10, 104, 122), .28, coat=.6); GOLD = mat('gold', (255, 190, 70), .24, metal=1); STEEL = mat('steel', (236, 241, 248), .34, metal=.55); VC = mat('paint', rough=.35, coat=.4); CAR = mat('caramel', (232, 134, 30), .2, sss=.3, coat=.7); WHITE = mat('white', (255, 252, 246), .4, coat=.3)
TABLE = mat('table', (255, 164, 34), .6); mesh('table', [(-60, -40, 0), (60, -40, 0), (60, 80, 0), (-60, 80, 0)], [(0, 1, 2, 3)], TABLE, 'TABLE')
# ---------------------------------------------------------------- chocolate
def piece(ax, ay, m, g):
    """one square of a bar: straight sides, a bevel, a raised top; ax, ay = half sizes"""
    prof = [(.0, .02), (.012, .004), (.03, .0), (.17, .0), (.185, .004), (.195, .014), (.20, .03), (.33, .098), (.37, .118), (.39, .134), (.40, .16), (.402, .2)]; n = 112; th = np.arange(n) * math.tau / n; c, s = np.cos(th), np.sin(th); v = []
    for z, q in prof:
        q *= min(1, .30 + .70 * (min(ax, ay) - .242) / .243 + .42 * (min(ax, ay) < .4))
        a, b = ax - q * 1.0, ay - q * 1.0; r = .075 if z < .19 else .06; hx, hy = a - r, b - r; sx, sy = np.sign(c + 1e-9), np.sign(s + 1e-9); qd = (th % (math.pi / 2)); px = sx * hx + r * c; py = sy * hy + r * s; v += list(np.stack([px, py, np.full(n, z)], 1))
    K = len(prof); f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(K - 1) for j in range(n)] + [tuple(range(n))[::-1], tuple((K - 1) * n + j for j in range(n))]; return mesh('piece', v, f, m, g)
def copies(o, n, g): return [o] + [reg(bpy.data.objects.new('p', o.data), g) for _ in range(n - 1)]
BR = copies(piece(.485, .485, CHOC, 'CH'), 30, 'CH'); PK = copies(piece(.485, .485, PINK, 'CH'), 5, 'CH'); HF = copies(piece(.485, .242, PINK, 'CH'), 8, 'CH')
def lay(objs, poses):
    """poses: (x, y, z, turn, squash) or None"""
    for i, o in enumerate(objs):
        p = poses[i] if i < len(poses) else None; o.hide_render = p is None
        if p is None: continue
        x, y, z, tw, q = (tuple(p) + (0, 0, 0))[:5]; tilt = p[5] if len(p) > 5 else (0, 0); o.location = (float(x), float(y), float(max(z, 0))); o.rotation_euler = (tilt[0], tilt[1], tw); o.scale = (1 + q * .5, 1 + q * .5, 1 - q)
def fall(t, t0, h=5., d=.34):
    """height and squash of something dropped to land at t0"""
    if t < t0 - d: return None
    if t < t0: u = (t0 - t) / d; return h * (1 - (1 - u) ** 2), 0
    s = t - t0; return .32 * abs(math.sin(s * 11)) * math.exp(-s * 7) * (s > .08), .28 * math.exp(-s * 13) * math.cos(s * 26)
def hop(t, t0, h=.45, d=.36): u = (t - t0) / d; return h * 4 * u * (1 - u) if 0 < u < 1 else 0
def squash(t, t0): s = t - t0; return .2 * math.exp(-s * 12) * math.cos(s * 24) if s > 0 else 0
def grid(n, cx=0., cy=0.): return [(cx + (i % n) - (n - 1) / 2, cy + (i // n) - (n - 1) / 2) for i in range(n * n)]
def fly(p, q, t, t0, d=.4, h=1.2, tw0=0., tw1=0.):
    u = k(t, t0, t0 + d); return (mix(p[0], q[0], u), mix(p[1], q[1], u), h * 4 * u * (1 - u), mix(tw0, tw1, u), squash(t, t0 + d))
CR = hair_ = None
rc = np.random.default_rng(3); NC = 70; CO = bpy.data.hair_curves.new('crumbs'); CO.add_curves([3] * NC); CO.attributes.new('radius', 'FLOAT', 'POINT'); CO.points.foreach_set('position', np.zeros(NC * 9, np.float32)); CO.attributes['radius'].data.foreach_set('value', np.zeros(NC * 3, np.float32)); CO.materials.append(CHOC); CRB = reg(bpy.data.objects.new('crumbs', CO), 'CRB'); SC.cycles_curves.shape = 'THICK'
cv, ca, cs = np.stack([rc.normal(0, 2.0, NC), rc.normal(0, 1.6, NC), rc.uniform(1.6, 4.4, NC)], 1), rc.uniform(0, 6.28, NC), rc.uniform(.02, .06, NC); cp = rc.uniform(-.5, .5, (NC, 2))
def crumbs(t, t0, at, wide=(1, .3), m=CHOC, size=1.):
    s = max(0, t - t0); p = np.stack([at[0] + cp[:, 0] * 2 * wide[0], at[1] + cp[:, 1] * 2 * wide[1], np.full(NC, at[2])], 1); land = (cv[:, 2] + np.sqrt(cv[:, 2] ** 2 + 2 * 12 * at[2])) / 12; q = np.minimum(s, land); p = p + cv * q[:, None]; p[:, 2] = np.maximum(.03, p[:, 2] - 6 * q * q); d = np.stack([np.cos(ca), np.sin(ca), 0 * ca], 1) * cs[:, None] * .7
    CO.points.foreach_set('position', (p[:, None] + np.array([-1, 0, 1])[None, :, None] * d[:, None]).astype(np.float32).ravel()); CO.attributes['radius'].data.foreach_set('value', ((cs * size * (s > 0))[:, None] * np.array([.7, 1, .7])).astype(np.float32).ravel()); CO.materials[0] = m; CO.update_tag()
# ---------------------------------------------------------------- numbers, signs, measuring
def digits(s, size, m, g, parent=None, depth=.16):
    cu = bpy.data.curves.new('d', 'FONT'); cu.body = s; cu.font = DIG; cu.size = size; cu.extrude = depth * size / 2; cu.bevel_depth = .02 * size; cu.bevel_resolution = 3; cu.resolution_u = 12; cu.align_x = 'LEFT'; o = bpy.data.objects.new('d', cu); COL.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    me.materials.clear(); me.materials.append(m); xs = [v.co.x for v in me.vertices]; x0, x1 = min(xs), max(xs)
    for v in me.vertices: v.co.x -= x0
    q = reg(bpy.data.objects.new('digits', me), g, parent); q['w'] = x1 - x0; return q
def radical(w, h, r, m, g, parent):
    """a root sign over a number w wide and h high, drawn in the xy plane"""
    P = [(-.62 * h, .42 * h), (-.46 * h, .50 * h), (-.27 * h, -.06 * h), (.02 * h, 1.17 * h), (w + .14 * h, 1.17 * h), (w + .14 * h, 1.02 * h)]; Q = []
    for a, b in zip(P, P[1:]): Q += [(mix(a[0], b[0], u), mix(a[1], b[1], u), 0) for u in np.linspace(0, 1, 14)[:-1]]
    Q.append((*P[-1], 0)); Q = np.array(Q); ker = np.array([1, 2, 3, 2, 1]) / 9; Q[2:-2] = np.stack([np.convolve(Q[:, i], ker, 'valid') for i in range(3)], 1); return tubes('root', [Q], r, m, g, parent, n=18)
def sign(name, num, rest, size=1.25):
    """a standing sign: root(num) rest; the empty at its middle scales it in"""
    e = empty(name); h = size * .70; a = digits(num, size, TEAL, name, e); wn = a['w']; ap = rest[0] == '~'; b = digits(rest[1:] if ap else rest, size, TEAL, name, e); aw = .62 * size if ap else 0; gap = .20 * size; x0 = .62 * h; tot = x0 + wn + .16 * h + gap + aw + b['w']; ox = -tot / 2; a.location = (ox + x0, 0, 0); b.location = (ox + x0 + wn + .16 * h + gap + aw, 0, 0); ap and tubes('approx', [[(ox + x0 + wn + .16 * h + gap + u * .46 * size, (.23 + dy + .055 * math.sin(u * 6.28)) * size, 0) for u in np.linspace(0, 1, 24)] for dy in (0, .22)], .062 * size, TEAL, name, e, n=16); r = radical(wn, h, .075 * size, TEAL, name, e); r.location = (ox + x0, 0, 0); return e
def pop(t, t0): s = t - t0; return 0.001 if s <= 0 else 1 - math.exp(-s * 13) * math.cos(s * 17)
def stand(e, t, t0, at, lean=.95, s=1.): q = pop(t, t0) * s; e.location = at; e.rotation_euler = (lean, 0, .03 * math.sin(t * 2.2)); e.scale = (q,) * 3
SG = {n: sign('S' + n, n, r) for n, r in (('9', '=3'), ('16', '=4'), ('20', '~4.5'), ('30', '=?'))}; SQ = sign('SQ20', '20', '=?')
ND = {}
for n in ('3', '4', '4.5', '?'): e = empty('N' + n); d = digits(n, 1.05, TEAL, 'N' + n, e); d.location = (-d['w'] / 2, 0, 0); ND[n] = e
BRK = mesh('bracket', np.zeros((4 * 14, 3)), [(4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j) for i in range(13) for j in range(4)] + [(3, 2, 1, 0), (52, 53, 54, 55)], GOLD, 'BRK', smooth=False)
def bracket(x0, x1, y, q=1.):
    """a gold ruler edge along the side, with a tick at both ends, growing from the left"""
    x1 = mix(x0, x1, q); w = .055; P = [(x0, y + .26), (x0, y + .13), (x0, y)] + [(mix(x0, x1, u), y) for u in np.linspace(0, 1, 8)] + [(x1, y), (x1, y + .13), (x1, y + .26)]; v = []
    for i, (x, yy) in enumerate(P):
        a = (w, 0) if i < 2 else (w, w) if i < 4 else (0, w) if i < 10 else (-w, w) if i < 12 else (-w, 0); v += [(x - a[0], yy - a[1], .02), (x + a[0], yy + a[1], .02), (x + a[0], yy + a[1], .13), (x - a[0], yy - a[1], .13)]
    BRK.data.vertices.foreach_set('co', np.array(v, np.float32).ravel()); BRK.data.update()
# the tape measure
TN = 161; tx = np.linspace(0, 1, TN); tapec = np.array([lin((34, 40, 52)) if (i % 10 < 2) else lin((255, 250, 236)) for i in range(TN)]); TAPE = mesh('tape', np.zeros((TN * 2, 3)), [(i, i + 1, TN + i + 1, TN + i) for i in range(TN - 1)], VC, 'TAPE', np.r_[np.array([lin((255, 250, 236))] * TN), tapec]); CASE = empty('TAPE'); rbox('case', (.95, .62, .86), .2, VC, 'TAPE', CASE, lambda p: np.broadcast_to(lin((232, 74, 66)), p.shape), n=24); dsc = lathe('disc', [0, .03, .05], lambda th, z: .27 if z < .04 else .24, lambda th, z, r: lin((255, 250, 240)), VC, 'TAPE', CASE, 48); dsc.rotation_euler = (math.pi / 2, 0, 0); dsc.location = (0, -.30, 0)
def tape(x0, x, y):
    X = x0 + tx * 4.0; X = np.minimum(X, x); v = np.r_[np.stack([X, np.full(TN, y - .20), np.full(TN, .05)], 1), np.stack([X, np.full(TN, y + .20), np.full(TN, .05)], 1)]; TAPE.data.vertices.foreach_set('co', v.astype(np.float32).ravel()); TAPE.data.update(); CASE.location = (x + .47, y, .43); CASE.rotation_euler = (0, .06 * math.sin(x * 9), 0)
# knife
KN = empty('KN'); xs = np.linspace(-2.45, 2.2, 40); prof = lambda x: .82 - .68 * clamp((-1.2 - x) / 1.25) ** 2.2; v = []; f = []
for x in xs: h = prof(x); v += [(x, 0, 0), (x, .012, .1), (x, .045, h), (x, -.045, h), (x, -.012, .1)]
f = [(5 * i + j, 5 * i + 5 + j, 5 * i + 5 + (j + 1) % 5, 5 * i + (j + 1) % 5) for i in range(39) for j in range(5)] + [(0, 1, 2, 3, 4), tuple(195 + j for j in range(5))[::-1]]; mesh('blade', v, f, STEEL, 'KN', None, KN, False); hd = rbox('handle', (2.6, .34, .62), .15, VC, 'KN', KN, lambda p: np.broadcast_to(lin((18, 96, 112)), p.shape)); hd.location = (3.35, 0, .52)
# calculator, cards, the big root sign of the opening
CA = empty('CA'); rbox('body', (1.9, 2.8, .4), .16, VC, 'CA', CA, lambda p: np.broadcast_to(lin((52, 62, 84)), p.shape)); sc_ = rbox('screen', (1.5, .62, .1), .05, VC, 'CA', CA, lambda p: np.broadcast_to(lin((176, 222, 190)), p.shape)); sc_.location = (0, .9, .19)
for i in range(16): b = rbox('key', (.32, .32, .16), .06, VC, 'CA', CA, lambda p, i=i: np.broadcast_to(lin((250, 120, 70) if i % 4 == 3 else (240, 242, 246)), p.shape), n=10); b.location = (-.57 + (i % 4) * .38, .25 - (i // 4) * .42, .22)
cd = digits('8.888', .5, TEAL, 'CA', CA, .05); cd.location = (-cd['w'] / 2, .74, .25)
CDS = []
for i in range(7): e = empty('CD'); rbox('card', (1.5, 2.0, .035), .016, VC, 'CD', e, lambda p: np.broadcast_to(lin((255, 253, 247)), p.shape), n=6); d = digits(('7x8', '9x6', '12x4', '5x7', '8x8', '3x9', '6x7')[i], .5, TEAL, 'CD', e, .03); d.location = (-d['w'] / 2, -.15, .02); CDS.append(e)
BIG = empty('BIG'); r_ = radical(1.7, 2.6, .21, TEAL, 'BIG', BIG); bx = digits('x', 2.2, TEAL, 'BIG', BIG, .14); bx.location = (.28, .15, 0)
# ---------------------------------------------------------------- the scenes. Grid of n: centre (0, CY)
CY = .55; YF = lambda n: CY - n / 2 - .42
def cam(t, keys, up=0):
    """up: pixels the picture is lifted (and drawn 6% smaller), so that nothing sits behind the captions at 1405"""
    glide(t, keys); CAM.data.dof.aperture_fstop = 5.6; CAM.data.shift_y = -up / 1920
    if up: CAM.data.lens *= .94
def hidech():
    for o in BR + PK + HF: o.hide_render = True
def s_open(t):
    show('TABLE', 'BIG', 'CH', 'CRB'); hidech(); hit = Wd(0, 'קובייה') + .06; sw = .10 * math.sin(t * 5); q = 1 if t < hit else max(.05, 1 - .95 * k(t, hit - .02, hit + .07)); up = pop(t + .5, 0); BIG.location = (-.35, .4, .22 + .12 * abs(math.sin(t * 5))); BIG.rotation_euler = (math.pi / 2, 0, sw * .6); BIG.scale = (1 + (1 - q) * .35, q, 1 + (1 - q) * 1.2)
    if q < .9: BIG.location.z = .12
    f = fall(t, hit, 9, .42); o = BR[0]; o.hide_render = f is None
    if f: o.location = (0, .4, f[0] + .12); o.rotation_euler = (0, 0, .3 + .5 * max(0, hit - t)); o.scale = (3.1 * (1 + f[1] * .4),) * 2 + (3.6 * (1 - f[1] * .8),)
    crumbs(t, hit, (0, -.6, .3), (1.6, 1), TEAL, 1.3); sh = .10 * math.exp(-max(0, t - hit) * 8) * math.sin(t * 90) * (t > hit); cam(t, [(0, (-1.4, -13.2, 4.4), (0, 0, 1.45), 36), (hit, (.2, -12.6, 5.2), (0, 0, 1.2), 36), (L[1], (.7, -11.0, 6.0), (0, .2, .7), 36)]); CAM.location.z += sh
ARR = Wd(1, 'ותסדרו') - .02; heap9 = [(-1.7, 1.9, .5), (.2, 2.2, -.3), (1.8, 1.6, .9), (-2.0, .2, 1.1), (-.3, .6, .2), (1.4, .1, -.6), (-1.3, -1.3, -.4), (.5, -1.1, .8), (1.9, -1.4, .3)]
def s_nine(t):
    show('TABLE', 'CH'); hidech(); g = grid(3, 0, CY); P = []
    for i in range(9):
        t0 = L[1] + .12 + i * .115; f = fall(t, t0, 7); h = heap9[i]
        if t < ARR + i * .075: P.append(None if f is None else (h[0], h[1], f[0], h[2], f[1]))
        else: P.append(fly(h, g[i], t, ARR + i * .075, .38, 1.1, h[2], 0))
    lay(BR, P); lay(PK, []); lay(HF, []); cam(t, [(L[1] - .08, (0, -9.6, 11.2), (0, .1, 0), 34), (L[2], (0, -9.2, 10.6), (0, .1, 0), 34)])
C2 = L[2] - .08; three = Wd(2, 'שלוש')
def s_three(t):
    show('TABLE', 'CH', 'BRK', 'N3', 'S9'); hidech(); g = grid(3, 0, CY); lay(BR, [(x, y, hop(t, three - .30 + i * .16, .5, .34) if i < 3 else 0, 0, squash(t, three + .04 + i * .16) * .7 if i < 3 else 0) for i, (x, y) in enumerate(g)]); q = k(t, three - .15, three + .3); bracket(-1.5, 1.5, YF(3), q); BRK.hide_render = q <= 0; stand(ND['3'], t, three + .12, (0, YF(3) - .86, .12), .75, .64); stand(SG['9'], t, Wd(2, 'זה') + .02, (0, CY + 2.35, .15), 1.0, 1.15); cam(t, [(C2, (-1.6, -8.4, 8.2), (0, .0, 0), 34), (three, (-.8, -8.8, 9.2), (0, .25, .1), 34), (L[3], (.3, -9.4, 9.8), (0, .55, .3), 34)], 60)
C3 = L[3] - .1; four = Wd(3, 'ארבע')
def s_four(t):
    show('TABLE', 'CH', 'BRK', 'N4', 'S16'); hidech(); g3, g4 = grid(3, 0, CY), grid(4, 0, CY); P = []; new = [i for i in range(16) if i % 4 == 3 or i // 4 == 3]; old = [i for i in range(16) if i not in new]; u = k(t, C3, C3 + .35)
    for j, i in enumerate(old): P.append((mix(g3[j][0], g4[i][0], u), mix(g3[j][1], g4[i][1], u), hop(t, four - .34 + i * .13, .5, .34) if i < 4 else 0, 0, 0))
    for j, i in enumerate(new): f = fall(t, L[3] + .30 + j * .13, 7); P.append(None if f is None else (*g4[i], f[0] + (hop(t, four - .34 + i * .13, .5, .34) if i < 4 else 0), 0, f[1]))
    lay(BR, P); q = k(t, four - .2, four + .3); bracket(-2, 2, YF(4), q); BRK.hide_render = q <= 0; stand(ND['4'], t, four + .1, (0, YF(4) - .90, .12), .75, .70); stand(SG['16'], t, Wd(3, 'זה') + .02, (0, CY + 2.95, .15), 1.0, 1.3); cam(t, [(C3, (0, -10.4, 11.2), (0, .35, 0), 34), (four, (.9, -11.0, 11.6), (0, .45, .1), 34), (L[4], (-.5, -11.6, 11.9), (0, .8, .3), 34)], 112)
C4 = L[4] - .15; how = Wd(4, 'כמה')
def s_ask(t):
    show('TABLE', 'CH', 'TAPE', 'N?'); hidech(); lay(BR, [(x, y, .10 * max(0, math.sin(t * 4 - i % 4 * .6 - i // 4 * .4)) * (t < how), 0, 0) for i, (x, y) in enumerate(grid(4, 0, CY))]); u = k(t, how, Wd(4, 'של') + .1); tape(-2.0, mix(-2.0, 2.0, u), YF(4) - .02); stand(ND['?'], t, Wd(4, 'הצד') - .05, (0, YF(4) - 1.12, .12), .85, .95); cam(t, [(C4, (-4.2, -11.8, 7.7), (-.15, .1, .2), 34), (how, (-3.4, -11.6, 7.6), (.1, -.2, .1), 34), (L[5], (1.8, -11.2, 9.4), (.2, -.2, .1), 34)], 60)
C5 = L[5] - .15
rr_ = np.random.default_rng(12); PILE = [(-1.5 + (i % 5) * .78 + rr_.uniform(-.06, .06), -.7 + (i // 5) * .98, rr_.uniform(-.5, .5)) for i in range(20)]
def s_twenty(t):
    show('TABLE', 'CH', 'SQ20'); hidech(); P, Q = [], []
    for i in range(20):
        x, y = -2.1 + (i % 5) * 1.05, -1.3 + (i // 5) * 1.05; f = fall(t, C5 + .15 + ((i * 7) % 20) * .028, 6, .3); p = None if f is None else (x, y, f[0], 0, f[1]); (Q if i % 5 == 4 else P).append(p)
    lay(BR, P); lay(PK, Q); stand(SQ, t, Wd(5, 'עשרים') - .05, (0, CY + 2.75, .15), 1.0, 1.3); cam(t, [(C5, (0, -11.2, 11.6), (0, .6, .2), 34), (L[6], (0, -10.7, 11.2), (0, .65, .25), 34)])
C6 = L[6] - .15; left = Wd(6, 'נשארו'); ROW = lambda i: (-1.545 + i * 1.03, YF(4) - .72)
def s_near(t):
    show('TABLE', 'CH', 'BRK', 'N4'); hidech(); g = grid(4, 0, CY); a = [(-2.1 + (i % 5) * 1.05, -1.3 + (i // 5) * 1.05) for i in range(20)]; br = [p for i, p in enumerate(a) if i % 5 != 4]; pk = [p for i, p in enumerate(a) if i % 5 == 4]; t1 = L[6] + .25
    lay(BR, [fly(br[i], g[i], t, t1 + (i % 4) * .05, .4, .35) for i in range(16)]); t2 = left - .1; lay(PK, [((lambda p: (p[0], p[1], p[2] + hop(t, Wd(6, 'ארבע קוביות'[:4], 0) * 0 + left + .72 + i * .11, .45, .3), p[3], p[4]))(fly((pk[i][0] + .22 * k(t, t1, t1 + .4), pk[i][1]), ROW(i), t, t2 + i * .08, .45, 1.3))) for i in range(4)])
    f4 = Wd(6, 'ארבע'); off = k(t, left - .22, left - .02); bracket(-2, 2, YF(4), k(t, f4 - .1, f4 + .3) * (1 - off)); BRK.hide_render = not f4 - .1 < t < left - .03; stand(ND['4'], t, f4 + .05, (0, YF(4) - .90, .12), .75, max(.001, .70 * (1 - off))); cam(t, [(C6, (0, -11.2, 11.6), (.12, .4, 0), 34), (left, (.4, -11.9, 12.0), (.32, .15, 0), 34), (L[7] - .15, (-.6, -10.6, 10.2), (0, -.5, 0), 34)], 85)
C7 = L[7] - .12; CHOP = Wd(7, 'אותן') + .02; STK = Wd(7, 'ומדביקים') + .02
TOP = [(-1.5 + i, CY + 2.25, 0.) for i in range(4)]; RGT = [(2.25, CY - 1.5 + i, math.pi / 2) for i in range(4)]
def strips(t):
    """the eight halves: apart after the cut, then four to the back side and four to the right side"""
    P = []
    for j in range(8):
        i, s = j % 4, (1 if j >= 4 else -1); x, y = ROW(i); o = .25 + .10 * k(t, CHOP, CHOP + .2); p = (x, y + s * o); q = TOP[i] if s > 0 else RGT[i]; P.append(fly(p, q, t, STK + (0 if s > 0 else .42) + i * .07, .46, 1.5, 0, q[2]))
    return P
def s_cut(t):
    show('TABLE', 'CH', 'KN', 'CRB'); hidech(); lay(BR, [(x, y, 0, 0, 0) for x, y in grid(4, 0, CY)]); y = ROW(0)[1]
    if t < CHOP: lay(PK, [(*ROW(i), 0, 0, 0) for i in range(4)])
    else: lay(HF, strips(t))
    dn = clamp((t - C7) / (CHOP - C7)); z = mix(2.6, 1.7, S01(dn * 1.6)) if dn < .62 else mix(1.7, 0, ((dn - .62) / .38) ** 2); up = k(t, CHOP + .16, CHOP + .62); KN.location = (.05 + 9 * up ** 2, y, (z if t < CHOP else 0) + 3.4 * up); KN.rotation_euler = (0, .05 * (1 - dn) - .25 * up, 0); crumbs(t, CHOP, (0, y, .25), (2, .15), PINK, .8); sh = .06 * math.exp(-max(0, t - CHOP) * 10) * math.sin(t * 90) * (t > CHOP); cam(t, [(C7, (-2.6, -12.2, 8.6), (.25, -1.3, .5), 34), (CHOP + .2, (-2.2, -11.8, 8.6), (.2, -1.35, .3), 34), (STK, (-.6, -11.4, 10.4), (.15, -.4, 0), 34), (L[8] - .1, (0, -10.9, 11.6), (.2, .35, 0), 34)], 60); CAM.location.z += sh
C8 = L[8] - .12; abt = Wd(8, 'בערך'); nw = Wd(8, 'ארבע')
GAP = tubes('gap', [[(2.0, CY + 2.0, .05), (2.5, CY + 2.0, .05), (2.5, CY + 2.5, .05), (2.0, CY + 2.5, .05), (2.0, CY + 2.0, .05)]], .035, GOLD, 'GAP', n=10)
def s_half(t):
    show('TABLE', 'CH', 'BRK', 'N4.5', 'S20', 'GAP'); hidech(); w = L[8]; lay(BR, [(x, y, 0, 0, 0) for x, y in grid(4, 0, CY)]); hp = [hop(t, Wd(8, 'גדל') + i * .05, .3, .34) for i in range(4)]; lay(HF, [(x, y, hp[i], a, 0) for i, (x, y, a) in enumerate(TOP)] + [(x, y, hp[i], a, 0) for i, (x, y, a) in enumerate(RGT)]); q = k(t, Wd(8, 'גדל') - .1, Wd(8, 'בחצי') + .3); bracket(-2, mix(2, 2.5, q), YF(4)); BRK.hide_render = False
    gp = .5 + .5 * math.sin((t - abt) * 12); GAP.hide_render = t < abt; GAP.location = (0, 0, .1 * gp); stand(ND['4.5'], t, Wd(8, 'בחצי') + .1, (.25, YF(4) - .90, .12), .75, .70); stand(SG['20'], t, nw - .02, (.15, CY + 3.35, .15), 1.0, 1.08); cam(t, [(C8, (0, -10.4, 11.2), (.2, .35, 0), 34), (Wd(8, 'אז'), (.9, -10.9, 11.4), (.2, .45, .1), 34), (L[9] - .15, (-.3, -11.9, 12.2), (.2, .85, .3), 34)], 112)
C9 = L[9] - .15
def s_free(t):
    show('TABLE', 'CH', 'CA', 'CD'); hidech(); h1 = Wd(9, 'מחשבון') + .34; h2 = Wd(9, 'לשנן') + .26; bx_ = lambda h: math.exp(-((t - h) * 7) ** 2); o = BR[0]; o.hide_render = False; o.location = (0, -.4, .02 + .30 * abs(math.sin(t * 5)) * (1 - max(bx_(h1), bx_(h2)))); lean = .45 * bx_(h1) - .45 * bx_(h2); o.rotation_euler = (0, lean, -.2 * bx_(h1) + .2 * bx_(h2)); o.scale = (2.0,) * 3; o.location.x = .75 * bx_(h1) - .75 * bx_(h2)
    a = k(t, C9, C9 + .3); s = max(0, t - h1); CA.location = (mix(5, 1.85, a) + 9 * s, .3 + 3 * s, 1.35 + 4.5 * s - 4 * s * s); CA.rotation_euler = (1.15 + 5 * s, .15 + 7 * s, -.12 + 3 * s); CA.scale = (.95,) * 3
    a2 = k(t, h1 + .2, h1 + .5); s = max(0, t - h2)
    for i, e in enumerate(CDS): e.location = (mix(-5, -1.8, a2) - (6 + i * 1.3) * s + .02 * i, .4 - .085 * i + (i - 3) * 1.1 * s, 1.2 + .035 * i + (2.5 + (i * 37 % 7) * .7) * s - 3.4 * s * s); e.rotation_euler = (1.15 + (i - 3) * 3 * s, (i * 53 % 7 - 3) * 2.4 * s, .12 + .05 * (i - 3) - 2.5 * s); e.scale = (.92,) * 3
    cam(t, [(C9, (0, -14.2, 6.0), (0, 0, .9), 34), (L[10], (0, -13.6, 5.8), (0, 0, .9), 34)])
C10 = L[10] - .15
def s_end(t):
    show('TABLE', 'CH', 'S30'); hidech(); g = grid(5, 0, CY + .1); w = lambda i, j: .28 * max(0, math.sin(t * 6.5 - (i + j) * .55)); P = []
    for i in range(25): f = fall(t, C10 + .08 + ((i * 7) % 25) * .022, 6, .28); P.append(None if f is None else (*g[i], f[0] + w(i % 5, i // 5) * k(t, C10 + 1., C10 + 1.4), 0, f[1]))
    lay(BR, P); Q = []
    for i in range(5): f = fall(t, C10 + .75 + i * .07, 6, .28); Q.append(None if f is None else (-2.04 + 1.02 * i, CY - 3.25, f[0] + w(i, 0) * k(t, C10 + 1.2, C10 + 1.6), 0, f[1]))
    lay(PK, Q); stand(SG['30'], t, Wd(10, 'תנסו') - .1, (0, CY + 3.5, .15), 1.0, 1.45); cam(t, [(C10, (0, -13.4, 13.8), (0, .35, .2), 34), (END, (0, -12.8, 13.2), (0, .45, .25), 34)], 95)
if __name__ == '__main__': run([(0, s_open), (L[1] - .08, s_nine), (C2, s_three), (C3, s_four), (C4, s_ask), (C5, s_twenty), (C6, s_near), (C7, s_cut), (C8, s_half), (C9, s_free), (C10, s_end)])
