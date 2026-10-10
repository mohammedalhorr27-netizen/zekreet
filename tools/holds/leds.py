# Where each LED goes, and the order the LED strings run in.
# Every T-nut position gets one LED in a 13 mm hole straight below it. Under a hold, the LED sits 15 mm clear of the
# hold's lowest edge (so the hold can't hide it); everywhere else it is 60 mm below the T-nut.
# Wiring order (the LED number): up main column A, down the offset column between A and B, up column B ... up column M.
#   main column c (0-12), row r (1-19):          led = 37c + (r - 1)
#   offset column c (0-11), row j (1-18):        led = 37c + 19 + (18 - j)
# `python3 leds.py` writes the drill map (CSV) for the carpenter; build_data.py puts the drops into src/data.js.
import json, math, os, csv
HERE = os.path.dirname(os.path.abspath(__file__))
GAP, DEFAULT = 15, 60
COLS = 'ABCDEFGHIJKLM'

def outline(h, rot, cx, cy):
    th = math.radians(rot); out = []
    for k in range(48):
        a = k / 48 * 2 * math.pi; r = h['rad'][(24 - k) % 48]       # front view: the model's x axis is mirrored
        x, y = r * math.cos(a), r * math.sin(a)
        out.append((cx + x * math.cos(th) + y * math.sin(th), cy - x * math.sin(th) + y * math.cos(th)))
    return out

def _inside(pt, pg):
    x, y = pt; c = False
    for i in range(len(pg)):
        x1, y1 = pg[i]; x2, y2 = pg[(i + 1) % len(pg)]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
    return c

def _edge(pt, pg):  # signed distance to the outline: negative inside
    best = 1e9
    for i in range(len(pg)):
        (x1, y1), (x2, y2) = pg[i], pg[(i + 1) % len(pg)]
        dx, dy = x2 - x1, y2 - y1; L = dx * dx + dy * dy or 1
        t = max(0, min(1, ((pt[0] - x1) * dx + (pt[1] - y1) * dy) / L))
        best = min(best, math.hypot(pt[0] - x1 - t * dx, pt[1] - y1 - t * dy))
    return -best if _inside(pt, pg) else best

def drops(holds, place):
    """{(c, r): mm below the T-nut} for every held main hole"""
    H = {h['id']: h for h in holds}
    polys = {(c, r): outline(H[hid], rot, 200 + 200 * c, 200 * r) for hid, c, r, rot in place}
    nuts = [(200 + 200 * c, 200 * r) for c in range(13) for r in range(1, 20)] + [(300 + 200 * i, 300 + 200 * j) for i in range(12) for j in range(18)]
    out = {}
    for (c, r), pg in polys.items():
        x, y = 200 + 200 * c, 200 * r
        for d in range(40, 171, 5):
            pt = (x, y - d)
            if _edge(pt, pg) < GAP or pt[1] < 25: continue
            if min(_edge(pt, q) for k, q in polys.items() if k != (c, r) and abs(k[0] - c) <= 2 and abs(k[1] - r) <= 2) < 10: continue
            if min(math.hypot(pt[0] - a, pt[1] - b) for a, b in nuts) < 28: continue
            out[(c, r)] = d; break
        else:
            raise SystemExit(f'no clear LED spot below {COLS[c]}{r}')
    return out

def all_leds(holds, place):
    d = drops(holds, place); held = {(c, r): hid for hid, c, r, rot in place}; leds = []
    for c in range(13):
        for r in range(1, 20):
            x, y = 200 + 200 * c, 200 * r; dd = d.get((c, r), DEFAULT)
            leds.append(dict(hole=f'{COLS[c]}{r}', grid='main', x=x, y=y - dd, drop=dd, hold=held.get((c, r), '')))
        if c < 12:
            for j in range(18, 0, -1):
                x, y = 300 + 200 * c, 300 + 200 * (j - 1)
                leds.append(dict(hole=f'{COLS[c]}.5-{j}.5', grid='offset', x=x, y=y - DEFAULT, drop=DEFAULT, hold=''))
    return leds

if __name__ == '__main__':
    holds = json.load(open(os.path.join(HERE, 'gen', 'holds.json')))
    place = json.load(open(os.path.join(HERE, 'placement.json')))['place']
    leds = all_leds(holds, place)
    path = os.path.join(HERE, 'led-drill-map.csv')
    with open(path, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['led_number', 'string', 'hole', 'grid', 'led_x_mm_from_left', 'led_y_mm_from_bottom', 'mm_below_tnut', 'hold_id', 'power_feed_here'])
        for i, l in enumerate(leds):
            w.writerow([i + 1, i // 50 + 1, l['hole'], l['grid'], l['x'], l['y'], l['drop'], l['hold'], 'yes' if i % 50 == 0 else ''])
    print(len(leds), 'LEDs ->', path)
