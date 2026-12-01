"""Picture sheets of the v11 set: every hold, two views (on the wall, 3/4 from above), label and key numbers.

usage: python sheets.py <out_dir>   (reads <out>/report/*.json and <out>/stl/*.stl, writes <out>/pictures/*.png)
"""
import sys, os, json, glob
import numpy as np
import trimesh
from PIL import Image, ImageDraw, ImageFont
from render import view
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rules as R

THEME_COL = {'calligraphy': (0.83, 0.71, 0.50), 'desertrose': (0.80, 0.58, 0.48), 'skyline': (0.56, 0.62, 0.66),
             'limestone': (0.84, 0.78, 0.62)}
TYPE_ORDER = ['jug', 'minijug', 'edge', 'crimp', 'smallcrimp', 'fingeredge', 'pinch', 'sloper', 'foot', 'smear']
TYPE_TITLE = {'jug': 'Jugs', 'minijug': 'Mini jugs', 'edge': 'Edges and rails', 'crimp': 'Crimps', 'smallcrimp': 'Micro crimps',
              'pinch': 'Pinches', 'sloper': 'Slopers', 'pocket': 'Pockets', 'fingeredge': '2- and 3-finger edges', 'foot': 'Foot holds', 'smear': 'Smear pads'}


def font(s, b=False):
    p = '/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if b else '')
    return ImageFont.truetype(p, s)


def tile(stl, colour, scale, C=300):
    m = trimesh.load(stl, force='mesh')
    V = np.asarray(m.vertices, float); T = np.asarray(m.faces, np.int64)
    c = (V.min(0) + V.max(0)) / 2
    a, _ = view(V, T, 0, 89.9, size=C, color=colour, scale=scale, center=c)
    b, _ = view(V, T, 160, 38, size=C, color=colour, scale=scale, center=c)
    return np.concatenate([a, b], 1)


def main(out):
    reps = [json.load(open(f)) for f in sorted(glob.glob(f'{out}/report/*.json'))]
    reps = [r for r in reps if 'stem' in r]
    os.makedirs(f'{out}/pictures', exist_ok=True)
    C = 300
    scale = 0.86 * C / 175.0                  # one scale for every hold: sizes compare directly
    files = []
    for typ in TYPE_ORDER:
        rs = [r for r in reps if r['type'] == typ]
        if not rs:
            continue
        cols = 3
        rows = -(-len(rs) // cols)
        W = cols * 2 * C
        Hh = 80 + rows * (C + 92)
        img = Image.new('RGB', (W, Hh), (237, 235, 227))
        d = ImageDraw.Draw(img)
        d.text((24, 22), f'Zekreet Board Set 02 (v11) · {TYPE_TITLE[typ]} · {len(rs)} holds · all at one scale (tile = 175 mm)',
               fill=(26, 13, 16), font=font(30, True))
        for i, r in enumerate(rs):
            x = (i % cols) * 2 * C; y = 80 + (i // cols) * (C + 92)
            im = tile(f"{out}/stl/{r['stem']}.stl", THEME_COL[r['theme']], scale, C)
            img.paste(Image.fromarray((im * 255).astype(np.uint8)), (x, y))
            g = r['geometry']; hw = r['hardware']; gr = r.get('grade', {})
            line1 = f"{r['id']}  {r['name']}"
            bits = []
            if g.get('depth_mm'):
                bits.append(f"{g['depth_mm']:.0f} mm deep, {g.get('incut_deg', 0):.0f}° incut")
            sp = r['spec']['p']
            if typ == 'pinch':
                bits.append(f"{sp['w']:.0f} mm wide")
            if typ in ('sloper', 'smear'):
                bits.append(f"{sp['b']:.0f}° slope")
            if typ == 'pocket':
                bits.append(f"{sp['fingers']} fingers, {sp['pd']:.0f} mm deep")
            if typ == 'fingeredge':
                bits.insert(0, f"{sp['fingers']} fingers")
            if 'role' not in gr and gr:
                g40 = gr.get('40')
                last = max((int(k) for k, v in gr.items() if v is not None), default=0)
                bits.append(f"V{gr.get('0', 0):.1f} at 0°, " + (f"V{g40:.1f} at 40°" if g40 is not None else f"V{gr[str(last)]:.1f} at {last}°, too slopey beyond"))
            else:
                bits.append('foot hold')
            line2 = ' · '.join(bits)
            fe = r.get('fea') or {}
            line3 = (f"{g['size_mm'][0]:.0f}×{g['size_mm'][1]:.0f}×{g['size_mm'][2]:.0f} mm · M10×{hw['bolt_len']} + {hw['screws']} screw"
                     f"{'s' if hw['screws'] != 1 else ''} · {fe.get('vm_max', 0):.1f} MPa at 2.4 kN · {'PASS' if r['ok'] else 'FAIL'}")
            d.text((x + 16, y + C + 6), line1, fill=(26, 13, 16), font=font(22, True))
            d.text((x + 16, y + C + 36), line2, fill=(91, 74, 68), font=font(17))
            d.text((x + 16, y + C + 60), line3, fill=(138, 21, 56) if not r['ok'] else (91, 74, 68), font=font(15))
        p = f'{out}/pictures/set02-{TYPE_ORDER.index(typ) + 1:02d}-{typ}.png'
        img.save(p, optimize=True)
        files.append(p)
        print(p, img.size)
    return files


if __name__ == '__main__':
    main(sys.argv[1])
