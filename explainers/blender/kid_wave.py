"""A short test of the boy alive: he blinks, waves, winks with a thumb up. python3 explainers/blender/kid_wave.py <dir> [pct] [samples]; or --frames a,b"""
import sys, math, os, bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import kid; from kid import *
FPS = 24; N = 120; out = sys.argv[1]; pct = int(sys.argv[2]) if len(sys.argv) > 2 else 60; smp = int(sys.argv[3]) if len(sys.argv) > 3 else 12; only = range(N) if len(sys.argv) < 5 else range(int(sys.argv[4].split('/')[0]), N, int(sys.argv[4].split('/')[1])) if '/' in sys.argv[4] else [int(x) for x in sys.argv[4].split(',')]; os.makedirs(out, exist_ok=True)
ea = lambda x: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, x))); sg = lambda t, a, b: ea((t - a) / (b - a)); L3 = lambda a, b, k: V(a).lerp(V(b), k)
def mixe(a, b, k):
    o = {}
    for q in set(a) | set(b): d = {'w': .115, 'open': 0, 'smile': .5, 'skew': 0, 'up': (50, 50), 'low': (-40, -40), 'brow': (.2, .2), 'btilt': (0, 0), 'look': (0, 0), 'puff': .3, 'pupil': .25, 'red': 0, 'slant': 0, 'cross': .05}[q]; x, y = a.get(q, d), b.get(q, d); o[q] = tuple(u + (v - u) * k for u, v in zip(x, y)) if isinstance(x, tuple) else x + (y - x) * k
    return o
def handmix(a, b, k): x, y = POSES[a], POSES[b]; return tuple(tuple(u + (v - u) * k for u, v in zip(p, q)) if isinstance(p, tuple) else p + (q - p) * k for p, q in zip(x, y))
def pose(t):
    br = math.sin(t * 2.4) * .006; w = sg(t, .45, .95) * (1 - sg(t, 2.35, 2.8)); th = sg(t, 2.95, 3.4); wag = math.sin((t - .9) * 10.5) * sg(t, .8, 1.1) * (1 - sg(t, 2.2, 2.5)); R0, L0 = STAND['arms']; W1 = WAVE['arms'][1]; T0 = THUMB['arms'][0]
    Lw = L3(L0[2], W1[2] + V((.06 + .085 * wag, 0, -.02 * abs(wag))), w); Le = L3(L0[1], W1[1], w) + V((.05, -.10, 0)) * math.sin(math.pi * w); La = (L3(L0[0], W1[0], w), Le, Lw); pop = 1 + .0 * th; Rw = L3(R0[2], T0[2], th) + V((-.05, -.10, .02)) * math.sin(math.pi * th); Ra = (R0[0], L3(R0[1], T0[1], th), Rw)
    a0, b0 = V((0, 0, -1)), V((.05 + .32 * wag, -.05, 1)); ld = (V((.8 * math.sin(math.pi * w), -.5 * math.sin(math.pi * w), 0)) + a0.lerp(b0, w)).normalized(); lb = L3((1, -.15, 0), (0, 1, 0), w); rd = (L3((-.03, -.25, -1), (.55, -.80, .08), th)).normalized(); rb = L3((-1, -.15, 0), (-.85, -.5, .1), th)
    e = mixe(EXPR['happy'], EXPR['laugh'], sg(t, .5, .8) * (1 - sg(t, 2.4, 2.7))); talk = sg(t, .8, .9) * (1 - sg(t, 2.1, 2.3)); e['open'] *= 1 - talk * (.45 + .45 * math.sin(t * 17)); e = mixe(e, EXPR['cheeky'], sg(t, 3.1, 3.3)); e['up'] = tuple(u if t < 3.0 else u for u in e['up'])
    bl = max(math.exp(-((t - c) / .05) ** 2) for c in (.3, 1.75, 2.75)); e['up'] = tuple(u + (-16 - u) * bl for u in e['up']); e['low'] = tuple(u + (-18 - u) * bl for u in e['low']); hd = (.07 * w - .06 * th + .02 * math.sin(t * 1.9), -.02 * w + .03 * math.sin(t * 3) * talk - .03 * th, .10 * w - .09 * th + .03 * wag)
    arms = tuple(tuple(q + V((0, 0, br)) for q in a) for a in (Ra, La)); return dict(STAND, expr=e, head=hd, arms=arms, dirs=(rd, ld), backs=(rb, lb), hands=(handmix('rest', 'thumb', th), handmix('rest', 'open', w)))
bpy.ops.wm.read_factory_settings(use_empty=True); m = materials(); studio(); S = bpy.context.scene; keep = set(bpy.data.objects); camera(((0, 0, 2.02), 2.95, 0, .02), 1080, 1350); keep = set(bpy.data.objects)
S.render.engine = 'CYCLES'; S.cycles.samples = smp; S.cycles.use_denoising = True; S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 1080, 1350, pct; S.view_settings.view_transform = 'Khronos PBR Neutral'; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 94
for f in only:
    fn = '%s/f%04d.jpg' % (os.path.abspath(out), f)
    if os.path.exists(fn): continue
    for o in set(bpy.data.objects) - keep: d = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(d)
    boy(pose(f / FPS), m); S.render.filepath = fn; bpy.ops.render.render(write_still=True)
