"""Build the local sizing volume in memory. This volume only modifies a calculation."""
from mesh_io import *
def region(box):
    l,r,b,t,lo,hi=box
    pad=m3.Manifold.cylinder(70.0,20.0,20.0,128)
    beam=m3.Manifold.cube((r-l,t-b,hi-lo)).translate((l,b,lo))
    obj=pad+beam
    assert obj.status()==m3.Error.NoError and obj.volume()>pad.volume()
    return obj
