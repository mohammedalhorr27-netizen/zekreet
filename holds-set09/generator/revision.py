"""Set 08 variant map. Set 05 numbers identify control geometry. Coordinates are local mm."""
def refine(p):
    i=p['id'];k=p['no'];t=p['type'];style=p['style']
    if i in (1,2,5,15,31,43,51,52,145,149,165,166,171,175,183,195,253,259):
        return
    if t=='chip':
        if i in (213,229):p.update(revision='toe',base=4.0)
        if i==219:p.update(revision='toe',side=5.6,soft_ends=True,blend_scale=.48)
        return
    if t=='smear':
        p.update(revision='contact',dish=1.65 if i==255 else 2.0 if i==263 else 0,
                 bias=0 if i!=257 else 1.55)
        return
    if t=='pinch':
        form={167:'spindle',173:'drop',177:'orb',179:'blade',181:'waist',185:'drop',187:'key',
              189:'waist',191:'orb',193:'drop'}[i]
        p.update(revision='pinch',kind=form,thumb=p['thumb'] if form in ('drop','key') else 0)
        if form=='orb':p.update(P=42 if i==177 else 46,r=11,w=70.5 if i==177 else 70)
        if i==177:p.update(floor=15.5)
        if form=='waist':p.update(w=57 if i==181 else 54,P=39,r=8.5)
        if form=='blade':p.update(w=47,r=7.4,P=39)
        if form=='drop':p.update(w={173:52,185:52,193:65}[i],r=8.6)
        return
    if t=='micro':
        if i in (151,155):p.update(revision='fin',kind='offset' if i==151 else 'crescent',taper=1.1,side=6.5,end_relief=True)
        return
    p.update(revision='form',outline=('strata','ribbon','petal','tower')[style])
    if t=='jug':
        if i==13:
            p.update(kind='recovery',side=12)
        elif i in (3,11):
            p.update(kind='bucket',d=29 if i==3 else 27,a=25 if i==3 else 22,w=73 if i==3 else 76,r=8.7,b=9.7,roll=21,side=12,cheek=4)
        elif i in (9,129):
            p.update(kind='palm',d=31 if i==9 else 28,a=16 if i==9 else 13,w=91,r=11.5,b=11,roll=35,side=14,cheek=0)
        else:
            p.update(kind='directional',r=9.8,b=9.5,roll=24,taper=4,base=8,a=18 if i==7 else 14,d=27,side=12,cheek=2)
        p.update(B=40,X=p['w']/2+20)
    elif t=='finish':
        if i==49:p.update(kind='split match',w=140,side=12,cheek=0)
        p.update(B=41,X=p['w']/2+15)
    elif t=='edge':
        # Broader fan, soft crest, angled outer end.
        p.update(B=39,X=58+2*(k%3),w=74+4*(k%4),r=5.9,b=round(p['d']*.315,2),side=9,roll=14)
        if i==77:p.update(d=22,r=6.3,taper=3.2,b=7.0,w=84,kind='sweep',base=7)
        if i==69:p.update(kind='finish edge',d=21,a=14,taper=1,cy=32)
    elif t=='crimp':
        p.update(X=46.5+(k%2),B=38,cy=30,w=min(p['w'],56),side=7.7,base=11.3,
                 b=round(p['d']*.39,2))
        if i==141:p.update(d=14.5,a=8,b=5.6,kind='offset',taper=1.5)
        if i in (117,123,131):p.update(base=12.7,b=6.0)
    elif t=='rail':
        p.update(B=38,X=p['w']/2+15,side=9)
        if i==105:p.update(kind='saddle',taper=3,base=8)
        if i==107:p.update(kind='split rail',w=111,a=14,d=23,taper=3)
        if i==109:p.update(kind='crescent',a=4)
    elif t=='minijug':
        p.update(B=38,X=max(48,p['w']/2+17),side=10)
    elif t=='fingeredge':
        p.update(B=39,X=52,side=10)
    elif t=='undercling':
        p.update(B=41,X=54,side=10,base=7.5,taper=2.0)
    elif t=='sloper':
        p.update(B=42,X=64,side=14)
        if i in (197,211):p.update(P=46 if i==197 else 42,r=23,kind='dome')
        elif i in (199,205):p.update(kind='palm ramp',P=40)
    if 'd' in p:p.update(end_relief=True)
    p['soft_ends']=True
    p['blend_scale']=.42
    p['throw']=(1,1.25,.8,1.1)[k%4]
    p['trim']=.9
    p['pin_y']=-10
    p['pin_x']=round(max(30.5,p['X']*(.647 if p['X']<61 else .645)),2)
    if t in ('crimp','minijug'):
        p.update(pin_x=33.0,pin_y=-3.5)
    if t=='crimp':p.update(X=49.5+p['no']%2)
