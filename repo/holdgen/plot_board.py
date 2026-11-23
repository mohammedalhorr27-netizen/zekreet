"""Draw the Set 01 v8 placement: hold footprints coloured by grade at 0/10/20/30/40 deg."""
import json, math, os, sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from outline import footprint
from placement import holes, ANGLES, NC, NR, OC, OR

HERE = os.path.dirname(os.path.abspath(__file__))
specs = {h['id']: h for h in json.load(open(os.path.join(HERE, 'holds.json')))}
rows = json.load(open(os.path.join(HERE, '..', 'project', 'board', 'set01-v8-placement.json')))
COL = ['#3d8b4f', '#2f6db3', '#d9a21b', '#d2582c', '#7a1f3d', '#2b2b2b', '#000000', '#000000']
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'project', 'board', 'set01-v8-placement.png')
fig, axs = plt.subplots(1, 5, figsize=(26, 8.6))
for ax, ang in zip(axs, ANGLES):
    for h in holes():
        ax.plot(h['x'], h['y'], '.', color='#c9c4b8', ms=2)
    cnt = [0] * 8
    for r in rows:
        s = specs[r['id']]
        P, _ = footprint(s)
        a = math.radians(r['rot'])
        R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
        Q = P @ R.T + [r['x'], r['y']]
        g = r['grade_by_angle'][str(ang)]
        gi = min(int(round(g)), 7)
        cnt[gi] += 0 if r['foot'] else 1
        ax.add_patch(Polygon(Q, closed=True, fc=COL[gi], ec='#222', lw=0.4, alpha=0.9 if not r['foot'] else 0.45))
        # grip direction tick
        d = R @ np.array([0, 1.0])
        ax.plot([r['x'], r['x'] + 28 * d[0]], [r['y'], r['y'] + 28 * d[1]], color='white', lw=1)
    ax.axhline(500, color='#888', lw=0.6, ls='--')
    ax.axvline(1200, color='#bbb', lw=0.5, ls=':')
    ax.set_xlim(-200, 2600); ax.set_ylim(-200, 3800); ax.set_aspect('equal'); ax.axis('off')
    ax.set_title(f"{ang}°  hands: " + ' '.join(f"V{i}:{c}" for i, c in enumerate(cnt) if c), fontsize=10)
fig.suptitle('Zekreetboard Set 01 v8 placement — colour = hold grade at each board angle (green V0 → maroon V4, black V5+); faded = foot band; white tick = pull direction', fontsize=11)
fig.tight_layout()
fig.savefig(out, dpi=70)
print(out)
