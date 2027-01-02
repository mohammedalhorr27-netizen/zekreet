"""Merge independently sliced files and tagged sensitivity results for a new analysis."""
from pathlib import Path
from collections import Counter
import csv,sys,hashlib,json
from catalog import ROOT,masters,SPEC,key
from decision import decision
from check_batch import flagged

def dump(name,obj):
    (ROOT/name).write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
def write(name,rows):
    with (ROOT/name).open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def merge(folder):
    if not __debug__:raise RuntimeError('Assertions required')
    rows=list(csv.DictReader(open(ROOT/'holds.csv',encoding='utf8')))
    assert len(rows)==264
    records={}; audit=[]; n_trial=n_case=0; base=set()
    for i,r in enumerate(rows,1):
        k=r['id'];assert k==key(i)
        rec=json.loads((ROOT/'reports'/(k+'.json')).read_text())
        m=i if i in SPEC else i-1
        assert rec['master']==key(m) and rec['released_for_climbing']==False
        mode,trials=decision(m)
        assert mode!='pending',k
        solid=rec['elastic_master']
        assert not flagged(solid)
        if i==m:
            base.add(solid['base_sha256'])
            n_trial+=len(trials);n_case+=sum(len(t['cases']) for t in trials)
        for j,t in enumerate(trials,1):
            assert t['base_sha256']==solid['base_sha256'] and t['flags']==flagged(t)
            assert t['comparison']==j and len(t['cases'])==len(solid['cases'])
        selected=solid if mode=='solid' else trials[-1]
        assert not flagged(selected)
        a=json.loads((folder/(k+'-'+mode+'.json')).read_text())
        assert a['master']==key(m) and a['mode']==mode and a.get('body',k)==k
        assert a['sha256']==rec['files']['stl_sha256']==hashlib.sha256((ROOT/r['stl']).read_bytes()).hexdigest(),k
        assert a['grams']>0 and abs(a['grams']-a['meta'][2]*.00107)<1e-6
        assert a.get('block')==(None if mode=='solid' else selected['block']),k
        label={'zones':'A','zoneB':'B','zoneC':'C','solid':'dense'}[mode]
        g=round(a['grams'],5)
        rec['light_trials']=trials
        rec['material_study']=dict(mode=mode,profile=label,body=k,master=key(m),estimation='individual CAD slice',
            density_g_cm3=1.07,filament_g=g,extrusion_mm3=a['meta'][2],layers=int(a['layer']),block=a.get('block'),
            modifier='None' if mode=='solid' else 'Union of block and axial cylinder in local mm. See regions.py.',
            source_stl_sha256=a['sha256'],selected_model='elastic_master' if mode=='solid' else f'light_trials[{len(trials)-1}]',
            warning='Research estimate only. No physical validation. Mesh files do not embed the analysis settings.')
        records[k]=rec
        r.update(surface_design=rec['params']['motion'],estimate_profile=label,estimated_filament_g=g)
        audit.append(dict(id=k,master=key(m),status=r['status'],type=r['type'],position=r['position'],solid_g=r['solid_g'],
            profile=label,extrusion_mm3=a['meta'][2],estimated_filament_g=g,layers=int(a['layer']),
            core_volume_fraction=selected.get('core_volume_fraction',0) if label!='dense' else 0,
            sensitivity_trials=len(trials),rejected_trials=sum(bool(t['flags']) for t in trials),
            selected_z_MPa=selected['szz_screen'],selected_reg_z_MPa=selected['szz_reg_screen'],selected_vm_MPa=selected['vm_max'],
            selected_preload_MPa=selected['sustained']['tension_p999'],model_status='UNVALIDATED'))
    assert len(base)==len(list(masters()))==136
    info=dict(description='CuraEngine via cura-wasm 1.5.2. 18 new slices and 246 retained Set 08 estimates on unchanged meshes. Unvalidated estimates, no hardware or print waste.',
        slicing_runs=len(audit),new_slicing_runs=18,retained_slices=246,master_count=len(base),sensitivity_runs=n_trial,sensitivity_cases=n_case,density_g_cm3=1.07)
    for side in ('wall','spare'):
        x=[r for r in audit if (r['status']=='wall')==(side=='wall')]
        assert len(x)==(224 if side=='wall' else 40)
        g=round(sum(r['estimated_filament_g'] for r in x),5)
        info[side+'_g']=g
        info[side+'_profiles']=Counter(r['profile'] for r in x)
        info[side+'_families_g']={t:round(sum(r['estimated_filament_g'] for r in x if r['type']==t),5) for t in sorted({r['type'] for r in x})}
        if side=='wall':
            info['wall_plus_5_percent_g']=round(1.05*g,3)
            info['wall_margin_g']=round(30000-g,3)
            info['wall_over_stretch_g']=round(g-25000,3)
            info['wall_max_extra_percent']=round((30000/g-1)*100,2)
    info['all_g']=round(info['wall_g']+info['spare_g'],5)
    plan=json.loads((ROOT/'layout.json').read_text())
    plan['summary'].update(wall_filament_g=info['wall_g'],spare_filament_g=info['spare_g'],all_filament_g=info['all_g'],
        mass_note='mass_g totals are solid CAD. filament_g totals are generic slicer estimates excluding waste and hardware.')
    for k,rec in records.items():dump('reports/'+k+'.json',rec)
    write('holds.csv',rows);write('filament.csv',audit)
    dump('filament-summary.json',info);dump('layout.json',plan)
    print(json.dumps(info,indent=2))
if __name__=='__main__':merge(Path(sys.argv[1]))
