"""Bench checks on sampled surfaces and original load assumptions. No working load is implied."""
import numpy as np
import hardware
from math import radians,sin,tan
import rules as R

def mechanical(H):
    """Vectorised equivalent of hardware.insert_force and screw_tension over all convex footprint edges."""
    P=H.hull
    E=np.roll(P,-1,axis=0)-P
    e=E/np.linalg.norm(E,axis=1)[:,None]
    normals=np.c_[e[:,1],-e[:,0]]
    b=(P*normals).sum(1)
    insert,pull,arm=0,0,0
    S=np.array([[q['x'],q['y']] for q in H.hw[-2:]])
    a=np.maximum(0,b[:,None]-normals@S.T)
    for patch in H.patches():
        pts=hardware.patch_points(patch)
        arm=max(arm,float(np.linalg.norm(pts[:,:2],axis=1).max()))
        for d in patch['dirs']:
            M=d[2]*(b[None,:]-pts[:,:2]@normals.T)+pts[:,2:3]*(normals@d[:2])[None,:]
            insert=max(insert,float(d[2]),float(np.max(M/np.maximum(b,1))))
            pull=max(pull,float(d[2])/2,float(np.max(M*np.max(a,axis=1)/np.maximum(.0001,(a*a).sum(1)))))
    if H.so:
        return dict(withdrawal_est_N=round(pull*R.F_EN,2),withdrawal_limit_N=R.SCREW_PULL_MAX,
                    withdrawal_ratio=round(pull*R.F_EN/R.SCREW_PULL_MAX,4),passes_estimate=pull*R.F_EN<=R.SCREW_PULL_MAX)
    cap=sum(np.linalg.norm(s)*hardware.screw_force(q['zs']) for q,s in zip(H.hw[1:],S))/1000
    demand=arm*R.F_ROT/1000
    return dict(insert_est_N=round(insert*R.F_INSERT),insert_limit_N=R.INSERT_MAX,
       pin_moment_est_Nm=round(cap,2),pin_scenario_Nm=round(demand,2),moment_ratio=round(cap/demand,4),
       minimum_ratio=R.ROT_FACTOR,passes_estimate=bool(cap>=R.ROT_FACTOR*demand and insert*R.F_INSERT<=R.INSERT_MAX))
def section(v,t,x=0,axis=0):
    """Intersect the actual triangulation with a plane, retaining full segments."""
    tri=v[t]
    q=tri[:,:,axis]
    tri=tri[(q.max(1)>x)&(q.min(1)<=x)]
    adj=np.roll(tri,-1,axis=1)
    x1,x2=tri[:,:,axis],adj[:,:,axis]
    mask=(x1>x)!=(x2>x)
    s1,s2=tri[mask],adj[mask]
    w=(x-s1[:,axis])/(s2[:,axis]-s1[:,axis])
    return (s1+w[:,None]*(s2-s1)).reshape(-1,2,3)[:,:,[1-axis,2]]
def at_z(section,z,side=1):
    (a,b),(c,d)=section.transpose(1,2,0)
    z=np.array(z)[:,None]
    ok=(b>z)!=(d>z)
    return np.where(ok,side*(a+(z-b)*(c-a)/np.where(b==d,1,d-b)),-1000).max(axis=1)*side
def measure(H,v,t):
    p=H.p;tpe=H.t
    a=radians(p['a'])
    if tpe=='pinch':
        spans=[]
        for y in [-16,0,16]:
            line=section(v,t,y+.001,1)
            heights=[H.P-h for h in [17,12,9]]
            spans.append((at_z(line,heights)-at_z(line,heights,-1)).round(3).tolist())
        return dict(central_span_mm=spans[1][1],span_grid_mm=spans,span_grid_note='Rows y=-16,0,16. Columns z=P-17,-12,-9. Includes thumb swell.')
    result=[]
    for frac in [-.23,0,.23]:
        x=frac*H.w+.001
        sec=section(v,t,x)
        if 'd' in p:
            z0=p['base']-p['taper']*(2*x/H.w)
            start=z0+p['b']*(1+sin(a));end=p['base']+p['d']
            zz=np.linspace(start+.25,end-.25,21)
            span=np.arange(z0+1,min(p['P']-.45,end+6),.07)
            yy=at_z(sec,span)
            btm=np.where(span<=max(start+.25,z0+p['b']+1),yy,999).argmin()
            height=float(np.max(yy[btm:])-yy[btm])
            peak=span[btm+yy[btm:].argmax()]
            assert yy[btm]>0 and end-start>1
            result.append(dict(x_mm=round(x,2),hook_rise_mm=round(height,2),crest_z_mm=round(peak,2),straight_run_mm=round(end-start,2)))
        elif tpe=='sloper':
            zz=np.linspace(4,13,21)
            result.append(dict(x_mm=round(x,2)))
        else:
            zz=np.linspace(H.P-4,H.P-1,21);result.append(dict(x_mm=round(x,2)))
        yy=at_z(sec,zz)
        assert yy.min()>0
        result[-1]['bed_incut_deg']=round(float(np.degrees(np.arctan(np.polyfit(zz,yy,1)[0]))),2)
    return dict(samples=result,nominal_grip_width_mm=H.w,center_incut_deg=result[1]['bed_incut_deg'],
        center_hook_mm=result[1].get('hook_rise_mm'))
