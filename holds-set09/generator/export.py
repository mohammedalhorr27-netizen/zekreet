"""Both file formats are emitted from one identified mesh and parsed back for equality."""
import os
for var in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[var]='1'
from shapes import *
from quality import screen
from check_batch import flagged
from solve import CACHE,sha
from catalog import *
from measures import mechanical,measure
from concurrent.futures import ProcessPoolExecutor
import sys,json,zipfile,struct,re,traceback
from xml.sax.saxutils import escape
from xml.etree import ElementTree as ET
import trimesh
def mark(m,i,h):
    """Readable when viewed from the mounting side, arrow points toward local +y."""
    name='9'+str(i).zfill(3)
    cs,w,ht=text_section(name,1.18)
    scale=.70 if h.so else .89
    y={'chip':-16,'smear':9,'micro':-24,'pinch':-23}.get(h.t,-17)
    pts=np.array([[x,yy] for x in (-w*scale*.55,w*scale*.55) for yy in (y-4,y+4)])
    assert np.max(h.field(pts[:,0],pts[:,1],1.7))<-1.5
    back=m3.Manifold.extrude(cs,1.45).scale((scale,scale,1)).mirror((1,0,0)).translate((w*scale/2,y-3.5*scale,-1))
    part=m-back
    assert part.status()==m3.Error.NoError and part.genus()==len(h.hw)
    return clean(part)
def write3(v,t,file,name):
    ns='http://schemas.microsoft.com/3dmanufacturing/core/2015/02'
    intro=f'<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xml:lang="en-US" xmlns="{ns}"><metadata name="Title">{escape(name)}</metadata><resources><object id="1" type="model" name="{escape(name)}"><mesh><vertices>'
    # Nine significant decimal digits give a lossless float32 round trip.
    vertices=''.join('<vertex x="%.9g" y="%.9g" z="%.9g"/>'%(x,y,z) for x,y,z in v)
    triangles=''.join('<triangle v1="%d" v2="%d" v3="%d"/>'%(a,b,c) for a,b,c in t)
    data=intro+vertices+'</vertices><triangles>'+triangles+'</triangles></mesh></object></resources><build><item objectid="1"/></build></model>'
    with zipfile.ZipFile(file,'w',zipfile.ZIP_DEFLATED,compresslevel=4) as z:
        z.writestr('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="r1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr('3D/3dmodel.model',data)
def verify(stl,three):
    with zipfile.ZipFile(three) as z:
        m=ET.fromstring(z.read('3D/3dmodel.model'))
        assert m.attrib['unit']=='millimeter'
        vv=np.array([(e.get('x'),e.get('y'),e.get('z')) for e in m.iterfind('.//{*}vertex')],dtype=np.float32)
        tt=np.array([(e.get('v1'),e.get('v2'),e.get('v3')) for e in m.iterfind('.//{*}triangle')],dtype=np.int32)
    st=stl.read_bytes()
    n=struct.unpack_from('<I',st,80)[0]
    assert n==len(tt) and len(st)==84+50*n
    tri=np.ndarray((n,3,3),dtype='<f4',buffer=st,offset=96,strides=(50,12,4))
    assert np.array_equal(tri,vv[tt]), 'triangles differ'
    return {'triangle_coordinates_identical':True,'stl_sha256':sha(st),'3mf_sha256':sha(three.read_bytes())}
def publish(i):
    if i not in ninth.IDS:raise ValueError(i)
    j=json.loads((CACHE/f'{i}.json').read_text());fe=j['elastic']
    assert not flagged(fe),flagged(fe)
    source=np.load(CACHE/f'{i}.npz');v,t=source['v'],source['t']
    assert fe['base_sha256']==sha(v.tobytes()+t.tobytes())
    shape=Shape(i);shape.fit()
    assert j['spec']==shape.p and j['hw']==shape.hw, 'stale job'
    P=v[v[:,2]<.01,:2];shape.hull=P[ConvexHull(P).vertices]
    estimate=mechanical(shape)
    assert estimate['passes_estimate'], estimate
    m=to_manifold(v,t)
    for code in ([i] if i in CENTRE else [i,i+1]):
        right=code!=i
        part=m.mirror((1,0,0)) if right else m
        if right:assert abs(m.volume()-part.volume())<.005
        part=mark(part,code,shape)
        pv,pt=mesh_arrays(part)
        geometry=screen(pv,pt)
        assert geometry['solid'] and geometry['min_area']>0 and not geometry['intersections'] and geometry['overhang']<100,geometry
        x=trimesh.Trimesh(pv,pt,process=True)
        assert x.euler_number==2-2*len(shape.hw) and x.body_count==1
        geometry.update(faces=len(pt),volume_cm3=round(x.volume/1000,3),size_mm=x.extents.round(2).tolist(),mass_g_solid=round(R.DENSITY*x.volume/1000,2),body_count=1,
           base_mark='9'+str(code).zfill(3)+' up',through_holes=len(shape.hw),grip=measure(shape,pv*np.array([-1,1,1]) if right else pv,pt))
        hw=[dict(q,x=-q['x'] if right else q['x']) for q in shape.hw]
        k=key(code);name=shape.p['name'];stem=k+'_'+shape.t
        stl=ROOT/'stl'/(stem+'.stl');three=ROOT/'3mf'/(stem+'.3mf')
        title=k+' '+name+' | Zekreet 09 | Prototype - no load rating'
        write_stl(part,stl,title);write3(pv,pt,three,title)
        files=verify(stl,three)
        manifest=dict(id=k,name=name,hand='C' if i in CENTRE else ('R' if right else 'L'),twin=None if i in CENTRE else key(i if right else i+1),
          master=key(i),prototype_only=True,physical_validation=False,frame='X right, Y up, Z out. Master parameters and simulation coordinates precede reflection. Hardware coordinates are final.',
          params=j['spec'],geometry=geometry,hardware=hw,bolt_length_model_mm=shape.L or None,
          mount_model=estimate,elastic_master=fe,files=dict(stl=str(stl.relative_to(ROOT)),model=str(three.relative_to(ROOT)),**files))
        (ROOT/'reports'/(k+'.json')).write_text(json.dumps(manifest,indent=2,default=lambda x:x.tolist()))
    return key(i)
def guarded(i):
    try:return publish(i)
    except Exception as e:return f'FAIL {i} {traceback.format_exc()}'
if __name__=='__main__':
    ids=list(map(int,sys.argv[1:])) or [i for i in masters() if (CACHE/f'{i}.json').exists() and (not (ROOT/'reports'/(key(i)+'.json')).exists() or (i not in CENTRE and not (ROOT/'reports'/(key(i+1)+'.json')).exists()))]
    with ProcessPoolExecutor(int(os.environ.get('EXPORTERS',3))) as pool:
        failed=False
        for result in pool.map(guarded,ids):
            print(result,flush=True)
            failed |= result.startswith('FAIL')
        if failed:raise SystemExit(1)
