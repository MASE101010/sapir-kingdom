"""An old donkey and a farmer bear for the story films (front is -y, feet on z=0). The donkey stands about 2.5 tall with his ears, the bear about 2.3 with
his hat. Eyes with real lids, a jaw that opens, ears that say how he feels, legs of two parts whose hooves stay on the ground."""
import math
from mathutils import Vector as V, Matrix, Euler
from rig import M, ball, cone, cyl, box, empty, dome, tube, torus, mats
from crab import stick, REC, SMOOTH, hide
def eye(parent, loc, r, skin, turn=0, brow=None):
    m = mats(); ec = empty(loc, parent); ec.rotation_euler = (0, 0, turn); e = empty((0, 0, 0), ec); k = r / .16; ball((0, 0, 0), r, m['WHITE'], e, seg=48)
    ball((0, -.126 * k, 0), (.096 * k, .032 * k, .096 * k), m['IRIS'], e, seg=32); ball((0, -.143 * k, 0), (.062 * k, .018 * k, .062 * k), m['PUPIL'], e, seg=32); gl = [ball((-.02 * k, -.156 * k, .042 * k), (.024 * k, .01 * k, .024 * k), m['GLINT'], e, seg=12), ball((.03 * k, -.156 * k, -.036 * k), (.012 * k, .007 * k, .012 * k), m['GLINT'], e, seg=10)]; [o.__setitem__('s0', tuple(o.scale)) for o in gl]
    return dict(ec=ec, e=e, U=dome(r * 1.085, skin, ec), L=dome(r * 1.07, skin, ec, bottom=True), b=ball((0, -r * .75, r * 1.5), (r * .72, r * .3, r * .24), brow, ec, seg=20), r=r, turn=turn, gl=gl)
def set_eye(q, sd, look, close, low, brow):
    for o in q['gl']: o.scale = [v * (close < .80) for v in o['s0']]            # a closed lid has no spark
    q['e'].rotation_euler = (-look[1] * .5, 0, -look[0] * .5 - q['turn'] * .6); q['U'].rotation_euler = (math.radians(-62 + 156 * close), 0, 0); q['L'].rotation_euler = (math.radians(64 - 64 * max(low, close * .5)), 0, 0); q['b'].rotation_euler = (0, sd * brow * .6, 0); q['b'].location = (0, -q['r'] * .8, q['r'] * (1.42 + .18 * max(0, brow)) - close * q['r'] * .3)
def blink(t, ph): bt = ((t * .27 + .31 * ph + .2) % 1) / .27 - 3.3; b = max(0, 1 - abs(bt) / .11); return b * b * (3 - 2 * b)
def make_donkey(scale=.86):
    m = mats(); c = {'scale': scale}; G = M('dk', (150, 158, 186), .85, sss=.12, sheen=.7); G2 = M('dk2', (112, 114, 134), .85, sss=.1, sheen=.6); C = M('dkc', (240, 234, 226), .85, sss=.2, sheen=.6); H = M('hoof', (74, 66, 70), .5); PK = M('earp', (244, 176, 176), .85, sss=.3); W = M('oldw', (250, 250, 250), .9, sheen=.8); N = M('nost', (92, 74, 84), .7)
    root = c['root'] = empty(); b = c['body'] = empty((0, 0, 0), root); ball((0, .06, .98), (.45, .7, .43), G, b, seg=56); ball((0, .04, .84), (.37, .58, .34), C, b, seg=48); ball((0, .42, 1.02), (.41, .38, .4), G, b, seg=40)
    c['pile'] = [ball((0, 0, 0), 1, M('pile', (134, 86, 52), .95), b, seg=20) for _ in range(5)]
    c['tail'] = empty((0, .72, 1.16), b); tube([(0, 0, 0), (0, .16, -.04), (0, .22, -.26), (0, .2, -.44)], .035, G, c['tail']); ball((0, .2, -.52), (.07, .07, .13), G2, c['tail'], seg=20)
    nk = c['neck'] = empty((0, -.42, 1.18), b); [ball((0, -.095 * i, .1 * i), (.27 - .012 * i, .27 - .01 * i, .24), G, nk, seg=32) for i in range(5)]; [ball((0, .2 - .09 * i, .14 + .12 * i), (.085, .13, .15), G2, nk, seg=20) for i in range(5)]
    h = c['head'] = empty((0, -.44, .54), nk); ball((0, 0, 0), (.35, .36, .36), G, h, seg=56); ball((0, -.3, -.15), (.265, .3, .225), C, h, seg=48); ball((0, .02, .32), (.12, .16, .14), G2, h, seg=24); ball((0, -.12, .36), (.09, .13, .09), G2, h, rot=(.5, 0, 0), seg=20)
    for s in (-1, 1): ball((s * .1, -.57, -.1), (.032, .02, .045), N, h, seg=16); ball((s * .26, -.24, -.08), (.06, .045, .045), m['BLUSH'], h, seg=16)
    j = c['jaw'] = empty((0, -.18, -.25), h); ball((0, -.17, -.05), (.19, .21, .075), C, j, seg=32); ball((0, -.17, -.0), (.155, .175, .05), m['MOUTH'], j, seg=24); ball((0, -.2, .025), (.08, .11, .025), m['TONGUE'], j, seg=20)
    c['smile'] = tube([(-.17, -.45, -.2), (-.1, -.55, -.26), (.1, -.55, -.26), (.17, -.45, -.2)], .013, m['BROW'], h)
    c['eyes'] = [eye(h, (s * .165, -.255, .13), .148, G, s * .26, W) for s in (-1, 1)]; c['tears'] = [ball((0, 0, 0), .04, m['TEAR'], h, seg=14) for _ in range(4)]; c['ears'] = []
    for s in (-1, 1): e = empty((s * .2, .04, .27), h); ball((0, 0, .34), (.115, .075, .4), G, e, seg=32); ball((0, -.045, .33), (.07, .045, .31), PK, e, seg=24); ball((0, 0, .7), (.06, .05, .09), G2, e, seg=16); c['ears'].append(e)
    c['legs'] = [(sx, sy, cyl((0, 0, 0), .115, 1, G, root, v=24), cyl((0, 0, 0), .09, 1, G, root, v=24), ball((0, 0, 0), .112, G, root, seg=20), cone((0, 0, 0), .125, .15, H, root, r2=.1)) for sy in (-1, 1) for sx in (-1, 1)]
    return c
def pose_donkey(c, t, pos=(0, 0, 0), yaw=0, pitch=0, roll=0, look=(0, 0), lid=.12, low=0, brow=0, mouth=0, sad=0, head=(0, 0, 0), neck=0, ears=(0, 0), step=0, dist=0, shake=0, tear=0, squash=0, pile=0, tuck=0, ph=0, blinks=True, grow=1):
    """head: (turn, nod up, tilt). ears: 0 up, 1 drooped, negative back. pile: earth on his back 0..1. tuck: legs in the air."""
    r = c['root']; s = c['scale'] * grow; sh = math.sin(t * 36) * shake; r.location = pos; r.rotation_euler = (pitch, roll, yaw); r.scale = (s * (1 + .09 * squash), s * (1 + .09 * squash), s * (1 - .15 * squash)); q = dist * 4.2 / s; br = math.sin(t * 1.9 + ph) * .012
    b = c['body']; b.location = (0, 0, br + abs(math.sin(q)) * .05 * step - .1 * squash); b.rotation_euler = (0, sh * .2, sh * .07); c['neck'].rotation_euler = (neck, sh * -.18, head[0] * .4); c['head'].rotation_euler = (-head[1], head[2] + sh * .3, head[0] * .6)
    close = max(lid, blink(t, ph) if blinks else 0, .8 * min(1, shake * 1.4))
    for i, e in enumerate(c['eyes']): set_eye(e, -1 if i == 0 else 1, look, close, low, brow)
    c['jaw'].rotation_euler = (.62 * mouth, 0, 0); c['jaw'].location = (0, -.18, -.25 + .04 * (1 - min(1, mouth * 4))); c['smile'].scale = (1, 1, 1 - 1.9 * sad) if mouth < .1 else (0, 0, 0); c['smile'].location = (0, 0, -.44 * sad) if mouth < .1 else (0, 0, 0)
    for i, e in enumerate(c['ears']): sd = -1 if i == 0 else 1; a = ears[i]; e.rotation_euler = (-.5 * min(0, a) - .12 * max(0, a), sd * (.16 + 1.45 * max(0, a)) + math.sin(t * 2.2 + i * 2 + ph) * .05 + sh * .9 * sd * (1 if i else -1), 0)
    c['tail'].rotation_euler = (.1, 0, math.sin(t * 2.6 + ph) * .3 + sh * .8)
    for i, o in enumerate(c['pile']): x, y, z, k = ((0, .1, 1.4, .24), (-.16, -.12, 1.36, .17), (.15, .3, 1.36, .18), (.12, -.1, 1.38, .15), (-.13, .34, 1.35, .15))[i]; o.location = (x, y, z); o.scale = (k * 1.15 * pile, k * 1.15 * pile, k * .75 * pile)
    for i, o in enumerate(c['tears']): u = (t * .75 + i * .27) % 1; sd = -1 if i % 2 else 1; k = (1 - u * .5) * tear; o.location = (sd * (.21 + .03 * u), -.4 - .05 * u, .02 - u * .45); o.scale = (.04 * k, .04 * k, .058 * k)
    bz = b.location.z
    for sx, sy, a1, a2, kn, hf in c['legs']:
        p = q + (0 if sx * sy > 0 else math.pi); hip = V((sx * .23, .02 + sy * .42, .8 + bz)); lift = max(0, math.sin(p)) * .17 * step; sw = -math.cos(p) * .22 * step
        foot = V((sx * .25, .04 + sy * .46 + sw, .07 + lift)); foot = foot.lerp(V((sx * .27, .04 + sy * .62 + math.sin(t * 13 + sx + sy * 2) * .1, .3)), tuck); knee = (hip + foot) / 2 + V((sx * .02, -.06 * sy - .3 * lift, 0)); stick(a1, hip, knee); stick(a2, knee, foot); kn.location = knee; hf.location = foot
def make_bear(scale=.95):
    m = mats(); c = {'scale': scale}; B = M('bear', (168, 104, 58), .85, sss=.12, sheen=.8); B2 = M('bear2', (232, 190, 140), .85, sss=.2, sheen=.6); OV = M('overall', (44, 92, 176), .85, sheen=.4); SH = M('shirt', (222, 66, 58), .85, sheen=.4); ST = M('straw', (244, 206, 110), .8, sheen=.3); NO = M('bnose', (48, 32, 32), .3); BT = M('btn', (250, 210, 70), .3); BO = M('boot', (96, 60, 40), .6)
    root = c['root'] = empty(); b = c['body'] = empty((0, 0, 0), root); ball((0, 0, .78), (.52, .44, .5), OV, b, seg=56); ball((0, 0, 1.08), (.46, .39, .36), SH, b, seg=48); box((0, -.36, 1.02), (.46, .08, .34), OV, b, rot=(-.22, 0, 0), bevel=.04)
    for s in (-1, 1): ball((s * .17, -.41, 1.14), .035, BT, b, seg=14); tube([(s * .17, -.38, 1.14), (s * .24, -.3, 1.32), (s * .24, 0, 1.42), (s * .2, .3, 1.2)], .045, OV, b); ball((s * .24, -.06, .16), (.2, .28, .17), BO, root, seg=28); cyl((s * .23, 0, .36), .18, .32, OV, root)
    h = c['head'] = empty((0, -.04, 1.46), b); ball((0, 0, .2), (.44, .41, .39), B, h, seg=56); ball((0, -.32, .08), (.21, .17, .15), B2, h, seg=36); ball((0, -.48, .14), (.075, .05, .055), NO, h, seg=20); c['mouthO'] = ball((0, -.455, .0), (.07, .03, .05), m['MOUTH'], h, seg=20); c['smile'] = tube([(-.1, -.44, .03), (-.05, -.475, -.01), (.05, -.475, -.01), (.1, -.44, .03)], .012, m['BROW'], h)
    for s in (-1, 1): ball((s * .36, .04, .5), (.14, .08, .14), B, h, seg=24); ball((s * .36, -.03, .5), (.08, .05, .08), B2, h, seg=20); ball((s * .29, -.3, .1), (.07, .045, .05), m['BLUSH'], h, seg=16)
    c['eyes'] = [eye(h, (s * .15, -.3, .28), .115, B, s * .22, M('bbrow', (96, 56, 30), .8)) for s in (-1, 1)]
    ht = c['hat'] = empty((0, .02, .5), h); ht.rotation_euler = (-.32, 0, 0); cone((0, 0, .02), .58, .09, ST, ht, r2=.45); ball((0, 0, .1), (.36, .36, .24), ST, ht, seg=40); torus((0, 0, .1), .355, .04, SH, ht)
    c['arms'] = [(cyl((0, 0, 0), .12, 1, SH, root, v=24), cyl((0, 0, 0), .105, 1, SH, root, v=24), ball((0, 0, 0), .125, SH, root, seg=20), ball((0, 0, 0), (.14, .13, .14), B, root, seg=28)) for _ in (0, 1)]
    WD = M('handle', (190, 132, 76), .6); SM = M('blade', (150, 160, 176), .35, metal=.5); sv = c['shovel'] = empty(); cyl((0, 0, .75), .035, 1.5, WD, sv); box((0, 0, 1.52), (.26, .05, .06), WD, sv, bevel=.02); ball((0, -.0, -.16), (.2, .045, .27), SM, sv, seg=28); c['load'] = ball((0, -.07, -.14), (.2, .13, .2), M('load', (134, 86, 52), .95), sv, seg=20)
    return c
def pose_bear(c, t, pos=(0, 0, 0), yaw=0, pitch=0, look=(0, 0), lid=.1, low=0, brow=0, mouth=0, sad=0, head=(0, 0, 0), hands=(None, None), shovel=None, load=0, squash=0, step=0, dist=0, ph=0):
    """hands: a point in the world, ('l', x, y, z) in his own space, or None. shovel: (grip point, blade point) in the world, or None."""
    r = c['root']; s = c['scale']; r.location = pos; r.rotation_euler = (0, 0, yaw); r.scale = (s * (1 + .07 * squash), s * (1 + .07 * squash), s * (1 - .12 * squash)); mw = Matrix.LocRotScale(V(pos), Euler((0, 0, yaw)), V(r.scale)); inv = mw.inverted(); b = c['body']; b.rotation_euler = (pitch, 0, 0); b.location = (0, 0, math.sin(t * 1.8 + ph) * .012 + abs(math.sin(dist * 4)) * .05 * step)
    c['head'].rotation_euler = (head[1], head[2], head[0]); close = max(lid, blink(t, ph))
    for i, e in enumerate(c['eyes']): set_eye(e, -1 if i == 0 else 1, look, close, low, brow)
    c['mouthO'].scale = (.07 * (1 + .3 * mouth), .03, .012 + .075 * mouth) if mouth > .06 else (0, 0, 0); c['smile'].scale = (0, 0, 0) if mouth > .06 else (1, 1, 1 - 1.9 * sad); c['smile'].location = (0, 0, .02 * sad); R = Euler((pitch, 0, 0)).to_matrix()
    if shovel:
        A, B = V(shovel[0]), V(shovel[1]); d = (A - B).normalized(); c['shovel'].location = B; c['shovel'].rotation_mode = 'QUATERNION'; c['shovel'].rotation_quaternion = d.to_track_quat('Z', 'Y'); c['shovel'].scale = (1, 1, 1); c['load'].scale = (.2 * load, .13 * load, .2 * load)
    else: c['shovel'].scale = (0, 0, 0)
    for i, (a1, a2, el, pw) in enumerate(c['arms']):
        sd = -1 if i == 0 else 1; so = R @ V((sd * .42, -.02, 1.2)) + V(b.location); g = hands[i]; g = V((sd * .56, -.16, .66)) if g is None else V(g[1:]) if g[0] == 'l' else inv @ V(g)
        key = (id(c), i)
        if REC[0] is not None: REC[0].setdefault(key, []).append((g.copy(), V((0, 0, 1)))); continue
        if key in SMOOTH: g = SMOOTH[key][0]
        mid = (so + g) / 2 + V((sd * .16, .06, -.12)) * max(.2, 1 - (g - so).length * .6); stick(a1, so, mid); stick(a2, mid, g); el.location = mid; pw.location = g
