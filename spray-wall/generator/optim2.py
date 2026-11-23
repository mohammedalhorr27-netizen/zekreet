from optim import *
best=[]
for up in [x/100 for x in range(-120,-34,5)]:
  for hg in [x/100 for x in range(80,261,10)]:
    for ssb in [x/100 for x in range(250,361,10)]:
      r=forces(up,hg,ssb)
      Ls=[x[1] for x in r]; T=[x[2] for x in r]
      D=max(Ls)-min(Ls)
      if min(Ls) < D+0.55 or max(Ls)>3.0: continue
      if min(T)<0: continue
      best.append((round(max(abs(t) for t in T),2),up,hg,ssb,round(D,3),[round(l,3) for l in Ls],[round(t,1) for t in T]))
best.sort()
for b in best[:25]: print(b)
