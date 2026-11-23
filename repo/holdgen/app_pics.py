"""Hold pictures for the Zekreet app (src/holds/H###.webp), rendered from the final STL files.

Each picture is one 2:1 sprite with a transparent background:
  left half   face-on, as you see the hold on the wall, centred on its fixing point (the T-nut), so the app
              can turn it by the hold's board rotation and it matches the board drawing;
  right half  three-quarter view from above the grip, which shows the incut and the depth.
The hold is drawn in its family's two colours: the face colour over the base colour, split at 40 % of its
height, the same split as the app's family swatch.
Run: python app_pics.py [app_dir]   (writes <app_dir>/src/holds/, about 2.5 MB for 180 holds)
"""
import glob, json, math, os, sys
import numpy as np
import trimesh
from PIL import Image
from holds import Hold
from render import _raster, crease_normals

HERE = os.path.dirname(os.path.abspath(__file__))
STL = os.path.join(HERE, '..', 'print', 'stl')
PX = 300          # pixels per view (the hold card shows each view at about 150 CSS px, so this is 2x)
SS = 3            # supersampling for smooth edges
FAM = {  # face colour, base colour: the app's family table (src/data.js fam)
    'CS': ('#e9c46a', '#1f1d36'), 'DR': ('#ecd2b4', '#b86c52'), 'DN': ('#ff3d7f', '#1b1b20'), 'ZL': ('#efe8da', '#c49a62'),
    'DT': ('#f4f1ea', '#161514'), 'MS': ('#f0bf2a', '#2c2b29'), 'JF': ('#ff5a1f', '#161514'), 'ZX': ('#d9b28a', '#7a3a1c'),
}


def rgb(h):
    c = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255.0
    c = c ** 2.2                                  # to linear light
    return np.maximum(c, 0.018)                   # near-black bases keep a little shading so the form reads


def frame(az, el):
    a, e = math.radians(az), math.radians(el)
    fwd = -np.array([math.cos(e) * math.sin(a), -math.cos(e) * math.cos(a), math.sin(e)])
    up0 = np.array([0, 0, 1.0]) if abs(el) < 89 else np.array([0, 1.0, 0])
    right = np.cross(fwd, up0); right /= np.linalg.norm(right)
    return fwd, right, np.cross(right, fwd)


def shoot(V, T, N, Zw, az, el, center, scale, size):
    """Rasterise; returns normal image, world-height image and coverage mask."""
    fwd, right, up = frame(az, el)
    Q = V - center
    S = np.stack([size / 2 + (Q @ right) * scale, size / 2 - (Q @ up) * scale], 1)
    sz = Q @ fwd
    S3 = S[T].reshape(-1, 2).astype(np.float64); z3 = sz[T].reshape(-1).astype(np.float64)
    T3 = np.arange(len(S3)).reshape(-1, 3).astype(np.int64)
    img = np.zeros((size, size, 3)); zb = np.full((size, size), np.inf)
    _raster(S3, z3, N.astype(np.float64), T3, img, zb, size, size)
    att = np.zeros((size, size, 3)); zb2 = np.full((size, size), np.inf)
    _raster(S3, z3, np.repeat(Zw[T].reshape(-1, 1), 3, 1).astype(np.float64), T3, att, zb2, size, size)
    return img, att[..., 0], np.isfinite(zb), (fwd, right, up)


def shade(img, zimg, mask, axes, face, base, zsplit):
    fwd, right, up = axes
    n = img / np.maximum(np.linalg.norm(img, axis=2, keepdims=True), 1e-9)
    L1 = -fwd * 0.55 + up * 0.70 - right * 0.45; L1 /= np.linalg.norm(L1)     # key light, upper left
    L2 = right * 0.7 - fwd * 0.4 - up * 0.2; L2 /= np.linalg.norm(L2)          # fill, lower right
    dif = np.clip(n @ L1, 0, 1) * 0.78 + np.clip(n @ L2, 0, 1) * 0.22
    h = L1 - fwd; h /= np.linalg.norm(h)
    spec = np.clip(n @ h, 0, 1) ** 30 * 0.22
    rim = np.clip(1 - np.abs(n @ -fwd), 0, 1) ** 3 * 0.10                       # soft edge light so dark bases read
    t = np.clip((zimg - zsplit + 0.8) / 1.6, 0, 1)[..., None]
    col = base * (1 - t) + face * t
    lin = col * (0.20 + dif[..., None]) + spec[..., None] + rim[..., None]
    srgb = np.clip(lin, 0, 1) ** (1 / 2.2)
    return np.where(mask[..., None], srgb, 0)


def down(rgbimg, mask, k):
    """Box-filter supersampled colour with premultiplied alpha."""
    H, W = mask.shape
    a = mask.astype(np.float64)
    pre = rgbimg * a[..., None]
    pre = pre.reshape(H // k, k, W // k, k, 3).mean((1, 3)); a = a.reshape(H // k, k, W // k, k).mean((1, 3))
    col = pre / np.maximum(a[..., None], 1e-9)
    return np.dstack([np.clip(col, 0, 1), a])


def picture(path, fam, anchor):
    m = trimesh.load(path)
    V = np.asarray(m.vertices, np.float64); T = np.asarray(m.faces, np.int64)
    N = crease_normals(V, T, 38).reshape(-1, 3)
    Zw = V[:, 2]; H = Zw.max()
    face, base = (rgb(c) for c in FAM[fam])
    zsplit = 0.4 * H
    big = PX * SS
    # face-on: centred on the fixing point; scaled so the hold fits in a circle, which any rotation keeps in frame
    c0 = np.array([anchor[0], anchor[1], H / 2])
    R = np.max(np.hypot(V[:, 0] - anchor[0], V[:, 1] - anchor[1]))
    img, zi, mk, ax = shoot(V, T, N, Zw, 0, 89.9, c0, 0.47 * big / R, big)
    left = down(shade(img, zi, mk, ax, face, base, zsplit), mk, SS)
    # three-quarter from above the grip, fitted to the frame
    fwd, right, up = frame(152, 34)
    Q = V - (V.min(0) + V.max(0)) / 2
    sx, sy = Q @ right, Q @ up
    cen = (V.min(0) + V.max(0)) / 2 + right * (sx.max() + sx.min()) / 2 + up * (sy.max() + sy.min()) / 2
    sc = 0.90 * big / max(np.ptp(sx), np.ptp(sy))
    img, zi, mk, ax = shoot(V, T, N, Zw, 152, 34, cen, sc, big)
    right_ = down(shade(img, zi, mk, ax, face, base, zsplit), mk, SS)
    return np.concatenate([left, right_], 1)


def main(app):
    specs = json.load(open(os.path.join(HERE, 'holds.json')))
    rep = {os.path.basename(f)[:-5]: json.load(open(f)) for f in glob.glob(os.path.join(HERE, '..', 'print', 'report', '*.json'))}
    out = os.path.join(app, 'src', 'holds')
    os.makedirs(out, exist_ok=True)
    only = set(sys.argv[2:])
    total = 0
    for s in specs:
        if only and s['id'] not in only:
            continue
        bolt = [q for q in rep[s['id']]['hardware'] if q['t'] == 'bolt']
        if bolt:
            anchor = (bolt[0]['x'], bolt[0]['y'])
        else:
            H = Hold(s); H.build_details(); anchor = H.centroid()
        f = glob.glob(os.path.join(STL, s['id'] + '_*.stl'))[0]
        im = picture(f, s['th'], anchor)
        dst = os.path.join(out, s['id'] + '.webp')
        Image.fromarray((im * 255 + 0.5).astype(np.uint8), 'RGBA').save(dst, 'WEBP', quality=80, alpha_quality=70, method=6)
        total += os.path.getsize(dst)
    print(f'{len(only) or len(specs)} pictures, {total / 1e6:.2f} MB, in {out}')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..', 'zk-app', 'zekreet-board-mobile-2.0'))
