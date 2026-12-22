from solve import *
from shapes import *
import pymeshlab as ml
import trimesh
def inter(v,t):
    ms=ml.MeshSet()
    ms.add_mesh(ml.Mesh(v.astype('float64'),t.astype('int32')))
    ms.compute_selection_by_self_intersections_per_face()
    return ms.current_mesh().selected_face_number()
def screen(v,t):
    obj=trimesh.Trimesh(v,t,process=True)
    mask=(obj.face_normals[:,2]<-0.5)&(obj.triangles_center[:,2]>0.6)
    area=obj.area_faces[mask].sum()
    return dict(solid=bool(obj.is_volume),min_area=float(obj.area_faces.min()),intersections=inter(v,t),overhang=round(float(area),2))
if __name__=='__main__':
 for i in masters():
    path=CACHE/f'{i}.npz'
    if not path.exists():continue
    z=np.load(path);q=screen(z['v'],z['t'])
    if q['intersections'] or q['overhang']>10:print(i,q,flush=True)
