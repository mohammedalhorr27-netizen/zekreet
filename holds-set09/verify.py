"""Offline archive and CAD traceability checks. Requires only Python 3."""
import hashlib, pathlib, sys, json, csv, collections, zipfile
ROOT = pathlib.Path(__file__).resolve().parent
def require(condition, message):
    if not condition:
        raise ValueError(message)
def read_rows(filename):
    with (ROOT/filename).open(encoding='utf-8', newline='') as stream:
        return list(csv.DictReader(stream))
def verify():
    holds=read_rows('holds.csv')
    wall=read_rows('layout.csv')
    plan=json.loads((ROOT/'layout.json').read_text())
    ids={r['id'] for r in holds}
    require(len(holds)==len(ids)==264 and len(wall)==224, 'Catalog count')
    require(len({(r['x_mm'], r['y_mm']) for r in wall})==len({r['projector_id'] for r in wall})==224, 'Duplicate wall target')
    require({r['id'] for r in wall}=={r['id'] for r in plan['places']}=={r['id'] for r in holds if r['status']=='wall'}, 'Wall ID mismatch')
    require(set(plan['spares'])==ids-{r['id'] for r in wall},'Spare ID mismatch')
    require(len(read_rows('screw-audit.csv'))==448,'Screw count')
    for manifest in ROOT.glob('SHA256SUMS*'):
        for line in manifest.read_text().splitlines():
            digest,rel=line.split('  ',1)
            require(hashlib.sha256((ROOT/rel).read_bytes()).hexdigest()==digest,rel)
    update=(ROOT/'UPDATE-ONLY.txt').is_file()
    active={k for k in ids if k.startswith('Z9-')}
    require(len(active)==18 and active=={x['id'] for x in holds if x['type'] in ('micro','smear')},'Replacement roster')
    count=collections.Counter()
    material=(ROOT/'filament-summary.json').exists()
    if material:
        stats=json.loads((ROOT/'filament-summary.json').read_text())
        usage=read_rows('filament.csv')
        index={r['id']:r for r in usage}
        require(set(index)==ids and len(usage)==264 and stats['slicing_runs']==264,'Study coverage')
        for group in ['wall','spare']:
            selected=[r for r in usage if r['status']==group]
            grams=sum(float(r['estimated_filament_g']) for r in selected)
            require(len(selected)==(224 if group=='wall' else 40),'Allocation')
            require(abs(grams-stats[group+'_g'])<.0001 and abs(grams-plan['summary'][group+'_filament_g'])<.0001,group)
            require(collections.Counter(r['profile'] for r in selected)==stats[group+'_profiles'],group)
        require(abs(stats['wall_g']+stats['spare_g']-stats['all_g'])<.0001,'Total')
        bases=set()
        runs=cases=0
    for row in holds:
        k=row['id']
        report=json.loads((ROOT/'reports'/(k+'.json')).read_text())
        require(report['id']==k and report['prototype_only'] and not report['released_for_climbing'],k)
        require(report['geometry']['solid'] and report['geometry']['body_count']==1 and report['geometry']['intersections']==0, k)
        require(report['files']['triangle_coordinates_identical'],k)
        if material:
            use=report['material_study']
            require(use['body']==k and use['source_stl_sha256']==report['files']['stl_sha256'],k)
            require(use['profile']==index[k]['profile']==row['estimate_profile'],k)
            require(use['master']==report['master']==index[k]['master'],k)
            require(index[k]['status']==row['status'] and index[k]['type']==row['type'],k)
            require(abs(use['filament_g']-use['extrusion_mm3']*.00107)<.00001,k)
            require(use['filament_g']==float(index[k]['estimated_filament_g'])==float(row['estimated_filament_g']),k)
            base=report['elastic_master']
            checks=report['light_trials']
            if use['master']==k:
                bases.add(base['base_sha256'])
                runs+=len(checks)
                cases+=sum(len(v['cases']) for v in checks)
            require(all(t['base_sha256']==base['base_sha256'] for t in checks),k)
            if use['profile']=='dense':
                require(use['block'] is None and all(v['flags'] for v in checks),k)
                chosen=base
            else:
                chosen=checks[-1]
                require(use['profile']=='ABC'[len(checks)-1] and chosen['block']==use['block'],k)
                require(all(v['flags'] for v in checks[:-1]) and not chosen['flags'],k)
            for v in (chosen,base):
                require(v['szz_screen']<=7 and v['szz_reg_screen']<=10 and v['vm_max']<=12 and v['sustained']['tension_p999']<=4,k)
            require(chosen['szz_screen']==float(index[k]['selected_z_MPa']) and chosen['vm_max']==float(index[k]['selected_vm_MPa']),k)
        if update and k not in active:continue
        for f,d in [('stl','stl_sha256'),('model','3mf_sha256')]:
            path=ROOT/row[f]
            if path.parent.exists():
                data=path.read_bytes()
                require(hashlib.sha256(data).hexdigest()==report['files'][d],k)
                if f=='model':
                    with zipfile.ZipFile(path) as z:require(z.testzip() is None,k)
                count[path.suffix]+=1
    if material:
        require(len(bases)==stats['master_count']==136 and runs==stats['sensitivity_runs'] and cases==stats['sensitivity_cases'],'Unique masters and study counts')
        print('Verified the material ledger and',runs,'comparisons,',cases,'sensitivity cases')
    n=18 if update else 264
    require(count=={'.stl':n,'.3mf':n},'Mesh count')
    for folder in ['stl','3mf']:
        require(len(list((ROOT/folder).glob('*.'+folder)))==n,'Unexpected additional files')
    if (ROOT/'app-audit.json').exists():
        by_id={r['id']:r for r in wall}
        pairs={k:v['twin'] or k for k,v in by_id.items()}
        for k,m in pairs.items():
            a,b=by_id[k],by_id[m]
            require(pairs[m]==k and a['type']==b['type'] and float(a['x_mm'])==-float(b['x_mm']) and float(a['y_mm'])==float(b['y_mm']) and (float(a['turn_deg'])+float(b['turn_deg']))%360==0,k)
        cross=read_rows('app-target-crosswalk.csv')
        require(len(cross)==len({r['app_position'] for r in cross})==224 and {r['new_id'] for r in cross}==set(by_id),'App positions')
        for r in cross:
            w=by_id[r['new_id']]
            require(r['set09_target']==w['projector_id'] and r['old_id']==w['source_position_id'] and w['type']==r['new_type'],r['new_id'])
            require(all(float(w[t])==float(r['new_'+t]) for t in ('x_mm','y_mm','turn_deg')),r['new_id'])
        log=json.loads((ROOT/'app-audit.json').read_text())
        problems=read_rows('problem-review.csv')
        require(len({r['source_problem'] for r in problems})==len(problems)==log['problem_count']==1000,'Problem IDs')
        for field,summary in [('angle_deg','angles'),('priority','priorities')]:
            require(collections.Counter(r[field] for r in problems)==log[summary],field)
        counts=collections.Counter()
        for r in problems:
            require(r['grade']=='UNRATED' and r['clearance']=='PENDING',r['source_problem'])
            for c in ('start','hands','finish','foot'):
                counts.update(r[c].split())
        require(sum(counts.values())==log['reference_count']==6967 and counts==log['direct_reference_counts'],'Problem tally')
        require(set(counts)<=set(by_id) and set(log['unreferenced'])==set(by_id)-set(counts),'Problem targets')
        plans=read_rows('review-circuits.csv')
        lookup={r['brief']:r for r in plans}
        require(len(plans)==len(lookup)==40 and collections.Counter(r['angle_deg'] for r in plans)==dict(zip(("0","10","20","30","40"),(10,10,8,6,6))),'Brief count')
        raw=json.loads((ROOT/'review-circuits.json').read_text())
        require(plans==[{k:' '.join(v) if isinstance(v,list) else str(v) for k,v in row.items()} for row in raw],'Brief formats')
        for r in plans:
            m=lookup[r['mirror']]
            require(m['mirror']==r['brief'] and m['angle_deg']==r['angle_deg'] and r['released']=='False' and r['grade']=='UNRATED' and r['professional_review']=='PENDING',r['brief'])
            for field in ('start','hands','finish','foot_observations'):
                require([pairs[k] for k in r[field].split()]==m[field].split(),r['brief']+' '+field)
        extra=plans[30:]
        for r in extra:
            require({by_id[k]['hand'] for k in (r['start']+' '+r['hands']+' '+r['finish']).split()}>={'L','R'},'Lateral coverage')
        require(active<={k for r in extra for field in ('hands','foot_observations') for k in r[field].split()},'New brief coverage')
        affected=[r for r in problems if any(k in active for field in ('start','hands','finish','foot') for k in r[field].split())]
        require(affected==read_rows('problems-affected.csv'),'Affected references')
        print('Verified 40 comparison briefs and 1,000 problem records including',len(affected),'affected records')
    comp=read_rows('comparison.csv')
    require(len(comp)==18 and active=={r['set09'] for r in comp},'Comparison coverage')
    for r in comp:
        require(all(float(r[f+'_09'])>float(r[f+'_08']) for f in ('contact','outer')),'Radius comparison')
        if r['family']=='micro':
            require(float(r['bed_09'])>=float(r['bed_08']),'Center bed')
    lines=read_rows('sections.csv')
    for k in active:
        a=[float(r['height_mm']) for r in lines if r['id']==k]
        b=[float(r['height_mm']) for r in lines if r['id']==by_id[k]['twin']]
        require(len(a)==len(b)==(41 if by_id[k]['type']=='micro' else 49) and max(abs(x-y) for x,y in zip(a,b[::-1]))<.02,'Mirror profile '+k)
    print('Verified 264 records, 224 positions, 40 spares, 18 revised contact sections and',dict(count))
if __name__=='__main__':verify()
