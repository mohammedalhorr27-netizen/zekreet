"""Generate one body for each master and screen the unmarked body. Failed runs never create a finished manifest."""
import os
for v in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[v]='1'
import sys,time,json,hashlib,traceback,subprocess
from concurrent.futures import ThreadPoolExecutor
from catalog import *
from ninth import IDS
from pathlib import Path
from math import *
CACHE=Path(os.environ.get('SET09_CACHE',ROOT/'analysis')).resolve()
CACHE.mkdir(exist_ok=True,parents=True)
def sha(b):return hashlib.sha256(b).hexdigest()
def single(i):
    from shapes import Shape,mesh_arrays
    from elastic import fea
    import numpy as np
    from scipy.spatial import ConvexHull
    from mesh_io import to_manifold
    import trimesh
    s=Shape(i)
    from quality import inter
    for h in [.68,.61,.57,.64,.55,.58,.52]:
        try:
            m=s.make(h)
            v,t=mesh_arrays(m)
            body=trimesh.Trimesh(v,t,process=True)
            assert body.is_volume and body.euler_number==2-2*len(s.hw)
            assert body.area_faces.min()>0
            assert inter(v,t)==0, 'self-contact on surface'
            f=fea(s,m,verbose=True)
            assert 'error' not in f and f['cases'] and all('error' not in z for z in f['cases'])
            break
        except Exception as exc:
            print('resample',h,str(exc),flush=True)
            if h==.52:raise
            s=Shape(i)
    f['model']='P2 solid, submodel without rear ID. Isotropic linear elasticity. Unrated.'
    f['k']=round(min(1.25,max(1.10,1.25-.02*(s.p.get('b',s.p['r'])-2.5))),3)
    f['szz_screen']=round(f['k']*f['szz_max'],3)
    f['szz_reg_screen']=round(f['k']*f['szz_reg_max'],3)
    f['base_sha256']=sha(v.tobytes()+t.tobytes())
    f['spacing_mm']=h
    np.savez(CACHE/f'{i}.npz',v=v,t=t)
    (CACHE/f'{i}.json').write_text(json.dumps(dict(spec=s.p,hw=s.hw,elastic=f),indent=2,default=lambda o:o.tolist()))
if __name__=='__main__':
 if sys.argv[1:2]==['worker']:
    single(int(sys.argv[2]))
 else:
    def call(i):
        if (CACHE/f'{i}.json').exists() and 'FORCE' not in os.environ:return
        t=time.time()
        with open(CACHE/f'job{i}.log','w') as f:
            r=subprocess.run([sys.executable,__file__,'worker',str(i)],stdout=f,stderr=f)
        print(i,r.returncode,round(time.time()-t,2), flush=True)
        r.check_returncode()
    ids=list(map(int,sys.argv[1:])) or list(IDS)
    with ThreadPoolExecutor(int(os.environ.get('WORKERS',1))) as pool:list(pool.map(call,ids))
