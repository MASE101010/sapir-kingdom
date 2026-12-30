"""The elephant of 9011 (front is -y, feet on z=0): one skin from the forehead to the soles, a trunk that goes where it is told, ears that lag behind the head, legs that stand on the ground.
kind 'adult' is about 2.7 tall, 'calf' about 1.15: the same bones, other proportions (big head, big eyes, short legs)."""
import math
import numpy as np
import bpy
from mathutils import Vector as V, Matrix, Euler
import rig, skin, nature
from rig import M, ball, empty, dome, mats, add, lin
from donkey import eye, set_eye, blink
NT = 13
P_ = dict(adult=dict(b=1.0, leg=1.10, lr=1.0, hd=1.0, hz=1.92, hy=-1.18, tl=1.42, tr=.205, eye=.115, ear=1.0), calf=dict(b=.44, leg=.42, lr=.50, hd=.62, hz=.84, hy=-.58, tl=.60, tr=.105, eye=.098, ear=.56))
def plan(k):
    q = P_[k]; b, lg, hd, hz, hy = q['b'], q['leg'], q['hd'], q['hz'], q['hy']; bz = lg + .24 * b; H = V((0, hy, hz)); B = {'hips': (None, (0, .46 * b, bz)), 'chest': ('hips', (0, -.05 * b, bz + .06 * b)), 'neck': ('chest', (0, -.52 * b, bz + .22 * b)), 'head': ('neck', (0, hy + .30 * hd, hz - .06 * hd))}; S = []
    S += [('hips', (0, .42 * b, bz), (0, .30 * b, bz + .02 * b), .60 * b, .62 * b, .10 * b, (1.0, 1.05, 1.0)), ('chest', (0, -.05 * b, bz + .02 * b), (0, -.34 * b, bz + .06 * b), .62 * b, .58 * b, .16 * b, (1.0, 1, 1.02)), ('neck', (0, -.55 * b, bz + .20 * b), (0, hy + .36 * hd, hz - .10 * hd), .46 * b, .36 * hd, .22 * b, (1, 1, 1))]
    S += [('head', H + V((0, .04, .02)) * hd, H + V((0, -.02, -.02)) * hd, .47 * hd, .45 * hd, .14 * hd, (1, .98, 1)), ('head', H + V((-.13, -.10, .24)) * hd, H + V((.13, -.10, .24)) * hd, .27 * hd, .27 * hd, .12 * hd, (1, 1, 1))]
    S += [('head', H + V((s * .23, -.20, -.22)) * hd, H + V((s * .15, -.30, -.26)) * hd, .23 * hd, .18 * hd, .12 * hd, (1, 1, 1)) for s in (-1, 1)]
    t0 = H + V((0, -.34, -.10)) * hd; L = q['tl']; pts = [t0]; 
    for i in range(1, NT + 1): u = i / NT; a = .95 * math.exp(-u * 3.4) + .06; pts.append(pts[-1] + V((0, -math.sin(a), -math.cos(a))) * (L / NT))
    r = lambda u: q['tr'] * (1 - .66 * u ** .75) * (1 if u < .97 else 1.10)
    for i in range(NT): B['t%d' % i] = ('head' if i == 0 else 't%d' % (i - 1), tuple(pts[i])); S.append(('t%d' % i, tuple(pts[i]), tuple(pts[i + 1]), r(i / NT), r((i + 1) / NT), (.16 if i == 0 else .05) * hd, (1, 1, 1)))
    B['jaw'] = ('head', tuple(H + V((0, -.06, -.30)) * hd))
    lr = q['lr']; legs = {}
    for n, x, y, pa in (('fl', -.33, -.36, 'chest'), ('fr', .33, -.36, 'chest'), ('hl', -.33, .50, 'hips'), ('hr', .33, .50, 'hips')):
        x *= b; y *= b; hz_ = lg + .02 * b; kz = lg * .53; B[n + 'u'] = (pa, (x, y, hz_)); B[n + 'd'] = (n + 'u', (x, y, kz)); B[n + 'f'] = (n + 'd', (x, y, lg * .13)); legs[n] = (hz_ - kz, kz - lg * .13)
        S += [(n + 'u', (x, y, hz_ + .10 * b), (x, y, kz), .30 * lr if n[0] == 'h' else .27 * lr, .205 * lr, .14 * b, (1, 1.05, 1)), (n + 'd', (x, y, kz), (x, y, lg * .16), .205 * lr, .20 * lr, .05 * b, (1, 1, 1)), (n + 'f', (x, y - .015 * lr, lg * .10), (x, y - .03 * lr, .10 * lr), .205 * lr, .228 * lr, .05 * b, (1, 1.06, 1))]
    B['tail'] = ('hips', (0, .46 * b + .56 * b, bz + .22 * b)); S = [(s[0], tuple(s[1]), tuple(s[2]), *s[3:]) for s in S]; return q, B, S, legs, H, pts
def hide_mat(name, main, dark, pink):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; K = nt.links; N = nt.nodes; b = N['Principled BSDF']; b.inputs['Roughness'].default_value = .72; b.inputs['Subsurface Weight'].default_value = .10; b.inputs['Subsurface Radius'].default_value = (.2, .1, .08); b.inputs['Subsurface Scale'].default_value = .08; b.inputs['Sheen Weight'].default_value = .25
    a = N.new('ShaderNodeAttribute'); a.attribute_name = 'Col'; re = N.new('ShaderNodeAttribute'); re.attribute_name = 'rest'; K.new(a.outputs['Color'], b.inputs['Base Color']); prev = None
    for sc, st, st_, ds in ((1.0, (7, 7, 24), .38, .014), (1.0, (3, 3, 9), .35, .02), (1.0, (42, 42, 42), .25, .004)):            # folds across the limbs, and the grain of the skin
        mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = st; K.new(re.outputs['Vector'], mp.inputs[0]); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = 3; n.inputs['Distortion'].default_value = .6; K.new(mp.outputs[0], n.inputs['Vector']); bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = st_; bp.inputs['Distance'].default_value = ds; K.new(n.outputs['Fac'], bp.inputs['Height'])
        if prev: K.new(prev.outputs[0], bp.inputs['Normal'])
        prev = bp
    K.new(prev.outputs[0], b.inputs['Normal']); return m
def make_elephant(name='el', kind='adult', main=(128, 146, 182), dark=(82, 94, 130), pink=(238, 160, 164), force=False):
    q, B, S, legs, H, pts = plan(kind); hd = q['hd']; m = mats(); z = skin.build('elephant_' + kind, S, B, .034 if kind == 'adult' else .017, floor=0., reach=.16 * q['b'], force=force); P = z['P']; cav = z['cav'][:, None]
    c = dict(q=q, B=B, legs=legs, kind=kind, H=H); col = lambda x: np.array(lin(x)); C = np.tile(col(main), (len(P), 1)); C = C * (1 - np.clip(cav, 0, 1) * .55) + col(dark) * np.clip(cav, 0, 1) * .55; low = np.clip(1 - P[:, 2] / (.35 * q['leg']), 0, 1)[:, None]; C = C * (1 - .35 * low) + col(dark) * .35 * low
    tip = np.clip(((pts[-1].z + .16 * q['tl']) - P[:, 2]) / (.16 * q['tl']), 0, 1) * (P[:, 1] < H.y - .3 * hd); C = C * (1 - .45 * tip[:, None]) + col(pink) * .45 * tip[:, None]
    for s in (-1, 1): d_ = np.linalg.norm((P - np.array(H + V((s * .335, -.36, -.13)) * hd)) / (np.array((1, 1, .8)) * hd), axis=1); k_ = np.exp(-(d_ / .085) ** 2)[:, None] * .75; C = C * (1 - k_) + col((240, 130, 140)) * k_            # the blush is in the skin, not a disc on it
    def on(p, up=.4): d_ = ((P - np.array(p)) ** 2).sum(1); i_ = np.argsort(d_)[:6]; c_ = P[i_].mean(0); n_ = c_ - np.array(H); n_ /= np.linalg.norm(n_); return V(c_ + n_ * up * .011 * hd)
    HM = hide_mat(name + 'h', main, dark, pink); r = c['root'] = empty(); c['skin'] = sk = skin.Skin(name, z, B, HM, C, 1); add(sk.o, r); L = c['lid'] = M(name + 'l', tuple(int(v * .96) for v in main), .7, sss=.1); D = M(name + 'd', dark, .8); PK = M(name + 'p', pink, .75, sss=.35); NL = M(name + 'n', (236, 228, 214), .45, sss=.2)
    hb = V(B['head'][1]); h = c['head'] = empty((0, 0, 0), r); at = lambda p: H + V(p) * hd - hb
    IV = M(name + 'iv', (250, 242, 222), .3, sss=.2)
    for s in (-1, 1):                                                 # the corner of the smile, and (when grown) a small tusk
        rig.tube([tuple(on(H + V(p) * hd) - hb) for p in ((s * .13, -.52, -.36), (s * .19, -.50, -.36), (s * .25, -.46, -.34), (s * .30, -.42, -.30), (s * .335, -.38, -.245))], .010 * hd, D, h)
        if kind == 'adult': rig.tube([tuple(at(p)) for p in ((s * .19, -.34, -.33), (s * .21, -.50, -.44), (s * .215, -.62, -.47), (s * .21, -.72, -.44))], .036, IV, h); ball(at((s * .21, -.72, -.44)), .036, IV, h, seg=16)
    c['eyes'] = [eye(h, at((s * .225, -.375, .075)), q['eye'], L, s * .34, D) for s in (-1, 1)]
    jb = V(B['jaw'][1]); j = c['jaw'] = empty((0, 0, 0), r); ball(H + V((0, -.25, -.415)) * hd - jb, (.185 * hd, .235 * hd, .115 * hd), L, j, rot=(.12, 0, 0), seg=36); ball(H + V((0, -.27, -.355)) * hd - jb, (.155 * hd, .195 * hd, .085 * hd), m['MOUTH'], j, rot=(.12, 0, 0), seg=28); ball(H + V((0, -.32, -.315)) * hd - jb, (.085 * hd, .13 * hd, .055 * hd), m['TONGUE'], j, rot=(.12, 0, 0), seg=20)
    c['feet'] = {}
    for n in legs:
        f = V(B[n + 'f'][1]); e = c['feet'][n] = empty((0, 0, 0), r)
        for a in (-.62, -.21, .21, .62): R_ = .232 * q['lr']; ball((math.sin(a) * R_ * .97, -math.cos(a) * R_ * 1.03 - .03 * q['lr'], .075 * q['lr'] - f.z), (.052 * q['lr'], .026 * q['lr'], .06 * q['lr']), NL, e, rot=(0, 0, a), seg=16)
    c['ears'] = []; ek = q['ear']
    for s in (-1, 1):                                                 # an ear: a soft sheet on three joints, thick at its root and thin at its edge
        nu, nv = 18, 27; vs = []; uv = []; cl = []
        for i in range(nu):
            u = 1 - (1 - i / (nu - 1)) ** 1.9
            for k in range(nv):
                w = .5 - .5 * math.cos(math.pi * (k / (nv - 1))) * .55 - .5 * .45 * (1 - 2 * k / (nv - 1)); hh = (.30 + .50 * math.sin(math.pi * min(1, u * .66 + .08))) * math.sqrt(max(0, 1 - max(0, (u - .40) / .625) ** 2)) + .006; top, bot = .55 * hh + .10 * u, -.98 * hh + .10 * u; zz = top + (bot - top) * w; x = .80 * u - .07 * u ** 3 * (2 * w - 1) ** 2 - .10 * w ** 2 * u; y = .16 * u - .10 * math.sin(math.pi * u) + .035 * math.sin(w * 9 + u * 3) * u + .10 * (w - .3) ** 2; vs.append((s * x * ek, y * ek, zz * ek)); e_ = max(0, 1 - 2.2 * abs(u - .45)) * max(0, 1 - 2.2 * abs(w - .42)); cl.append(col(main) * (1 - e_) + col(pink) * e_)
        F = [(i * nv + k, (i + 1) * nv + k, (i + 1) * nv + k + 1, i * nv + k + 1) for i in range(nu - 1) for k in range(nv - 1)]; F = F if s > 0 else [f[::-1] for f in F]; vs = np.array(vs); g_ = vs.reshape(nu, nv, 3)
        for _ in range(26):                                            # the rim is rounded, then the inside follows it
            rim = np.concatenate([g_[:, 0], g_[-1, 1:-1], g_[::-1, -1]]); rim[4:-4] = .5 * rim[4:-4] + .25 * (rim[3:-5] + rim[5:-3]); g_[:, 0] = rim[:nu]; g_[-1, 1:-1] = rim[nu:nu + nv - 2]; g_[:, -1] = rim[nu + nv - 2:][::-1]; g_[1:-1, 1:-1] = .4 * g_[1:-1, 1:-1] + .15 * (g_[:-2, 1:-1] + g_[2:, 1:-1] + g_[1:-1, :-2] + g_[1:-1, 2:])
        EB = {'e0': (None, (0, 0, 0)), 'e1': ('e0', (s * .24 * ek, 0, 0)), 'e2': ('e1', (s * .50 * ek, 0, 0))}; X = np.abs(vs[:, 0]) / ek; W = np.stack([np.clip(1 - (X - .12) / .24, 0, 1), np.zeros(len(X)), np.clip((X - .38) / .24, 0, 1), np.zeros(len(X))], 1); W[:, 1] = 1 - W[:, 0] - W[:, 2]
        me_ = skin.Skin(name + 'ear', dict(P=vs.astype(np.float32), Q=np.array(F), J=np.tile(np.array([0, 1, 2, 2]), (len(vs), 1)), W=W), EB, HM, np.array(cl), 1); md = me_.o.modifiers.new('t', 'SOLIDIFY'); md.thickness = .055 * ek; md.offset = 0; e = empty(at((s * .40, .06, .13)), h); add(me_.o, e); c['ears'].append((e, me_, s))
    b = q['b']; tb = V(B['tail'][1]); from monkey import spline; c['tail'] = spline([tuple(tb + V((0, .05 + .05 * i, -.09 * i)) * b) for i in range(8)], [.05 * b - .004 * b * i for i in range(8)], L, r); c['tuft'] = ball((0, 0, 0), (.05 * b, .05 * b, .11 * b), D, r, seg=20)
    if kind == 'calf': from eagle import down; down(name + 'hair', h, tuple(at((0, -.05, .44))), (.10 * hd, .13 * hd, .08 * hd), dark, 300, .085, lambda d: d[:, 2] > .3, r=.0016)
    c['tears'] = [ball((0, 0, 0), 1, m['TEAR'], h, seg=14) for _ in (0, 1)]; return c
def trunk_curl(curl=0., side=0., lift=0., wave=0., t=0., hook=0.):
    """rotations of the trunk's joints. lift raises it from the root, curl rolls it forward and up along its length, hook only its end"""
    R = {}
    for i in range(NT): u = i / (NT - 1); R['t%d' % i] = (-(lift * max(0, 1 - u * 1.6) * .42 + curl * (.10 + .20 * u) + hook * max(0, u - .55) * .95) + wave * .05 * math.sin(t * 2.1 - u * 3.2) * (.3 + u), 0, side * .11 * (1 - .4 * u) + wave * .035 * math.sin(t * 1.4 - u * 2.6 + 1) * (.3 + u))
    return R
def pose_elephant(c, t, pos=(0, 0, 0), yaw=0, pitch=0, roll=0, bob=0, look=(0, 0), lid=.10, low=0, brow=0, sad=0, mouth=0, head=(0, 0, 0), neck=(0, 0, 0), trunk=None, reach=None, ears=(0, 0), feet=None, dist=0, walk=0, stride=None, sit=0, tear=0, ph=0, blinks=True, chest=(0, 0, 0), tail=(0, 0), ground=None):
    """head/neck: (turn, nod, tilt). reach: (world point, how much 0..1) for the tip of the trunk. feet: {leg: world point}; the others stand or walk (dist, walk). ears: (open, fold)
    ground(x, y): height of the ground, for every foot"""
    q = c['q']; b = q['b']; r = c['root']; r.location = pos; r.rotation_euler = (pitch, roll, yaw); mw = Matrix.LocRotScale(V(pos), Euler((pitch, roll, yaw)), None); inv = mw.inverted(); sk = c['skin']; B = c['B']; st = stride or .95 * q['leg']; br = nature.breath(t, .30, ph)
    lifted = {}; fl = {}; stand = {}
    for i, n in enumerate(('hl', 'fl', 'hr', 'fr')):
        f = V(B[n + 'f'][1]); of, up, dn = nature.gait(dist + ph, i, st, (0, .25, .5, .75), .72); g = V((f.x, f.y - of * walk, f.z + up * .17 * q['leg'] * walk))
        if feet and feet.get(n) is not None: g = inv @ V(feet[n])
        elif ground is not None: w = mw @ g; w.z = ground(w.x, w.y) + f.z + up * .17 * q['leg'] * walk; g = inv @ w
        fl[n] = g; lifted[n] = up * walk; down_ = lifted[n] < .02 or (feet and feet.get(n) is not None); stand[n] = down_
    sway = math.sin((dist + ph) / st * math.tau) * walk; bz = bob + .018 * b * math.sin((dist + ph) / st * math.tau * 2) * walk - .012 * b * (1 - walk) * math.sin(t * .9 + ph) - .10 * q['leg'] * walk; R = {'hips': (0, .025 * sway, .03 * sway), 'chest': (chest[1] + .012 * br, chest[2] - .02 * sway, chest[0] - .03 * sway), 'neck': (neck[1] * 1 - chest[1] * .5, neck[2], neck[0]), 'head': (head[1] + .03 * math.sin((dist + ph) / st * math.tau * 2 - .8) * walk, head[2], head[0]), 'jaw': (-.0 + .62 * max(0, mouth), 0, 0)}
    if sit: R['hips'] = (-.55 * sit, 0, 0); R['chest'] = (R['chest'][0] + .10 * sit, 0, R['chest'][2])
    R.update(trunk if trunk is not None else trunk_curl(.12, 0, 0, 1, t + ph)); sh = {'hips': (0, 0, bz - .42 * q['leg'] * sit)}; M0 = sk.fk(R, sh)
    need = 0.                                                           # the body sinks as much as the legs on the ground need to reach it
    for n, (l1, l2) in c['legs'].items():
        hp = M0[n + 'u'].translation; d2 = (fl[n].x - hp.x) ** 2 + (fl[n].y - hp.y) ** 2; ft_z = V(c['B'][n + 'f'][1]).z; need = max(need, (hp.z - (fl[n].z if stand[n] else ft_z) - math.sqrt(max(.01, ((l1 + l2) * .992) ** 2 - d2))) * max(0, 1 - lifted[n] * 1.0))
    if need > 0: sh['hips'] = (0, 0, sh['hips'][2] - need); M0 = sk.fk(R, sh)
    if reach is not None and reach[1] > 0:                              # the trunk finds the point by itself: from the root and from the tip in turn, its joints never sharper than they can be
        T = inv @ V(reach[0]); X = [M0['t%d' % i].translation.copy() for i in range(NT)]; e = V(B['t%d' % (NT - 1)][1]) - V(B['t%d' % (NT - 2)][1]); X.append(M0['t%d' % (NT - 1)] @ e); l = [(X[i + 1] - X[i]).length for i in range(NT)]; X0 = X[0].copy(); T = X[-1].lerp(T, reach[1])
        for _ in range(24):
            X[-1] = T.copy()
            for i in range(NT - 1, -1, -1): X[i] = X[i + 1] + (X[i] - X[i + 1]).normalized() * l[i]
            X[0] = X0.copy()
            for i in range(NT): X[i + 1] = X[i] + (X[i + 1] - X[i]).normalized() * l[i]
            for i in range(1, NT): X[i] = X[i].lerp((X[i - 1] + X[i + 1]) / 2, .18)
        pr = M0['head']; kb = min(1, reach[1] * 3); R0 = {n_: (r_.to_quaternion() if isinstance(r_, Matrix) else Euler(r_).to_quaternion()) for n_, r_ in R.items() if n_[0] == 't' and n_[1:].isdigit()}
        for i in range(NT):
            rest = (V(B['t%d' % (i + 1)][1]) if i < NT - 1 else V(B['t%d' % i][1]) + e) - V(B['t%d' % i][1]); w = pr.to_3x3().inverted() @ (X[i + 1] - X[i]); Rl = skin.turn(rest, w); pr = pr @ Rl; R['t%d' % i] = Rl if kb >= 1 else R0['t%d' % i].slerp(Rl.to_quaternion(), kb).to_matrix().to_4x4()
    for n, (l1, l2) in c['legs'].items():
        pm = M0['chest' if n[0] == 'f' else 'hips'].to_3x3(); hp = M0[n + 'u'].translation; kn, ft = skin.two_bone(hp, fl[n], l1, l2, (0, -1 if n[0] == 'f' else -1, 0)); a = skin.turn((0, 0, -1), pm.inverted() @ (kn - hp)); R[n + 'u'] = a; m1 = pm @ a.to_3x3(); d = skin.turn((0, 0, -1), m1.inverted() @ (ft - kn)); R[n + 'd'] = d; m2 = m1 @ d.to_3x3(); up = lifted[n]; R[n + 'f'] = (m2.inverted() @ (Euler((.45 * up, 0, 0)).to_matrix() if feet is None or feet.get(n) is None else Euler((.0, 0, 0)).to_matrix())).to_4x4()
    Mw = sk.pose(R, sh); c['M'] = Mw; hb = Mw['head']; c['head'].matrix_basis = hb; c['jaw'].matrix_basis = Mw['jaw']; [setattr(c['feet'][n], 'matrix_basis', Mw[n + 'f']) for n in c['feet']]
    close = max(lid, blink(t, ph) if blinks else 0)
    for i, e in enumerate(c['eyes']): sd = -1 if i == 0 else 1; set_eye(e, sd, look, close, low, brow); e['b'].rotation_euler = (0, sd * (brow * .35 + .5 * sad), 0); e['b'].location.y = -q['eye'] * .52; e['b'].scale = (q['eye'] * .62, q['eye'] * .24, q['eye'] * .17)
    for e, sk_, s in c['ears']: a, fo = ears; sk_.pose({'e0': (0, 0, s * (-.45 - .75 * (1 - a) * -1 if False else .95 - 1.05 * a)), 'e1': (0, 0, s * (.10 + fo)), 'e2': (.06 * math.sin(t * 1.7 + s + ph), 0, s * (.08 + fo * 1.2))})
    hp = Mw['hips']; tb = V(B['tail'][1]) - V(B['hips'][1]); base = hp @ tb; pts = [base + V((math.sin(tail[0] + .25 * math.sin(t * 1.6 + ph - i * .35)) * .10 * i, .04 + .035 * i + tail[1] * .05 * i, -.085 * i)) * b for i in range(8)]
    for p, x in zip(c['tail'].data.splines[0].points, pts): p.co = (*x, 1)
    c['tuft'].location = pts[-1] + V((0, 0, -.05 * b)); H = c['H']; hh = V(B['head'][1])
    for i, o in enumerate(c['tears']): u = (t * .7 + i * .5) % 1; k = (1 - u * .4) * tear * q['eye'] * .3; sd = -1 if i == 0 else 1; o.location = H + V((sd * (.25 + .05 * u), -.47 + .02 * u, -.02 - u * .28)) * q['hd'] - hh; o.scale = (k, k * .8, k * 1.35)
    return c
def tip(c): r = c['root']; return Matrix.LocRotScale(r.location, r.rotation_euler, None) @ c['M']['t%d' % (NT - 1)].translation
