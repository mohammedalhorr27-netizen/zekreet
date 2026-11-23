import math, itertools
HP=0.31; L=3.95
ANG=[0,10,20,30,40]
def face(s,th): t=math.radians(th); return (s*math.sin(t), HP+s*math.cos(t))
def back(s,d,th):
    t=math.radians(th); u,v=face(s,th); return (u-d*math.cos(t), v+d*math.sin(t))
W_PANEL=3.4  # kN, est
CG_S=1.98; CG_D=0.10
CLIMB=4.0    # kN dynamic, 2 climbers
def forces(up,hg,ssb):
    out=[]
    for th in ANG:
        A=back(ssb,0.208,th); G=(up,hg)
        dx,dy=A[0]-G[0],A[1]-G[1]; Ls=math.hypot(dx,dy); ex,ey=dx/Ls,dy/Ls
        # moment about hinge (0,HP) of strut tension acting on panel at A toward G: F = -T*(ex,ey)
        rx,ry=A[0],A[1]-HP
        mT = rx*(-ey)-ry*(-ex)   # z-moment per unit tension (ccw +)
        cg=back(CG_S,CG_D,th)
        # gravity moments (cw = forward tipping). ccw positive => gravity moment = -W*u
        Mg=-W_PANEL*cg[0]
        cl=face(3.8,th); Mc=-CLIMB*max(cl[0],0.35)  # climber at least 0.35 m in front
        T=-(Mg+Mc)/mT   # equilibrium: T*mT + Mg + Mc = 0
        out.append((th,Ls,T,abs(mT)))
    return out
best=[]
for up in [x/100 for x in range(-90,-34,5)]:
  for hg in [x/100 for x in range(140,261,10)]:
    for ssb in [x/100 for x in range(250,351,10)]:
      r=forces(up,hg,ssb)
      Ls=[x[1] for x in r]; T=[x[2] for x in r]
      if min(Ls)<1.2 or max(Ls)-min(Ls)>1.05: continue
      best.append((max(abs(t) for t in T),up,hg,ssb,[round(l,3) for l in Ls],[round(t,1) for t in T]))
best.sort()
for b in best[:15]: print(b)
