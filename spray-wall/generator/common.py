import design as D
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Cairo:wght@600;700;800;900&family=IBM+Plex+Sans+Arabic:wght@400;500;600;700'
         '&family=Barlow:wght@400;600;700&family=Barlow+Condensed:ital,wght@1,800;1,900&family=JetBrains+Mono:wght@400;600&display=swap" rel="stylesheet">')
BASE_CSS = """
:root{--ink:#1a0d10;--maroon:#8a1538;--cream:#f4ecde;--sand:#e8d5b0;--soft:#5b4a44;--line:#d9ccb8;--card:#f7f1e6}
*{box-sizing:border-box;margin:0;padding:0}
html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{font-family:'IBM Plex Sans Arabic',sans-serif;color:var(--ink);background:#fff;direction:rtl}
.num,.mono{font-family:'JetBrains Mono',monospace;direction:ltr;unicode-bidi:isolate;white-space:nowrap}
.lat{font-family:'Barlow',sans-serif;direction:ltr;unicode-bidi:isolate}
h1,h2,h3{font-family:'Cairo',sans-serif;font-weight:800;line-height:1.25}
svg.dwg{display:block}
table{border-collapse:collapse;width:100%}
th,td{border-bottom:0.25mm solid var(--line);padding:1.1mm 1.6mm;text-align:right;vertical-align:top}
th{font-family:'Cairo',sans-serif;font-weight:700;background:var(--card);color:var(--maroon)}
.tag{display:inline-flex;align-items:center;justify-content:center;width:4.6mm;height:4.6mm;border-radius:50%;background:var(--maroon);color:#fff;font-family:'Barlow',sans-serif;font-weight:700;font-size:2.6mm;margin-left:1.4mm;flex:none}
.legend{list-style:none}
.legend li{display:flex;gap:0.6mm;align-items:flex-start;margin-bottom:1.2mm;line-height:1.45}
.note{background:var(--card);border-right:1.2mm solid var(--maroon);padding:2mm 3mm;line-height:1.55}
.warn{background:#fbe9ec;border-right:1.2mm solid var(--maroon);padding:2mm 3mm;line-height:1.55}
ol.steps{padding-right:5mm}
ol.steps li{margin-bottom:1.4mm;line-height:1.5}
ul.dots{padding-right:4.5mm}
ul.dots li{margin-bottom:1.1mm;line-height:1.5}
.check li{list-style:none;position:relative;padding-right:6mm;margin-bottom:1.3mm;line-height:1.5}
.check li:before{content:'';position:absolute;right:0;top:0.9mm;width:3.2mm;height:3.2mm;border:0.35mm solid var(--maroon);border-radius:0.6mm}
.fig svg{width:100%;height:100%}
.fig{display:flex;align-items:center;justify-content:center;min-height:0;min-width:0;overflow:hidden}
.cap{font-size:2.7mm;color:var(--soft);text-align:center;margin-top:1mm}
"""
def svg_html(s, extra=''):
    return s.svg().replace('<svg ', f'<svg preserveAspectRatio="xMidYMid meet" {extra} ', 1)
def legend(items):
    return '<ul class="legend">' + ''.join(f'<li><span class="tag">{n}</span><span>{t}</span></li>' for n, t in items) + '</ul>'
def n(x): return f'<span class="num">{x}</span>'
def nx(p, x): return n(f'{p} {x}')
