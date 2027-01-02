from solve import *
def flagged(f):
    limits=[('szz_screen',7),('szz_reg_screen',10),('vm_max',12)]
    reasons=[str(k)+' '+str(f[k]) for k,v in limits if f[k]>v]
    su=f.get('sustained') or {}
    if su.get('tension_p999',100)>4:reasons.append('preload '+str(su.get('tension_p999')))
    return reasons
if __name__=='__main__':
  done=0; errors=0
  for i in masters():
    file=CACHE/f'{i}.json'
    if file.exists():
        f=json.loads(file.read_text())['elastic'];done+=1
        if flagged(f):errors+=1
        if flagged(f) or len(sys.argv)>1:print(i,f['dofs'],f['szz_screen'],f['vm_max'],(f['sustained'] or {}).get('tension_p999'),flagged(f))
  print(done)
  if errors or done!=len(masters()):raise SystemExit(1)
