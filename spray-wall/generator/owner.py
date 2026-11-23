import design as D, d2, model3d as M, steps3d as ST
from common import *
from svgkit import Svg
DATE = '27 أكتوبر 2026'
SUM = D.summary(); SH = D.strut_holes()
CSS = BASE_CSS + """
@page{size:210mm 297mm;margin:0}
.pg{width:210mm;height:297mm;padding:14mm 15mm 11mm;display:flex;flex-direction:column;page-break-after:always;overflow:hidden;font-size:3.35mm;line-height:1.6}
.hd{display:flex;justify-content:space-between;align-items:baseline;border-bottom:0.5mm solid var(--ink);padding-bottom:2mm;margin-bottom:5mm}
.hd h2{font-size:7mm}
.hd .w{font-family:'Barlow Condensed',sans-serif;font-style:italic;font-weight:900;font-size:4.4mm;color:var(--maroon);text-transform:uppercase;direction:ltr}
.ft{margin-top:auto;display:flex;justify-content:space-between;font-size:2.5mm;color:var(--soft);border-top:0.25mm solid var(--line);padding-top:1.6mm}
.lead{font-size:4mm;line-height:1.6;margin-bottom:4mm}
h3{font-size:4.2mm;color:var(--maroon);margin:4mm 0 1.5mm}
.g2{display:grid;grid-template-columns:1fr 1fr;gap:5mm}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:3mm;margin:4mm 0}
.kpi{background:var(--card);border-radius:2mm;padding:3mm}
.kpi b{display:block;font-family:'Barlow Condensed',sans-serif;font-style:italic;font-weight:900;font-size:8mm;color:var(--maroon);line-height:1;direction:ltr;text-align:right}
.kpi span{font-size:2.9mm;color:var(--soft)}
.cover{background:var(--ink);color:var(--cream)}
.cover .hd{border-color:var(--cream)}
.stp6{display:grid;grid-template-columns:1fr 1fr;gap:4mm}
.st{border:0.25mm solid var(--line);border-radius:2mm;padding:3mm}
.st .fig{height:44mm}
.st b{font-family:'Cairo',sans-serif;color:var(--maroon)}
.st p{font-size:3mm;line-height:1.5}
.st ul{padding-right:4mm;font-size:2.95mm;line-height:1.5;color:var(--soft)}
.angles{display:grid;grid-template-columns:repeat(5,1fr);gap:2mm}
.angles .fig{height:46mm}
"""
PAGES = []
def pg(title, html, cls=''):
    PAGES.append((title, html, cls))

# 1 cover
iso = M.build(40, mats_op=0.85).render(200)
PAGES.append(('cover', f'''<div class="hd"><h2 style="color:var(--cream)">دليل المالك</h2><span class="w" style="color:var(--sand)">Zekreet Board</span></div>
<h1 style="font-size:12mm;color:#fff;line-height:1.2">جدار التسلق في الحوش<br><span style="color:var(--sand)">بالمقاس الجديد</span></h1>
<p style="font-size:4.2mm;color:var(--sand);margin-top:3mm">لوح {n('2.80 × 3.95')} م، يميل من {n('0°')} إلى {n('40°')}، على إطار حديدي قائم بذاته. لا ثقب في البيت.</p>
<div class="fig" style="height:150mm;margin:4mm 0;background:#f4ecde;border-radius:3mm;padding:4mm">{svg_html(iso)}</div>
<div class="kpis" style="color:var(--ink)"><div class="kpi"><b>463</b><span>ثقب صامولة وإضاءة</span></div><div class="kpi"><b>180</b><span>مسكة من مجموعة Set 01</span></div><div class="kpi"><b>5</b><span>زوايا: 0 · 10 · 20 · 30 · 40</span></div><div class="kpi"><b>0</b><span>ثقوب في حائط البيت أو أرضيته</span></div></div>
<p style="font-size:3.2mm;color:var(--sand)">مع هذا الدليل ملف منفصل للنجار والحدّاد: «مخططات النجار» (14 ورقة). هذا الدليل لك أنت: القرار، المساحة، الترتيب، ما تفحصه في كل مرحلة، تغيير الزاوية، السلامة والصيانة.</p>''', 'cover'))

# 2 what changed
sides = ''.join(f'<div class="fig">{svg_html(d2.side_view(th, k=0.02, small=True, mats=True)[0])}</div>' for th in D.ANGLES)
pl = d2.plan_view(k=0.022)[0]
pg('ما الذي تغيّر', f'''<p class="lead">الخطة السابقة كانت لوحاً {n('2.44 × 2.84')} م على زاوية ثابتة {n('15°')}، بهيكل خشبي و24 بلوكة ثقل. اللوح الجديد أطول بمتر وأعرض، ويميل حتى {n('40°')}. لذلك تغيّر الهيكل الذي يحمله.</p>
<div class="angles">{sides}</div>
<div class="cap">اللوح عند كل زاوية. الرقم العمودي أعلى نقطة، والأفقي بروز أعلى اللوح للأمام (مم).</div>
<h3>لماذا إطار حديدي بدل البلوك</h3>
<p>عند {n('40°')} يتعلق المتسلق على بعد {n('2.5')} م أمام المفصلات، واللوح نفسه يزن نحو {n(f'{round(D.PANEL_KG)}')} كغ. لمنع الانقلاب بالبلوك وحده تحتاج أكثر من طن خلف اللوح. الحل: قضيبان حديديان على الأرض يمتدان {n('3.2')} م للأمام تحت الفرشات. الحمل كله يقع بين طرفيهما، فلا ينقلب الإطار، ولا يحتاج بلوكاً ولا تثبيتاً بالحائط أو الأرض.</p>
<div class="g2"><div><h3>المساحة</h3><ul class="dots"><li>الإطار {n('3.2 × 3.7')} م، واترك {n('0.5')} م حوله: مساحة مستوية {n('4.2 × 4.7')} م.</li>
<li>الارتفاع: {n('4.26')} م عند {n('0°')} و{n('3.44')} م عند {n('40°')}. فوقه سماء مفتوحة أو {n('4.4')} م خالية على الأقل.</li>
<li>الوزن: اللوح نحو {n(round(D.PANEL_KG))} كغ والحديد نحو {n('400')} كغ.</li>
<li>الفرشات {n('3.0 × 3.2')} م بين القضيبين، سماكة {n('250–300')} مم.</li></ul></div>
<div class="fig" style="height:70mm">{svg_html(pl)}</div></div>''')

# 3 before you buy + who
pg('قبل أن تشتري', f'''<p class="lead">خمس دقائق قياس الآن توفّر تعديلاً مكلفاً لاحقاً. كل بند يغيّر رقماً في المخططات إن جاء مختلفاً.</p>
<ul class="check">
<li>قِس المكان: مساحة مستوية {n('4.2 × 4.7')} م. ضع لوحاً مستقيماً طوله {n('3')} م وميزان ماء: أي انخفاض أكثر من {n('10')} مم يحتاج حشوات تحت القضبان (الحدّاد يعرف).</li>
<li>انظر للأعلى: لا مظلة ولا سلك ولا شجرة فوق المساحة حتى {n('4.4')} م.</li>
<li>اتجاه الوجه: اجعل وجه اللوح نحو الشمال إن أمكن. الشمس في الجنوب، فيبقى الوجه والمسكات في الظل أغلب النهار، والإضاءة تُرى أوضح.</li>
<li>الإدخال: هل يدخل قضيب حديد طوله {n('3.7')} م ولوح خشب {n('2.44')} م من الباب إلى الحوش؟ إن لم يدخل، اطلب من الحدّاد قضيباً من قطعتين بوصلة براغي.</li>
<li>الكهرباء: مقبس خارجي محمي بقاطع تسرب (RCD) قريب من مكان علبة التحكم. الكهربائي يركّبه إن لم يوجد.</li>
<li>الجيران: عند {n('0°')} يرتفع اللوح {n('4.26')} م، وقد يعلو سور الحوش.</li></ul>
<h3>من يعمل ماذا</h3>
<table><tr><th>الشخص</th><th>العمل</th><th>ملفه</th></tr>
<tr><td><b>النجار</b></td><td>الألواح الست وثقوبها وصواميلها، الهيكل الخشبي، رفع اللوح وتركيب الألواح، تركيب الإضاءة من الخلف</td><td>مخططات النجار 1–9 و12–14، ودليل الإضاءة</td></tr>
<tr><td><b>الحدّاد</b></td><td>الإطار الحديدي، العارضة الحديدية للوح، الدعامتان، المفصلات، الجلفنة</td><td>مخططات النجار 10–11 و14</td></tr>
<tr><td><b>أنت</b></td><td>القياس والقرار، الفرشات، الرافعة، طقم الإضاءة، المسكات، الفحص في كل مرحلة، اختبار الحمل، التطبيق</td><td>هذا الدليل</td></tr>
<tr><td><b>فني إلكترونيات (اختياري)</b></td><td>داخل علبة التحكم إن لم تجهزها بنفسك</td><td>دليل الإضاءة، القسم 6</td></tr>
<tr><td><b>كهربائي</b></td><td>مقبس خارجي بقاطع تسرب فقط</td><td>—</td></tr></table>
<div class="note" style="margin-top:4mm">أرسل لكل واحد ملفه كاملاً، واطلب عرض سعر مكتوباً على «العمل والمواد حسب المخطط»، لا على «لوح تسلق» عام.</div>''')

# 4 timeline + what you buy
pg('الترتيب وما تشتريه أنت', f'''<table><tr><th>الأسبوع</th><th>ما يحدث</th></tr>
<tr><td class="num">1</td><td>قِس المكان. أرسل الملفات للنجار والحدّاد. اطلب سلاسل الإضاءة فوراً (تُصنع حسب الطلب وتتأخر أكثر من غيرها). اطلب الفرشات.</td></tr>
<tr><td class="num">2–3</td><td>الحدّاد يصنع الحديد. النجار يقص الألواح ويدهنها ويثقبها ويركّب الصواميل، ويبني الهيكل. استمر في طباعة المسكات.</td></tr>
<tr><td class="num">3</td><td>تركيب الإطار وضبط استوائه، ثم الهيكل على المفصلات، ثم رفعه إلى {n('0°')} وتركيب الألواح.</td></tr>
<tr><td class="num">4</td><td>وضعية الصيانة: اللوح على الحوامل والوجه للأسفل، وتركيب الإضاءة واختبارها. رفعه إلى زاويته، اختبار الحمل، الفرشات.</td></tr>
<tr><td class="num">5</td><td>تركيب المسكات من خريطة التطبيق. أول جلسة.</td></tr></table>
<h3>ما تشتريه أنت</h3>
<table><tr><th>البند</th><th>المواصفة</th><th>الكمية</th></tr>
<tr><td>فرشات سقوط</td><td>للخارج بغطاء PVC، سماكة {n('250–300')} مم، تغطي {n('3.0 × 3.2')} م بلا فراغات (مثلاً قطعتان {n('1.5 × 3.2')} م)</td><td>1 طقم</td></tr>
<tr><td>رافعة سلسلة يدوية</td><td>Lever hoist {n('1')} طن، سلسلة {n('3')} م، أو {n('1.5')} م مع حزام رفع {n('2')} م، وقفلا رفع {n('1')} طن</td><td>1</td></tr>
<tr><td>ميزان زاوية رقمي</td><td>لضبط الزوايا</td><td>1</td></tr>
<tr><td>طقم الإضاءة</td><td>حسب دليل الإضاءة: 10 سلاسل WS2811، علبة التحكم، المحوّل</td><td>1</td></tr>
<tr><td>براغي المسكات</td><td>SHCS درجة 8.8: {n('M10×45')} ×107، {n('M10×40')} ×27، {n('M10×35')} ×4، وحلقة M10 لكل واحد</td><td>138</td></tr>
<tr><td>براغي خشب للمسكات</td><td>غاطسة {n('5 مم')}، أطوال {n('25–90')} حسب ملف holds.csv: براغي منع الدوران للمسكات المثبتة ببرغي، و2–3 لكل مسكة من المسكات الـ42 المثبتة بالبراغي فقط</td><td>حسب الملف</td></tr>
<tr><td>إسفنج حماية</td><td>عازل أنابيب أو إسفنج للقضيبين وواجهة عارضة المفصلات</td><td>8 م</td></tr></table>''')

# 5 stages and checks
CHK = [
 ('الإطار الحديدي', ['كل القضبان على وسائدها المطاطية، لا شيء معلق', 'عارضة المفصلات مستوية: فرق أقل من 3 مم', 'كل براغي الوصلات مركّبة ومشدودة', 'الجلفنة سليمة، لا حواف حادة']),
 ('الهيكل على الحوامل', ['القطران متساويان (≈ 4842 مم، فرق أقل من 3 مم)', 'القوائم في أماكنها حسب الورقة 4', 'العارضة الحديدية مثبتة بكل القوائم']),
 ('الرفع إلى 0°', ['مسمارا القفل في ثقبي 0° بصامولتيهما', 'الدعامتان تنزلقان دون احتكاك', 'لا أحد تحت اللوح أثناء الرفع']),
 ('تركيب الألواح', ['الفاصل الأفقي مستوٍ لا درجة فيه', 'لا رأس برغي بارز، ولا طرف برغي يخرج من الوجه', 'عدد الثقوب في كل قطعة كما في الخريطة']),
 ('وضعية الصيانة والإضاءة', ['اللوح على 6 حوامل والوجه للأسفل', 'اختبار الكنس الأخضر من A1 إلى M19 (دليل الإضاءة)', 'لا سلك خلف صامولة']),
 ('الزاوية والاختبار', ['اختبار الحمل على 40° و20° نجح (الورقة 13)', 'الفرشات بلا فراغات، والإسفنج على القضبان', 'ثم المسكات'])]
cells = ''
for i, (t, items) in enumerate(CHK, 1):
    sv = ST.step(i).render(110)
    cells += f'<div class="st"><b><span class="tag">{i}</span>{t}</b><div class="fig">{svg_html(sv)}</div><ul class="check" style="font-size:2.95mm">' + ''.join(f'<li>{x}</li>' for x in items) + '</ul></div>'
pg('مراحل البناء وما تفحصه', f'<p class="lead" style="margin-bottom:3mm">لا تنتقل إلى المرحلة التالية قبل أن تُعلَّم مربعات المرحلة الحالية.</p><div class="stp6">{cells}</div>')

# 6 angle change
av = d2.side_view(20, k=0.034, show_hoist=True, ghost=[0, 40], dims=False)[0]
rows = ''.join(f"<tr><td class='num'>{th}°</td><td class='num'>{SH['holes'][th]}</td><td class='num'>{SUM[th]['top_h']}</td><td class='num'>{SUM[th]['overhang']}</td></tr>" for th in D.ANGLES)
pg('تغيير الزاوية', f'''<div class="g2"><div class="fig" style="height:110mm">{svg_html(av)}</div>
<div><p>الدعامتان تنزلقان، وفي كل دعامة خمسة ثقوب مكتوب عليها زاويتها. الرافعة تحمل اللوح أثناء التغيير فقط.</p>
<table><tr><th>الزاوية</th><th>ثقب الداخلي من مسمار A</th><th>أعلى نقطة</th><th>البروز</th></tr>{rows}</table></div></div>
<h3>الخطوات (شخصان، 10 دقائق)</h3>
<ol class="steps"><li>لا أحد على اللوح أو تحته. ارفع الفرشة الأمامية إن كانت ستعيق.</li>
<li>علّق الرافعة بقفلي الرفع بين لسان وسط العارضة الخلفية ولسان وسط ظهر اللوح، وشدّها حتى يدور مسمارا القفل بسهولة.</li>
<li>فك صامولتي النايلوك وأخرج المسمارين.</li>
<li>قصّر السلسلة لتقريب اللوح من {n('0°')}، أو أطلها ليميل أكثر. أحدكما يشغّل الرافعة والآخر يراقب الدعامتين.</li>
<li>حين يقابل ثقب الزاوية الجديدة ثقب القفل في الدعامتين معاً، أدخل المسمارين وركّب الصامولتين وشدّهما.</li>
<li>أرخِ الرافعة، ثم هزّ أعلى اللوح: لا خلوص.</li>
<li>في التطبيق غيّر زاوية اللوح، فتظهر مسائل تلك الزاوية (100 مسألة لكل زاوية).</li></ol>
<div class="warn">لا تتسلق واللوح معلق على الرافعة وحدها، ولا تفك أكثر من مسمار قفل واحد والرافعة غير مشدودة.</div>''')

# 7 safety
fz = d2.plan_view(k=0.024, fall=True, th_outline=(40,))[0]
pg('السلامة', f'''<div class="g2"><div><h3 style="margin-top:0">الفرشات</h3><ul class="dots">
<li>تغطي ما بين القضيبين كاملاً: {n('3.0')} م عرضاً و{n('3.2')} م من عارضة المفصلات إلى طرفي القضيبين.</li>
<li>سماكة {n('250–300')} مم: سطحها يكون بمستوى عارضة المفصلات ({n('295')} مم).</li>
<li>لا فراغ بين القطع، ولا حافة صلبة مكشوفة: إسفنج على القضيبين وعلى واجهة عارضة المفصلات وعلى المائلين حتى ارتفاع {n('1.5')} م.</li>
<li>عند {n('40°')} يقع السقوط حتى {n('3')} م أمام المفصلات، فلا تقصّر الفرشات.</li></ul></div>
<div class="fig" style="height:85mm">{svg_html(fz)}</div></div>
<h3>قواعد اللوح</h3><ul class="dots">
<li>متسلق واحد في كل مرة. الإطار محسوب لشخصين مع هامش، لكن متسلقين معاً يسقط أحدهما على الآخر.</li>
<li>لا أحد يقف على الفرشات تحت متسلق.</li>
<li>الأطفال تحت إشراف دائم. لا تعلّق على الدعامتين ولا على الإطار.</li>
<li>قبل كل جلسة: مسمارا القفل في مكانهما بصامولتيهما، ونظرة على الدعامتين والمفصلات.</li>
<li>الحرارة: في الصيف تسلّق قبل 9 صباحاً أو بعد الغروب. المس المسكة أولاً: إن لم تستطع إمساكها 5 ثوانٍ فالبلاستيك أطرى من أن تثق به.</li></ul>
<h3>أول جلسة</h3><ul class="check">
<li>اختبار الحمل في مخططات النجار (الورقة 13) نجح وأنت حاضر.</li>
<li>كل مسكة قدم: اضغط عليها بوزنك عند ارتفاع الركبة قبل أن تثق بها أعلى.</li>
<li>كل مسكة يد تحت {n('1.5')} م: تعلّق عليها قبل أن تتسلق فوقها.</li>
<li>بعد أول أسبوع: أعد شد براغي المسكات، فالـASA يستقر قليلاً تحت الحلقة. الشد باليد بمفتاح قصير، نحو {n('4')} نيوتن·م فقط، وبرغي منع الدوران هو ما يمنع الدوران.</li></ul>''')

# 8 maintenance
pg('الصيانة في الحوش', f'''<p class="lead">الشمس والرطوبة هما خصما اللوح. فحص قصير منتظم يكفي.</p>
<table><tr><th>متى</th><th>ماذا</th></tr>
<tr><td>قبل كل جلسة</td><td>مسمارا القفل وصامولتاهما. لا شيء غريب تحت الفرشات.</td></tr>
<tr><td>أسبوعياً في الشهر الأول</td><td>براغي المسكات (4 نيوتن·م، لا أكثر). أي مسكة فيها خط أبيض أو شق حول الثقب تُستبدل.</td></tr>
<tr><td>شهرياً</td><td>براغي المفصلات والعارضة الحديدية والوصلات الحديدية. أي نقطة صدأ: فرشاة سلك ثم دهان زنك. الفرشات تُرفع وتُجفف.</td></tr>
<tr><td>كل 6 أشهر</td><td>الخشب: شقوق، انتفاخ في حواف الخشب الرقائقي، رؤوس براغي صدئة. دهان ترميمي حيث تقشّر الدهان.</td></tr>
<tr><td>بعد كل مطر أو غبار شديد</td><td>تجفيف الفرشات، تنظيف المسكات بالماء والصابون، والتأكد أن علبة التحكم مغلقة.</td></tr>
<tr><td>سنوياً</td><td>اختبار الحمل من جديد على 40°.</td></tr></table>
<h3>الإضاءة والكهرباء</h3><ul class="dots"><li>المحوّل في الظل، داخل البيت أو في صندوق مهوّى، ومقبسه بقاطع تسرب.</li><li>اللوح يُرى أوضح في الظل؛ مظلة فوق منطقة التسلق تساعد، بشرط أن تكون أعلى من {n('4.4')} م أو تُزال قبل الرفع إلى {n('0°')}.</li><li>إن انطفأ جزء من الإضاءة: انظر جدول الأعطال في دليل الإضاءة.</li></ul>
<h3>الوصول إلى ظهر اللوح لاحقاً</h3><p>لأي إصلاح في الإضاءة: أنزل اللوح بالرافعة إلى وضعية الصيانة ({n('90°')}، الوجه للأسفل على الحوامل) كما في خطوة التركيب 5. لا تتسلق على ظهر اللوح.</p>''')

# 9 engineering
def r(x): return f'{x:.1f}'
er = ''.join(f"<tr><td class='num'>{th}°</td><td class='num'>{r(SUM[th]['lc1']['T'])}</td><td class='num'>{r(SUM[th]['lc2']['T'])}</td><td class='num'>{r(SUM[th]['lc2']['R0'])}</td><td class='num'>{r(SUM[th]['lc2']['R1'])}</td><td class='num'>{r(SUM[th]['lc2']['Mmax'])}</td></tr>" for th in D.ANGLES)
pg('الأرقام الهندسية', f'''<p class="lead">هذا ما حسبته لاختيار المقاسات، حتى تعرف هامش الأمان وتعطيه لمهندس إن احتجت.</p>
<h3>الأحمال</h3><ul class="dots"><li>اللوح كاملاً مع المسكات والإضاءة: نحو {n(round(D.PANEL_KG))} كغ.</li>
<li>الاستخدام العادي: متسلق {n('100')} كغ عند أعلى المسكات، مع معامل حركة {n('1.5')}.</li>
<li>الحمل الزائد (للتصميم): متسلقان {n('100')} كغ معاً عند الأعلى وعلى جانب واحد، مع معامل حركة {n('2')}.</li></ul>
<h3>النتائج لكل جانب</h3>
<table><tr><th>الزاوية</th><th>شد الدعامة، عادي (كيلونيوتن)</th><th>شد الدعامة، زائد</th><th>ضغط القضيب على الأرض: الخلف</th><th>الأمام</th><th>عزم القضيب (كن·م)</th></tr>{er}</table>
<p class="small" style="color:var(--soft)">ضغط الطرفين على الأرض موجب في كل الحالات، أي لا ينقلب الإطار حتى مع الحمل الزائد على {n('40°')}.</p>
<h3>هامش المقاسات عند الحمل الزائد على 40°</h3><table>
<tr><th>العنصر</th><th>المقاس</th><th>الإجهاد التقريبي</th><th>المسموح</th></tr>
<tr><td>القضيب الأرضي</td><td class="num">RHS 150×100×5</td><td class="num">≈ 96 MPa</td><td class="num">≈ 165 MPa</td></tr>
<tr><td>العارضة الحديدية للوح</td><td class="num">RHS 120×60×4</td><td class="num">≈ 64 MPa</td><td class="num">≈ 165 MPa</td></tr>
<tr><td>القوائم الخشبية</td><td class="num">45×145</td><td class="num">≈ 6 MPa</td><td class="num">≈ 10 MPa</td></tr>
<tr><td>مسمار الدعامة</td><td class="num">M16 8.8</td><td class="num">6.2 kN</td><td class="num">&gt; 100 kN</td></tr></table>
<div class="warn" style="margin-top:4mm">هذه حسابات يدوية مبسطة، ليست تصميماً معتمداً بختم مهندس. لبيتك مع اختبار الحمل هي كافية في رأيي. قبل تركيب لوح مثله في مدرسة أو مول أو أي مكان عام، اطلب من مهندس إنشائي مراجعة الإطار والوصلات الملحومة.</div>''')

def build():
    out = ''
    N = len(PAGES)
    for i, (t, h, cls) in enumerate(PAGES, 1):
        if cls == 'cover':
            out += f'<section class="pg cover">{h}<div class="ft" style="color:var(--sand);border-color:#4a3a3c"><span>زكريت بورد · دليل المالك · {DATE}</span><span class="num">{i} / {N}</span></div></section>'
        else:
            out += f'<section class="pg"><div class="hd"><h2>{t}</h2><span class="w">Zekreet Board</span></div>{h}<div class="ft"><span>زكريت بورد · دليل المالك · {DATE}</span><span class="num">{i} / {N}</span></div></section>'
    return f'<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><title>زكريت بورد · دليل المالك</title>{FONTS}<style>{CSS}</style></head><body>{out}</body></html>'
if __name__ == '__main__':
    import sys; open(sys.argv[1], 'w').write(build())
