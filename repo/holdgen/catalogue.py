"""Build print/index.html: a review catalogue of the v8 print files (renders,
spec, fixing, checks) plus the board placement. Renders are converted to WebP."""
import json, os, glob, html
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'print')
GR = ['V0', 'V1', 'V2', 'V3', 'V4']
KIND_LABEL = {'Jug': 'Jug', 'Mini-jug': 'Mini-jug', 'Training edge': 'Edge', 'Advanced crimp': 'Crimp',
              'Sloper': 'Sloper', 'Pinch': 'Pinch', 'Pocket · 3-finger': 'Pocket', 'Pocket · 2-finger': 'Pocket'}
THEME = {'CS': 'Calligraffiti Sweep', 'DR': 'Desert Rose', 'DN': 'Doha Neon', 'ZL': 'Zekreet Limestone',
         'DT': 'Dual-Tex Street', 'MS': 'Moonboard Strict', 'JF': 'Jedariart Feature', 'ZX': 'Zekreet Landscape'}


def main():
    specs = json.load(open(os.path.join(HERE, 'holds.json')))
    rep = {}
    for f in sorted(glob.glob(os.path.join(OUT, 'report', '*.json'))):
        rep[os.path.basename(f)[:-5]] = json.load(open(f))
    os.makedirs(os.path.join(OUT, 'web'), exist_ok=True)
    rows = []
    for h in specs:
        r = rep.get(h['id'], {})
        png = os.path.join(OUT, 'renders', h['id'] + '.png')
        if os.path.exists(png):
            im = Image.open(png).convert('RGB')
            im.save(os.path.join(OUT, 'web', h['id'] + '.webp'), 'WEBP', quality=78, method=6)
        hw = r.get('hardware', [])
        bolt = [q for q in hw if q['t'] == 'bolt']
        scr = [q for q in hw if q['t'] == 'screw']
        slen = lambda q: int(min(100, max(25, 5 * ((q['h'] - 1 + 17) // 5))))
        if bolt:
            fix = f"M10×{bolt[0]['bolt']} + washer" + (f" · anti-spin 5×{slen(scr[0])}" if scr else '')
        elif scr:
            fix = f"{len(scr)} × wood screw 5×{min(slen(q) for q in scr)}"
        else:
            fix = '—'
        dims = [r['bbox_max'][i] - r['bbox_min'][i] for i in range(3)] if 'bbox_max' in r else [h['W'], h['H'], h['t']]
        rows.append(dict(id=h['id'], name=h['name'], g=h['g'], cls=KIND_LABEL.get(h['cls'], h['cls']),
                         theme=THEME.get(h['th'], h['th']), size='×'.join(f'{v:.0f}' for v in dims),
                         depth=h['d'], inc=r.get('incut_built', h['inc']), lip=r.get('lip_r', h['r']),
                         fix=fix, conv=bool(r.get('converted')), gc='/'.join(h['gc']),
                         tris=r.get('tris', 0), vol=round(r.get('volume', 0) / 1000), mb=r.get('file_mb', 0),
                         ok=bool(r.get('ok')), built='tris' in r))
    bp = os.path.join(HERE, '..', 'project', 'board', 'set01-v8-placement.png')   # drawn by plot_board_app.py from the app's placement
    if os.path.exists(bp):
        Image.open(bp).convert('RGB').save(os.path.join(OUT, 'board.webp'), 'WEBP', quality=85, method=6)
    n_ok = sum(r['ok'] for r in rows)
    n_bolt = sum(r['fix'].startswith('M10') for r in rows)
    n_conv = sum(r['conv'] for r in rows)
    tot_vol = sum(r['vol'] for r in rows)
    data = json.dumps(rows, separators=(',', ':'))
    page = TEMPLATE.replace('__DATA__', data).replace('__NOK__', str(n_ok)).replace('__NBOLT__', str(n_bolt)) \
        .replace('__NSCREW__', str(len(rows) - n_bolt)).replace('__NCONV__', str(n_conv)) \
        .replace('__KG__', f'{tot_vol * 1.07 * 0.5 / 1000:.0f}')
    open(os.path.join(OUT, 'index.html'), 'w').write(page)
    print('catalogue rows', len(rows), 'verified', n_ok)


TEMPLATE = r"""<meta charset="utf-8">
<title>Zekreetboard Set 01 v8</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:ital,wght@1,700;1,800&family=Barlow:wght@400;500;600&family=JetBrains+Mono:wght@400;600&display=swap">
<style>
/* layout: masthead with the verdict, method strip, filter bar, then a 2-up grid of four-view hold sheets; board map and print sheet close the page */
:root{
  --bg:#f4ecde; --panel:#fbf6ec; --ink:#1a0d10; --muted:#5d574d; --line:#e4dcc0;
  --maroon:#8a1538; --army:#4e5a2b; --olive:#6b5a2e; --gold:#c7a44a;
  --ok:#3f6b2a; --warn:#a35a12;
  --g0:#3d8b4f; --g1:#2f6db3; --g2:#c9921a; --g3:#c4512a; --g4:#7a1f3d;
  --display:"Barlow Condensed","Arial Narrow",system-ui,sans-serif;
  --body:"Barlow",system-ui,-apple-system,"Segoe UI",sans-serif;
  --mono:"JetBrains Mono",ui-monospace,Menlo,Consolas,monospace;
}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){
  --bg:#140a0c; --panel:#1f1316; --ink:#f4ecde; --muted:#b7ab98; --line:#3a2a2c;
  --maroon:#d0577a; --army:#a3b26b; --olive:#c7a44a; --gold:#d9b85f; --ok:#8cc46a; --warn:#e3a05a;
  --g0:#5fb873; --g1:#6aa3e6; --g2:#e0b040; --g3:#ea7a50; --g4:#d0577a; color-scheme:dark}}
:root[data-theme="dark"]{
  --bg:#140a0c; --panel:#1f1316; --ink:#f4ecde; --muted:#b7ab98; --line:#3a2a2c;
  --maroon:#d0577a; --army:#a3b26b; --olive:#c7a44a; --gold:#d9b85f; --ok:#8cc46a; --warn:#e3a05a;
  --g0:#5fb873; --g1:#6aa3e6; --g2:#e0b040; --g3:#ea7a50; --g4:#d0577a; color-scheme:dark}
*{box-sizing:border-box}
body{background:var(--bg);color:var(--ink);font:16px/1.5 var(--body);margin:0}
.wrap{max-width:1240px;margin:0 auto;padding-inline:20px;padding-block:28px 64px;display:grid;gap:40px}
.eyebrow{font:600 11px/1 var(--mono);letter-spacing:.14em;text-transform:uppercase;color:var(--maroon)}
h1,h2{font-family:var(--display);font-style:italic;font-weight:800;text-transform:uppercase;letter-spacing:.01em;margin:0;text-wrap:balance}
h1{font-size:clamp(40px,7vw,76px);line-height:.92}
h2{font-size:clamp(26px,3.6vw,36px);line-height:1}
p{margin:0;max-width:68ch}
.mast{display:grid;gap:18px;border-top:6px solid var(--maroon);padding-top:20px}
.lede{font-size:18px;color:var(--muted)}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:0;border-top:2px solid var(--ink)}
.stat{padding:12px 14px 4px 0;display:grid;gap:2px}
.stat b{font:800 italic 40px/1 var(--display);font-variant-numeric:tabular-nums}
.stat span{font:400 12px/1.3 var(--mono);color:var(--muted);text-transform:uppercase;letter-spacing:.06em}
.method{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:24px}
.method div{display:grid;gap:8px;align-content:start;min-width:0}
.method h3{font:600 12px/1.2 var(--mono);text-transform:uppercase;letter-spacing:.1em;margin:0;color:var(--army)}
.method ul{margin:0;padding-left:18px;display:grid;gap:4px;font-size:15px}
.bar{position:sticky;top:env(safe-area-inset-top,0px);z-index:5;background:var(--bg);padding-block:10px;border-bottom:1px solid var(--line);display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.chip{font:600 12px/1 var(--mono);letter-spacing:.06em;border:1.5px solid var(--line);background:var(--panel);color:var(--ink);border-radius:999px;padding:8px 12px;cursor:pointer}
.chip[aria-pressed="true"]{background:var(--ink);color:var(--bg);border-color:var(--ink)}
.chip:focus-visible,input:focus-visible{outline:2px solid var(--maroon);outline-offset:2px}
.bar input{font:500 14px var(--body);padding:8px 12px;border:1.5px solid var(--line);border-radius:8px;background:var(--panel);color:var(--ink);min-width:0;flex:1 1 180px}
.count{font:400 12px var(--mono);color:var(--muted);margin-left:auto}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,560px),1fr));gap:22px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:6px;overflow:hidden;display:grid;grid-template-rows:auto 1fr}
.card img{display:block;width:100%;aspect-ratio:1280/368;object-fit:cover;background:#ece9e2}
.meta{padding:12px 14px 14px;display:grid;gap:8px;min-width:0}
.top{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap}
.gr{font:800 italic 22px/1 var(--display);color:#fff;padding:3px 8px 2px;border-radius:3px}
.nm{font:800 italic 24px/1 var(--display);text-transform:uppercase}
.id{font:600 12px var(--mono);color:var(--muted)}
.kv{display:grid;grid-template-columns:repeat(auto-fill,minmax(120px,1fr));gap:6px 14px;font-size:13px}
.kv span{display:grid}
.kv i{font:400 10px/1.4 var(--mono);font-style:normal;text-transform:uppercase;letter-spacing:.08em;color:var(--muted)}
.kv b{font-weight:600;font-variant-numeric:tabular-nums}
.pill{font:600 11px var(--mono);letter-spacing:.05em;padding:3px 8px;border-radius:999px;border:1px solid currentColor}
.pill.ok{color:var(--ok)} .pill.warn{color:var(--warn)}
.board{display:grid;gap:14px}
.board figure{margin:0;overflow-x:auto;border:1px solid var(--line);border-radius:6px;background:#fff}
.board img{max-width:none;width:1500px;display:block}
.sheet{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:20px}
.sheet div{border-top:2px solid var(--ink);padding-top:10px;display:grid;gap:6px;align-content:start}
.sheet h3{font:600 12px var(--mono);text-transform:uppercase;letter-spacing:.1em;margin:0}
.sheet p,.sheet li{font-size:14px}
.sheet ul{margin:0;padding-left:18px}
.empty{color:var(--muted);font:400 14px var(--mono)}
@media (prefers-reduced-motion:no-preference){.card{transition:transform .15s}.card:hover{transform:translateY(-2px)}}
</style>
<div class="wrap">
  <header class="mast">
    <div class="eyebrow">Zekreetboard · Set 01 · v8 print files · ASA</div>
    <h1>180 holds, rebuilt as real solids</h1>
    <p class="lede">The v7 files were a 2-D outline lifted into a height map, which is why they looked like a converted picture in the slicer: no undercuts, blobby tops, missing geometry. v8 models every hold in 3-D code (signed-distance modelling) with carved incut buckets, exact lip radii, true-cylinder bolt bores and a flat back, then checks every written file the way a slicer reads it.</p>
    <div class="stats">
      <div class="stat"><b>__NOK__/180</b><span>files pass all checks</span></div>
      <div class="stat"><b>__NBOLT__</b><span>M10 bolt-on</span></div>
      <div class="stat"><b>__NSCREW__</b><span>screw-on (thin holds)</span></div>
      <div class="stat"><b>~__KG__ kg</b><span>ASA at ~35 % infill</span></div>
    </div>
  </header>

  <section class="method" aria-label="How the holds were made">
    <div><h3>How each hold is built</h3><ul>
      <li>Mass on the footprint: a tilted plateau, low at the bottom edge and highest at the lip, with rounded shoulders.</li>
      <li>Grip carved out: incut shelf with an exact circular lip, cheeks on jugs, stadium pockets, pinch walls that flare outward.</li>
      <li>Theme detail kept off the grip: calligraphic grooves, crystal facets, eroded limestone, dual texture, neon channel.</li>
    </ul></div>
    <div><h3>Rules from the research</h3><ul>
      <li>Effective incut = incut − board angle, so jug buckets get 25° (mini-jugs 15°) and stay positive at 40°. Edges keep your 3–7°.</li>
      <li>Lip radius 3–4 mm. Pockets 36 mm (two fingers) or 52 mm (three fingers), with an 8° floor.</li>
      <li>M10: 11 mm hole, 22 mm counterbore for the head plus a washer, at least 8 mm of floor, at least 25 mm thick at the bolt.</li>
    </ul></div>
    <div><h3>Checked on every file</h3><ul>
      <li>Closed watertight solid, one body, consistent normals, no zero-area faces.</li>
      <li>Number of through-holes (genus) equals the number of fixings.</li>
      <li>Flat back at z = 0, millimetres, slicer-style reload of the written STL.</li>
    </ul></div>
  </section>

  <section style="display:grid;gap:14px" aria-label="Holds">
    <h2>The set</h2>
    <div class="bar" role="toolbar" aria-label="Filter holds">
      <button class="chip" data-g="all" aria-pressed="true" id="f-all">All</button>
      <button class="chip" data-g="0" aria-pressed="false" id="f-0">V0</button>
      <button class="chip" data-g="1" aria-pressed="false" id="f-1">V1</button>
      <button class="chip" data-g="2" aria-pressed="false" id="f-2">V2</button>
      <button class="chip" data-g="3" aria-pressed="false" id="f-3">V3</button>
      <button class="chip" data-g="4" aria-pressed="false" id="f-4">V4</button>
      <input id="q" type="search" placeholder="Search H042, sloper, Desert Rose…" aria-label="Search holds">
      <span class="count" id="count"></span>
    </div>
    <div class="grid" id="grid"></div>
  </section>

  <section class="board" aria-label="Board placement">
    <div class="eyebrow">App 2.1 · 2.80 × 3.95 m board · 13 × 19 main grid · 0–40°</div>
    <h2>Board placement for 0, 10, 20, 30 and 40°</h2>
    <p>One layout for every angle, built in the app's own hold pipeline. Colour shows each hold's grade at that angle (green V0 to maroon V4, black V5 and harder). The board is mirrored about column G in pairs of the same hold type, with the foot band in rows 1–3, starts in rows 4–7, an X of jugs corner to corner and matchable finish jugs on top. The optimiser also checks every 60 cm patch at each angle for an easy, a medium and a hard hold, and cuts the underclings above the start zone in half. The auto-setter hits every grade exactly at every angle: V0–V5 at 0°, up to V7 at 20° and V1–V8 at 30–40°. Scroll sideways to see all five angles.</p>
    <figure><img src="board.webp" alt="Five board maps of the 180 holds, coloured by grade at 0, 10, 20, 30 and 40 degrees"></figure>
  </section>

  <section class="sheet" aria-label="Print and fit">
    <div><h3>Print</h3><ul>
      <li>ASA (PETG-CF also fine; not PLA). 0.4 mm nozzle, 0.16–0.20 mm layers.</li>
      <li>6–8 walls, 3 mm top and bottom shells, 30–35 % gyroid infill. Use 45 % for jugs over 60 mm tall and for pinches.</li>
      <li>Back flat on the bed, no supports, 5 mm brim, enclosure. Do not rescale.</li>
    </ul></div>
    <div><h3>Fit</h3><ul>
      <li>Bolt-on: M10 socket-head screw (length per card) plus a DIN 125 washer under the head.</li>
      <li>Tighten firmly with a short hex key, about 4 Nm max: more crushes the infill under the washer. The anti-spin screw stops the hold turning. Re-check after the first two sessions.</li>
      <li>Screw-on and anti-spin: 5 mm countersunk wood screws.</li>
    </ul></div>
    <div><h3>Before climbing</h3><ul>
      <li>Proof-load each hold with body weight. Retire any hold that shows white stress marks or cracks around the bore.</li>
      <li>Grades are setter estimates until climbed and voted in the app.</li>
    </ul></div>
  </section>
</div>
<script>
const ROWS = __DATA__;
const GC = ['var(--g0)','var(--g1)','var(--g2)','var(--g3)','var(--g4)'];
const grid = document.getElementById('grid'), q = document.getElementById('q'), count = document.getElementById('count');
let g = 'all';
try { const s = localStorage.getItem('zk-v8-g'); if (s) g = s; } catch (e) {}
function esc(s){return String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));}
function card(r){
  const st = !r.built ? '<span class="pill warn">not built</span>' : r.ok ? '<span class="pill ok">✓ watertight · verified</span>' : '<span class="pill warn">needs check</span>';
  return `<article class="card"><img loading="lazy" src="web/${r.id}.webp" alt="${esc(r.name)}: face-on, three-quarter, grip and side views">
  <div class="meta"><div class="top"><span class="gr" style="background:${GC[r.g]}">V${r.g}</span><span class="nm">${esc(r.name)}</span><span class="id">${r.id} · ${esc(r.cls)} · ${esc(r.theme)}</span></div>
  <div class="kv"><span><i>Size W×H×T</i><b>${r.size} mm</b></span><span><i>Grip depth</i><b>${r.depth} mm</b></span><span><i>Incut · lip</i><b>${r.inc}° · r${r.lip}</b></span>
  <span><i>Fixing</i><b>${esc(r.fix)}${r.conv?' (thin)':''}</b></span><span><i>Grade 0/20/40°</i><b>${r.gc}</b></span><span><i>Mesh</i><b>${(r.tris/1000).toFixed(0)}k tris · ${r.vol} cm³</b></span></div>
  <div>${st}</div></div></article>`;
}
function draw(){
  const t = q.value.trim().toLowerCase();
  const list = ROWS.filter(r => (g==='all' || String(r.g)===g) && (!t || (r.id+' '+r.name+' '+r.cls+' '+r.theme).toLowerCase().includes(t)));
  grid.innerHTML = list.length ? list.map(card).join('') : '<p class="empty">No holds match. Clear the search or pick another grade.</p>';
  count.textContent = list.length + ' of 180';
  document.querySelectorAll('.chip').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.g===g)));
}
document.querySelectorAll('.chip').forEach(b => b.addEventListener('click', () => { g = b.dataset.g; try{localStorage.setItem('zk-v8-g', g);}catch(e){} draw(); }));
q.addEventListener('input', draw);
draw();
</script>
"""

if __name__ == '__main__':
    main()
