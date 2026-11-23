"""Hold footprints: exact port of polyShape()/smoothPoly() from the v7 page so
the new solids keep the footprints the app and shop drawings already use."""
import math
import numpy as np


def rng_from(seed):
    st = [seed & 0xFFFFFFFF]

    def imul(a, b):
        return (a * b) & 0xFFFFFFFF

    def u():
        s = (st[0] + 0x6D2B79F5) & 0xFFFFFFFF
        st[0] = s
        t = imul(s ^ (s >> 15), 1 | s)
        t = ((t + imul(t ^ (t >> 7), 61 | t)) & 0xFFFFFFFF) ^ t
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296
    return u


def poly_shape(shape, W, H, u):
    hw, hh = W / 2, H / 2
    A = lambda n: [i / n * math.pi * 2 for i in range(n)]
    sg = lambda v: (v > 0) - (v < 0)

    def se(n, e):
        return [[hw * sg(math.cos(a)) * abs(math.cos(a)) ** (2 / e), hh * sg(math.sin(a)) * abs(math.sin(a)) ** (2 / e)] for a in A(n)]
    if shape in ('rect', 'sq'):
        p = se(64, 6)
    elif shape == 'hex':
        p = [[hw * math.cos(a), hh * math.sin(a) * 1.155] for a in A(6)]
    elif shape == 'dia':
        p = [[0, -hh], [hw, 0], [0, hh], [-hw, 0]]
    elif shape == 'chev':
        p = [[-hw, hh], [-hw * .4, hh], [0, hh * .4], [hw * .4, hh], [hw, hh], [0, -hh]]
    elif shape == 'chevu':
        p = [[-hw, -hh], [0, hh], [hw, -hh], [hw * .4, -hh], [0, -hh * .4], [-hw * .4, -hh]]
    elif shape in ('cres', 'cresf'):
        s_, t_ = 0.8, 1.1
        k = 2 / (s_ + t_)
        q = []
        for i in range(25):
            x = -1 + i / 12
            q.append([x * hw, ((s_ * x * x - s_ / 2) - t_ / 2) * k * hh])
        for i in range(24, -1, -1):
            x = -1 + i / 12
            q.append([x * hw, ((s_ * x * x - s_ / 2) + t_ / 2) * k * hh])
        p = [[x, -z] for x, z in q] if shape == 'cresf' else q
    elif shape == 'tear':
        p = [[hw * math.cos(a) * (0.35 + 0.65 * (math.sin(a) + 1) / 2), hh * math.sin(a)] for a in A(64)]
    elif shape == 'drop':
        p = [[hw * math.cos(a) * (0.12 + 0.88 * ((math.sin(a) + 1) / 2) ** 0.6), hh * math.sin(a)] for a in A(64)]
    elif shape == 'star':
        p = []
        for a in A(80):
            r = 0.74 + 0.26 * math.cos(5 * (a - math.pi / 2))
            p.append([hw * r * math.cos(a), hh * r * math.sin(a)])
    elif shape in ('kid', 'j'):
        p = []
        for a in A(64):
            d = math.atan2(math.sin(a + math.pi / 2), math.cos(a + math.pi / 2))
            p.append([hw * math.cos(a), hh * math.sin(a) + 0.4 * hh * math.exp(-((d / 0.7) ** 2))])
        if shape == 'j':
            p = [[x * (1 + 0.25 * z / hh), z] for x, z in p]
    elif shape == 'blob':
        hs = []
        for k in (2, 3, 4, 5):
            hs.append((k, (0.3 / k) * (u() * 2 - 1), u() * math.pi * 2))
        p = []
        for a in A(64):
            r = 1 + sum(q[1] * math.cos(q[0] * a + q[2]) for q in hs)
            p.append([hw * r * math.cos(a), hh * r * math.sin(a)])
    elif shape == 's':
        p = []
        for a in A(64):
            x = hw * math.cos(a)
            p.append([x, hh * 0.8 * math.sin(a) + 0.2 * hh * math.sin(math.pi * x / hw)])
    elif shape == 't':
        p = [[-hw, hh], [hw, hh], [hw, hh * .25], [hw * .35, hh * .25], [hw * .35, -hh], [-hw * .35, -hh], [-hw * .35, hh * .25], [-hw, hh * .25]]
    elif shape == 'l':
        p = [[-hw, hh], [-hw * .1, hh], [-hw * .1, -hh * .1], [hw, -hh * .1], [hw, -hh], [-hw, -hh]]
    elif shape == 'shield':
        p = [[-hw, hh], [hw, hh], [hw, -hh * .1], [0, -hh], [-hw, -hh * .1]]
    elif shape == 'trap':
        p = [[-hw, hh], [hw, hh], [hw * .65, -hh], [-hw * .65, -hh]]
    elif shape == 'para':
        p = [[-hw * .6, hh], [hw, hh], [hw * .6, -hh], [-hw, -hh]]
    elif shape == 'slash':
        p = [[-hw * .3, hh], [hw, hh * .3], [hw * .3, -hh], [-hw, -hh * .3]]
    elif shape == 'half':
        p = [[hw * math.cos(i / 32 * math.pi), -hh + 2 * hh * math.sin(i / 32 * math.pi)] for i in range(33)]
    elif shape == 'tri':
        p = [[-hw, -hh], [hw, -hh], [-hw, hh]]
    elif shape == 'teq':
        p = [[0, hh], [hw, -hh], [-hw, -hh]]
    else:
        p = [[hw * math.cos(a), hh * math.sin(a)] for a in A(64)]
    A2 = cx = cz = 0.0
    for i in range(len(p)):
        x1, z1 = p[i]
        x2, z2 = p[(i + 1) % len(p)]
        c = x1 * z2 - x2 * z1
        A2 += c; cx += (x1 + x2) * c; cz += (z1 + z2) * c
    cx /= 3 * A2; cz /= 3 * A2
    out = np.array([[x - cx, z - cz] for x, z in p])
    if A2 < 0:  # keep counter-clockwise
        out = out[::-1]
    return out


def smooth_poly(p, sp, R):
    q = []
    n_ = len(p)
    for i in range(n_):
        a, b = p[i], p[(i + 1) % n_]
        n = max(1, math.ceil(math.hypot(b[0] - a[0], b[1] - a[1]) / sp))
        for k in range(n):
            q.append([a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n])
    q = np.array(q)
    it = round(R * R / (0.5 * sp * sp))
    for _ in range(it):
        q = 0.25 * np.roll(q, 1, 0) + 0.5 * q + 0.25 * np.roll(q, -1, 0)
    return q


def footprint(h):
    u = rng_from(h['n'] * 7919 + 311)
    raw = poly_shape(h['shape'], h['W'], h['H'], u)
    return smooth_poly(raw, 1.0, 6 if h['mt'] == 'pinch' else 5), u
