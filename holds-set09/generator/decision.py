"""Choose the first candidate within the comparison limits in a predefined order."""
import json
from solve import CACHE
from catalog import SPEC
def decision(i):
    if SPEC[i]['type'] in ('micro','chip','smear'):return 'solid',[]
    trials=[]
    for ext in ('zones','zoneB','zoneC'):
        f=CACHE/f'{i}.{ext}'
        if not f.exists():return 'pending',trials
        data=json.loads(f.read_text())
        src=json.loads((CACHE/f'{i}.json').read_text())
        assert data['base_sha256']==src['elastic']['base_sha256']
        trials.append(data)
        if not data['flags']:return ext,trials
    return 'solid',trials
