"""Packs the parts we use of MakeHuman's CC0 base mesh (makehumancommunity/makehuman, assets released as CC0 1.0) into human.npz.
python3 explainers/blender/human_pack.py <makehuman/data folder>"""
import sys, json, glob, os, numpy as np
D = sys.argv[1]; V, G, g = [], {}, None
for l in open(D + '/3dobjs/base.obj'):
    if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
    elif l.startswith('g '): g = l.split()[1]
    elif l.startswith('f '): G.setdefault(g, []).append([int(x.split('/')[0]) - 1 for x in l.split()[1:]])
V = np.array(V, np.float32); out = {'V': V}
for k in ('body', 'helper-tights', 'helper-upper-teeth', 'helper-lower-teeth', 'helper-tongue', 'helper-l-eye', 'helper-r-eye'): out['F_' + k] = np.array([f if len(f) == 4 else f + [f[-1]] for f in G[k]], np.int32)
T = D + '/targets/'; M = 'macrodetails/'; SX = [(g, a) for g in ('male', 'female') for a in ('young', 'old', 'child')]; want = [M + f'{e}-{g}-{a}' for g, a in SX for e in ('caucasian', 'african')] + [M + f'universal-{g}-{a}-{u}muscle-{w}weight' for g, a in SX for u in ('min', 'average', 'max') for w in ('min', 'average', 'max')] + [M + f'proportions/{g}-{a}-averagemuscle-averageweight-idealproportions' for g, a in SX]
for d in ('head', 'eyes', 'nose', 'mouth', 'chin', 'cheek', 'forehead', 'eyebrows', 'ears', 'neck', 'torso', 'stomach', 'armslegs', 'hip', 'expression/units/caucasian'): want += [d + '/' + os.path.basename(f)[:-7] for f in sorted(glob.glob(T + d + '/*.target'))]
names, I, X, P = [], [], [], [0]
for w in want:
    f = T + w + '.target'
    if not os.path.exists(f): print('no', w); continue
    a = np.array([[float(x) for x in l.split()] for l in open(f) if l.strip() and l[0] != '#']).reshape(-1, 4)
    names.append(w.replace('macrodetails/', 'm/').replace('expression/units/caucasian/', 'x/')); I.append(a[:, 0].astype(np.int32)); X.append(a[:, 1:].astype(np.float16)); P.append(P[-1] + len(a))
out.update(names=np.array(names), I=np.concatenate(I), X=np.concatenate(X), P=np.array(P)); s = json.load(open(D + '/rigs/default.mhskel')); w = json.load(open(D + '/rigs/default_weights.mhw'))['weights']; B = list(s['bones'])
order = []; 
def add(b):
    p = s['bones'][b]['parent']
    if p and p not in order: add(p)
    if b not in order: order.append(b)
for b in B: add(b)
out['bones'] = np.array(order); out['parent'] = np.array([order.index(s['bones'][b]['parent']) if s['bones'][b]['parent'] else -1 for b in order]); J = s['joints']
for e in ('head', 'tail'): L = [J[s['bones'][b][e]] for b in order]; out['J' + e] = np.concatenate(L).astype(np.int32); out['N' + e] = np.cumsum([0] + [len(x) for x in L])
wi = [np.array(w.get(b, []), np.float64).reshape(-1, 2) for b in order]; out['WI'] = np.concatenate([x[:, 0] for x in wi]).astype(np.int32); out['WX'] = np.concatenate([x[:, 1] for x in wi]).astype(np.float32); out['WP'] = np.cumsum([0] + [len(x) for x in wi])
np.savez_compressed(os.path.dirname(os.path.abspath(__file__)) + '/human.npz', **out); print(len(names))
