p='svgkit.py'; s=open(p).read()
s=s.replace("""        tr = f' transform="rotate({f(rot)} {f(x)} {f(y)})"' if rot else ''
        dr = ' direction="rtl" unicode-bidi="embed"' if rtl else ''""","""        tr = f' transform="rotate({f(rot)} {f(x)} {f(y)})"' if rot else ''
        if any('\\u0600' <= ch <= '\\u06ff' for ch in str(s)): rtl = True
        dr = ' direction="rtl" unicode-bidi="embed"' if rtl else ''""")
s=s.replace("""viewBox="{vb}" style="{style}">""","""viewBox="{vb}" style="direction:ltr;{style}">""")
open(p,'w').write(s)
p='common.py'; s=open(p).read()
s=s.replace(".fig{display:flex;align-items:center;justify-content:center}",".fig{display:flex;align-items:center;justify-content:center;min-height:0;min-width:0;overflow:hidden}")
open(p,'w').write(s)
p='carpenter.py'; s=open(p).read()
s=s.replace(".body{flex:1;display:grid;gap:5mm;min-height:0;font-size:3.05mm}",".body{flex:1;display:grid;gap:5mm;min-height:0;font-size:3.05mm;grid-template-rows:minmax(0,1fr)}")
s=s.replace(".col{display:flex;flex-direction:column;gap:3mm;min-height:0}",".col{display:flex;flex-direction:column;gap:3mm;min-height:0;min-width:0}")
s=s.replace("""sheet('الأبعاد والزوايا', ('grid-template-columns:118mm 1fr 62mm', f'''""","""sheet('الأبعاد والزوايا', ('grid-template-columns:112mm 1fr', f'''""")
s=s.replace("""<div class="warn small">الزاوية 0° ترفع اللوح إلى {n('4.26')} م. الحوش مكشوف، لكن تأكد أن لا مظلة ولا سلك فوق مساحة {n('3.2 × 3.7')} م.</div></div>
<div class="fig">{svg_html(sv)}</div>
<div class="col"><div class="fig" style="flex:1">{svg_html(pl)}</div><div class="cap">مسقط أفقي: {n('3200 × 3700')} مم، واترك {n('500')} مم حوله خالية.</div></div>'''""","""<div class="warn small">الزاوية 0° ترفع اللوح إلى {n('4.26')} م. الحوش مكشوف، لكن تأكد أن لا مظلة ولا سلك فوق مساحة {n('3.2 × 3.7')} م.</div>
<div style="display:flex;gap:3mm;flex:1;min-height:0"><div class="fig" style="flex:1">{svg_html(pl)}</div><div class="cap" style="width:34mm;text-align:right;align-self:center">مسقط من أعلى: {n('3200 × 3700')} مم. اترك {n('500')} مم حوله خالية. الخط المتقطع: اللوح عند 0° و40°.</div></div></div>
<div class="fig">{svg_html(sv)}</div>'''""")
open(p,'w').write(s)
print(s.count("grid-template-columns:112mm"))
