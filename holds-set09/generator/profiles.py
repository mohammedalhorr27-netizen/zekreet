"""Measure marked STL triangles, in mm. The board rotation is excluded from the local sections."""
import json,csv
from pathlib import Path
from catalog import ROOT,key,ninth
import numpy as np
from measures import section,at_z
def read_mesh(path):
    data=path.read_bytes()
    n=int.from_bytes(data[80:84],'little')
    assert 84+50*n==len(data)
    v=np.ndarray((n,3,3),dtype='<f4',buffer=data,offset=96,strides=(50,12,4)).astype(float)
    return v.reshape(-1,3),np.arange(3*n).reshape(-1,3)
def trace(root,k):
    report=json.loads((root/'reports'/(k+'.json')).read_text())
    p=report['params']
    v,t=read_mesh(root/report['files']['stl'])
    vals=[]
    if p['type']=='micro':
        xs=np.linspace(-p['w']*.4,p['w']*.4,41)
        for x in xs:
            seg=section(v,t,x+.0001)
            # Crest at the transition from the bed to the outer roll
            zz=np.arange(p['base']+p['d']-1,min(p['P']-.25,p['base']+p['d']+3),.02)
            yy=at_z(seg,zz)
            vals.append(yy.max())
        label='lip_y'
    else:
        xs=np.arange(-24.,25.,1.)
        line=section(v,t,12.0001,1)
        vals=at_z(line[:,:,::-1],xs)
        label='face_z'
    assert min(vals)>0
    return [(round(x,4),round(y,4)) for x,y in zip(xs,vals)],label
def build(base):
    with open(ROOT/'sections.csv','w',newline='') as fd:
        out=csv.writer(fd)
        out.writerow(['id','station','x_mm','coordinate','height_mm'])
        for i in ninth.IDS:
            for path,k in [(base,'Z8-%03d'%i),(ROOT,key(i))]:
                l1,name=trace(path,k)
                l2,_=trace(path,k[:3]+str(i+1))
                delta=max(abs(a[1]-b[1]) for a,b in zip(l1,l2[::-1]))
                assert delta<.02,(k,delta)
                for part,seq in [(k,l1),(k[:3]+str(i+1),l2)]:
                    for j,(x,y) in enumerate(seq):out.writerow([part,j,x,name,y])
                inc=10 if i<200 else 12
                print(k,name,[round(y,2) for x,y in l1[::inc]],'mirror',round(delta,4))
if __name__=='__main__':
    import sys
    build(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT.parent/'Set08')
