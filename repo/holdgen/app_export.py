"""Export the v8 holds for the Zekreet app's hold pipeline (tools/holds/v8/holds-v8.json).

Per hold: the front-view outline as 48 radii around the fixing point (the T-nut the hold sits on: the
M10 bolt, or the footprint centre for screw-on holds), the grip weight around the outline, size,
volume, fixings and as-built grip data.  Radii use the app's convention (build_data.front()):
arr[m] = R(pi - 2*pi*m/48), R measured counter-clockwise from +x in the front view, y up.
"""
import json, math, os, glob, sys
import numpy as np
from holds import Hold

HERE = os.path.dirname(os.path.abspath(__file__))
N = 48


def ray_max(poly, ox, oy, th):
    dx, dy = math.cos(th), math.sin(th)
    a = poly; b = np.roll(poly, -1, 0)
    ex, ey = b[:, 0] - a[:, 0], b[:, 1] - a[:, 1]
    den = dx * ey - dy * ex
    with np.errstate(divide='ignore', invalid='ignore'):
        t = ((a[:, 0] - ox) * ey - (a[:, 1] - oy) * ex) / den
        u = ((a[:, 0] - ox) * dy - (a[:, 1] - oy) * dx) / den
    ok = (np.abs(den) > 1e-12) & (t > 0) & (u >= 0) & (u <= 1)
    if not ok.any():
        return 0.0, None
    k = int(np.argmax(np.where(ok, t, -1)))
    n = np.array([ey[k], -ex[k]]); n /= np.linalg.norm(n) or 1   # outward for a counter-clockwise polygon
    return float(t[k]), n


def smooth(a, b, x):
    t = min(1, max(0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def export(out_path):
    specs = json.load(open(os.path.join(HERE, 'holds.json')))
    rep = {os.path.basename(f)[:-5]: json.load(open(f)) for f in glob.glob(os.path.join(HERE, '..', 'print', 'report', '*.json'))}
    rows = []
    for s in specs:
        r = rep[s['id']]
        H = Hold(s)
        H.build_details()
        hw = r['hardware']
        bolt = [q for q in hw if q['t'] == 'bolt']
        P = H.poly
        if H.kind == 'pinch':   # walls flare out toward the top: use the widest outline
            c = P.mean(0); fl = math.tan(H.inc) * 0.72 * H.T
            P = c + (P - c) * (1 + fl / np.maximum(np.linalg.norm(P - c, axis=1, keepdims=True), 1))
        if bolt:
            ax, ay = bolt[0]['x'], bolt[0]['y']
        else:
            ax, ay = H.centroid()
        rad, w48 = [], []
        for m in range(N):
            th = math.pi - 2 * math.pi * m / N
            d, n = ray_max(P, ax, ay, th)
            rad.append(round(d))
            if n is None:
                w48.append(0.0)
            elif H.kind == 'pinch':
                w48.append(round(smooth(0.45, 0.85, abs(n[0])), 3))
            else:
                w48.append(round(smooth(0.3, 0.8, n[1]), 3))
        dims = [round(r['bbox_max'][i] - r['bbox_min'][i]) for i in range(3)]
        slen = lambda q: int(min(100, max(25, 5 * math.floor((q['h'] - 1 + 17) / 5))))
        scr = [q for q in hw if q['t'] == 'screw']
        rows.append(dict(id=s['id'], kind=H.kind, dims=dims, vol=round(r['volume'] / 1000),
                         bolt=bolt[0]['bolt'] if bolt else 0, floor=round(bolt[0]['zs'], 1) if bolt else 0,
                         screwOn=0 if bolt else len(scr), screwLen=0 if bolt else min(slen(q) for q in scr),
                         antiSpin=slen(scr[0]) if (bolt and scr) else 0,
                         inc=r['incut_built'], lip=r['lip_r'], converted=bool(r.get('converted')),
                         anchor=[round(ax - P[:, 0].mean(), 1), round(ay - P[:, 1].mean(), 1)],
                         rad=rad, W48=w48, tris=r['tris'], ok=bool(r.get('ok'))))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    json.dump(rows, open(out_path, 'w'), separators=(',', ':'))
    print('exported', len(rows), 'holds to', out_path, '; not ok:', [x['id'] for x in rows if not x['ok']])


if __name__ == '__main__':
    export(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'print', 'holds-v8-app.json'))
