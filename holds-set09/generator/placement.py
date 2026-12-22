"""Check rotated footprints, all fasteners and all 368 insert centers in the updated panel frame."""
import json,numpy as np,math,csv
from catalog import *
from solve import CACHE
from scipy.spatial import ConvexHull,cKDTree
from shapely.geometry import Polygon
from shapely import affinity
from itertools import combinations
def rows_to_csv(name,rows):
    with open(ROOT/name,'w',newline='') as f:
        d=csv.DictWriter(f,fieldnames=list(rows[0]))
        d.writeheader(); d.writerows(rows)
def rotation(a):
    a=math.radians(a)
    return np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]])
HOLES=np.array([(100*k,145+100*j) for j in range(35) for k in range(-10+(j%2),11,2)])
assert len(HOLES)==368
TREE=cKDTree(HOLES)
def hull(i):
    d=np.load(CACHE/f'{i}.npz')['v'][:,:2]
    return d[ConvexHull(d).vertices]
def hw(i):return json.loads((CACHE/f'{i}.json').read_text())['hw']
def loc(i,r=None):
    x,y,ang,j=(r or WALL[i])
    v=hull(i)@rotation(ang)+[x,y]
    screws=np.array([[q['x'],q['y']] for q in hw(i) if q['t']=='screw'])@rotation(ang)+[x,y]
    return Polygon(v),screws
def allpos(strict=True):
    positions={}
    for i in WALL:
        if not (CACHE/f'{i}.json').exists() and not strict:continue
        f,s=loc(i);positions[i]=(f,s)
        if i not in CENTRE:
            positions[i+1]=(affinity.scale(f,-1,1,origin=(0,0)),s*[-1,1])
    return positions
def audit(P):
    gaps=sorted((round(P[i][0].distance(P[j][0]),2),i,j) for i,j in combinations(P,2) if abs(P[i][0].centroid.x-P[j][0].centroid.x)<300 and abs(P[i][0].centroid.y-P[j][0].centroid.y)<300)
    edges=sorted((round(min(x+1220,1220-X,y,3660-Y),2),i) for i,(p,s) in P.items() for x,y,X,Y in [p.bounds])
    insert=sorted((round(float(TREE.query(s)[0].min()),2),i) for i,(p,s) in P.items())
    return gaps,edges,insert
if __name__=='__main__':
    P=allpos(False);g,e,s=audit(P);print('loaded',len(P),'min',g[:4],e[:5],s[:6]);print('gaps',[a for a in g if a[0]<40 and a[1]%2]);print('screws',[a for a in s if a[0]<33 and a[1]%2])

def build():
    with open(ROOT/'generator'/'targets.csv') as ledger:PROJECTOR={(float(r['x_mm']),float(r['y_mm'])):int(r['projector_id']) for r in csv.DictReader(ledger)}
    import itertools,hashlib
    from measures import mechanical
    from shapes import Shape
    from check_batch import flagged
    from comfort import assess
    P=allpos()
    assert len(P)==224
    g,e,s=audit(P)
    assert g[0][0]>=40 and e[0][0]>45 and s[0][0]>=32,(g[:3],e[:3],s[:3])
    table=[];installed=[];screws=[];parts=[];centers=[];twins=[]
    for i in masters():
        src=json.loads((CACHE/f'{i}.json').read_text())
        p=SPEC[i];h=Shape(i);h.fit()
        assert h.hw==src['hw'] and h.p==src['spec']
        assert not flagged(src['elastic'])
        G=np.load(CACHE/f'{i}.npz')
        run=assess(h,G['v'])
        target={'jug':8.,'finish':7.,'minijug':6.5,'edge':4.5,'undercling':4.5,'rail':5.,'crimp':3.5,'micro':3.3,'fingeredge':4,'sloper':10,'pinch':4,'chip':2.2,'smear':2.0}[p['type']]
        assert run['contact']['p002_mm']>=target and run['wrap']['minimum_sample_mm']>=2.0,(i,run)
        for idx in ([i] if i in CENTRE else [i,i+1]):
            k=key(idx); f=ROOT/'reports'/(k+'.json');record=json.loads(f.read_text())
            assert record['elastic_master']==src['elastic'],k
            assert record['params']==h.p
            for typ,digest in [('stl','stl_sha256'),('model','3mf_sha256')]:
                assert hashlib.sha256((ROOT/record['files'][typ]).read_bytes()).hexdigest()==record['files'][digest]
            record.update(curvature_master=run,contact_target_mm=target,screen='geometry and model only',released_for_climbing=False)
            f.write_text(json.dumps(record,indent=2,ensure_ascii=False))
            geo=record['geometry']; grip=geo['grip'];q=record['elastic_master'];mt=record['mount_model']
            if idx==i:ref=grip
            else:
                assert ref==grip
                twins.append((i,idx))
            side=record['hand']
            station='spare';x=y=a=None;project=None
            if i in WALL:
                x,y,a,old=WALL[i]
                if idx>i:x=-x;a=-a;old+=1
                if h.so:
                    station='free'
                else:
                    assert TREE.query([x,y])[0]<.01
                    station='BCDEFGHIJKL'[int((x+1000)/200)]+str(int((y-145)/200)+1)
                project=PROJECTOR[(x,y)]
                installed.append(dict(id=k,source_position_id=f'Z4-{old:03}',type=p['type'],hand=side,twin=record['twin'],position=station,x_mm=x,y_mm=y,turn_deg=a,projector_id=project))
                centers.append((x,y))
                for n,(xx,yy) in enumerate(P[idx][1]):
                    screws.append(dict(id=k,n=n+1,x_mm=round(xx,3),y_mm=round(yy,3),nearest_insert_mm=round(float(TREE.query([xx,yy])[0]),3)))
            table.append(dict(id=k,name=p['name'],type=p['type'],variant=p['kind'],theme=p['theme'],hand=side,twin=record['twin'],status='wall' if i in WALL else 'spare',
               position=station,x_mm=x,y_mm=y,turn_deg=a,projector_id=project,nominal_width_mm=h.w,nominal_depth_mm=p.get('d'),
               central_span_mm=grip.get('central_span_mm'),central_bed_incut_deg=grip.get('center_incut_deg'),hook_mm=grip.get('center_hook_mm'),
               contact_target_mm=target,contact_p0_2_mm=run['contact']['p002_mm'],outside_p0_2_mm=run['wrap']['p002_mm'],
               X=geo['size_mm'][0],Y=geo['size_mm'][1],Z=geo['size_mm'][2],solid_g=geo['mass_g_solid'],bolt_mm=record['bolt_length_model_mm'],screw_count=2,
               model_screws_mm=' / '.join(str(5 if h.so else 6)+'x'+str(a['L']) for a in record['hardware'] if a['t']=='screw'),
               pin_ratio=mt.get('moment_ratio'),withdrawal_N=mt.get('withdrawal_est_N'),corrected_Z_MPa=q['szz_screen'],VM_MPa=q['vm_max'],preload_MPa=q['sustained']['tension_p999'],
               surface_design=p['motion'],central_straight_mm=grip.get('samples',[{},{}])[1].get('straight_run_mm'),outer_minimum_sample_mm=run['wrap']['minimum_sample_mm'],grade='UNRATED',physical_status='PROTOTYPE ONLY',stl=record['files']['stl'],model=record['files']['model']))
    assert len(set(centers))==224 and len(twins)==128 and len(table)==264 and len(screws)==448
    assert len(set(r['projector_id'] for r in installed))==224
    mapping={r['id']:r for r in installed}
    for r in installed:
        if r['twin']:
            b=mapping[r['twin']];assert (b['x_mm'],b['y_mm'],b['turn_deg'])==(-r['x_mm'],r['y_mm'],-r['turn_deg'])
        else:assert r['x_mm']==r['turn_deg']==0
    distances=cKDTree([[r['x_mm'],r['y_mm']] for r in screws]).query([[r['x_mm'],r['y_mm']] for r in screws],k=2)[0][:,1]
    stats=dict(body_gap_mm=g[0][0],closest_pair=[key(g[0][1]),key(g[0][2])],edge_gap_mm=e[0][0],screw_to_insert_mm=s[0][0],
               closest_screw=key(s[0][1]),nearest_screw_pair_mm=round(float(min(distances)),2),
               positions=224,spares=40,bolt_on=sum(r['position']!='free' for r in installed),screw_on=sum(r['position']=='free' for r in installed),
               all_mass_g=round(sum(r['solid_g'] for r in table),1),wall_mass_g=round(sum(r['solid_g'] for r in table if r['status']=='wall'),1),
               model_cases=sum(len(json.loads((CACHE/f'{i}.json').read_text())['elastic']['cases']) for i in masters()))
    rows_to_csv('holds.csv',table);rows_to_csv('layout.csv',installed);rows_to_csv('screw-audit.csv',screws)
    (ROOT/'layout.json').write_text(json.dumps(dict(set='Zekreet 09',revision='R1',status='geometry proposal, no approval for drilling or climbing',
        panel_mm=[2440,3660],pitch_mm=200,grid_rows=18,grid_columns='BCDEFGHIJKL',kickboard=False,insert_count=368,
        coordinates='millimetres in panel. X from G positive right. Y up from panel bottom. Positive turns clockwise.',
        projector='Proposed unique IDs with actual centers. Requires app and controller support. Validate the new frame before use.',
        summary=stats,places=installed,spares=[r['id'] for r in table if r['status']=='spare']),indent=2))
    print(json.dumps(stats))
