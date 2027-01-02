# the shots of 9013, read by story9013.py
BIG = {'x/mouth-corner-puller': 1.15, 'x/mouth-part-later': .33, 'x/mouth-upward-retraction': .48, 'mouth/mouth-angles-up': .5, 'cheek/l-cheek-trans-up': .4, 'cheek/r-cheek-trans-up': .4, 'x/eye-*-slit': .12, 'x/eyebrows-*-up': .15}
GLAD = {'x/mouth-corner-puller': .85, 'mouth/mouth-angles-up': .4, 'cheek/l-cheek-trans-up': .3, 'cheek/r-cheek-trans-up': .3, 'x/eyebrows-*-up': .2}; HURT = {'x/eyebrows-*-inner-up': .9, 'x/mouth-depression': .30, 'x/eye-*-opened-up': .15}; ICK = {'x/eye-*-slit': .7, 'x/eyebrows-*-down': .35, 'x/mouth-pursing': .25, 'x/mouth-depression': .25}
RT = lambda x, y, yaw=0., z=0.: Matrix.Translation((x, y, z)) @ Matrix.Rotation(yaw, 4, 'Z')
BASE = lambda P: {**STAND, **P.rel}
def ARM(n, s): P = actor(n); D = P.__dict__.setdefault('ARMS', {}); D.setdefault(s, Arm(P, s)); return D[s]
def X(n, s, tag, root=None, base=None, x0=None, **k):                      # a pose of an arm, solved once and kept
    P = actor(n); D = P.__dict__.setdefault('XS', {}); q = (s, tag)
    if q not in D: D[q] = ARM(n, s).solve(base or BASE(P), root if root is not None else Matrix(), x0, **k)
    return D[q]
def R0(n, s):
    P = actor(n); D = P.__dict__.setdefault('XS', {})
    if (s, 'rest') not in D: D[(s, 'rest')] = ARM(n, s).solve(BASE(P), Matrix(), at=palm_at(P, BASE(P), Matrix(), s), it=30)
    return D[(s, 'rest')]
def pth(u, *K):                                                           # through the keys (time, pose), softly
    if u <= K[0][0]: return K[0][1]
    for (a, p), (b, q) in zip(K, K[1:]):
        if u <= b: w = k_(u, a, b); return p * (1 - w) + q * w
    return K[-1][1]
def arms(n, base, L=None, R=None):
    T = ARM(n, 'L').turns(R0(n, 'L') if L is None else L, base); return ARM(n, 'R').turns(R0(n, 'R') if R is None else R, T)
inroom = lambda P, root, T, bone, p: (np.array(Matrix(root).to_4x4()) @ pose(P.v, T)[BN[bone]] @ np.r_[p, 1])[:3]
mouth = lambda P, root, T, out=.25: inroom(P, root, T, 'head', A(0, -1.95 - out, -1.95) * P.H0.E + P.H0.c)
turn = lambda yaw, v: (math.cos(yaw) * v[0] - math.sin(yaw) * v[1], math.sin(yaw) * v[0] + math.cos(yaw) * v[1], v[2])
now = lambda: CUTS[SHOT[0]]; then = lambda: CUTS[SHOT[0] + 1]
def hx(T, x=0, y=0, z=0, sp=0, sz=0): return plus(T, head=(x * .55, y, z * .6), neck01=(x * .25, 0, z * .2), neck02=(x * .2, 0, z * .2), spine01=(sp * .4, 0, sz * .4), spine02=(sp * .35, 0, sz * .35), spine03=(sp * .25, 0, sz * .25))
def tips(P, s='R'): f = lambda k: (P.M[BN[f'finger{k}-3.{s}']] @ np.r_[joint(P.v, f'finger{k}-3.{s}', 'tail'), 1])[:3]; return (f(2) + f(3) + f(4)) / 3, f(1)
def bite(P, s='R', n=110, dirty=.3, sz=.017, seed=3, up=0.):                     # the rice between the fingertips
    a, b = tips(P, s); ar = ARM(P.c['name'], s); H = P.M[BN['wrist.' + s]][:3, :3]; c = (a * .62 + b * .38 + A(0, 0, .004)) * (1 - up) + up * (a + H @ ar.n * .020 - H @ ar.hd * .052); r = np.random.default_rng(seed); p = nrm(r.normal(0, 1, (n, 3))) * (r.random(n) ** .33)[:, None] * sz * A(1.15, 1, .8); grains(c + p, seed, name='bite')
    if dirty: m = int(220 * dirty); q = nrm(r.normal(0, 1, (m, 3))) * sz * A(1.2, 1.05, .86); flake_mesh(c + q, r.uniform(.0007, .0022, m), r.uniform(0, 6, (m, 3)), ash_)
# ---------------- the kitchen
FX, FY = .0, .64; PUP = RT(FX, FY, .12); SAW = RT(.58, 2.00, -.30)          # the pupil at the pot; the teacher in the door
def kitchen(back=False): show('kitchen', 'pot', *(['kback'] if back else [])); sky((.56, .62, .70), .42); FIRE.data.energy = 3 + 1.2 * math.sin(FR[0] * .9) + .8 * math.sin(FR[0] * 1.7)
PB = lambda P: hx(BASE(P), 20, 0, 4, 13); PE = lambda P: hx(BASE(P), 6, 0, 2, 5)
def eatkeys(s='R'):
    P = actor('pupil'); G = (34, 24); a = X('pupil', s, 'pot', PUP, PB(P), tip=(.07, .21, RZ + .030), palm=(.05, .80, -.55), point=(.12, -.52, -.84), fing=G); b = X('pupil', s, 'lift', PUP, PB(P), a, tip=(.02, .25, RZ + .27), palm=(.1, .75, .1), point=(.25, -.55, .15), fing=G); m = mouth(P, PUP, PE(P), .42); c = X('pupil', s, 'mouth', PUP, PE(P), b, tip=tuple(m + A(0, -.006, -.010)), palm=(.10, .62, .70), point=(.42, .62, .42), fing=G); return a, b, c
def eater(t, t0, look=(0, -.3), face='calm', draw=True, per=2.3, root=None):
    """hand in the pot, up, into the mouth, chewing. t0: the moment the hand leaves the rice"""
    P = actor('pupil'); a, b, c = eatkeys()
    sd = X('pupil', 'L', 'side', PUP, PB(P), at=(FX + .34, FY - .02, .88), palm=(-.85, .1, -.2), point=(.15, -.25, -.95), fing=(14, 18))
    def T(u): s = u - t0; w = k_(s, .25, .85) * (1 - k_(s, 1.45, 2.1)); x = pth(s, (-.5, a), (.02, a), (.42, b), (.86, c), (1.28, c), (1.70, b), (2.15, a)); return arms('pupil', alive(blend(PB(P), PE(P), w), u, 1), L=sd, R=x)
    s = t - t0; ch = k_(s, 1.25, 1.4); op = pulse(s, .62, 1.16, .16); cw = ch * (.5 + .5 * math.sin(s * 15)); act('pupil', t, lambda u: (T(u), PUP if root is None else root), look=look, face=mixf((face, 1.), ({'x/mouth-open': .62}, op), ({'x/mouth-pursing': .22, 'x/mouth-open': .16}, cw), blink(t + .6, 1))); return P, s
def sagepeek(t, face, k=1., z=0.):
    P = actor('sage'); B = lambda u: alive(hx(BASE(P), 9, 0, 6, 10 * k, 4), u, 3); x = X('sage', 'L', 'jamb', SAW, hx(BASE(P), 9, 0, 6, 10, 4), at=(.853 - .022, 1.76, 1.30), palm=(1, 0, 0), point=(0, -.35, .93), fing=(6, 8)); return act('sage', t, lambda u: (arms('sage', B(u), L=x), SAW), look=(-.16, -.10), face=face)
def s_hook(t):           # 0. he eats, and someone sees
    kitchen(); a = now(); P, s = eater(t, a + .55, look=(.0, -.30 * (1 - pulse(t - a, 1.1, 2.0, .2))), face={'x/eyebrows-*-inner-up': .3}); s < 1.0 and bite(P, dirty=0); rice(.5); steam(t); w = k_(t, a + 1.0, a + 1.7); sagepeek(t, mixf(('calm', 1 - w), ('shock', .55 * w), ({'x/mouth-open': .2}, w), blink(t, 2)), k=w); h = headof(P); g = headof(CAST['sage']); f = V(h).lerp(V(g), k_(t, a + 1.35, a + 1.95)); cam(go(t, a, then(), (.02, -1.95, 1.56), (.16, -1.55, 1.58)), go(t, a, then(), (.16, .6, 1.10), (.25, .7, 1.24)), 35, 4.5, f)
def s_sagesees(t):       # 0b. the teacher's face, close
    kitchen(); a = now(); P = sagepeek(t, mixf(('shock', .5), ({'x/eyebrows-*-inner-up': .5, 'x/mouth-open': .15}, 1.), blink(t, 2))); h = headof(P); cam(go(t, a, then(), (.20, .55, 1.62), (.24, .78, 1.61)), (h[0] + .0, h[1], h[2] - .07), 40, 3.2, h)
def s_cook(t):           # 3. a kind man cooked them a pot of rice
    kitchen(); a = now(); P = actor('cook'); rt = RT(-.06, .68, .10); B0 = hx(BASE(P), 15, 0, 3, 8); sp = spoon_keys(P, rt, B0); ph = lambda u: (u * .42) % 1
    call = Wd(2, 'וקרא', -.1) if 'לקחת' in LN[2]['text'] else a + 9; c = lambda u: k_(u, call, call + .5)
    act('cook', t, lambda u: (arms('cook', alive(blend(B0, hx(BASE(P), 2, 0, 20, 3, 6), c(u)), u, 2), R=ring(sp, ph(u)), L=pth(u, (call, R0('cook', 'L')), (call + .55, X('cook', 'L', 'call', rt, hx(BASE(P), 2, 0, 20, 3, 6), at=(.44, .44, 1.40), palm=(-.5, .7, .3), point=(.05, -.25, .95), fing=(14, 18 )))) if SCENES[SHOT[0]][1] is s_call else None), rt), look=(.20 * c(t), -.30 * (1 - c(t))), face=mixf(('smile', .75), ({'x/mouth-open': .55}, pulse(t, call + .1, call + .9, .15) * (.6 + .4 * math.sin(t * 16))) if SCENES[SHOT[0]][1] is s_call else ({}, 0), blink(t, 3))); spoon(P, ph(t)); rice(0, 0); SCENES[SHOT[0]][1] is s_call or steam(t, n=7, al=.12, h=.7)
    return P, a
def spoon_dir(p): a = p * math.tau; q = A(SX + .07 * math.cos(a), SY + .02 + .055 * math.sin(a), RZ + .022); h = nrm(A(-.16, .50, .72) + .05 * A(math.cos(a), math.sin(a), 0)); return q, h
def spoon_keys(P, rt, B):
    if not hasattr(P, 'spk'):
        P.spk = []; x = None
        for p in np.linspace(0, 1, 7)[:-1]: q, h = spoon_dir(p); g = q + h * .36; pt = nrm(A(.75, -.62, .1) - h * (A(.75, -.62, .1) @ h)); n = np.cross(pt, h); n = n if n[1] < 0 else -n; x = ARM('cook', 'R').solve(B, rt, x, at=g - n * .030, palm=n, point=pt, fing=(58, 66), it=40, show='spoon' if p == 0 else ''); P.spk.append(x)
    return P.spk
def ring(K, p): n = len(K); i = int(p * n) % n; w = p * n - int(p * n); w = w * w * (3 - 2 * w) * .0 + w; return K[i] * (1 - w) + K[(i + 1) % n] * w
def spoon(P, p):
    ar = ARM('cook', 'R'); M = P.M[BN['wrist.R']]; g = (M @ np.r_[ar.mid + ar.n * .032, 1])[:3]; q, _ = spoon_dir(p); h = nrm(g - q); v, f = tube(np.stack([q + h * s for s in np.linspace(.03, .50, 24)]), .0085, .0085); mk('spoon', v, f, wood); a = np.linspace(0, math.tau, 24, endpoint=False); s_ = nrm(np.cross(h, A(0, 0, 1))); n_ = np.cross(s_, h); R = np.linspace(0, 1, 8); v = np.concatenate([q + h * .012 + (s_ * .030 * r * np.cos(a)[:, None] + h * .040 * r * np.sin(a)[:, None]) + n_ * (.012 * r * r - .008) for r in R]); i, j = np.meshgrid(np.arange(7), np.arange(24), indexing='ij'); o = mk('spoon', v, np.stack([i * 24 + j, i * 24 + (j + 1) % 24, (i + 1) * 24 + (j + 1) % 24, (i + 1) * 24 + j], -1).reshape(-1, 4), wood); d = o.modifiers.new('t', 'SOLIDIFY'); d.thickness = .004
def s_stir(t): P, a = s_cook(t); cam(go(t, a, then(), (.42, -1.55, 1.74), (.24, -1.30, 1.68)), go(t, a, then(), (.04, .45, 1.02), (.02, .5, 1.14)), 36, 5, (.05, .4, 1.1))
def s_call(t):           # 3b. and he called one pupil to take it
    P, a = s_cook(t); Q = actor('pupil'); st = a + .1; w = lambda u: max(0, min(1, (u - st) / 2.6)); f = lambda u: (u - st) * 7.5; y = lambda u: mix(2.25, 1.42, w(u)); g = lambda u: 1 - k_(u, st + 2.2, st + 2.6)
    act('pupil', t, lambda u: (stride('pupil', hx(BASE(Q), 3, 0, -6), f(u), .42 * g(u)), RT(.56, y(u), -.16, .012 * abs(math.cos(f(u) / 1)) * g(u))), look=(-.16, -.05), face=mixf((GLAD, .8), blink(t, 1))); cam(go(t, a, then(), (.10, -1.45, 1.62), (.16, -1.30, 1.60)), go(t, a, then(), (.15, .6, 1.47), (.19, .7, 1.45)), 41, 6, go(t, a + .6, a + 1.6, tuple(headof(P)), tuple(headof(Q))))
def stride(n, B, f, k=1., arm=True):                                     # one step of a walk: thigh, knee, arm the other way
    s = math.sin(f); kn = lambda q: 30 * max(0, math.cos(q)) + 6; B = plus(B, **{'upperleg01_L': (-19 * s * k, 0, 0), 'upperleg01_R': (19 * s * k, 0, 0), 'lowerleg01_L': (kn(f) * k, 0, 0), 'lowerleg01_R': (kn(f + math.pi) * k, 0, 0), 'spine01': (1.5, 0, 3 * s * k), 'spine03': (0, 0, -4 * s * k)}); l, r = R0(n, 'L').copy(), R0(n, 'R').copy(); sw = np.array([1., 0, 0]); l[:3] += sw * 13 * s * k; r[:3] -= sw * 13 * s * k; l[4] += 8; r[4] += 8; return arms(n, B, l, r)
def s_peek(t):           # 5a. the teacher looked in
    kitchen(); a = now(); q = k_(t, a + .05, a + .75); P = actor('sage'); rt = lambda u: RT(mix(1.02, .58, k_(u, a, a + .8)), 2.22, -.30); act('sage', t, lambda u: (arms('sage', alive(hx(BASE(P), 8, 0, 8, 10 * k_(u, a + .3, a + 1.), 4), u, 3)), rt(u)), look=(-.16, -.08), face=mixf(('calm', 1.), ({'x/eyebrows-*-up': .5, 'x/eye-*-opened-up': .3}, k_(t, a + .7, a + 1.)), blink(t, 2))); cam(go(t, a, then(), (.22, .05, 1.60), (.30, .35, 1.60)), (.60, 2.15, 1.50), 36, 4, (.6, 2.1, 1.6))
def s_sneak(t):          # 5b. and saw him put a hand in the pot and eat alone: from the door, over the teacher's view
    kitchen(True); a = now(); P, s = eater(t, a + 1.25, look=(0, -.3)); -.05 < s < 1.0 and bite(P, dirty=0); rice(.4); steam(t); h = headof(P); cam(go(t, a, then(), (1.45, -.60, 1.58), (1.15, -.72, 1.54)), go(t, a, then(), (.08, .38, 1.08), (.07, .40, 1.14)), 36, 4.5, h)
# ---------------- the two of them, afterwards
PU2 = RT(-.10, 1.02, .25); SA2 = RT(.44, .79, -.85)
def pair(t, pf, sf, pT=None, sT=None, pl=(.18, .06), sl=(-.05, -.05), xs=None):
    P, Q = actor('pupil'), actor('sage'); act('pupil', t, lambda u: (pT(u) if pT else arms('pupil', alive(hx(BASE(P), 0, 0, 14), u, 1)), PU2), look=pl, face=pf); act('sage', t, lambda u: (sT(u) if sT else arms('sage', alive(hx(BASE(Q), 8, 0, -4), u, 4)), SA2), look=sl, face=sf); return P, Q
def s_gentle(t):         # 6. he was not angry. he only said
    kitchen(); a = now(); w = Wd(5, 'את', -.1); Q = actor('sage'); op = X('sage', 'L', 'open', SA2, hx(BASE(Q), 8, 0, -4), at=(.34, .42, 1.16), palm=(-.25, .1, .95), point=(-.72, -.55, .25), fing=(10, 14)); m1, m2 = talk(t, (5, 5, 11)); g = lambda u: k_(u, w, w + .5) * (1 - .25 * k_(u, w + 1.8, w + 2.4)); nod = lambda u: 3 * math.sin((u - w) * 3.3) * k_(u, w, w + .3)
    P, Q = pair(t, mixf((HURT, .55), blink(t, 1)), mixf(('calm', 1.), ({'x/eyebrows-*-inner-up': .45}, 1.), m1, m2, blink(t, 2)), sT=lambda u: arms('sage', alive(hx(BASE(Q), 8 + nod(u), 0, -4 + 2 * math.sin(u * 1.5)), u, 4), L=R0('sage', 'L') * (1 - g(u)) + op * g(u))); rice(.4); steam(t); cam(go(t, a, then(), (.14, -1.95, 1.60), (.16, -1.55, 1.56)), go(t, a, then(), (.17, .8, 1.22), (.18, .8, 1.30)), 36, 5.5, headof(Q))
def s_pupilsays(t):      # 7a. I know, said the pupil. I only wanted...
    kitchen(); a = now(); m1, m2 = talk(t, (6, 0, 2), (6, 4, 10)); P = actor('pupil'); w = Wd(6, 'אני', -.1, 1); up = X('pupil', 'R', 'say', PU2, BASE(P), at=(-.30, .66, 1.02), palm=(.45, .1, .85), point=(.35, -.9, .2), fing=(12, 16)); g = lambda u: k_(u, w, w + .45) * (.93 + .07 * math.sin(u * 4)); act('pupil', t, lambda u: (arms('pupil', alive(hx(BASE(P), 1 + 2 * math.sin(u * 2.6), 0, 12 - 5 * k_(u, w, w + .5)), u, 1), R=R0('pupil', 'R') * (1 - g(u)) + up * g(u)), PU2), look=(.17, .06), face=mixf((HURT, .6), m1, m2, blink(t, 1))); h = headof(P); cam(go(t, a, then(), (.16, -.06, 1.50), (.13, .10, 1.50)), (h[0] + .03, h[1], h[2] - .10), 38, 3.6, h)
def macro(t, k=0., p0=(.16, -.42, 1.22), p1=(.14, -.34, 1.16), at=(.12, .10, None), fs=5): a = now(); q = (at[0], at[1], RZ + .01 if at[2] is None else at[2]); cam(go(t, a, then(), p0, p1), q, 42, fs, q, hand=.7)
def s_layer(t):          # 7b. to take off the layer that got dirty
    kitchen(); rice(0, 1.); steam(t, al=.07); a = now(); P = actor('pupil'); s = t - a; G = (30, 20); B = PB(P); u0 = X('pupil', 'R', 'over', PUP, B, eatkeys()[0], tip=(.03, .22, RZ + .13), palm=(.05, .80, -.55), point=(.12, -.62, -.75), fing=G); dn = X('pupil', 'R', 'dirty', PUP, B, u0, tip=(.105, .115, RZ + .034), palm=(.05, .72, -.66), point=(.15, -.66, -.72), fing=G); act('pupil', t, lambda u: (arms('pupil', B, R=pth(u - a, (.15, u0), (.95, dn), (3, dn))), PUP), draw=True); macro(t, p0=(.18, -.46, 1.28), p1=(.16, -.38, 1.20))
def s_fall(t):           # 8a. ash fell into the pot
    kitchen(); a = now(); rice(0, 0); steam(t, al=.07); ashfall(t, a - .25, 1.5); macro(t, p0=(.16, -.50, 1.24), p1=(.14, -.36, 1.18))
def s_nowaste(t):        # 8b. I did not want to throw food away, just because of the ash
    kitchen(); a = now(); P = actor('pupil'); B = hx(BASE(P), 14, 0, 2, 6); sh = X('pupil', 'R', 'show', PUP, B, eatkeys()[1], tip=(.03, .31, 1.265), palm=(.12, .15, .95), point=(.42, -.72, .45), fing=(26, 20)); d = X('pupil', 'R', 'show0', PUP, B, sh, tip=(.03, .28, 1.02), palm=(.12, .15, .95), point=(.42, -.80, .2), fing=(26, 20)); no = lambda u: 7 * math.sin((u - a) * 5.2) * pulse(u, a + .5, a + 1.7, .3); act('pupil', t, lambda u: (arms('pupil', alive(plus(B, head=(0, 0, no(u))), u, 1), R=pth(u, (a - .2, d), (a + .6, sh))), PUP), look=(.03, -.33), face=mixf((HURT, .8), blink(t, 2))); bite(P, dirty=1., n=190, sz=.021, up=1.); rice(.5, .6); steam(t); cam(go(t, a, then(), (.14, -.66, 1.52), (.11, -.48, 1.47)), go(t, a, then(), (.02, .45, 1.25), (.02, .45, 1.29)), 37, 4.5, go(t, a + .8, a + 1.8, (.03, .31, 1.265), tuple(headof(P))))
def s_myself(t):         # 9a. so I ate the dirty part myself
    kitchen(); a = now(); P, s = eater(t, a + .25, look=(0, -.2), face=mixf((ICK, k_(t, a + 1.0, a + 1.5)), ({'x/eyebrows-*-inner-up': .5}, 1.))); s < 1.0 and bite(P, dirty=1., n=150, sz=.019); rice(.8, .3); steam(t); h = headof(P); cam(go(t, a, then(), (.20, -.58, 1.44), (.16, -.42, 1.42)), (h[0] + .02, h[1], h[2] - .11), 37, 4, h)
def s_silent(t):         # 10a. the teacher was silent
    kitchen(); a = now(); Q = actor('sage'); d = k_(t, a + .3, a + 1.1); act('sage', t, lambda u: (arms('sage', alive(hx(BASE(Q), 8 + 9 * k_(u, a + .3, a + 1.1), 0, -4), u, 4)), SA2), look=(-.06, -.10 - .15 * d), face=mixf(('grave', .5), (HURT, .9 * d), ({'x/eye-*-closure': 1.1}, pulse(t, a + .7, a + 1.25, .2)))); h = headof(Q); cam(go(t, a, then(), (-.10, -.22, 1.56), (-.05, -.06, 1.56)), (h[0], h[1], h[2] - .10), 40, 3.4, h)
def hold(): # the teacher's hand on the pupil's shoulder
    P, Q = actor('pupil'), actor('sage')
    if not hasattr(Q, 'hold'):
        hT = arms('pupil', hx(BASE(P), 0, 0, 10)); M0 = np.array(PU2) @ pose(P.v, hT); wall = Wall(P, M0, .0085); B = hx(BASE(Q), 6, 0, -4); J = M0[BN['upperarm01.L']]; sh = J[:3, :3] @ joint(P.v, 'upperarm01.L') + J[:3, 3]; x0 = R0('sage', 'R'); up, on = ARM('sage', 'R').lay_on(B, SA2, wall, sh + A(.034, 0, .105), (-.62, .78, -.05), x0, 'hand'); Q.hold = (ARM('sage', 'R').way(B, SA2, wall, [x0, up, on], [0, .62, 1.]), {})
    return Q.hold
def s_shoulder(t):       # 10b. I saw it with my own eyes, and my eyes were wrong too
    kitchen(); a = now(); f, mem = hold(); P, Q = actor('pupil'), actor('sage'); u_ = lambda u: clamp((u - a - .15) / 1.5)
    def arm_(u):
        k = round(u_(u), 4)
        if k not in mem: mem[k] = f(k)
        return mem[k]
    m1, m2 = talk(t, (9, 2, 6), (9, 8, 12)); w = Wd(9, 'וגם', -.1); g = k_(t, w, w + .8); pair(t, mixf((GLAD, .35 + .65 * g), ({'x/eyebrows-*-inner-up': .4}, 1 - g), blink(t, 1)), mixf((HURT, .5 * (1 - g)), ('smile', .55 * g), m1, m2, blink(t, 2)), pT=lambda u: arms('pupil', hx(BASE(P), 0, 0, 10)), sT=lambda u: arms('sage', hx(BASE(Q), 6, 0, -4), R=arm_(u))); rice(.9); steam(t); cam(go(t, a, then(), (.14, -1.55, 1.54), (.15, -1.22, 1.52)), go(t, a, then(), (.15, .85, 1.28), (.15, .85, 1.34)), 36, 5.5, headof(Q))
# ---------------- the yard
LINE = (('tal', -.52, .62, .50), ('uri', -.06, 1.05, .30), ('noam', .40, .62, .05)); SYD = RT(1.02, .88, -.28)
def yard(): show('yard'); sky((.45, .66, .90), .75)
def bowl(n, root, B, h=.93, out=.30, full=0.):
    """both hands hold a bowl in front of the belly"""
    P = actor(n); yaw = Matrix(root).to_euler().z; k = P.v[:, 1 if False else 2].max() / 1.58 if False else 1.; c = A(*(np.array(Matrix(root).to_4x4()) @ A(0, -out, h, 1))[:3]); q = {}
    for s, sg in (('L', 1), ('R', -1)): q[s] = X(n, s, 'bowl', root, B, at=tuple(c + A(*turn(yaw, (sg * .083, .012, -.012)))), palm=turn(yaw, (-sg * .86, 0, .50)), point=turn(yaw, (-sg * .18, -.96, .12)), fing=(20, 18))
    return c, q
BP = [(0, 0), (.030, 0), (.034, .008), (.058, .026), (.076, .052), (.080, .060), (.075, .060), (.055, .032), (.03, .014), (0, .012)]
def drawbowl(c, m=None, full=0., seed=1):
    r, z = np.array(BP).T; d = np.r_[0, np.cumsum(np.hypot(np.diff(r), np.diff(z)))]; u = np.linspace(0, d[-1], 40); r, z = np.interp(u, d, r), np.interp(u, d, z); a = np.linspace(0, math.tau, 48, endpoint=False); c = A(*c) - A(0, 0, .036); v = np.stack([r[:, None] * np.cos(a), r[:, None] * np.sin(a), np.broadcast_to(z[:, None], (40, 48))], -1).reshape(-1, 3) + c; i, j = np.meshgrid(np.arange(39), np.arange(48), indexing='ij'); mk('bowl', v, np.stack([i * 48 + j, i * 48 + (j + 1) % 48, (i + 1) * 48 + (j + 1) % 48, (i + 1) * 48 + j], -1).reshape(-1, 4), m or clay)
    if full: p = disc(2400, .070, seed); zz = .050 + .030 * full * (1 - (p ** 2).sum(1) / .070 ** 2); zz -= np.random.default_rng(seed).random(len(p)) * .006; grains(np.concatenate([np.column_stack([p, zz]), np.column_stack([p * .98, zz - .007])]) + c, seed)
def pupils(t, face, full=0., look=(.1, .02), head=(0, 0, 12), only=None, lift=0.):
    for i, (n, x, y, yw) in enumerate(LINE):
        if only and n not in only: continue
        rt = RT(x, y, yw); P = actor(n); B = hx(BASE(P), *head); hgt = dict(tal=.90, uri=1.0, noam=.88)[n]; c, q = bowl(n, rt, B, hgt); f = face(n, i) if callable(face) else face; act(n, t, lambda u: (arms(n, alive(B, u, i * 1.7, .6), L=q['L'], R=q['R']), rt), look=look(i) if callable(look) else look, face=mixf((f, 1.), blink(t, i * 1.3))); ar = [ARM(n, s) for s in 'LR']; g = [(P.M[BN['wrist.' + s_.side]] @ np.r_[s_.mid, 1])[:3] for s_ in ar]; drawbowl((g[0] + g[1]) / 2 + A(*turn(yw, (0, -.012, .012))), (clay, clayD, cream)[i], full, i + 1)
def s_wait(t):           # 4. everybody waited for him
    yard(); a = now(); pupils(t, lambda n, i: {**HURT, 'x/mouth-depression': .2}, look=(.16, .02), head=(0, 0, 18)); P = actor('sage'); act('sage', t, lambda u: (arms('sage', alive(hx(BASE(P), 2, 0, 10 * k_(u, a + .4, a + .9)), u, 4)), SYD), look=(.05, 0), face=mixf(('calm', 1.), ({'x/eyebrows-*-inner-up': .4}, 1), blink(t, 2))); cam(go(t, a, then(), (.20, -4.1, 1.50), (.24, -3.80, 1.48)), (.27, .8, 1.12), 34, 8, (.1, .7, 1.3))
def s_clean(t):          # 9b. so that my friends get clean, good rice
    yard(); a = now(); pupils(t, lambda n, i: BIG if i != 1 else {**GLAD, 'x/mouth-corner-puller': 1.05}, full=1., look=lambda i: (0, -.30 * (1 - k_(t, a + .9 + .2 * i, a + 1.3 + .2 * i))), head=(6, 0, 0)); cam(go(t, a, then(), (-.04, -2.45, 1.66), (-.05, -2.15, 1.60)), go(t, a, then(), (-.05, .7, 1.00), (-.05, .7, 1.12)), 35, 7, (-.1, .55, 1.1))
def s_together(t):       # 16. and they all eat together
    yard(); a = now(); pupils(t, lambda n, i: BIG, full=1., look=lambda i: (.12 - .1 * i, .02), head=(0, 0, 4)); P, Q = actor('sage'), actor('pupil'); act('sage', t, lambda u: (arms('sage', alive(hx(BASE(P), 3, 0, -12), u, 4)), RT(.64, 1.30, -.12)), look=(-.12, -.02), face=mixf(('smile', 1.), blink(t, 2))); rt = RT(.86, .46, -.25); B = hx(BASE(Q), 0, 0, 0); c, q = bowl('pupil', rt, B, .94); act('pupil', t, lambda u: (arms('pupil', alive(B, u, 6, .6), L=q['L'], R=q['R']), rt), look=(0, .03), face=mixf((BIG, 1.), blink(t, 4))); drawbowl(c + A(0, 0, .0), copper, 1., 9); cam(go(t, a, then(), (.18, -3.45, 1.54), (.18, -3.85, 1.56)), (.18, .7, 1.10), 34, 9, (.2, .5, 1.3))
# ---------------- the desert
WALK = (('sage', 0., 0), ('pupil', -.95, 1.3), ('uri', -1.75, 2.9), ('tal', -2.50, 4.1), ('noam', -3.20, 5.6))
def desert(): show('dune'); sky((.98, .74, .52), .85)
def walkers(t, sel, v=.62, y0=7.6, sag=1.):
    for n, dx, ph in sel:
        P = actor(n); x = lambda u: dx + (u - now()) * v; yy = lambda u: y0 + .9 * math.sin(x(u) * .22); zz = lambda u: float(dune(np.array(x(u)), np.array(yy(u)))) + .016 * abs(math.cos(u * 4.4 + ph)); act(n, t, lambda u: (stride(n, hx(BASE(P), 14 * sag, 2 * math.sin(u * 2.2 + ph), 0, 9 * sag), u * 4.4 + ph, .8), RT(x(u), yy(u), math.pi / 2 - .30, zz(u))), look=(0, -.15), face=mixf((HURT, .8), ({'x/eye-*-slit': .5, 'x/mouth-open': .15}, 1), blink(t, ph)))
def s_walk(t): desert(); a = now(); walkers(t, WALK); x = (t - a) * .5; cam((-1.55 + x * .8, -2.4, 2.35), (-1.50 + x, 7.6, 1.82), 37, 11, (-1, 7.6, 2))
def s_walkclose(t): desert(); a = now(); walkers(t, WALK[:2], sag=.7); x = (t - a) * .62; cam((.35 + x, 3.9, 2.80), (-.42 + x, 7.6, 2.60), 38, 5.6, (0 + x, 7.5, 2.7))
# ---------------- us
BEN = RT(-.26, .52, .22)
def party(): show('party'); sky((.60, .70, .80), .35)
def s_empty(t):          # 12a. a friend did not come to your birthday?
    party(); a = now(); P = actor('ben'); act('ben', t, lambda u: (arms('ben', alive(hx(BASE(P), 8, 0, 6 + 16 * k_(u, a + .4, a + 1.)), u, 2)), BEN), look=(.20 * k_(t, a + .3, a + .8), -.15), face=mixf((HURT, .9), blink(t, 1))); cam(go(t, a, then(), (.04, -2.95, 1.56), (.06, -2.55, 1.52)), go(t, a, then(), (.04, .4, 1.10), (.06, .4, 1.14)), 34, 7, (-.1, .5, 1.3))
def s_sure(t):           # 12b. surely he does not care
    party(); a = now(); P = actor('ben'); B = hx(BASE(P), 3, 0, -2); g = lambda u: pulse(u, a + .1, a + 1.7, .35); x = {s: X('ben', s, 'shrug', BEN, B, at=(-.26 + sg * .36 + .06, .26, 1.14), palm=(-sg * .2, -.1, .95), point=(sg * .55, -.80, .15), fing=(12, 16)) for s, sg in (('L', 1), ('R', -1))}; act('ben', t, lambda u: (arms('ben', alive(plus(B, head=(0, 5 * g(u), 6 * math.sin((u - a) * 6) * g(u)), **{'clavicle_L': (0, -6 * g(u), 0), 'clavicle_R': (0, 6 * g(u), 0)}), u, 2), **{s: R0('ben', s) * (1 - g(u)) + x[s] * g(u) for s in 'LR'}), BEN), look=(.04, .03), face=mixf(({'x/eyebrows-*-down': .5, 'x/mouth-depression': .55, 'x/mouth-pursing': .15}, 1.), blink(t, 1))); h = headof(P); cam(go(t, a, then(), (.02, -1.35, 1.50), (-.04, -1.15, 1.50)), (h[0] + .02, h[1], h[2] - .22), 36, 4.5, h)
ADM = RT(.60, .44, -1.15, -.50); LIE = Matrix.Translation((-.16, -.62, BZ + .125)) @ Matrix.Rotation(math.radians(-90), 4, 'X')
def sitting(P): return {**BASE(P), 'upperleg01.L': (-82, 7, 0), 'upperleg01.R': (-82, -7, 0), 'lowerleg01.L': (84, 0, 0), 'lowerleg01.R': (84, 0, 0)}
def fatherpose(P): return {**hx(BASE(P), 14, 0, 0), 'upperleg01.L': (0, 1, 0), 'upperleg01.R': (0, -1, 0)}
FH = [.155, .30, BZ + .205]                                                # his hand, on the blanket
def dad(t):
    P = actor('father'); B = fatherpose(P); l = X('father', 'L', 'bed2' if hasattr(P, 'blk') else 'bed', LIE, B, at=FH, palm=(-.15, 0, -1), point=(-.30, -.95, 0), fing=(10, 10), elbow=0.); T = lambda u: plus(arms('father', B, L=l), spine02=(-1.0 * math.sin(u * 1.5), 0, 0)); act('father', t, lambda u: (T(u), LIE), look=(0, 0), face='sleep')
    if not hasattr(P, 'blk'):                                              # a blanket laid over him: it touches the body from above and is smooth everywhere else
        b = skin_dq(P.b1, P.M, W1); own = W1.toarray().argmax(1); nm = {i: n for n, i in BN.items()}; keep = np.array([not nm.get(i, '').endswith('.L') or not nm.get(i, '').startswith(('lowerarm', 'wrist', 'finger', 'meta')) for i in own]); u = np.zeros(len(b), bool); u[np.unique(Q1)] = True; b = b[keep & u]; gx, gy = np.meshgrid(np.linspace(-.66, .36, 78), np.linspace(-.64, .66, 98), indexing='ij'); z = np.full(gx.shape, BZ + .006); ix = np.round((b[:, 0] + .66) / 1.02 * 77).astype(int); iy = np.round((b[:, 1] + .64) / 1.30 * 97).astype(int); ok = (ix >= 0) & (ix < 78) & (iy >= 0) & (iy < 98); np.maximum.at(z, (ix[ok], iy[ok]), b[ok, 2] + .016); hard = z.copy()
        for k in range(90): q = z.copy(); q[1:-1, 1:-1] = (z[:-2, 1:-1] + z[2:, 1:-1] + z[1:-1, :-2] + z[1:-1, 2:]) / 4; q[1:-1, 0] = (z[:-2, 0] + z[2:, 0]) / 2; q[1:-1, -1] = (z[:-2, -1] + z[2:, -1]) / 2; z = np.maximum(hard, q)
        z += .007 * np.abs(np.sin(gx * 15 + 2.5 * np.sin(gy * 6) + gy * 9)) ** 1.5 * (.4 + .6 * np.sin(gy * 5 + gx * 3) ** 2) + .003 * np.sin(gx * 31 - gy * 17 + 2 * np.sin(gy * 13)); ed = np.minimum(S01((gx + .66) / .07), S01((.36 - gx) / .07)); z = z * ed + (BZ - .16) * (1 - ed); P.blk = np.stack([gx, gy, z], -1).reshape(-1, 3); g_ = np.linalg.norm(P.blk[:, :2] - A(FH[0], FH[1] - .02), axis=1) < .075; FH[2] = float(P.blk[g_, 2].max()) + .034; print('blanket under the hand', FH[2]); P.key = None; n_ = [o for o in bpy.data.objects if o not in STILL]; [bpy.data.objects.remove(o) for o in n_]; return dad(t)
    i, j = np.meshgrid(np.arange(77), np.arange(97), indexing='ij'); o = mk('blanket', P.blk + A(0, 0, .0015) * math.sin(t * 1.5), np.stack([i * 98 + j, (i + 1) * 98 + j, (i + 1) * 98 + j + 1, i * 98 + j + 1], -1).reshape(-1, 4), BLK, None, [('rest', P.blk)]); d = o.modifiers.new('t', 'SOLIDIFY'); d.thickness = .014; d.offset = 1; d = o.modifiers.new('s', 'SUBSURF'); d.levels = d.render_levels = 1; return P
BLK = cloth_('blk', (150, 168, 172))
def ward(t):
    show('ward'); sky((.34, .46, .66), .30); W = .36; x = np.linspace(-W / 2, W / 2, 160); q = (x / W * 2.6 + t * .0) % 1; y = .010 * np.exp(-((q - .25) / .03) ** 2) - .018 * np.exp(-((q - .36) / .012) ** 2) + .085 * np.exp(-((q - .40) / .014) ** 2) - .028 * np.exp(-((q - .445) / .013) ** 2) + .018 * np.exp(-((q - .66) / .05) ** 2); hd = ((t * .55) % 1) * W - W / 2; ok = ~((x > hd) & (x < hd + .035)); mk('ecg', *tube(np.stack([x, 0 * x + MON[1] - .054, MON[2] + .01 + y], 1)[x <= hd] if (x <= hd).sum() > 3 else np.stack([x[:4], 0 * x[:4] + MON[1] - .054, MON[2] + 0 * x[:4]], 1), .0022, .0022, m=6), ECG)
def adam(t, head, face, look, sl=12):
    P = actor('adam'); D = actor('father'); B = {**sitting(P)}; B = hx(B, *head, sl + 12)
    if ('R', 'hold') not in P.__dict__.setdefault('XS', {}): B_ = hx(sitting(P), 16, 0, 0, sl + 12); DM = np.array(LIE) @ pose(D.v, arms('father', fatherpose(D), L=D.XS[('L', 'bed2')])); J = DM[BN['wrist.L']]; d_ = ARM('father', 'L'); c_ = (J @ np.r_[d_.mid - d_.n * .025, 1])[:3]; P.XS[('R', 'hold')] = ARM('adam', 'R').lay_on(B_, ADM, Wall(D, DM, .002), c_ + A(0, 0, .03), (-.85, -.45, 0), R0('adam', 'R'), 'hold', raise_=.06)[1]
    l = X('adam', 'L', 'lap', ADM, B, at=(.36, .24, .68), palm=(0, 0, -1), point=(-.9, 0, 0), fing=(14, 14)) if False else R0('adam', 'L'); act('adam', t, lambda u: (arms('adam', alive(B, u, 2, .6), R=P.XS[('R', 'hold')], L=l), ADM), look=look, face=face); return P
def s_ward(t):           # 13a. he sat all night with his father, in hospital
    ward(t); a = now(); dad(t); P = adam(t, (16, 0, 0), mixf((HURT, .9), ({'x/eye-*-slit': .5}, 1), blink(t, 1)), (0, -.22)); cam(go(t, a, then(), (-1.72, .22, 2.02), (-1.62, .26, 1.94)), go(t, a, then(), (.19, .62, .90), (.22, .61, .95)), 29, 7, headof(P))
def s_wardclose(t):      # 13b. with his father
    ward(t); a = now(); dad(t); P = adam(t, (16, 0, 0), mixf((HURT, 1.), ({'x/eye-*-slit': .5}, 1), ({'x/eye-*-closure': 1.1}, pulse(t, a + .7, a + 1.3, .25))), (0, -.22)); h = headof(P); cam(go(t, a, then(), (-.55, -.34, 1.26), (-.42, -.22, 1.22)), (h[0] - .04, h[1], h[2] - .13), 40, 3.6, h)
BE2 = RT(.85, .90, -.55)
def s_ask(t):            # 15. so before you judge someone, ask him
    ward(t); a = now(); dad(t); HB = (-3, 0, -22); P = adam(t, HB, mixf(({'x/eyebrows-*-inner-up': .5}, 1.), (GLAD, .8 * k_(t, a + 1.2, a + 2.)), blink(t, 1)), (-.20, .12)); Q = actor('ben')
    if not hasattr(Q, 'hold'):
        PM = np.array(ADM) @ pose(P.v, arms('adam', hx(sitting(P), *HB, 24), R=P.XS[('R', 'hold')])); wall = Wall(P, PM, .0085); B = hx(BASE(Q), 12, 0, -6, 9); J = PM[BN['upperarm01.R']]; sh = J[:3, :3] @ joint(P.v, 'upperarm01.R') + J[:3, 3]; x0 = R0('ben', 'R'); up, on = ARM('ben', 'R').lay_on(B, BE2, wall, sh + A(-.022, .058, .08), (-.72, -.68, -.1), x0, 'ben hand'); Q.hold = (ARM('ben', 'R').way(B, BE2, wall, [x0, up, on], [0, .62, 1.]), {})
    f, mem = Q.hold; u_ = lambda u: round(clamp((u - a - .1) / 1.3), 4)
    def arm_(u): k = u_(u); k in mem or mem.__setitem__(k, f(k)); return mem[k]
    act('ben', t, lambda u: (arms('ben', hx(BASE(Q), 12, 0, -6, 9), R=arm_(u)), BE2), look=(-.06, -.16), face=mixf((HURT, .6), (GLAD, .5 * k_(t, a + 1., a + 2.)), blink(t, 3))); cam(go(t, a, then(), (-1.45, -.55, 1.56), (-1.15, -.38, 1.50)), go(t, a, then(), (.66, .64, 1.16), (.70, .66, 1.22)), 34, 5.5, headof(P))
def s_again(t):          # 11. one moment, and a whole story: what the teacher saw
    kitchen(True); a = now(); P, s = eater(t, a + 1.3, look=(0, -.3)); -.05 < s < 1. and bite(P, dirty=0); rice(.3); steam(t); d = k_(t, a, then()); cam((mix(1.05, .80, d), mix(3.1, 2.55, d), 1.62), (.05, .55, 1.16), 38, 5, headof(P))
def s_hand(t):           # 14a. the hand in the pot, everyone sees
    kitchen(); a = now(); P = actor('pupil'); B = PB(P); x = eatkeys()[0]; act('pupil', t, lambda u: (arms('pupil', alive(B, u, 1, .5), R=x), PUP), look=(0, -.3)); rice(0, 1.); steam(t, al=.10); cam(go(t, a, then(), (-.42, -.95, 1.42), (-.34, -.80, 1.36)), (.06, .25, .92), 38, 4.5, (.06, .22, .80))
def s_ash(t):            # 14b. the ash, nobody sees
    kitchen(); rice(0, 1.); steam(t, al=.06); macro(t, p0=(.17, -.30, 1.14), p1=(.145, -.16, 1.00), at=(.135, .065, None), fs=4)
GUYS = (); E2 = E_ + [END]
TL = [(0, s_hook), (Wd(0, 'גונב', -.35), s_sagesees), (L[1] - .1, s_walk), (Wd(1, 'מורה', -.1), s_walkclose), (L[2] - .1, s_stir), (Wd(2, 'וקרא', -.15), s_call), (L[3] - .1, s_wait), (L[4] - .1, s_peek), (Wd(4, 'וראה', -.15), s_sneak), (L[5] - .1, s_gentle), (L[6] - .1, s_pupilsays), (Wd(6, 'להוריד', -.1), s_layer), (L[7] - .1, s_fall), (Wd(7, 'אבל', -.1), s_nowaste), (L[8] - .1, s_myself), (Wd(8, 'כדי', -.1), s_clean), (L[9] - .1, s_silent), (Wd(9, 'ראיתי', -.1), s_shoulder), (L[10] - .1, s_again), (L[11] - .1, s_empty), (Wd(11, 'בטוח', -.1), s_sure), (L[12] - .1, s_ward), (Wd(12, 'עם', -.1), s_wardclose), (L[13] - .1, s_hand), (Wd(13, 'את', -.1, 1), s_ash), (L[14] - .1, s_ask), (L[15] - .1, s_together)]
SCENES = TL; CUTS = [round(a, 3) for a, _ in TL] + [END]
