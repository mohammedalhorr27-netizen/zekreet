"""Compile the comparison against original Set 08 R1 reports. Operates in the new edition only."""
from catalog import ROOT, key, ninth
from pathlib import Path
from collections import Counter
import re,csv,json,sys
def read(base,name):
    return list(csv.DictReader(open(base/(name+'.csv'),encoding='utf-8')))
def save(name,items):
    with (ROOT/(name+'.csv')).open('w',newline='') as file:
        w=csv.DictWriter(file,fieldnames=list(items[0]))
        w.writeheader();w.writerows(items)
def obj(base,name):
    return json.loads((base/(name+'.json')).read_text())
def update(base):
    assert ROOT.resolve()!=base.resolve()
    old=read(base,'holds');new=read(ROOT,'holds')
    assert len(new)==len(old)==264
    points=read(ROOT,'sections')
    def heights(k):return [float(r['height_mm']) for r in points if r['id']==k]
    out=[];total=0
    for i,(a,b) in enumerate(zip(old,new),1):
        k=key(i);prev=a['id'];assert k==b['id']
        for t in ['type','hand','position','x_mm','y_mm','turn_deg','status','projector_id']:
            assert a[t]==b[t],(k,t,a[t],b[t])
        A=obj(base,'reports/'+prev);B=obj(ROOT,'reports/'+k)
        if k==prev:
            assert A['files']==B['files'] and A['material_study']==B['material_study']
            continue
        assert a['type'] in ('micro','smear') and a['status']=='wall'
        for u,v in zip(A['hardware'],B['hardware']):
            assert all(u[t]==v[t] for t in ['x','y','L','zs','r','rh'])
        assert a['estimate_profile']==b['estimate_profile']=='dense'
        if b['hand']=='L':total+=len(B['elastic_master']['cases'])
        x=dict(set08=prev,set09=k,projector_id=b['projector_id'],family=b['type'],set08_form=a['variant'],set09_form=b['variant'],twin=b['twin'])
        for name,col in [('contact','contact_p0_2_mm'),('outer','outer_minimum_sample_mm'),('bed','central_straight_mm'),('hook','hook_mm'),('filament','estimated_filament_g'),('z_screen','corrected_Z_MPa'),('preload','preload_MPa')]:
            for label,row in [('08',a),('09',b)]:x[name+'_'+label]=row[col]
        assert float(x['contact_09'])>float(x['contact_08']) and float(x['outer_09'])>float(x['outer_08'])
        if b['type']=='micro':assert float(x['bed_09'])>=float(x['bed_08'])
        for y,name in [(prev,'08'),(k,'09')]:
            heights1=heights(y)
            for label,j in [('left',0),('mid',len(heights1)//2),('right',-1)]:x[label+'_'+name]=heights1[j]
        x['status']='UNRATED'
        out.append(x)
    assert total==17 and len(out)==18
    save('comparison',out)
    for n in ('problem-review.csv','app-audit.json','app-target-crosswalk.csv'):
        text=(base/n).read_text()
        text=re.sub(r'Z8-(\d{3})',lambda m:key(int(m.group(1))),text).replace('set08_target','set09_target')
        (ROOT/n).write_text(text)
    fields=['start','hands','finish','foot']
    legacy=read(ROOT,'problem-review')
    refs=[x for x in legacy if 'Z9-' in ' '.join(x[t] for t in fields)]
    save('problems-affected',refs)
    print('Legacy direct references',len(refs),'affected records', Counter(k for x in legacy for t in fields for k in x[t].split() if k.startswith('Z9-')))
    print('New 17 cases across 9 masters. All 18 radius pairs improved. Same positions and recesses.')
if __name__=='__main__':update(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT.parent/'Set08')
