"""Draw the app 2.1 placement (main grid, tools/holds/placement.json) coloured by grade at 0/10/20/30/40 deg."""
import json, math, os, sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
APP = sys.argv[1]; OUT = sys.argv[2]
H = {h['id']: h for h in json.load(open(os.path.join(APP, 'tools/holds/gen/holds.json')))}
P = json.load(open(os.path.join(APP, 'tools/holds/placement.json')))['place']
COL = ['#3d8b4f', '#2f6db3', '#d9a21b', '#d2582c', '#7a1f3d', '#2b2b2b', '#111', '#000']
def g(h, a):
    g0, g20, g40 = (int(x[1:]) for x in h['Z']['gc'])
    return g0 + (g20 - g0) * a / 20 if a <= 20 else g20 + (g40 - g20) * (a - 20) / 20
def outline(h, rot, cx, cy):   # same maths as tools/holds/leds.py
    th = math.radians(rot); out = []
    for k in range(48):
        a = k / 48 * 2 * math.pi; r = h['rad'][(24 - k) % 48]
        x, y = r * math.cos(a), r * math.sin(a)
        out.append((cx + x * math.cos(th) + y * math.sin(th), cy - x * math.sin(th) + y * math.cos(th)))
    return out
fig, axs = plt.subplots(1, 5, figsize=(26, 8.6))
for ax, ang in zip(axs, (0, 10, 20, 30, 40)):
    for c in range(13):
        for r in range(1, 20): ax.plot(200 + 200 * c, 200 * r, '.', color='#c9c4b8', ms=2)
    cnt = [0] * 8
    for hid, c, r, rot in P:
        h = H[hid]; cx, cy = 200 + 200 * c, 200 * r; gi = min(int(round(g(h, ang))), 7)
        foot = r <= 3
        if not foot: cnt[gi] += 1
        ax.add_patch(Polygon(outline(h, rot, cx, cy), closed=True, fc=COL[gi], ec='#222', lw=0.4, alpha=0.45 if foot else 0.92))
        th = math.radians(rot); ax.plot([cx, cx + 30 * math.sin(th)], [cy, cy + 30 * math.cos(th)], color='white', lw=1)
    ax.axhline(700, color='#888', lw=0.6, ls='--'); ax.axvline(1400, color='#bbb', lw=0.5, ls=':')
    ax.set_xlim(0, 2800); ax.set_ylim(0, 3950); ax.set_aspect('equal'); ax.axis('off')
    ax.set_title(f"{ang}°  hand holds: " + ' '.join(f"V{i}:{n}" for i, n in enumerate(cnt) if n), fontsize=10)
fig.suptitle('Zekreetboard app 2.1 · Set 01 v8 placement (13 × 19 main grid) · colour = grade at each angle (green V0 → maroon V4, black V5+) · faded = foot band · white tick = pull direction', fontsize=11)
fig.tight_layout(); fig.savefig(OUT, dpi=70); print(OUT)
