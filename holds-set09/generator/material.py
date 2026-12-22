"""Sensitivity study for the sparse core. This is not a constitutive law for printed ASA."""
import numpy as np
def stiffness(h,points):
    # Approximate the perimeter envelope with eight transverse and two axial probes.
    # Treat outer skin, shank walls and the full axial clamp zone as reference material.
    x,y,z=np.asarray(points).reshape(3,-1)
    m=(z>1.4) & (np.hypot(x,y)>20.)
    for q in h.hw[-2:]:
        r=np.hypot(x-q['x'],y-q['y'])
        m &= r>np.clip(q['rh']+(z-q['zs']),q['r'],q['rh']+.2)+3.2
    from zones import band
    region=band(h,getattr(h,"version",1))
    if region:
        l,r,b,t,lo,hi=region
        m&=~((x>l)&(x<r)&(y>b)&(y<t)&(z>lo)&(z<hi))
    for theta in np.arange(8)*np.pi/4:
        a=np.flatnonzero(m)
        m[a]&=h.field(x[a]+3.2*np.cos(theta),y[a]+3.2*np.sin(theta),z[a])<0
    for dz in (-1.4,1.4):
        a=np.flatnonzero(m)
        m[a]&=h.field(x[a],y[a],z[a]+dz)<0
    return np.where(m.reshape(points.shape[1:]),.10,1.)
