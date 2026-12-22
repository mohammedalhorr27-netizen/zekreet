"""Inclination of one outward central bed tangent in the room. No estimates of grades or comfort."""
import math, csv, json, itertools
from pathlib import Path
from catalog import ROOT

def inclination(incut,turn,tilt):
    a,r,t=map(math.radians,(incut,turn,tilt))
    return math.degrees(math.asin(max(-1,min(1,math.sin(a)*math.cos(r)*math.cos(t)-math.cos(a)*math.sin(t)))))
def evaluate():
    assert abs(inclination(20,0,40)+20)<1e-9
    assert abs(inclination(20,180,0)+20)<1e-9
    assert abs(inclination(20,-30,10)-inclination(20,30,10))<1e-9
    import numpy as np
    from shapely.geometry import MultiPoint
    from shapely import affinity
    import xml.etree.ElementTree as ET
    import zipfile
    installed=[r for r in csv.DictReader(open(ROOT/'holds.csv')) if r['status']=='wall']
    outlines={}
    for row in installed:
        p=ROOT/row['stl']
        if p.exists():
            data=p.read_bytes()
            count=int.from_bytes(data[80:84],'little')
            points=np.ndarray((count,3,3),dtype='<f4',buffer=data,offset=96,strides=(50,12,4)).reshape(-1,3)[:,:2]
        else:
            with zipfile.ZipFile(ROOT/row['model']) as f:
                data=ET.fromstring(f.read('3D/3dmodel.model'))
                points=np.array([(v.get('x'),v.get('y')) for v in data.iterfind('.//{*}vertex')],np.float32)
        from scipy.spatial import ConvexHull
        shape=MultiPoint(points[ConvexHull(points).vertices]).convex_hull
        rotated=affinity.rotate(shape,-float(row['turn_deg']),origin=(0,0))
        outlines[row['id']]=affinity.translate(rotated,float(row['x_mm']),float(row['y_mm']))
    checklist=[]
    for r in installed:
        k=r['id']; poly=outlines[k]
        x,y,X,Y=poly.bounds
        gap,neighbor=min((round(poly.distance(b),2),a) for a,b in outlines.items() if a!=k)
        record=dict(id=k,twin=r['twin'],type=r['type'],position=r['position'],turn_deg=r['turn_deg'],nearest_body=neighbor,
                    body_gap_mm=gap,panel_edge_mm=round(min(x+1220,1220-X,y,3660-Y),2),straight_center_mm=r['central_straight_mm'])
        for a in range(0,41,10):
            record['center_tangent_at_'+str(a)+'_deg']=round(inclination(float(r['central_bed_incut_deg']),float(r['turn_deg']),a),2) if r['central_straight_mm'] else ''
        checklist.append(record)
    assert len(checklist)==224
    with (ROOT/'wall-review.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(checklist[0]));w.writeheader();w.writerows(checklist)
    print('Final mesh nearest gaps',min(row['body_gap_mm'] for row in checklist),min(row['panel_edge_mm'] for row in checklist))
    print(sum(bool(row['straight_center_mm']) for row in checklist),'straight center runs')
if __name__=='__main__':evaluate()
