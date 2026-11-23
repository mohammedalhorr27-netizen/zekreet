# Where each LED goes, and the order the LED strings run in (Set 01 v10, app 2.4).
# Every T-nut position, main grid and offset grid, gets one LED in a 13 mm hole 85 mm straight below it. Every v10 hold
# stays within 70 mm of its fixing, so no hold at any turn can cover an LED (15 mm clear at least): one drilling rule for
# the whole board, and the holds can be moved or replaced later without drilling again.
# Wiring order (the LED number): up main column A, down the offset column between A and B, up column B ... up column M.
#   main column c (0-12), row r (1-19):          led = 37c + (r - 1)
#   offset column c (0-11), row j (1-18):        led = 37c + 19 + (18 - j)
# `python3 leds.py` checks every placed hold against every LED and writes the drill map (CSV) for the carpenter.
import json, math, os, csv
HERE = os.path.dirname(os.path.abspath(__file__))
GAP, DROP = 15, 85
COLS = 'ABCDEFGHIJKLM'

def outline(h, rot, cx, cy):
    th = math.radians(rot); out = []
    for k in range(48):
        a = k / 48 * 2 * math.pi; r = h['rad'][k]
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

def xy(c, r): return 200 + 200 * c, 200 * r          # main (integer c, r) and offset (half-integer) T-nuts alike

def all_leds(holds, place):
    H = {h['id']: h for h in holds}; held = {(p['c'], p['r']): p for p in place}
    polys = [(p, outline(H[p['id']], p['rot'], *xy(p['c'], p['r']))) for p in place]
    leds = []
    def led(c, r, grid, label):
        x, y = xy(c, r); pt = (x, y - DROP); p = held.get((c, r))
        clear = min((_edge(pt, pg) for q, pg in polys if abs(q['c'] - c) <= 1.5 and abs(q['r'] - r) <= 1.5), default=999)
        if clear < GAP: raise SystemExit(f'LED below {label} is only {clear:.0f} mm from a hold')
        leds.append(dict(hole=label, grid=grid, x=x, y=y - DROP, drop=DROP, hold=p['id'] if p else '', shape=p['shape'] if p else '', clear=clear))
    for c in range(13):
        for r in range(1, 20): led(c, r, 'main', f'{COLS[c]}{r}')
        if c < 12:
            for j in range(18, 0, -1): led(c + 0.5, j + 0.5, 'offset', f'{COLS[c]}.5-{j}.5')
    return leds

if __name__ == '__main__':
    holds = json.load(open(os.path.join(HERE, 'gen', 'holds.json')))
    place = json.load(open(os.path.join(HERE, 'placement.json')))['holds']
    leds = all_leds(holds, place)
    path = os.path.join(HERE, 'led-drill-map.csv')
    with open(path, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['led_number', 'string', 'hole', 'grid', 'led_x_mm_from_left', 'led_y_mm_from_bottom', 'mm_below_tnut', 'hold_id', 'shape', 'power_feed_here'])
        for i, l in enumerate(leds):
            w.writerow([i + 1, i // 50 + 1, l['hole'], l['grid'], f"{l['x']:g}", f"{l['y']:g}", l['drop'], l['hold'], l['shape'], 'yes' if i % 50 == 0 else ''])
    print(len(leds), 'LEDs ->', path, '| closest hold edge to an LED:', round(min(l['clear'] for l in leds)), 'mm')
