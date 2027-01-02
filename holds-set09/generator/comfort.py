"""Surface curvature screen, complementing measured section and projection checks.
Principal radii estimated by the differential implicit field before cutting the openings.
Holes, label, wall band and recess fillets are assessed separately from the hand surface.
"""
from shapes import *
def assess(s,v):
    q=(v[:,2]>2.5)
    for a in s.hw:
        rad=18.5 if a['t']=='bolt' else a['rh']+2
        q &= (v[:,0]-a['x'])**2+(v[:,1]-a['y'])**2>rad**2
    x=v[q];f=lambda v:s.field(*v.T);f0=f(x);n=len(x)
    gx=np.zeros_like(x);H=np.zeros((n,3,3));step=.7
    E=np.eye(3)*step
    for j,e in enumerate(E):
        a=f(x+e);b=f(x-e)
        gx[:,j]=(a-b)/(2*step);H[:,j,j]=(a+b-2*f0)/step**2
        for k in range(j):
            d=E[k]
            H[:,j,k]=H[:,k,j]=(f(x+e+d)-f(x+e-d)-f(x-e+d)+f(x-e-d))/(4*step**2)
    norm=np.maximum(np.linalg.norm(gx,axis=1),1e-7)
    u=gx/norm[:,None]; proj=np.eye(3)-u[:,:,None]*u[:,None,:]
    K=np.linalg.eigvalsh(proj@H@proj/norm[:,None,None])[:,-1]
    r=np.minimum(999,1/np.maximum(K,1e-8))
    if s.t=='pinch':
        grip=(np.abs(x[:,1])<=33)&(np.abs(x[:,0])>s.w/2-9)&(x[:,2]>5)
    else:
        grip=(x[:,1]>s.Y+s.curve(x[:,0])-7)&(np.abs(x[:,0])<s.w*.43)
    def stats(m):
        i=np.argmin(np.where(m,r,1e4))
        return dict(n=int(m.sum()),p002_mm=round(float(np.percentile(r[m],.2)),2),minimum_sample_mm=round(float(r[i]),2),at_mm=x[i].round(2).tolist())
    return {'contact':stats(grip),'wrap':stats(~grip)}
if __name__=='__main__':
    from solve import CACHE
    import json
    for i in SPEC:
        h=Shape(i);h.fit();v=np.load(CACHE/f'{i}.npz')['v']
        a=assess(h,v)
        (CACHE/f'{i}.comfort').write_text(json.dumps(a))
        print(i,h.t,*[b[k] for b in a.values() for k in ['p002_mm','minimum_sample_mm']],flush=True)
