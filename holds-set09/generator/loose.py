"""Generate coded unmounted comparisons with no holes or hardware. Keep on a table."""
from catalog import ROOT, SPEC, ninth
from shapes import Shape
from mesh_io import *
from quality import screen
from pathlib import Path
import csv,json,random,hashlib
class Loose(Shape):
    def fit(self):
        self.hw=[]
def one(i,params,code,folder):
    saved=SPEC[i]
    try:
        SPEC[i]=params
        shape=Loose(i)
        for resolution in (.68,.61,.57,.64,.55):
            try:
                body=shape.make(resolution)
                cs,w,_=text_section(str(code),1.18)
                marker=m3.Manifold.extrude(cs,1.45).scale((.7,.7,1)).mirror((1,0,0)).translate((w*.35,-13.5,-1.))
                body=clean(body-marker)
                v,t=mesh_arrays(body)
                data=screen(v,t)
                assert data['solid'] and data['intersections']==0 and data['min_area']>0
                assert body.genus()==0 and len(body.decompose())==1
                file=folder/f'{code}.stl'
                write_stl(body,file,'Loose comparison '+str(code)+' | No mounting or loading')
                return {'code':code,'file':file.name,'faces':len(t),'sha256':hashlib.sha256(file.read_bytes()).hexdigest()}
            except Exception:
                if resolution==.55:raise
    finally:SPEC[i]=saved
def run(base):
    folder=ROOT/'tabletop'
    (folder/'samples').mkdir(parents=True,exist_ok=True)
    rng=random.Random(933789)
    codes=rng.sample(range(100,990),18)
    key=[];tests=[]
    for j,i in enumerate(ninth.IDS,1):
        src=[(base,'Z8-'),(ROOT,'Z9-')]
        if rng.getrandbits(1):src.reverse()
        group=f'Pair {j:02}'
        a,b=codes.pop(),codes.pop()
        tests.append(dict(pair=group,first=a,second=b,condition='loose, no load',reviewer='',size_band='',material_batch='',surface='',contact_location='',first_comfort_1_to_5='',second_comfort_1_to_5='',first_release_1_to_5='',second_release_1_to_5='',catch_or_hotspot='',preferred_code_or_tie='',reason='',stop_or_retest=''))
        for code,(path,prefix) in zip((a,b),src):
            k=prefix+str(i)
            rec=json.loads((path/'reports'/(k+'.json')).read_text())
            info=one(i,rec['params'],code,folder/'samples')
            key.append(dict(pair=group,source=k,**info))
            print(code,k,info['faces'],flush=True)
    for name,rows in [('coordinator-key',key),('blinded-log',tests)]:
        with open(folder/(name+'.csv'),'w',newline='') as stream:
            csvout=csv.DictWriter(stream,fieldnames=list(rows[0]))
            csvout.writeheader();csvout.writerows(rows)
if __name__=='__main__':
    import sys
    run(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT.parent/'Set08')
