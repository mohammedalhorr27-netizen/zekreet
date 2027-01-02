"""Replicate extrusion estimates for the supplied study. Does not write machine instructions."""
import hashlib, json, subprocess, sys, zipfile, argparse, tempfile
from xml.etree import ElementTree as ET
from pathlib import Path
import numpy as np
from catalog import key, ROOT
from regions import region,write_stl

HERE=Path(__file__).resolve().parent
def digest(data):return hashlib.sha256(data).hexdigest()
def convert(data,dest):
    from io import BytesIO
    with zipfile.ZipFile(BytesIO(data)) as z:
        node=ET.fromstring(z.read('3D/3dmodel.model'))
        assert node.get('unit')=='millimeter'
        V=np.array([(n.get('x'),n.get('y'),n.get('z')) for n in node.iterfind('.//{*}vertex')],np.float32)
        T=np.array([(n.get('v1'),n.get('v2'),n.get('v3')) for n in node.iterfind('.//{*}triangle')],np.int32)
    faces=np.zeros(len(T),dtype=[('n','<f4',3),('v','<f4',(3,3)),('a','<u2')])
    faces['v']=V[T]
    a,b,c=V.astype(float)[T].transpose(1,0,2)
    n=np.cross(b-a,c-a)
    faces['n']=n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
    dest.write_bytes(b'Research'.ljust(80,b' ')+len(T).to_bytes(4,'little')+faces.tobytes())
def sample(i,three=False,output=None):
    k=key(i)
    report=json.loads((ROOT/'reports'/(k+'.json')).read_text())
    if 'material_study' in report and not output:
        study=report['material_study']
        mode=study['mode']; block=study['block']
    else:
        from decision import decision
        mode,trials=decision(int(report['master'][3:]))
        if mode=='pending':raise ValueError('Missing sensitivity results for '+k)
        block=None if mode=='solid' else trials[-1]['block']
    with tempfile.TemporaryDirectory() as t:
        pad=Path(t)/'pad.stl'
        if block is not None:write_stl(region(block),pad,'Region only')
        f=report['files'];body=ROOT/f['stl']
        if three or not body.exists():
            data=(ROOT/f['model']).read_bytes()
            assert digest(data)==f['3mf_sha256']
            body=Path(t)/'body.stl'
            convert(data,body)
        else:assert digest(body.read_bytes())==f['stl_sha256']
        out=subprocess.run(['node','estimate.cjs',str(body),mode,str(pad)],cwd=HERE,text=True,capture_output=True)
        if out.returncode:raise RuntimeError(k+' '+out.stderr[-550:])
        result=json.loads(out.stdout.strip().splitlines()[-1])
        if output:
            if three or body.parent!=ROOT/'stl':raise ValueError('Analysis merges require original binary STL')
            output.mkdir(exist_ok=True,parents=True)
            (output/(k+'-'+mode+'.json')).write_text(json.dumps(dict(**result,body=k,master=report['master'],block=block,sha256=f['stl_sha256'])))
        else:
            delta=result['grams']-study['filament_g']
            print(k,mode,round(result['grams'],5),'g','difference',round(delta,5),'g',flush=True)
            if abs(delta)>.01:raise ValueError('Recheck engine and model versions')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('ids',type=int,nargs='*')
    p.add_argument('--three',action='store_true',help='inspect 3MF input')
    p.add_argument('--output',type=Path,help='save numerical results in a new analysis directory')
    args=p.parse_args()
    for i in args.ids or range(1,265):sample(i,args.three,args.output)
