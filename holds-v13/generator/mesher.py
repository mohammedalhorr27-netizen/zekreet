"""SDF -> watertight, print-ready triangle mesh.

Pipeline
  1. narrow-band sampling: coarse grid, then fine samples only in blocks
     that can contain the surface (5-10x fewer evaluations);
  2. marching cubes (scikit-image, Lewiner) on the fine grid;
  3. Newton projection of every vertex onto the exact implicit surface,
     so the mesh is not stair-stepped by the voxel grid;
  4. quadric decimation to a sane triangle budget (curvature-aware);
  5. exact booleans in manifold3d: flat base plane, true-cylinder bolt
     and screw holes;
  6. verification: manifold/watertight, genus, volume, bbox, normals.
"""
import numpy as np
from skimage.measure import marching_cubes
import manifold3d as m3
import fast_simplification


def sample(f, lo, hi, h, block=8):
    lo = np.asarray(lo, float); hi = np.asarray(hi, float)
    n = np.ceil((hi - lo) / h).astype(int) + 1
    nb = np.ceil((n - 1) / block).astype(int)
    n = nb * block + 1
    H = h * block
    # coarse samples at block corners
    cx, cy, cz = [lo[i] + H * np.arange(nb[i] + 1) for i in range(3)]
    C = np.stack(np.meshgrid(cx, cy, cz, indexing='ij'), -1).reshape(-1, 3)
    dc = f(C).reshape(nb[0] + 1, nb[1] + 1, nb[2] + 1)
    lim = 1.6 * H * np.sqrt(3)  # generous: smooth/warped fields are not exact
    near = np.abs(dc) < lim
    act = np.zeros(nb, bool)
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                act |= near[dx:dx + nb[0], dy:dy + nb[1], dz:dz + nb[2]]
    # default: sign of nearest coarse corner, far magnitude
    F = np.empty(n, np.float32)
    idx = (np.arange(n[0]) + block // 2) // block
    idy = (np.arange(n[1]) + block // 2) // block
    idz = (np.arange(n[2]) + block // 2) // block
    F[:] = np.sign(dc[idx][:, idy][:, :, idz]) * lim
    bi = np.argwhere(act)
    g = np.arange(block + 1)
    loc = np.stack(np.meshgrid(g, g, g, indexing='ij'), -1).reshape(-1, 3)
    chunk = max(1, 3_000_000 // len(loc))
    for s in range(0, len(bi), chunk):
        b = bi[s:s + chunk]
        ijk = (b[:, None, :] * block + loc[None]).reshape(-1, 3)
        P = lo + ijk * h
        F[ijk[:, 0], ijk[:, 1], ijk[:, 2]] = f(P)
    return F, lo, n, act.mean()


def project(f, V, iters=3, eps=1e-3, maxstep=0.5):
    for _ in range(iters):
        d = f(V)
        g = np.zeros_like(V)
        for k in range(3):
            e = np.zeros(3); e[k] = eps
            g[:, k] = (f(V + e) - f(V - e)) / (2 * eps)
        g2 = np.maximum((g * g).sum(1), 1e-9)
        step = -(d / g2)[:, None] * g
        L = np.linalg.norm(step, axis=1)
        step *= np.minimum(1, maxstep / np.maximum(L, 1e-12))[:, None]
        V = V + step
    return V


def to_manifold(V, T):
    return m3.Manifold(m3.Mesh(vert_properties=np.asarray(V, np.float32),
                               tri_verts=np.asarray(T, np.uint32)))


def surface(f, lo, hi, h=0.4, target_tris=150_000, project_iters=2):
    F, lo, n, frac = sample(f, lo, hi, h)
    V, T, _, _ = marching_cubes(F, 0.0, spacing=(h, h, h), allow_degenerate=False)
    V = V + lo
    # skimage winding is already outward for a neg-inside field sampled on (x,y,z)
    V = project(f, V, iters=project_iters)
    raw = len(T)
    if len(T) > target_tris:
        V2, T2 = fast_simplification.simplify(V.astype(np.float32), T.astype(np.int64),
                                              target_reduction=1 - target_tris / len(T), agg=7)
        try:
            M = to_manifold(V2, T2)
            if M.status() == m3.Error.NoError and not M.is_empty():
                return M, raw, frac
        except Exception:
            pass
    return to_manifold(V, T), raw, frac


def cylinder(r, z0, z1, x=0.0, y=0.0, seg=128):
    return m3.Manifold.cylinder(z1 - z0, r, r, seg).translate((x, y, z0))


def cone(r0, r1, z0, z1, x=0.0, y=0.0, seg=128):
    return m3.Manifold.cylinder(z1 - z0, r0, r1, seg).translate((x, y, z0))


def mesh_arrays(M):
    m = M.to_mesh()
    return np.asarray(m.vert_properties)[:, :3].astype(np.float64), np.asarray(m.tri_verts).astype(np.int64)


def check(M):
    V, T = mesh_arrays(M)
    # every undirected edge must be shared by exactly two faces with opposite direction
    e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])
    key = e[:, 0] * len(V) + e[:, 1]
    rev = e[:, 1] * len(V) + e[:, 0]
    uk, cnt = np.unique(key, return_counts=True)
    dup = int((cnt > 1).sum())
    unpaired = int((~np.isin(key, rev)).sum())
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    vol = float(np.einsum('ij,ij->i', a, np.cross(b, c)).sum() / 6)
    area = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2
    euler = len(V) - len(uk) // 2 * 1 - 0  # placeholder replaced below
    E = len(uk) // 1
    # with paired directed edges, undirected edges = directed/2
    euler = len(V) - len(e) // 2 + len(T)
    return dict(tris=len(T), verts=len(V), volume=vol, dup_edges=dup, open_edges=unpaired,
                euler=int(euler), genus=int((2 - euler) // 2), min_area=float(area.min()),
                bbox_min=V.min(0).tolist(), bbox_max=V.max(0).tolist(),
                watertight=(dup == 0 and unpaired == 0 and vol > 0))


def write_stl(M, path, name='zekreetboard'):
    V, T = mesh_arrays(M)
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    nrm = np.cross(b - a, c - a)
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
    rec = np.zeros(len(T), dtype=[('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
    rec['n'] = nrm
    rec['v'] = np.stack([a, b, c], 1)
    with open(path, 'wb') as fh:
        hdr = name.encode()[:80].ljust(80, b' ')
        fh.write(hdr)
        fh.write(np.uint32(len(T)).tobytes())
        fh.write(rec.tobytes())


def clean(M, weld=5e-3, max_pass=6):
    """Remove sliver triangles left by booleans so the file stays watertight
    after a slicer merges vertices by float32 position:
      * weld vertices closer than `weld` mm (zero-length edges collapse);
      * flip the longest edge of 'needle' triangles (vertex on the opposite edge).
    Returns a new Manifold (manifold3d re-validates the topology)."""
    from scipy.spatial import cKDTree
    V, T = mesh_arrays(M)
    V = V.astype(np.float32).astype(np.float64)
    for _ in range(max_pass):
        # --- weld
        pairs = cKDTree(V).query_pairs(weld, output_type='ndarray')
        if len(pairs):
            parent = np.arange(len(V))
            def find(a):
                while parent[a] != a:
                    parent[a] = parent[parent[a]]; a = parent[a]
                return a
            for a, b in pairs:
                ra, rb = find(a), find(b)
                if ra != rb:
                    parent[max(ra, rb)] = min(ra, rb)
            root = np.array([find(i) for i in range(len(V))])
            T = root[T]
            T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]
        # --- needle flips
        a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
        area2 = np.linalg.norm(np.cross(b - a, c - a), axis=1)
        L = np.stack([np.linalg.norm(b - a, axis=1), np.linalg.norm(c - b, axis=1), np.linalg.norm(a - c, axis=1)], 1)
        h = area2 / np.maximum(L.max(1), 1e-12)          # smallest altitude
        bad = np.nonzero(h < 1e-4)[0]
        if len(bad) == 0 and len(pairs) == 0:
            break
        if len(bad):
            # directed edge -> triangle map
            e = {}
            for t_i, (x, y, z) in enumerate(T):
                e[(x, y)] = t_i; e[(y, z)] = t_i; e[(z, x)] = t_i
            used = set()
            for t_i in bad:
                if t_i in used:
                    continue
                k = int(np.argmax(L[t_i]))              # longest edge (k -> k+1)
                tri = T[t_i]
                p, q, r = tri[k], tri[(k + 1) % 3], tri[(k + 2) % 3]
                o = e.get((q, p))
                if o is None or o in used:
                    continue
                ot = T[o]
                s = [v for v in ot if v != p and v != q][0]
                if (r, s) in e or (s, r) in e or r == s:
                    continue                            # flip would make a non-manifold edge
                # flip edge p-q to r-s
                T[t_i] = (r, p, s)
                T[o] = (s, q, r)
                for k_ in ((p, q), (q, r), (r, p), (q, p), (p, s), (s, q)):
                    e.pop(k_, None)
                e[(r, p)] = t_i; e[(p, s)] = t_i; e[(s, r)] = t_i
                e[(s, q)] = o; e[(q, r)] = o; e[(r, s)] = o
                used.add(t_i); used.add(o)
    T = T[np.unique(np.sort(T, 1), axis=0, return_index=True)[1]]
    try:
        out = to_manifold(V, T)
        if out.status() == m3.Error.NoError and not out.is_empty() and abs(out.volume() - M.volume()) < 1e-3 * M.volume():
            return out
    except Exception:
        pass
    return M
