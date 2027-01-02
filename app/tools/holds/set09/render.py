# Mesh helpers for build09.py, the same code as tools/holds/set04/build_app04.py: read an STL, its outline, and a small picture.
import math, struct
import numpy as np

def stl(p):
    b = open(p, 'rb').read(); n = struct.unpack('<I', b[80:84])[0]
    a = np.frombuffer(b[84:84 + n * 50], dtype=np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]))
    return a['v'].reshape(-1, 3, 3).astype(np.float64)

N = 48
def outline(T):
    V = T.reshape(-1, 3); ang = np.arctan2(V[:, 1], V[:, 0]) % (2 * np.pi); r = np.hypot(V[:, 0], V[:, 1])
    k = np.round(ang / (2 * np.pi) * N).astype(int) % N
    rad = np.zeros(N); np.maximum.at(rad, k, r)
    for _ in range(2):   # fill empty bins from neighbours
        z = rad == 0; rad[z] = np.maximum(np.roll(rad, 1), np.roll(rad, -1))[z]
    return rad
def lipmask(t):
    th = np.arange(N) / N * 2 * np.pi
    if t in ('chip', 'smear'): return np.zeros(N, int)
    if t == 'pinch': return ((np.abs(np.cos(th)) > 0.8) * 9).astype(int)
    return ((np.sin(th) > 0.55) * 9).astype(int)   # the grip is on top in the hold's own frame (rot 0 = downpull)

def render(T, rgb, view, px=300, mm=150.0):
    """splat render of a triangle mesh: centroids, vertices and edge midpoints into a z-buffer, Lambert shading"""
    ss = 2; W = px * ss; s = W / mm
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    B = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1], [1/3, 1/3, 1/3], [.5, .5, 0], [0, .5, .5], [.5, 0, .5],
                  [2/3, 1/6, 1/6], [1/6, 2/3, 1/6], [1/6, 1/6, 2/3], [.4, .4, .2], [.2, .4, .4], [.4, .2, .4]])
    E = np.einsum('bk,tkd->tbd', B, T).reshape(-1, 3); Nn = np.repeat(n, len(B), 0)
    if view == 'three':   # from above the grip, tilted toward the viewer
        a = math.radians(-50); Rx = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
        b = math.radians(-20); Ry = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
        R = Ry @ Rx; E = E @ R.T; Nn = Nn @ R.T
        E[:, 1] -= (E[:, 1].max() + E[:, 1].min()) / 2
    f = Nn[:, 2] > -0.05; E, Nn = E[f], Nn[f]   # back faces can't be seen
    x = np.round(W / 2 + E[:, 0] * s).astype(int); y = np.round(W / 2 - E[:, 1] * s).astype(int)
    ok = (x >= 0) & (x < W) & (y >= 0) & (y < W); x, y, z, Nn = x[ok], y[ok], E[ok, 2], Nn[ok]
    o = np.argsort(z); x, y, Nn = x[o], y[o], Nn[o]   # nearest (largest z) written last
    img = np.zeros((W, W, 4)); L = np.array([-0.35, 0.55, 0.76]); L /= np.linalg.norm(L)
    sh = np.clip(Nn @ L, 0, 1) * 0.7 + 0.3 * np.clip(Nn[:, 2], 0, 1) + 0.12
    img[y, x, :3] = np.clip(np.outer(np.clip(sh, 0, 1.15), rgb), 0, 255); img[y, x, 3] = 255
    for _ in range(3):   # close pinholes between splats
        a = img[:, :, 3] == 0; best = np.zeros_like(img)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            sh2 = np.roll(np.roll(img, dy, 0), dx, 1); take = a & (sh2[:, :, 3] > 0) & (best[:, :, 3] == 0); best[take] = sh2[take]
        cnt = sum((np.roll(np.roll(img[:, :, 3], dy, 0), dx, 1) > 0).astype(int) for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        fill = a & (cnt >= 2); img[fill] = best[fill]
    return img.reshape(px, ss, px, ss, 4).mean((1, 3))

def hexrgb(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


def finer(T, edge=1.0):
    """Set 09's meshes have large flat triangles: halve the longest edge until the splats in render() leave no gaps"""
    done = []
    while len(T):
        e = np.linalg.norm(T - np.roll(T, -1, 1), axis=2); k = e.argmax(1); big = e[np.arange(len(T)), k] > edge
        done.append(T[~big]); T, k = T[big], k[big]
        if len(T):
            n = np.arange(len(T)); a, b, c = T[n, k], T[n, (k + 1) % 3], T[n, (k + 2) % 3]; m = (a + b) / 2
            T = np.concatenate([np.stack((a, m, c), 1), np.stack((m, b, c), 1)])
    return np.concatenate(done)

def picture(T, hex, h, out):
    from PIL import Image
    mm = max(150.0, max(float(h['X']), float(h['Y'])) * 1.12); rgb = hexrgb(hex); T = finer(T)
    im = np.concatenate([render(T, rgb, 'face', 300, mm), render(T, rgb, 'three', 300, mm)], 1)
    Image.fromarray(im.astype(np.uint8), 'RGBA').save(out, 'WEBP', quality=72, method=6)
