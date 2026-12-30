"""How things move in the 3D films (the reasons are in RULES.md). Everything is a pure function of the time, so any render machine can draw any frame."""
import math
import numpy as np
from functools import lru_cache
G = 9.81
def gravity(scene_height, real_height): return G * scene_height / real_height        # a thing drawn bigger than it is must fall faster, or it looks weightless
def fall_time(h, g=G): return math.sqrt(2 * max(0, h) / g)
def drop(t, t0, z0, z1, g=G, bounce=.3, n=4):
    """height of a thing let go at t0 from z0 over a floor z1: speeds up, then smaller and smaller jumps, then rest"""
    if t <= t0: return z0
    u = t - t0; T = fall_time(z0 - z1, g)
    if u < T: return z0 - g * u * u / 2
    u -= T; v = g * T * bounce
    for _ in range(n):
        d = 2 * v / g
        if u < d: return z1 + v * u - g * u * u / 2
        u -= d; v *= bounce
    return z1
def throw(t, t0, p0, p1, T, g=G):
    """a thing in the air from p0 to p1 in T seconds: a parabola, straight and even seen from above"""
    p0, p1 = np.array(p0, float), np.array(p1, float); u = min(max(t - t0, 0), T); q = p0 + (p1 - p0) * u / T; q[2] = p0[2] + ((p1[2] - p0[2]) / T + g * T / 2) * u - g * u * u / 2; return q
def leap(h, g=G): return 2 * math.sqrt(2 * h / g)                  # how long a jump of height h stays in the air
def follow(f, t, t0, hz=2.0, damp=.35, step=1 / 96):
    """a loose part (ear, tail, hair, belly) that follows f(t): it starts late, passes the place and settles. f may give a number or an array"""
    w = hz * math.tau; n = max(1, int(math.ceil((t - t0) / step))); 
    if t <= t0: return np.array(f(t0), float)
    n = min(n, 480); a = t - n * step; x = np.array(f(max(a, t0)), float); v = x * 0
    for i in range(n): v = v + ((np.array(f(max(t0, a + (i + 1) * step)), float) - x) * w * w - 2 * damp * w * v) * step; x = x + v * step
    return x
def squash(speed, k=.04, m=.25): q = min(m, abs(speed) * k); return (1 / math.sqrt(1 + q), 1 / math.sqrt(1 + q), 1 + q)      # stretch along z, the volume stays
def flat(k): return (1 / math.sqrt(1 - k), 1 / math.sqrt(1 - k), 1 - k)                                                        # squash, the volume stays
def gait(dist, i, stride, order=(0, .5, .75, .25), duty=.70):
    """a walk that never slides. dist: how far the body went; leg i. Gives (offset of the foot from its place under the body, how high 0..1, on the ground?).
    While the foot is down its offset goes back exactly as fast as the body goes forward, so in the world it stands still."""
    p = (dist / stride + order[i]) % 1.0; a = duty * stride / 2
    if p < duty: return a - p * stride, 0., True
    u = (p - duty) / (1 - duty); e = u * u * (3 - 2 * u); return -a + 2 * a * e, math.sin(math.pi * u) ** .8, False
def breath(t, hz=.28, ph=0): u = (t * hz + ph) % 1; return (math.sin(math.pi * u / .42) ** 2 if u < .42 else 0) if u < .42 else 0     # in, out, and a rest
def wind(x, t, k=1.0): return k * (.55 + .45 * math.sin(t * .7 - x * .35)) * (1 + .35 * math.sin(t * 2.3 - x * 1.1) + .15 * math.sin(t * 5.1 - x * 2.7))   # one wind for all the plants: it passes from one to the next
class Line:
    """a rope or a string: points held at a length, heavy, lying on the ground. Simulate once, save."""
    def __init__(s, P, r=.02, g=-9.8, damp=1.0, bend=.15, endw=1.0): s.ew = endw; s.x = np.array(P, float); s.v = s.x * 0; s.L = np.linalg.norm(np.diff(s.x, axis=0), axis=1); s.r = r; s.g = g; s.d = damp; s.b = bend
    def step(s, dt, a=None, b=None, ground=None, mu=.7, it=30, posts=()):
        x0 = s.x.copy(); s.v[:, 2] += s.g * dt; s.v *= math.exp(-s.d * dt); x = s.x + s.v * dt; w = np.ones(len(x)); w[-1] = s.ew
        for k, p in ((0, a), (-1, b)):
            if p is not None: x[k] = p; w[k] = 0
        for _ in range(it):
            for q in (0, 1): i = np.arange(q, len(x) - 1, 2); d = x[i + 1] - x[i]; l = np.linalg.norm(d, axis=1); W = np.maximum(w[i] + w[i + 1], 1e-9); c = ((l - s.L[i]) / l / W)[:, None] * d; x[i] += w[i][:, None] * c; x[i + 1] -= w[i + 1][:, None] * c
        m = (x[:-2] + x[2:]) / 2 - x[1:-1]; x[1:-1] += (w[1:-1] * s.b * .1)[:, None] * m
        for px, py, pr, ph in posts:                                    # legs, trunks of trees: the rope goes round them
            d = x[:, :2] - (px, py); l = np.linalg.norm(d, axis=1); q = (l < pr + s.r) & (x[:, 2] < ph) & (w > 0); x[q, :2] += d[q] / np.maximum(l[q], 1e-6)[:, None] * (pr + s.r - l[q])[:, None]
        if ground is not None:
            z = np.array([ground(p[0], p[1]) for p in x]) + s.r; h = np.maximum(0, z - x[:, 2]) * (w > 0); on = h > 0; x[on, 2] = z[on]; mv = x - x0; l = np.linalg.norm(mv[:, :2], axis=1); k = np.minimum(1, mu * (h + 2e-4) / np.maximum(l, 1e-9)) * on; x[:, :2] -= mv[:, :2] * k[:, None]
        s.v = (x - x0) / dt; s.x = x
