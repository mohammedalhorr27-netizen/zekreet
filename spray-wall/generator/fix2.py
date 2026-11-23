import re
p='common.py'; s=open(p).read()
s=s.replace(".num,.mono{font-family:'JetBrains Mono',monospace;direction:ltr;unicode-bidi:isolate}",".num,.mono{font-family:'JetBrains Mono',monospace;direction:ltr;unicode-bidi:isolate;white-space:nowrap}")
s=s.replace("def n(x): return f'<span class=\"num\">{x}</span>'","def n(x): return f'<span class=\"num\">{x}</span>'\ndef nx(p, x): return n(f'{p} {x}')")
open(p,'w').write(s)
p='carpenter.py'; s=open(p).read()
s=re.sub(r"([XY]) \{n\(", r"{nx('\1', ", s)
s=s.replace('<table class="mtx">','<table class="mtx" style="direction:ltr">')
# piece maps at equal scale
s=s.replace("sa, ta, ea = S.piece_map(pa, k=0.072); sb, tb_, eb = S.piece_map(pb, k=0.072)","sa, ta, ea = S.piece_map(pa, k=0.072); sb, tb_, eb = S.piece_map(pb, k=0.072, pad_to=pa['h'])")
# steel 1 layout
s=s.replace("""<div class="col"><div class="fig" style="flex:1.5;min-height:0">{svg_html(sf)}</div>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:4mm;flex:1;min-height:0"><div class="col"><b>عارضة المفصلات</b><div class="fig" style="flex:1;min-height:0">{svg_html(hb)}</div></div><div class="col"><b>العارضة الحديدية للوح</b><div class="fig" style="flex:1;min-height:0">{svg_html(sb)}</div></div></div></div>""",
"""<div class="col"><div class="fig" style="flex:2.2;min-height:0">{svg_html(sf)}</div>
<b>عارضة المفصلات (منظر أمامي)</b><div class="fig" style="flex:0.8;min-height:0">{svg_html(hb)}</div>
<b>العارضة الحديدية للوح (منظر من الخلف)</b><div class="fig" style="flex:0.65;min-height:0">{svg_html(sb)}</div></div>""")
# steel 2 layout
s=s.replace("""sheet('الحديد 2 · الدعامتان', ('grid-template-columns:1fr 100mm', f'''
<div class="col"><div class="fig" style="flex:1;min-height:0">{svg_html(stv)}</div>""","""sheet('الحديد 2 · الدعامتان', ('grid-template-columns:1fr 1fr;grid-template-rows:70mm minmax(0,1fr)', f'''
<div class="fig" style="grid-column:1/-1">{svg_html(stv)}</div>
<div class="col">""")
s=s.replace("""الأنبوب الخارجي (أحمر) يُثبَّت على القائم عند G. الأنبوب الداخلي يُثبَّت على اللوح عند A وينزلق داخل الخارجي. ثقب قفل واحد في الخارجي، وخمسة ثقوب في الداخلي، واحد لكل زاوية. مسمار القفل {n('M16×110')} درجة 8.8 بصامولة نايلوك.</div></div>""","""الأنبوب الخارجي (أحمر) يُثبَّت على القائم عند G. الأنبوب الداخلي يُثبَّت على اللوح عند A وينزلق داخل الخارجي. ثقب قفل واحد في الخارجي، وخمسة ثقوب في الداخلي، واحد لكل زاوية. مسمار القفل {n('M16×110')} درجة 8.8 بصامولة نايلوك.</div>""")
s=s.replace("""<div class="col small"><table><tr><th>الزاوية</th><th>طول الدعامة G–A</th><th>ثقب الداخلي من مسمار A</th></tr>{hrows}</table>""","""<table class="small"><tr><th>الزاوية</th><th>طول الدعامة G–A</th><th>ثقب الداخلي من مسمار A</th></tr>{hrows}</table></div>
<div class="col small">""")
s=s.replace("sheet('تغيير الزاوية · اختبار الحمل · التسليم', ('grid-template-columns:78mm 1fr 1fr'","sheet('تغيير الزاوية · اختبار الحمل · التسليم', ('grid-template-columns:96mm 1fr 1fr'")
open(p,'w').write(s)
p='steel.py'; s=open(p).read()
s=s.replace("def piece_map(p, k=0.075):","def piece_map(p, k=0.075, pad_to=None):")
s=s.replace("""    v.text(W_ / 2, H_ + 120, p['name'], size=5, c=MAROON, font=LAT, weight=700)
    v.text(W_ / 2, H_ + 60, f"{W_} × {H_}", size=2.2, c=MAROON)""","""    v.text(W_ / 2, H_ + 120, p['name'], size=5, c=MAROON, font=LAT, weight=700)
    v.text(W_ / 2, H_ + 60, f"{W_} × {H_}", size=2.2, c=MAROON)
    if pad_to: s._bb(*v.p(W_ / 2, pad_to + 160))""")
open(p,'w').write(s)
print('ok')
