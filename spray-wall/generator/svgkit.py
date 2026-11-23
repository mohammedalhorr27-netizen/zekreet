"""Tiny SVG helpers for technical drawings (units = drawing units, usually mm on paper scale)."""
import math, html
INK = '#1a0d10'; MAROON = '#8a1538'; SOFT = '#5b4a44'; FAINT = '#b9aa98'
PLY = '#efdcb8'; PLY_EDGE = '#c9a56a'; TIMBER = '#d8ad6f'; TIMBER_DK = '#a87a3e'
STEEL = '#8d99a6'; STEEL_DK = '#5d6874'; RUBBER = '#2b2b2b'; MAT = '#3f5563'; LED = '#1f9e8f'
TNUT = '#4a4a4a'; GROUND = '#9c8f80'
MONO = "'JetBrains Mono', 'DejaVu Sans Mono', monospace"
AR = "'IBM Plex Sans Arabic', 'Noto Sans Arabic', sans-serif"
LAT = "'Barlow', 'IBM Plex Sans Arabic', sans-serif"

def esc(s): return html.escape(str(s), quote=True)
def f(x): return ('%.2f' % x).rstrip('0').rstrip('.')

class Svg:
    def __init__(self, w, h, vb=None, cls='dwg', autofit=False, pad=2.5):
        self.w, self.h = w, h; self.vb = vb or (0, 0, w, h); self.el = []; self.defs = []; self.cls = cls
        self.autofit = autofit; self.pad = pad; self.bb = [1e9, 1e9, -1e9, -1e9]
    def _bb(self, x, y, r=0):
        b = self.bb; b[0] = min(b[0], x - r); b[1] = min(b[1], y - r); b[2] = max(b[2], x + r); b[3] = max(b[3], y + r)
    def add(self, s): self.el.append(s); return self
    def line(self, x1, y1, x2, y2, c=INK, w=0.35, dash=None, cap='round', op=1):
        d = f' stroke-dasharray="{dash}"' if dash else ''
        o = f' opacity="{op}"' if op != 1 else ''
        self._bb(x1, y1); self._bb(x2, y2)
        return self.add(f'<line x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" stroke="{c}" stroke-width="{f(w)}" stroke-linecap="{cap}"{d}{o}/>')
    def rect(self, x, y, w, h, fill='none', c=INK, sw=0.35, dash=None, rx=0, op=1, extra=''):
        d = f' stroke-dasharray="{dash}"' if dash else ''
        o = f' opacity="{op}"' if op != 1 else ''
        st = f' stroke="{c}" stroke-width="{f(sw)}"' if c else ''
        self._bb(x, y); self._bb(x + w, y + h)
        return self.add(f'<rect x="{f(min(x,x+w))}" y="{f(min(y,y+h))}" width="{f(abs(w))}" height="{f(abs(h))}" rx="{f(rx)}" fill="{fill}"{st}{d}{o}{extra}/>')
    def poly(self, pts, fill='none', c=INK, sw=0.35, close=True, dash=None, op=1, join='round'):
        p = ' '.join(f'{f(x)},{f(y)}' for x, y in pts)
        for x, y in pts: self._bb(x, y)
        tag = 'polygon' if close else 'polyline'
        d = f' stroke-dasharray="{dash}"' if dash else ''
        o = f' opacity="{op}"' if op != 1 else ''
        st = f' stroke="{c}" stroke-width="{f(sw)}" stroke-linejoin="{join}"' if c else ''
        return self.add(f'<{tag} points="{p}" fill="{fill}"{st}{d}{o}/>')
    def path(self, d, fill='none', c=INK, sw=0.35, dash=None, op=1):
        da = f' stroke-dasharray="{dash}"' if dash else ''
        o = f' opacity="{op}"' if op != 1 else ''
        st = f' stroke="{c}" stroke-width="{f(sw)}"' if c else ''
        return self.add(f'<path d="{d}" fill="{fill}"{st}{da}{o} stroke-linejoin="round" stroke-linecap="round"/>')
    def circle(self, x, y, r, fill='none', c=INK, sw=0.3, op=1):
        o = f' opacity="{op}"' if op != 1 else ''
        st = f' stroke="{c}" stroke-width="{f(sw)}"' if c else ''
        self._bb(x, y, r)
        return self.add(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{fill}"{st}{o}/>')
    def text(self, x, y, s, size=3, c=INK, anchor='middle', font=MONO, weight=400, rot=0, rtl=False, italic=False, op=1, base='middle'):
        tr = f' transform="rotate({f(rot)} {f(x)} {f(y)})"' if rot else ''
        if any('\u0600' <= ch <= '\u06ff' for ch in str(s)): rtl = True
        dr = ' direction="rtl" unicode-bidi="embed"' if rtl else ''
        it = ' font-style="italic"' if italic else ''
        o = f' opacity="{op}"' if op != 1 else ''
        hw = len(str(s)) * size * 0.3
        self._bb(x - (hw if anchor == 'middle' else (2 * hw if anchor == 'end' else 0)), y - size * 0.6)
        self._bb(x + (hw if anchor == 'middle' else (2 * hw if anchor == 'start' else 0)), y + size * 0.6)
        return self.add(f'<text x="{f(x)}" y="{f(y)}" font-family="{font}" font-size="{f(size)}" font-weight="{weight}" fill="{c}" text-anchor="{anchor}" dominant-baseline="{base}"{tr}{dr}{it}{o}>{esc(s)}</text>')
    def tag(self, x, y, n, r=2.6, fill=MAROON, c='#fff', size=None):
        self.circle(x, y, r, fill=fill, c='none')
        return self.text(x, y + 0.1, n, size=size or r * 1.25, c=c, weight=700, font=LAT)
    def leader(self, x1, y1, x2, y2, n, r=2.6, c=MAROON):
        self.line(x1, y1, x2, y2, c=c, w=0.3)
        self.circle(x1, y1, 0.6, fill=c, c='none')
        return self.tag(x2, y2, n, r=r)
    def arrow(self, x1, y1, x2, y2, c=INK, w=0.3, head=1.6):
        self.line(x1, y1, x2, y2, c=c, w=w)
        a = math.atan2(y2 - y1, x2 - x1)
        p1 = (x2 - head * math.cos(a - 0.4), y2 - head * math.sin(a - 0.4))
        p2 = (x2 - head * math.cos(a + 0.4), y2 - head * math.sin(a + 0.4))
        return self.poly([(x2, y2), p1, p2], fill=c, c=c, sw=0.1)
    def dim(self, x1, y1, x2, y2, label, off=6, size=2.6, c=SOFT, ext=True, tick=1.2, text_off=1.6):
        """aligned dimension between two points, offset to the left of the direction p1->p2"""
        dx, dy = x2 - x1, y2 - y1; L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L, dx / L
        a1 = (x1 + nx * off, y1 + ny * off); a2 = (x2 + nx * off, y2 + ny * off)
        if ext:
            s = 1 if off > 0 else -1
            self.line(x1 + nx * s * 1, y1 + ny * s * 1, a1[0] + nx * s * 1.2, a1[1] + ny * s * 1.2, c=c, w=0.18)
            self.line(x2 + nx * s * 1, y2 + ny * s * 1, a2[0] + nx * s * 1.2, a2[1] + ny * s * 1.2, c=c, w=0.18)
        self.line(*a1, *a2, c=c, w=0.22)
        ux, uy = dx / L, dy / L
        for (px, py) in (a1, a2):
            self.line(px - (ux + nx) * tick * 0.7, py - (uy + ny) * tick * 0.7, px + (ux + nx) * tick * 0.7, py + (uy + ny) * tick * 0.7, c=c, w=0.35)
        mx, my = (a1[0] + a2[0]) / 2, (a1[1] + a2[1]) / 2
        ang = math.degrees(math.atan2(dy, dx))
        if ang > 90.01 or ang < -89.99: ang += 180
        s = 1 if off >= 0 else -1
        tx, ty = mx + nx * text_off * s, my + ny * text_off * s
        # keep text on the outside of the dimension line
        self.add(f'<text x="{f(tx)}" y="{f(ty)}" font-family="{MONO}" font-size="{f(size)}" fill="{c}" text-anchor="middle" dominant-baseline="middle" transform="rotate({f(ang)} {f(tx)} {f(ty)})" paint-order="stroke" stroke="#fff" stroke-width="0.8">{esc(label)}</text>')
        return self
    def hatch_def(self, id, color=TIMBER_DK, gap=1.6, w=0.15, ang=45):
        self.defs.append(f'<pattern id="{id}" patternUnits="userSpaceOnUse" width="{f(gap)}" height="{f(gap)}" patternTransform="rotate({ang})"><line x1="0" y1="0" x2="0" y2="{f(gap)}" stroke="{color}" stroke-width="{f(w)}"/></pattern>')
    def svg(self, style=''):
        if self.autofit and self.bb[0] < 1e8:
            b = self.bb; p = self.pad
            self.vb = (b[0] - p, b[1] - p, b[2] - b[0] + 2 * p, b[3] - b[1] + 2 * p); self.w, self.h = self.vb[2], self.vb[3]
        vb = ' '.join(f(v) for v in self.vb)
        defs = f'<defs>{"".join(self.defs)}</defs>' if self.defs else ''
        return f'<svg class="{self.cls}" xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" style="direction:ltr;{style}">{defs}{"".join(self.el)}</svg>'
