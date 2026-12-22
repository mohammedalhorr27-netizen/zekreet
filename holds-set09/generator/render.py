"""Render actual exported geometry using depth and a diffuse studio light."""
import ctypes,subprocess,tempfile
import numpy as np
from scipy.ndimage import gaussian_filter as blur
from pathlib import Path
from PIL import Image
from catalog import *
from math import cos,sin,radians
lib=Path(tempfile.mkdtemp())/'rt.so'
subprocess.run(['g++','-O3','-shared','-fPIC',str(Path(__file__).with_name('raster.cpp')),'-o',str(lib)],check=True)
rt=ctypes.CDLL(str(lib)).raster
lib.unlink();lib.parent.rmdir()
colors=['#c4a87c','#8baea8','#d68160','#829bb7']
def rgb(c):return np.array([int(c[k:k+2],16) for k in (1,3,5)])
def image(v,t,style,width=510,height=418,az=-20,el=52,span=None,bg='#f7f5f0'):
    a,e=map(radians,[az,el])
    M=np.array([[cos(a),sin(a),0],[sin(a)*cos(e),-cos(a)*cos(e),sin(e)],[-sin(a)*sin(e),cos(a)*sin(e),cos(e)]])
    pts=np.ascontiguousarray(v@M.T,dtype='float64');faces=np.ascontiguousarray(t,dtype=np.int32)
    scale=min(width*.88/np.ptp(pts[:,0]),height*.86/np.ptp(pts[:,1])) if span is None else width/span
    pts=(pts-.5*(pts.min(0)+pts.max(0)))*scale+[width/2,height/2,650]
    depth=np.zeros((height,width),np.float32)
    rt(width,height,len(t),*[ctypes.c_void_p(q.ctypes.data) for q in (pts,faces,depth)])
    inside=depth>0
    smooth=blur(depth,.86)
    y,x=np.gradient(smooth)
    light=(.81-.42*x-.53*y)/np.sqrt(1+x*x+y*y)
    occlusion=np.clip((blur(depth,width*.021)-depth)/(.035*width),0,1)
    shadow=blur(np.roll(inside.astype(float),(height//44,width//55),(0,1)),width*.016)
    fill=(.70+light*.39-occlusion*.36)[:,:,None]*rgb(colors[style])
    spec=(np.maximum(0,(.944-.21*x-.26*y)/np.sqrt(1+x*x+y*y))**26)*15
    result=np.where(inside[:,:,None],fill+spec[:,:,None],rgb(bg)*(1-.18*shadow[:,:,None]))
    return Image.fromarray(np.clip(result,0,255).astype(np.uint8))
if __name__=='__main__':
    import trimesh,sys
    ids=list(map(int,sys.argv[1:])) or [1,9,43,171]
    frame=Image.new('RGB',(4*320,((len(ids)+3)//4)*254),'#f7f5f0')
    for j,i in enumerate(ids):
        path=next((ROOT/'stl').glob(key(i)+'_*.stl'),None)
        if path is None:
            path=next((ROOT/'3mf').glob(key(i)+'_*.3mf'))
        mesh=trimesh.load(path,force='mesh',process=False)
        master=i if i in SPEC else i-1
        frame.paste(image(mesh.vertices,mesh.faces,SPEC[master]['style'],640,508).resize((320,254)),(320*(j%4),254*(j//4)))
    frame.save('inspection.jpg',quality=90)
