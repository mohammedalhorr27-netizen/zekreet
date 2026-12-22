"""Provisional setting briefs for independent reviewers. No grades or approval to climb."""
from catalog import *
import math,json,csv
# Angle, title, setting question, start, intended hand targets, finish, foot references.
# Foot lists are observations for the review team, never exclusive restrictions.
PLANS=[
(0,'First light','Compare the low start and the first change of hand against the mirror.',41,[25,129,13,17,5,57,37],45,[253,241,231,243]),
(0,'Wind lines','Do the sloping palms invite a different choice from the edges?',39,[195,29,73,207,79,209,3],43,[219,247,239,235]),
(0,'Pearl beds','Compare resting a pad on the fan with contacting the wider shelf.',1,[139,75,133,33,65,121,35],107,[255,225,227,249]),
(10,'Tidal step','Test changes of toe direction across the center without a kickboard.',41,[105,147,173,33,95,7,101],49,[257,217,225,231,227]),
(10,'Crystalline','Distinguish the outer shoulder and release of the two pinches.',25,[29,193,187,31,183,109,37,189],43,[213,261,239,243,249]),
(10,'Quiet feet','Check the shallow dish against the tilted pad at the edge of the panel.',39,[9,11,93,77,79,27,159,83],45,[229,237,223,263,235]),
(20,'Saddle','Compare the two gripping stations on the upper rail and the matching finish.',1,[105,13,89,171,169,101],49,[245,253,225,227]),
(20,'At the quarry','Compare the near-vertical, diagonal and horizontal thumb positions.',177,[181,13,191,171,179,37,189],45,[251,241,231,243,249]),
(20,'Three ridges','Distinguish the pull directions of the lower and upper underclings.',91,[105,13,89,33,95,7,23],2,[217,225,227]),
(30,'Strata','Look for a different resting place at each end of the rails.',41,[105,147,17,5,109,57,101],107,[255,241,231,243]),
(30,'Shore break','Record how hand size affects the outer compression and crown.',9,[175,11,207,183,209,3],43,[219,247,239,263,235]),
(30,'Headland','Compare the wide pinch and angled rail to the fan and offset beds.',25,[129,13,191,157,179,169,115],69,[213,261,239,243,249]),
(40,'Return line','Check whether an intended recovery is accessible from each side.',41,[25,129,13,17,5,169,7,101],49,[257,217,231,227]),
(40,'Upper turn','Check access to the upper undercling from both directions.',1,[15,13,17,33,95,7,23],2,[253,225,227]),
(40,'Long shadow','Compare the positive jugs with the two stations at the finish.',39,[9,11,93,31,27,37,3],43,[237,247,239,235,249])]
# Set 09 adds digital comparison briefs for the new shapes. Every brief spans both sides.
PLANS.extend([
(0,'Outer line','Check whether the outer diagonal crimp and elevated saddle are distinguishable from nearby options.',39,[9,11,145,31,5,33,96,8,24],50,[219,237,239,263,235]),
(0,'Shallow arc','Compare the central saddle with a flat lip. Identify possible conflicts at the adjacent pinch.',41,[25,105,149,14,18,34,96,8,24],50,[257,241,225,228]),
(10,'Taper','Inspect the reversing diagonal near the center and the position of the narrow end.',41,[25,129,13,17,33,151,8,24],50,[255,241,231,226,228]),
(10,'Crescent','Compare the curved and diagonal contacts. Does the crown interrupt the intended lateral transition?',1,[139,105,75,13,17,33,155,96,8,24],50,[259,225,231,227]),
(20,'Two ramps','Compare the broad and banked pads in the contact map. Keep the hand references constant.',41,[25,105,15,14,18,34,96,8,24],50,[253,257,241,225,228])])
def build():
    rows={int(r['id'][3:]):r for r in csv.DictReader(open(ROOT/'layout.csv'))}
    trials=[]
    for j,(angle,name,focus,start,hands,end,feet) in enumerate(PLANS,1):
        for side in (0,1):
            def mirror(i):return int(rows[i]['twin'][3:]) if side and rows[i]['twin'] else i
            path=list(map(mirror,[start,*hands,end])); foot=list(map(mirror,feet))
            assert all(i in rows for i in path+foot)
            assert len(path)==len(set(path)) and not set(path)&set(foot)
            assert all(rows[i]['type'] in ('chip','smear') for i in foot)
            assert all(rows[i]['type'] not in ('chip','smear') for i in path)
            def coord(i):return tuple(float(rows[i][k]) for k in ['x_mm','y_mm'])
            lengths=[math.dist(coord(a),coord(b)) for a,b in zip(path,path[1:])]
            assert coord(path[-1])[1]==3545
            dist=round(max(lengths),1)
            if side:assert dist==trials[-1]['max_consecutive_target_gap_mm']
            t=dict(brief=f'Q{j:02d}'+('R' if side else 'L'),mirror=f'Q{j:02d}'+('L' if side else 'R'),name=name,
                   angle_deg=angle,start=key(path[0]),hands=[key(i) for i in path[1:-1]],finish=key(path[-1]),foot_observations=[key(i) for i in foot],
                   max_consecutive_target_gap_mm=dist,question=focus,grade='UNRATED',professional_review='PENDING',released=False)
            trials.append(t)
    assert len(trials)==40
    (ROOT/'review-circuits.json').write_text(json.dumps(trials,indent=2))
    with open(ROOT/'review-circuits.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=trials[0].keys());w.writeheader()
        for t in trials:w.writerow({k:' '.join(v) if isinstance(v,list) else v for k,v in t.items()})
    print('Largest adjacent gap per pair',[(q['name'],q['max_consecutive_target_gap_mm']) for q in trials[::2]])
if __name__=='__main__':build()
