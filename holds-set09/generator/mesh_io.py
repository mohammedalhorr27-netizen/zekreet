"""Set 08 • mesh helpers derived from Zekreet holds-v13, cc22a40."""
import numpy as np, manifold3d as m3
def to_manifold(V, T):
    return m3.Manifold(m3.Mesh(vert_properties=np.asarray(V, np.float32),
                               tri_verts=np.asarray(T, np.uint32)))


def mesh_arrays(M):
    m = M.to_mesh()
    return np.asarray(m.vert_properties)[:, :3].astype(np.float64), np.asarray(m.tri_verts).astype(np.int64)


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
SEG = {'a': ((0, 7), (4, 7)), 'b': ((4, 7), (4, 3.5)), 'c': ((4, 3.5), (4, 0)), 'd': ((0, 0), (4, 0)),
       'e': ((0, 0), (0, 3.5)), 'f': ((0, 3.5), (0, 7)), 'g': ((0, 3.5), (4, 3.5))}
DIGITS = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '7': 'abc',
          '8': 'abcdefg', '9': 'abcdfg'}


def _stroke(p0, p1, w):
    p0 = np.asarray(p0, float); p1 = np.asarray(p1, float)
    d = p1 - p0
    L = np.linalg.norm(d)
    t = d / L; n = np.array([-t[1], t[0]]) * w / 2
    a, b = p0 - t * w / 2, p1 + t * w / 2
    return [tuple(a - n), tuple(b - n), tuple(b + n), tuple(a + n)]


def text_section(txt, w=1.3):
    polys = []
    x = 0.0
    for ch in txt:
        for sgm in DIGITS[ch]:
            p0, p1 = SEG[sgm]
            polys.append(_stroke((p0[0] + x, p0[1]), (p1[0] + x, p1[1]), w))
        x += 6.2
    ax = x + 1.0                                     # arrow pointing up the wall (+y)
    for p0, p1 in (((ax, 0), (ax, 7)), ((ax - 2.2, 4.6), (ax, 7)), ((ax + 2.2, 4.6), (ax, 7))):
        polys.append(_stroke(p0, p1, w))
    cs = None
    for pl in polys:
        c = m3.CrossSection([pl])
        cs = c if cs is None else cs + c
    return cs, ax + 2.2 + 0.7, 7.0 + 0.7


