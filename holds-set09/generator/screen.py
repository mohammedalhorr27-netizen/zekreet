"""Surface and hardware acceptance for each master body. The same limits apply to all revisions."""
from solve import *
from comfort import *
from measures import mechanical,measure
from check_batch import flagged
import trimesh
def test(i):
    a=json.loads((CACHE/f'{i}.json').read_text())
    src=np.load(CACHE/f'{i}.npz');v,t=src['v'],src['t']
    h=Shape(i);h.fit()
    assert h.hw==a['hw'] and h.p==a['spec'],i
    pts=v[v[:,2]<.01,:2];h.hull=pts[ConvexHull(pts).vertices]
    f=a['elastic'];mt=mechanical(h)
    target={'jug':8.,'finish':7.,'minijug':6.5,'edge':4.5,'undercling':4.5,'rail':5.,'crimp':3.5,'micro':3.3,'fingeredge':4,'sloper':10,'pinch':4,'chip':2.2,'smear':2.0}[h.t]
    run=assess(h,v)
    gr=measure(h,v,t)
    issues=flagged(f)
    if run['contact']['p002_mm']<target:issues.append('contact')
    if run['wrap']['minimum_sample_mm']<2:issues.append('outside')
    if not mt['passes_estimate']:issues.append('fixing')
    mass=round(trimesh.Trimesh(v,t,process=False).volume*1.07/1000,1)
    d=dict(id=key(i),type=h.t,issues=' '.join(issues),solid_g=mass,contact=run['contact']['p002_mm'],outside=run['wrap']['minimum_sample_mm'],outside_at=run['wrap']['at_mm'],Z=f['szz_screen'],pre=f['sustained']['tension_p999'],moment=mt.get('moment_ratio',mt.get('withdrawal_ratio')),span=gr.get('central_span_mm',''))
    return d
if __name__=='__main__':
    for i in masters():
        if not (CACHE/f'{i}.json').exists():continue
        if 'revision' not in SPEC[i] and 'FULL' not in os.environ:continue
        path=CACHE/f'{i}.screen'
        if not path.exists() or path.stat().st_mtime<(CACHE/f'{i}.json').stat().st_mtime:
            d=test(i);path.write_text(json.dumps(d))
        else:d=json.loads(path.read_text())
        if d['issues'] or '-a' in sys.argv:print(' '.join(map(str,d.values())),flush=True)
