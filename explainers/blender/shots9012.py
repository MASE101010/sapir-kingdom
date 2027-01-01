# the shots of 9012, read by story9012.py
REST = lambda P: {**STAND, **P.rel}
def armto(P, tag, side, target, palm, root, curl=(6, 10, 6), base=None):
    D = P.__dict__.setdefault('arms', {})
    if tag not in D: q = reach(P, base or REST(P), side, target, palm, root); D[tag] = {k: v for k, v in {**q, **grip(P.v, curl, 2, 12)}.items() if k.endswith('.' + side) and k.split('.')[0].startswith(('upperarm', 'lowerarm', 'wrist', 'finger'))}
    return D[tag]
def withc(T, arm, k): return blend(T, {**T, **arm}, k) if k > 0 else T
def living(n=0): show('living'); bedlight(0); W_.inputs[1].default_value = .5; [setattr(o, 'hide_render', i >= n) for i, d in enumerate(DISH) for o in d]
RG = .024; FR_ = -math.pi / 2                                            # the rug, and the angle towards the lens
def s_hungry(t):         # 0. it looks at the food and turns its head away
    living(1); a = Wd(0, 'הפסיק') - .15; b = k_(t, -.6, .45); k = k_(t, a, a + .65); face = mix(FR_ + .42, FR_ - .80, k); snake(coil((0, -.30, RG), .36, 2.3, base=-1.0, face=face, rise=mix(mix(.42, .22, b), .50, k), out=mix(.05, .16, b * (1 - k)), pitch=mix(.45 * b, -.12, k)), flick(t, .15, 1.75)); cam(go(t, 0, 2.2, (.30, -2.70, .62), (.12, -2.55, .55)), go(t, 0, 2.2, (.09, -.45, .16), (.05, -.42, .20)), 38, 4)
def days(n, seed):
    def f(t): a = CUTS[SHOT[0]]; living(n); snake(coil((0, -.30, RG), .36, 2.3, base=-1.0, face=FR_ - .75 + .15 * seed + .06 * math.sin(t * 2), rise=.34 - .06 * seed, out=.06, pitch=.10), flick(t, a + .35)); z = .10 * seed; cam((.05 - .12 * seed, -2.75 - z, 1.25 + z), (0, -.50 - .05 * seed, .06), 38, 6)
    f.__name__ = 's_day%d' % n; return f
def manlook(P, t, k=1.): return alive(plus(REST(P), head=(17 * k, 0, 3), neck01=(10 * k, 0, 0), neck02=(8 * k, 0, 0), spine01=(5 * k, 0, 0)), t)
def s_worry(t):          # 2. the man who raised it is worried
    living(7); a = CUTS[4]; P = actor('man'); q = k_(t, a + .45, a + 1.1); hx = Matrix.Translation((-.06, .52, 0)) @ Matrix.Rotation(-.06, 4, 'Z'); no = math.sin((t - a) * 6) * pulse(t, a + .7, CUTS[5], .3)
    open_ = [armto(P, 'wL', 'L', (.26, .22, 1.06), (-.2, -.5, .9), hx), armto(P, 'wR', 'R', (-.38, .24, 1.06), (.2, -.5, .9), hx)]; ga = lambda u: k_(u, a + .25, a + .8)
    act('man', t, lambda u: (plus(withc(withc(manlook(P, u), open_[0], ga(u)), open_[1], ga(u)), head=(0, 0, 7 * math.sin((u - a) * 6) * pulse(u, a + .7, CUTS[5], .3))), hx), look=(0, -.34), face=mixf(('worry', 1.), blink(t, 1))); snake(coil((.05, -.42, RG), .34, 2.3, base=-1.0, face=FR_ + .5, rise=.26, out=.06, pitch=.1)); cam(go(t, a, a + 1.9, (.55, -3.9, .62), (.38, -2.75, 1.05)), go(t, a, a + 1.9, (-.02, .2, .86), (-.05, .4, 1.14)), 38, 6, headof(P))
def s_lace(t):           # 3. when it was as small as a shoelace
    living(0); a = CUTS[5]; P = actor('man'); rt = Matrix.Translation((0, .75, 0)); G0 = (.10, .30, 1.20)
    if not hasattr(P, 'palm'): P.palm = plus({**reach(P, REST(P), 'L', G0, (0, -.25, 1), rt), **{k: v for k, v in grip(P.v, (5, 8, 6), 2, 14).items() if k.endswith('.L')}}, head=(20, 0, -3), neck01=(10, 0, 0))
    act('man', t, lambda u: (alive(P.palm, u, 1), rt), look=(0, -.4), face=mixf(('smile', .9), blink(t))); w = P.M[BN['wrist.L']]; k3 = (w @ np.r_[joint(P.v, 'finger3-1.L'), 1])[:3]; wr = (w @ np.r_[joint(P.v, 'wrist.L'), 1])[:3]; tip = (P.M[BN['finger3-3.L']] @ np.r_[joint(P.v, 'finger3-3.L', 'tail'), 1])[:3]; B = skin_dq(P.H.w, P.M, WF); near = B[np.linalg.norm(B - (k3 + wr) / 2, axis=1) < .16]; T_ = cKDTree(near[:, :2])
    ax = nrm((tip - wr) * A(1, 1, 0)); sd = np.cross(A(0, 0, 1), ax); s = np.linspace(0, 1, 90); cr = k_(t, a, a + 3) * .012; ln = .19; y = (s - .5) * ln * .80 + cr; x = .016 * np.sin(s * 9 - t * 1.6) * (1 - .4 * s); P0 = wr * .45 + k3 * .55; Q = P0 + ax * y[:, None] + sd * x[:, None]; z = np.array([near[i, 2].max() if len(i) else np.nan for i in T_.query_ball_point(Q[:, :2], .006)]); ok = ~np.isnan(z); z = np.interp(s, s[ok], z[ok]); z = np.convolve(np.pad(z, 6, 'edge'), np.ones(13) / 13, 'valid') + .0042; Q[:, 2] = z + .016 * S01((s - .78) / .2); K = 9.; n0 = set(bpy.data.objects); snake((Q - P0) * K, flick(t, a + .5, a + 1.7), r=.036)
    for o in set(bpy.data.objects) - n0: o.matrix_world = Matrix.Translation(P0) @ Matrix.Scale(1 / K, 4)
    h = headof(P); cam(go(t, a, a + 3.0, (P0[0] + .16, P0[1] - .52, P0[2] + .58), (P0[0] + .10, P0[1] - .42, P0[2] + .50)), (P0[0] + .01, P0[1] - .01, P0[2] - .03), 40, 5, P0)
# ---- the bed
LIE = Matrix.Translation((-.33, -.86, MT + .125)) @ Matrix.Rotation(math.radians(-90), 4, 'X')
def bedpose(P, kind=0):
    B = {**STAND, **grip(P.v, (12, 16, 10)), 'upperarm01.L': (10, 30, 0), 'upperarm01.R': (10, -30, 0), 'lowerarm01.L': (18, 2, 10), 'lowerarm01.R': (18, -2, -10), 'neck01': (10, 0, 0), 'head': (0, 0, -16)}
    return {0: B, 1: {**B, 'head': (0, 0, 24), 'upperarm01.R': (10, -14, 0), 'upperleg01.L': (0, 1, 0)}, 2: {**B, 'head': (2, 0, -34), 'upperleg01.R': (0, -9, 0), 'upperarm01.L': (10, 36, 0)}}[kind]
def sleeper(t, kind=0, face='sleep', T=None, look=(0, 0), **k): P = actor('bedman'); B = T or (lambda u: bedpose(P, kind)); return act('bedman', t, lambda u: (plus(B(u), spine02=(-1.1 * math.sin(u * 1.6), 0, 0)), LIE), look=look, face=face, bare=True, **k)
def s_night(t):          # 4. at night: he sleeps, and something lifts its head
    show('bed'); bedlight(1); a = CUTS[6]; sleeper(t); k = k_(t, a + .1, a + 1.1); snake(coil((.30, -2.05, .03), .27, 2.2, r=.05, base=-1.0, face=1.75 + .12 * math.sin(t * 2), rise=mix(.10, .62, k), out=.05, pitch=mix(.3, -.05, k)), flick(t, a + 1.15)); cam(go(t, a, a + 2, (.30, -4.35, 1.20), (.26, -4.1, 1.26)), (.0, -.6, .56), 36, 8, (.3, -1.4, .7))
def s_climb(t):          # 5a. up onto the bed
    show('bed'); bedlight(1); a = CUTS[7]; sleeper(t); h = mix(2.15, 4.25, (t - a) / (CUTS[8] - a)); snake(on_track(h), flick(t, a + .5, a + 1.2)); cam(go(t, a, a + 1.6, (1.45, -2.60, .92), (1.25, -2.45, 1.02)), go(t, a, a + 1.6, (.40, -.95, .42), (.28, -.62, .58)), 34, 5)
def topcam(t, a, z=3.05, d=0.): cam(go(t, a, a + 3, (.22, -1.55, z + .25), (.16, -1.45, z + .12)), (.0 + d, .05, .50), 33, 9)
def s_stretch(t):        # 5b. and stretches out next to him
    show('bed'); bedlight(1); a = CUTS[8]; sleeper(t); e = CUTS[9]; snake(beside(1 - k_(t, a + .15, e - .05), y1=mix(.80, .98, k_(t, a, e))), flick(t, a + .3)); topcam(t, a)
def s_ruler_straight(t): # 6. straight as a ruler
    show('bed'); bedlight(1); a = CUTS[9]; sleeper(t); snake(beside(0.), flick(t, a + .55)); cam(go(t, a, a + 1.5, (-.04, -2.25, 1.95), (-.04, -2.10, 1.86)), (-.06, .18, .50), 36, 6, (.1, .0, .6))
def s_loves(t):          # 7. he loves me, thinks the man
    show('bed'); bedlight(1); a = CUTS[10]; P = actor('bedman'); q = k_(t, a + .5, a + 1.2); w = k_(t, a + .05, a + .5); sm = k_(t, a + .9, a + 1.6); b = bedpose(P)
    sleeper(t, T=lambda u: plus(blend(b, {**b, 'head': (4, 0, 40), 'neck02': (0, 0, 10)}, k_(u, a + .5, a + 1.2))), look=(.22 * q, .05), face=mixf(('sleep', 1 - w), ('smile', sm), blink(t + .9, 2) if t > a + 1.4 else ({}, 0))); snake(beside(0., x0=.10, y1=.99), flick(t, a + 1.4, a + 3.1)); cam(go(t, a, a + 4, (-.04, -.50, 2.00), (-.06, -.36, 1.88)), (-.13, .80, .68), 31, 5, headof(P))
def night(i):            # 8. one night, and another
    def f(t): a = CUTS[11 + i]; show('bed'); d = k_(t, CUTS[12 + i] - .30, CUTS[12 + i]); bedlight(1 - d); sleeper(t, kind=1 + i); snake(beside(.0, x0=.20 - .05 * i, y1=.99), flick(t, a + .3)); topcam(CUTS[11] + (t - CUTS[11]), CUTS[11], 3.0 - .12 * i)
    f.__name__ = 's_night%d' % (i + 2); return f
# ---- the clinic
CM = Matrix.Translation((-.43, .47, 0)) @ Matrix.Rotation(.42, 4, 'Z'); CV = Matrix.Translation((.45, .50, 0)) @ Matrix.Rotation(-.40, 4, 'Z'); SC_ = (.02, -.07, TZ)
def table_snake(t, face=FR_ + .2, rise=.34, out=.05, pitch=.05, **k): snake(coil(SC_, .24, 2.3, r=.048, base=-1.2, face=face, rise=rise, out=out, pitch=pitch), **k)
def vetstand(P): return plus(REST(P), head=(8, 0, 0), neck01=(5, 0, 0))
def man_clinic(t, face, turn=(4, 0, 6), look=(.12, 0), root=CM, T=None): P = actor('man'); return act('man', t, lambda u: (alive(plus(REST(P), head=turn) if T is None else T(u), u, 2), root), look=look, face=face)
def vet_clinic(t, face, turn=(8, 0, -6), look=(-.1, 0), T=None): P = actor('vet'); return act('vet', t, lambda u: (alive(plus(REST(P), head=turn) if T is None else T(u), u, 5), CV), look=look, face=face)
def s_clinic(t):         # 9. in the morning, at the vet's
    show('clinic'); W_.inputs[0].default_value = (.42, .55, .68, 1); W_.inputs[1].default_value = .30; a = CUTS[13]; b = a + .7; P, Q = actor('man'), actor('vet')
    man_clinic(t, mixf(('worry', .7), blink(t)), T=lambda u: withc(plus(REST(P), head=(15, 0, 4), neck01=(8, 0, 0)), armto(P, 'show', 'L', (-.22, .10, 1.19), (.2, -.3, .95), CM), k_(u, a + .1, a + .7)), look=(0, -.25)); vet_clinic(t, mixf(('grave', .5), blink(t, 1)), T=lambda u: plus(REST(Q), head=(mix(4, 17, k_(u, b, b + .7)), 0, -6), neck01=(mix(2, 9, k_(u, b, b + .7)), 0, 0), spine01=(mix(0, 6, k_(u, b, b + .7)), 0, 0)), look=(-.05, -.25)); table_snake(t, FR_ + .3 * math.sin(t * .8), flick_=0) if False else table_snake(t, FR_ + .25 * math.sin(t * .9), tongue=flick(t, a + .5, a + 1.7)); cam(go(t, a, a + 2.5, (-.55, -3.25, 1.34), (.30, -2.95, 1.46)), go(t, a, a + 2.5, (.0, .2, 1.16), (.01, .2, 1.20)), 36, 8)
def s_says(t):           # 10. he does not eat. but every night he lies down beside me
    show('clinic'); W_.inputs[0].default_value = (.42, .55, .68, 1); W_.inputs[1].default_value = .30; a = CUTS[14]; P = actor('man'); w = Wd(10, 'אבל') - .15; k = k_(t, w, w + .6); m1, m2 = talk(t, (10, 0, 3), (10, 5, 11)); man_clinic(t, mixf(('worry', 1 - .75 * k), ('smile', .55 * k), m1, m2, blink(t, 2)), T=lambda u: plus(withc(withc(REST(P), armto(P, 'tR', 'R', (-.60, .10, 1.20), (.3, -.5, .8), CM), pulse(u, a + .15, w + .2, .4) + .9 * pulse(u, w + .5, CUTS[15] + 1, .5) * (.9 + .1 * math.sin(u * 5))), armto(P, 'tL', 'L', (-.16, .14, 1.20), (-.3, -.5, .8), CM), .95 * k_(u, w + .2, w + .9) * (.92 + .08 * math.sin(u * 4.2))), head=(mix(6, 1, k_(u, w, w + .6)) + 2.2 * math.sin(u * 3.1), 2 * k_(u, w, w + .6), 8 + 2 * math.sin(u * 1.7))), look=(.20, .02)); table_snake(t, FR_ + 1.0); h = headof(P); cam(go(t, a, a + 4.4, (.52, -1.55, 1.60), (.42, -1.22, 1.60)), (h[0] + .03, h[1], 1.46), 40, 4, h)
def s_love(t):           # 11. that is love, right?
    show('clinic'); W_.inputs[0].default_value = (.42, .55, .68, 1); W_.inputs[1].default_value = .30; a = CUTS[15]; P = actor('man'); m1, m2 = talk(t, (11, 0, 3)); q = k_(t, Wd(11, 'נכון') - .1, Wd(11, 'נכון') + .3); man_clinic(t, mixf(('smile', .8), ({'x/eyebrows-*-inner-up': .8, 'x/eyebrows-*-up': .4}, q), m1, m2, blink(t, 2)), T=lambda u: plus(withc(REST(P), armto(P, 'heart', 'R', tuple((np.array(CM) @ np.r_[joint(P.v, 'spine01') * A(0, 1, 1) + A(.035, -.225, -.01), 1])[:3]), tuple(np.array(CM)[:3, :3] @ A(.15, 1, .1)), CM), k_(u, a - .3, a + .35)), head=(0, 5 * k_(u, Wd(11, 'נכון') - .1, Wd(11, 'נכון') + .3), 10)), look=(.20, .02)); h = headof(P); cam(go(t, a, a + 2, (.26, -1.02, 1.56), (.20, -.84, 1.57)), (h[0] + .01, h[1], h[2] - .15), 42, 3.4, h)
def s_glasses(t):        # 12. the vet takes off his glasses: two fingers on the hinge, forward off the ears, then down
    show('clinic'); W_.inputs[0].default_value = (.42, .55, .68, 1); W_.inputs[1].default_value = .30; a = CUTS[16]; P = actor('vet'); g0 = Wd(12, 'הוריד') - .92; B0 = plus(REST(P), head=(8, 0, -6)); C4 = np.array(CV.to_4x4())
    KT = (0., .80, .97, 1.37, 2.10)                                       # seconds after g0: rest, holds them, holds, off the ears, before the chest
    if not hasattr(P, 'gk'):
        pt, lead = pinch(P.v, 'R'); H0_ = Head(P.v, P.ey); loc = A(-1.80, -1.34, .03) * H0_.E + H0_.c; P.hinge = loc; P.gk = []; st = None; P.pt = pt; P.lead = lead
        for fw, dn, tl, hx in ((0, 0, 0, 8), (.075, -.012, 6, 7), (.17, -.21, 26, 5)):       # how far forward, how far down, how much they tip, the head
            hb = C4 @ pose(P.v, plus(B0, head=(hx - 8, 0, 0))); h = hb[BN['head']] if fw < .1 else C4 @ pose(P.v, B0)[BN['head']]; f = nrm(h[:3, :3] @ A(0, -1, 0)); side_ = nrm(h[:3, :3] @ A(-1, 0, 0)); p = (h @ np.r_[loc, 1])[:3] + f * fw + A(0, 0, 1) * dn + side_ * (.0 if fw < .1 else .035)
            q = reach(P, {**B0, **pt}, 'R', p, tuple(f * -.35 - side_ * .80 + A(0, 0, .15)), CV, lead=lead, near=st is not None, start=st); st = np.array([q[n] for n in ('upperarm01.R', 'lowerarm01.R', 'wrist.R')]).ravel(); P.gk.append(({**{k: v for k, v in q.items() if k.split('.')[0] in ('upperarm01', 'lowerarm01', 'wrist')}, **pt}, tl))
    K = [P.gk[0][0], P.gk[0][0], P.gk[1][0], P.gk[2][0]]; near_ = blend({}, P.gk[0][0], .86); op = {k: v for k, v in grip(P.v, (14, 20, 10), 3, 20).items() if k.endswith('.R')}
    def T(u):
        s = u - g0
        if s < KT[1]: x = blend(B0, {**B0, **K[0], **blend(op, P.pt, k_(s, KT[1] - .22, KT[1]))}, k_(s, KT[0], KT[1] - .04))
        elif s < KT[2]: x = {**B0, **K[0]}
        elif s < KT[3]: x = blend({**B0, **K[1]}, {**B0, **K[2]}, k_(s, KT[2], KT[3]))
        else: x = blend({**B0, **K[2]}, {**B0, **K[3]}, k_(s, KT[3] - .0, KT[4]))
        return plus(x, head=(4 * k_(s, KT[3], KT[4]), 0, 0))
    MM = lambda u: C4 @ pose(P.v, alive(T(u), u, 5)); P.gx = None; s = t - g0
    if s > KT[1]:                                                         # from here the fingers carry them: the hinge is always between the two tips, the frame tips by its own weight
        M0, M1 = MM(g0 + KT[1]), MM(t); pin = (M1[BN['wrist.R']] @ np.r_[P.lead, 1])[:3]; p0 = (M0[BN['wrist.R']] @ np.r_[P.lead, 1])[:3]; h0 = M0[BN['head']]; off = (h0 @ np.r_[P.hinge, 1])[:3] - p0; tl = 7 * k_(s, KT[2], KT[3]) + 20 * k_(s, KT[3], KT[4]) + 3.5 * math.exp(-max(0, s - KT[4]) * 3) * math.sin((s - KT[4]) * 11) * (s > KT[4]); ax = Matrix.Rotation(math.radians(tl), 3, V((h0[:3, :3] @ A(1, 0, 0)).tolist())); yw = Matrix.Rotation(math.radians(-16 * k_(s, KT[3], KT[4])), 3, 'Z'); R = np.array(yw @ ax) @ h0[:3, :3]; rel = k_(s, KT[1], KT[1] + .12); G = np.eye(4); G[:3, :3] = R; G[:3, 3] = pin + off * (1 - rel) - R @ P.hinge
        P.gx = G
    vet_clinic(t, mixf(('grave', 1.), ({'x/eyebrows-*-inner-up': .5}, k_(s, KT[2], KT[4])), ({'x/eye-*-closure': 1.16}, pulse(s, KT[2] - .05, KT[3] + .05, .12)), blink(t + 1, 1)), T=T, look=(-.14, -.10 * pulse(s, KT[3], KT[4] + .1, .3))); P.gx = None; h = headof(P); cam(go(t, a, a + 2.6, (-.02, -1.28, 1.50), (.06, -1.14, 1.50)), (h[0] - .07, h[1], h[2] - .15), 40, 5, (h[0] - .05, h[1] - .12, h[2]))
def s_nothug(t):         # 13. he is not hugging you
    show('clinic'); W_.inputs[0].default_value = (.42, .55, .68, 1); W_.inputs[1].default_value = .30; a = CUTS[17]; P = actor('vet'); P.noglasses = True; m1, m2 = talk(t, (13, 0, 4)); vet_clinic(t, mixf(('grave', 1.1), m1, m2, blink(t, 1)), T=lambda u: plus(REST(P), head=(6, 0, -8 + 7 * math.sin((u - a) * 7) * pulse(u, a + .05, a + 1.2, .2))), look=(-.16, .02)); P.noglasses = False; h = headof(P); cam(go(t, a, a + 2.5, (.10, -.80, 1.46), (.16, -.55, 1.50)), (h[0], h[1], h[2] - .06), 40, 3.4, h)
def s_measure(t):        # 14. he is measuring you
    a = CUTS[18]; show('bed', 'ruler'); bedlight(1); sleeper(t); snake(beside(0.), flick(t, a + .7)); g = k_(t, a + .05, a + .85); RBAR.location = (RX, RY0 + (RY1 - RY0) * g / 2, MT + .012); RBAR.scale = (1, max(.001, (RY1 - RY0) * g), 1); [setattr(o, 'hide_render', i / 20 > g) for i, o in enumerate(TICK)]; RENDS[1].hide_render = g < .98; topcam(t, a, 2.95, .03)
def s_xray(t):           # 15. he is not ill. he is making room
    a = CUTS[19]; w = Wd(15, 'מפנה') - .1; g = k_(t, w, w + .5); show('clinic', 'xray', *(['xman'] if g > .01 else [])); Q = V(c_)
    for o in SETS['xman']: o.matrix_world = Matrix.Translation(Q) @ Matrix.Scale(max(.01, g * (1 + .10 * math.sin(math.pi * g))), 4) @ Matrix.Translation(-Q)
    cam(go(t, a, a + 3, (.10, -.55, 1.56), (.03, .05, 1.58)), (0, 1.58, 1.56), 40, 6)
def s_manlooks(t):       # 16a. the man looked at the snake
    show('clinic'); W_.inputs[0].default_value = (.42, .55, .68, 1); W_.inputs[1].default_value = .30; a = CUTS[20]; P = actor('man'); q = k_(t, a + .25, a + .9); man_clinic(t, mixf(('smile', .3 * (1 - q)), ('worry', .6 * q), ('shock', .75 * k_(t, a + .8, a + 1.2)), blink(t + .4, 2)), T=lambda u: plus(REST(P), head=(mix(2, 20, k_(u, a + .25, a + .9)), 0, mix(10, 2, k_(u, a + .25, a + .9))), neck01=(10 * k_(u, a + .25, a + .9), 0, 0)), look=(mix(.2, .05, q), -.38 * q)); table_snake(t, FR_ + 1.0, rise=.30); h = headof(P); cam(go(t, a, a + 1.5, (.16, -1.42, 1.34), (.12, -1.30, 1.34)), (h[0] + .08, h[1], 1.34), 38, 4, h)
def s_snakelooks(t):     # 16b. and the snake looked at him
    show('clinic'); W_.inputs[0].default_value = (.42, .55, .68, 1); W_.inputs[1].default_value = .30; a = CUTS[21]; k = k_(t, a + .1, a + .8); table_snake(t, mix(FR_ + 1.4, FR_ + .12, k), rise=mix(.28, .36, k), pitch=mix(.05, -.10, k), tongue=flick(t, a + .95)); cam(go(t, a, a + 1.8, (.10, -1.05, 1.36), (.08, -.92, 1.34)), (.02, -.15, 1.22), 40, 3.4, (.02, -.30, 1.29))
def s_back(t):           # 17. not everyone who comes close to you loves you
    show('clinic'); W_.inputs[0].default_value = (.42, .55, .68, 1); W_.inputs[1].default_value = .30; a = CUTS[22]; P, Q = actor('man'), actor('vet'); Q.noglasses = True; rt = lambda u: Matrix.Translation((-.05 * k_(u, a + .3, a + 2), .34 * k_(u, a + .3, a + 2.0), 0)) @ CM; act('man', t, lambda u: (alive(withc(withc(plus(REST(P), head=(13, 0, 5), neck01=(6, 0, 0), spine01=(-5 * k_(u, a + .3, a + 1.2), 0, 0)), armto(P, 'upR', 'R', (-.66, .08, 1.30), (.35, -1, .15), CM), k_(u, a + .25, a + .75)), armto(P, 'upL', 'L', (-.20, .21, 1.27), (.35, -1, .15), CM), k_(u, a + .3, a + .8)), u, 2), rt(u)), look=(.05, -.30), face=mixf(('shock', .5), ('worry', .6), blink(t, 2))); w = Wd(17, 'אוהב') - .3; vet_clinic(t, mixf(('grave', .9), blink(t, 1)), T=lambda u: plus(REST(Q), head=(6, 0, -14 + 5 * math.sin((u - w) * 6) * pulse(u, w, w + 1.1, .2))), look=(-.2, 0)); Q.noglasses = False; table_snake(t, mix(FR_ + .12, FR_ - 1.15, k_(t, a + .4, a + 1.6)), rise=.36, tongue=flick(t, a + 1.9)); cam(go(t, a, a + 2.9, (.45, -3.0, 1.30), (-.20, -2.75, 1.42)), (0, .25, 1.20), 36, 8)
def s_eye(t):            # 18. sometimes he only checks if you fit
    show('clinic'); W_.inputs[0].default_value = (.42, .55, .68, 1); W_.inputs[1].default_value = .30; a = CUTS[23]; w = Wd(18, 'בודק') - .1; k = k_(t, w, w + 1.1); snake(coil(SC_, .24, 2.3, r=.048, base=-1.2, face=FR_ + .30 - .55 * k_(t, a, w + .2) + .35 * k, rise=mix(.30, .40, k_(t, a, a + 1.4)) - .05 * k, out=mix(.06, .13, k), pitch=.02 - .10 * k), flick(t, a + .35, w + .35, w + 1.15)); cam(go(t, a, a + 2.8, (.04, -1.02, 1.36), (.03, -.90, 1.35)), (.02, -.3, 1.27), 46, 3, (.02, -.36, 1.29))
def s_alone(t):          # 19. he sleeps alone now. well, he lies there
    show('bed', 'door'); bedlight(1); a = CUTS[24]; P = actor('bedman'); b = {**bedpose(P), 'head': (10, 0, 0), 'neck01': (14, 0, 0)}; e = k_(t, a + .5, a + .8) - k_(t, a + 1.1, a + 1.4); sleeper(t, T=lambda u: plus(b, head=(0, 0, 26 * (k_(u, a + .5, a + .8) - k_(u, a + 1.1, a + 1.4)))), look=(.3 * e, 0), face=mixf(('shock', .8), ('worry', .5), blink(t, 2))); cam(go(t, a, a + 2, (.10, -1.35, 1.95), (.06, -1.15, 1.80)), (-.12, .45, .62), 36, 6, headof(P))
SCENES = [(0, s_hungry), (L[1] - .10, days(1, 0)), (Wd(1, 'יומיים') - .06, days(2, 1)), (Wd(1, 'שבוע') - .06, days(7, 2)), (L[2] - .12, s_worry), (L[3] - .12, s_lace), (L[4] - .12, s_night), (L[5] - .12, s_climb), (Wd(5, 'ונמתח') - .10, s_stretch), (L[6] - .10, s_ruler_straight), (L[7] - .12, s_loves), (L[8] - .12, night(0)), (Wd(8, 'ועוד') - .08, night(1)), (L[9] - .12, s_clinic), (L[10] - .12, s_says), (L[11] - .10, s_love), (L[12] - .15, s_glasses), (L[13] - .10, s_nothug), (L[14] - .12, s_measure), (L[15] - .12, s_xray), (L[16] - .12, s_manlooks), (Wd(16, 'הנחש', n=1) - .10, s_snakelooks), (L[17] - .12, s_back), (L[18] - .12, s_eye), (L[19] - .15, s_alone)]
CUTS = [a for a, f in SCENES] + [END + 1]
