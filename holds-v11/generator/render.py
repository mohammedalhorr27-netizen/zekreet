"""Small z-buffer rasteriser (numba) for verification renders of meshes."""
import numpy as np
from numba import njit
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


@njit(cache=True)
def _raster(S, Z, nrm, T, img, zb, W, H):
    for t in range(T.shape[0]):
        a, b, c = T[t, 0], T[t, 1], T[t, 2]
        x0, y0, z0 = S[a, 0], S[a, 1], Z[a]
        x1, y1, z1 = S[b, 0], S[b, 1], Z[b]
        x2, y2, z2 = S[c, 0], S[c, 1], Z[c]
        den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(den) < 1e-12:
            continue
        mnx = max(int(min(x0, x1, x2)), 0); mxx = min(int(max(x0, x1, x2)) + 1, W - 1)
        mny = max(int(min(y0, y1, y2)), 0); mxy = min(int(max(y0, y1, y2)) + 1, H - 1)
        for py in range(mny, mxy + 1):
            for px in range(mnx, mxx + 1):
                fx = px + 0.5; fy = py + 0.5
                l0 = ((y1 - y2) * (fx - x2) + (x2 - x1) * (fy - y2)) / den
                l1 = ((y2 - y0) * (fx - x2) + (x0 - x2) * (fy - y2)) / den
                l2 = 1 - l0 - l1
                if l0 < 0 or l1 < 0 or l2 < 0:
                    continue
                z = l0 * z0 + l1 * z1 + l2 * z2
                if z < zb[py, px]:
                    zb[py, px] = z
                    for k in range(3):
                        img[py, px, k] = l0 * nrm[a, k] + l1 * nrm[b, k] + l2 * nrm[c, k]


@njit(cache=True)
def _crease(T, fn, start, faces, out, cosmax):
    for f in range(T.shape[0]):
        for k in range(3):
            v = T[f, k]
            sx = 0.0; sy = 0.0; sz = 0.0
            for q in range(start[v], start[v + 1]):
                g = faces[q]
                d = fn[f, 0] * fn[g, 0] + fn[f, 1] * fn[g, 1] + fn[f, 2] * fn[g, 2]
                L = np.sqrt((fn[f] ** 2).sum() * (fn[g] ** 2).sum()) + 1e-30
                if d / L > cosmax:
                    sx += fn[g, 0]; sy += fn[g, 1]; sz += fn[g, 2]
            out[f, k, 0] = sx; out[f, k, 1] = sy; out[f, k, 2] = sz


def crease_normals(V, T, angle=40):
    """Per-corner normals averaged only across faces within `angle` degrees,
    so sharp edges (lip-to-back, base) shade crisply."""
    fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    order = np.argsort(T.ravel(), kind='stable')
    faces = (order // 3).astype(np.int64)
    cnt = np.bincount(T.ravel(), minlength=len(V))
    start = np.concatenate([[0], np.cumsum(cnt)]).astype(np.int64)
    out = np.zeros((len(T), 3, 3))
    _crease(T.astype(np.int64), fn, start, faces, out, np.cos(np.radians(angle)))
    return out


def view(V, T, az, el, size=520, color=(0.80, 0.55, 0.40), flat=False, scale=None, center=None):
    """Orthographic render. az/el in degrees; returns RGB float image."""
    a, e = np.radians(az), np.radians(el)
    fwd = -np.array([np.cos(e) * np.sin(a), -np.cos(e) * np.cos(a), np.sin(e)])  # camera looks along fwd
    up0 = np.array([0, 0, 1.0]) if abs(el) < 89 else np.array([0, 1.0, 0])
    right = np.cross(fwd, up0); right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    if center is None:
        center = (V.min(0) + V.max(0)) / 2
    Q = V - center
    sx, sy, sz = Q @ right, Q @ up, Q @ fwd
    if scale is None:
        scale = 0.86 * size / max(np.ptp(sx), np.ptp(sy), 1e-6)
    S = np.stack([size / 2 + sx * scale, size / 2 - sy * scale], 1)
    if flat:
        fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
        fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12)
        V2 = V[T].reshape(-1, 3); T2 = np.arange(len(V2)).reshape(-1, 3)
        N = np.repeat(fn, 3, 0); S = S[T].reshape(-1, 2); sz = sz[T].reshape(-1)
        T = T2
    else:
        N = crease_normals(V, T).reshape(-1, 3)
        S = S[T].reshape(-1, 2); sz = sz[T].reshape(-1)
        T = np.arange(len(N)).reshape(-1, 3)
    img = np.zeros((size, size, 3)); zb = np.full((size, size), np.inf)
    _raster(S.astype(np.float64), sz.astype(np.float64), N.astype(np.float64), T.astype(np.int64), img, zb, size, size)
    mask = np.isfinite(zb)
    n = img / np.maximum(np.linalg.norm(img, axis=2, keepdims=True), 1e-9)
    L1 = -fwd * 0.45 + up * 0.75 + right * -0.45; L1 /= np.linalg.norm(L1)
    L2 = right * 0.8 - fwd * 0.3; L2 /= np.linalg.norm(L2)
    dif = np.clip(n @ L1, 0, 1) * 0.75 + np.clip(n @ L2, 0, 1) * 0.25
    h = (L1 - fwd); h /= np.linalg.norm(h)
    spec = np.clip(n @ h, 0, 1) ** 40 * 0.35
    col = np.asarray(color)[None, None] * (0.22 + dif[..., None]) + spec[..., None]
    out = np.ones((size, size, 3)) * np.array([0.93, 0.92, 0.89])
    out[mask] = np.clip(col[mask], 0, 1)
    return out, scale


VIEWS = [('face-on (as on the wall)', 0, 89.9), ('3/4 from above', 150, 40), ('from above the grip', 180, 12), ('side profile', 90, 0)]


def sheet(V, T, title, path, info=''):
    fig, ax = plt.subplots(1, 4, figsize=(16, 4.6))
    sc = None
    for k, (nm, az, el) in enumerate(VIEWS):
        im, s = view(V, T, az, el, scale=None)
        ax[k].imshow(im); ax[k].set_title(nm, fontsize=9); ax[k].axis('off')
    fig.suptitle(title + ('\n' + info if info else ''), fontsize=10)
    fig.tight_layout()
    fig.savefig(path, dpi=80)
    plt.close(fig)
