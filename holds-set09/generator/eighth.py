"""Set 08 keeps role numbers stable even when an installed piece moves to the bench."""
def relayout(prior):
    nextmap=dict(prior)
    def set_at(i,slot,angle):
        x,y,_,source=prior[slot]
        nextmap[i]=(x,y,angle,source)
    del nextmap[103]
    for row in [(95,103,165),(183,183,45),(189,189,-55),(41,23,-14),(23,41,10),(109,109,45)]:
        set_at(*row)
    return nextmap

def evolve(p):
    i=p['id']; t=p['type']; k=p['no']
    p['edition']=8
    p['revision8']='comparison control'
    if t=='pinch' and i not in (167,175,179,187):
        p.update(revision8='rounded thumb transition',r=p['r']+1.55)
        if i==191:p.update(r=16.2,thumb=3.3,calm=True)
        if i==193:p.update(r=10.6)
    if t=='micro':
        p.update(revision8='compact heel',B=31.5,X=46.5,side=7.15,r=4.45)
    if t=='crimp' and i not in (117,119,123,125,131):
        p.update(revision8='short scalloped body',B=28.6,side=8.3,blend_scale=.55,r=max(p['r'],4.9))
    if t=='edge' and i not in (53,59,61):
        p.update(revision8='elongated shelf',side=10.7,blend_scale=.55,r=max(p['r']+.45,6.35))
        if i in (63,71,79):p.update(r=6.8,side=11.6)
        if i in (51,52):p.update(w=p['w']+7,X=p['X']+3.75,cy=33)
        if i==55:p.update(B=34.5)
    if t=='undercling' and i in (85,87,91,95,99):
        p.update(revision8='scoop corner',r=7.85,side=13.4,blend_scale=.56)
    if t=='rail' and i!=103:
        p.update(revision8='offset resting zone',r=7.4,side=11.2,blend_scale=.55,rest=1)
        if i==101:p.update(r=8.5,taper=2.25)
    if t=='fingeredge':
        p.update(revision8='finger clearance',side=12.25,blend_scale=.545,r=6.45,cheek=0)
    if i in (5,7,9,153):
        p.update(revision8='wrap and release',r=p['r']+1.15,roll=p['roll']+1.5,side=14.9,blend_scale=.54)
        if i==153:p.update(r=11.9,side=15.4,blend_scale=.55)
    if i in (43,49):
        p.update(revision8='wider hand stations',w=p['w']+5,r=10.1)
    if i in (23,39,41):
        p.update(revision8='graded start and finish')
        if i==41:p.update(d=26.5,a=21,r=8.5)
        if i==39:p.update(d=23.0,a=11.0,r=8.45)
        if i==23:p.update(a=10,taper=1.5)
    if i in (207,209):
        p.update(revision8='softer crown',side=17.5,blend_scale=.58,r=(26 if i==207 else 20.5))
    if i in (217,219,221,223,229,233,237,243,249,255,257,263):
        p.update(revision8='shoe transition',r=p['r']+.35,side=p['side']+.4)
    if i in (52,55,57,63,65,69,73,77,81):
        p['side']+=.6
        p['blend_scale']=.58
    if i==63:p.update(side=11.6,blend_scale=.55)
    if i==95:p.update(X=54,cy=33,r=8.45,side=13.8,blend_scale=.56)
    if i in (137,141):
        p.update(base=12.9,b=6.2,cy=31,d=p['d']+.5)
    if t=='micro':p.update(B=39 if i==145 else 44.5,X=47.25)
    # Local radius sweeps favor a shorter falloff on a thin edge.
    if i in (52,55,57,63,65,69,73,77,81):
        p['blend_scale']=(4.9 if i==63 else 5.0)/p['side']
    if t=='fingeredge':
        p['blend_scale']=(4.6 if i in (157,163) else 5.1)/p['side']
    if i in (85,91,95):p['blend_scale']=(6.2 if i==95 else 5.1)/p['side']
    if i in (171,173):p.update(rim8=16.5)
    if i==177:p.update(r=12.3,rim8=14.)
    if i==191:p.update(r=16.7)
    if i==207:p.update(r=25.4,blend_scale=.59,a=27)
    if i in (107,207):
        p['blend_scale']=(5.1 if i==107 else 8.10)/p['side']
    if i==63:p.update(X=59.,blend_scale=4.8/p['side'])
    if i==153:p.update(r=12.75,roll=28,blend_scale=8.35/p['side'],X=59.)
    if i==209:p.update(blend_scale=7.65/p['side'])
