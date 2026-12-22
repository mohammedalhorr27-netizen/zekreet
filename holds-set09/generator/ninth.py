"""Set 09 R1. New untested contact studies for the nine screw-on master pairs only."""
import numpy as np
MICRO={
 # title, depth, incut, nominal working width, lip, root, roll, taper
 145:('datum',10.6,4,66,5.05,3.94,7.0,0.),
 149:('shallow saddle',11.6,7,68,5.2,3.94,7.1,0.),
 151:('diagonal',10.35,2,64,5.0,3.9,6.9,.75),
 155:('crescent',11.2,5,70,5.15,4.,7.,.35)}
PAD={
 # title, longitudinal ramp angle, envelope, inherited reference for the numerical correction, side blend scale
 253:('apron',12,15.,4.4,7.6),
 255:('trough',16,16.,4.75,7.6),
 257:('bank',18,16.,4.75,7.6),
 259:('dune',14,15.,4.4,7.6),
 263:('saddle',20,17.,4.75,7.6)}
IDS=tuple(MICRO)+tuple(PAD)
def update(p):
    i=p['id']
    if i not in IDS:return
    p.update(edition=9,revision='contact9',soft_ends=True,motion='continuous contact')
    if i in MICRO:
        kind,d,a,w,r,b,roll,taper=MICRO[i]
        p.update(kind=kind,d=d,a=a,w=w,r=r,b=b,roll=roll,taper=taper,side=8.0,blend_scale=.57)
    else:
        kind,a,P,r,side=PAD[i]
        for old in ('bias','dish'):p.pop(old,None)
        p.update(kind=kind,a=a,P=P,r=r,side=side,blend_scale=.49,upper_blend=3.35,bed_blend=1.6)
def line(i,u):
    """Continuous along the entire finger line, with gradual end changes and no individual pockets."""
    if i==145:return -.65*u*u
    if i==149:return 2.55*u*u+.28*u
    if i==151:return -3.65*u+.55*np.sin(np.pi*u)
    if i==155:return -2.95*u*u+.24*u
    return 0.*u
def ramp(i,x,y):
    """Broad left-master surfaces, mirrored only after the contact field is finished."""
    if i==253:return .26*(x/32.)**2
    if i==255:return 1.65*np.exp(-((x/18.)**2+((y-11)/20.)**2))
    if i==257:return 2.35*np.tanh(x/20.)*np.exp(-((y-13)/23.)**2)
    if i==259:return -1.72*np.exp(-((x/23.)**2+((y-11)/16.)**2))
    if i==263:return 1.9*np.exp(-(((x-.52*(y-11))/16.5)**2+((y-11)/22.)**2))-.50*np.tanh(x/25.)
    raise ValueError(i)
def outline(i,x,y,z,X,B):
    """Shape cues follow the sole contact. All are mirrored before placement."""
    u=x/X;v=y/B
    side=np.abs(x)-X+.085*z+1.40*v*v
    lower=-y-B+.16*z+2.65*u*u
    upper=y-32+1.25*u*u
    radius=15
    if i==255:
        # Shallow valley with raised wings, centered on the trough.
        upper=y-29-4.8*np.tanh(1.65*u)**2+1.55*u*u
        side=side+1.1-1.55*np.tanh(v*1.8)
        lower=lower+2.1*u*u
        radius=14
    elif i==257:
        # The silhouette descends on the same side as the crossfall.
        upper=y-31+5.1*u+2.25*u*u
        side=np.abs(x+3.1*np.tanh((y+7)/17))-X+.085*z+2.8*v*v
        lower=lower+.85*u
        radius=16
    elif i==259:
        # Continuous oval canopy over the high point.
        upper=y-33+9.7*u*u
        side=side+3.25*np.maximum(v,0)**2
        lower=lower+.40*u*u
        radius=15
    elif i==263:
        # Oblique saddle. A slight outward sweep at the top marks the channel.
        upper=y-30.5+2.0*u*u-4.6*np.sin(2.55*u)
        side=np.abs(x-3.3*np.tanh((y+10)/18))-X+.085*z+1.85*v*v
        lower=lower-1.45*u
        radius=15
    return side,lower,upper,radius
