"""The little bird of 9011 (front is -y, feet on z=0, about .42 tall): one skin for body, neck, head and tail, down over it, wings of single feathers that fold flat on the body."""
import math
import numpy as np
from mathutils import Vector as V, Matrix, Euler
import rig, skin, nature
from rig import M, ball, cone, empty, mats, add, lin
from donkey import eye, set_eye, blink
from eagle import blade, lay
BONES = {'body': (None, (0, .0, .16)), 'head': ('body', (0, -.045, .235)), 'tail': ('body', (0, .115, .165))}
SH = [('body', (0, .045, .150), (0, -.020, .165), .098, .108, .05, (1, 1.08, 1)), ('head', (0, -.050, .290), (0, -.060, .305), .098, .092, .055, (1, 1, .97)), ('tail', (0, .115, .160), (0, .205, .195), .040, .020, .05, (1.5, 1, .6))]
def make_bird(name='bd', main=(250, 176, 44), light=(255, 240, 200), dark=(214, 84, 44)):
    m = mats(); z = skin.build('bird', SH, BONES, .0085, reach=.05); P = z['P']; col = lambda x: np.array(lin(x)); C = np.tile(col(main), (len(P), 1)); be = np.clip((-P[:, 1] - .02) / .05, 0, 1) * np.clip((.27 - P[:, 2]) / .05, 0, 1); C = C * (1 - be[:, None]) + col(light) * be[:, None]; cr = np.clip((P[:, 2] - .335) / .03, 0, 1)[:, None]; C = C * (1 - cr) + col(dark) * cr
    import bpy; mt = bpy.data.materials.new(name); mt.use_nodes = True; b = mt.node_tree.nodes['Principled BSDF']; a = mt.node_tree.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'Col'; mt.node_tree.links.new(a.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .85; b.inputs['Sheen Weight'].default_value = .6; b.inputs['Subsurface Weight'].default_value = .15; b.inputs['Subsurface Scale'].default_value = .02
    c = {}; r = c['root'] = empty(); c['skin'] = sk = skin.Skin(name, z, BONES, mt, C, 1); add(sk.o, r); L = M(name + 'l', main, .8); D = M(name + 'd', dark, .7); BK = M(name + 'bk', (70, 66, 74), .35); F1 = M(name + 'f1', (222, 120, 40), .7, sss=.15); F2 = M(name + 'f2', (150, 70, 40), .7, sss=.15)
    h = c['head'] = empty((0, 0, 0), r); hb = V(BONES['head'][1]); c['eyes'] = [eye(h, V((s * .050, -.118, .318)) - hb, .034, L, s * .42, D) for s in (-1, 1)]; c['bu'] = cone(V((0, -.170, .290)) - hb, .021, .060, BK, h, rot=(math.pi / 2, 0, 0), scale=(1, .62, 1)); c['bl'] = empty(V((0, -.145, .281)) - hb, h); cone((0, -.020, 0), .016, .044, BK, c['bl'], rot=(math.pi / 2, 0, 0), scale=(1, .5, 1))
    for i in range(4): lay(blade(D, h), V((0, -.050 + .018 * i, .392 - .006 * i)) - hb, (0, .55 + .1 * i, .8), (0, -1, .5), .022, .060 - .006 * i, .004)      # the crest
    c['wings'] = []
    for s in (-1, 1):
        w = empty((s * .092, -.020, .205), r); fe = [lay(blade(F2 if i > 3 else F1, w), (s * .004 * i, .008 * i, -.010 * i), (s * .10, 1, -.42 - .05 * i), (s, .1, .2), .036, .105 + .014 * (i % 4) + .02 * (i > 3), .008) for i in range(7)]; c['wings'].append((w, s))
    t = c['tail'] = empty((0, 0, 0), r); tb = V(BONES['tail'][1]); [lay(blade(F2, t), V((k * .010, .185, .190)) - tb, (k * .22, 1, .30), (0, -.3, 1), .030, .13, .005) for k in (-1, 0, 1)]
    c['legs'] = []
    for s in (-1, 1): g = empty((s * .040, .012, .075), r); rig.tube([(0, 0, .01), (0, .006, -.03), (0, 0, -.068)], .0055, BK, g); [rig.tube([(0, 0, -.068), (math.sin(a) * .020, -math.cos(a) * .020, -.066), (math.sin(a) * .040, -math.cos(a) * .040, -.071)], .0045, BK, g) for a in (-.55, 0, .55, math.pi)]; c['legs'].append(g)
    return c
def pose_bird(c, t, pos=(0, 0, 0), yaw=0, pitch=0, roll=0, head=(0, 0, 0), look=(0, 0), beak=0, flap=0, spread=0, lid=.04, brow=0, scale=1, tail=0, crouch=0, ph=0, blinks=True, legs=0):
    """spread 0 folded .. 1 open; flap: the angle of the open wings. head jumps from place to place like a bird's: give it steps, not slow turns"""
    r = c['root']; r.location = pos; r.rotation_euler = (pitch, roll, yaw); r.scale = (scale,) * 3; br = .006 * math.sin(t * 5 + ph); Mw = c['skin'].pose({'body': (0, 0, 0), 'head': (head[1], head[2], head[0]), 'tail': (-.25 * tail, 0, 0)}, {'body': (0, 0, br - .035 * crouch)}); c['head'].matrix_basis = Mw['head']; c['tail'].matrix_basis = Mw['tail']; close = max(lid, blink(t * 1.3, ph + .4) if blinks else 0)
    for i, e in enumerate(c['eyes']): sd = -1 if i == 0 else 1; set_eye(e, sd, look, close, 0, brow); e['b'].scale = (0, 0, 0)
    c['bl'].rotation_euler = (.6 * beak, 0, 0); c['bu'].rotation_euler = (math.pi / 2 - .15 * beak, 0, 0)
    for w, s in c['wings']: w.location = (s * .092, -.020, .205 - .035 * crouch); w.rotation_euler = (0, -s * (spread * 1.25 + flap * spread) , -s * spread * 1.15); w.scale = (1 + .9 * spread,) * 3
    for g in c['legs']: g.scale = (1, 1, 1 - .45 * crouch); g.rotation_euler = (legs, 0, 0); g.location.z = .075 - .028 * crouch
