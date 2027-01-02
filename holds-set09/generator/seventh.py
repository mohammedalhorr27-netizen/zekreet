"""Set 08. Geometry is distinct from the Set 06 starting point. All dimensions in mm."""
def sculpt(p):
    i=p['id']; k=p['no']; t=p['type'];s=p['wave']
    p['edition']=7
    p['motion']={'jug':'outside roll','minijug':'graduated catch','finish':'two hand transition','edge':'progressive shelf','undercling':'wrist clearance','rail':'travel along lip','crimp':'pad support','micro':'exit radius','fingeredge':'outer finger space','pinch':'opposition','sloper':'compound palm','chip':'toe placement','smear':'sole contact'}[t]
    if t=='pinch':
        p.update(B=51.5)
        if i==191:p.update(kind='mantle',w=57.5,thumb=3.8,P=42,r=10.2,a=-3)
        if i in [173,185,193]:p['thumb']+=.7
        if i==177:p.update(B=53)
        return
    if t=='chip':
        p.update(B=25,X=32+(k%3),r=3.45,side=5.25,soft_ends=True,blend_scale=.55,end_relief=True)
        return
    if t=='smear':
        p.update(B=25.5,X=41.5,side=6,r=4.4)
        return
    if t=='micro':
        p.update(B=(47 if i in (149,151,155) else 39),X=48,soft_ends=True,side=6.9,blend_scale=.54,r=4.25,end_relief=True)
        return
    if p.get('revision')!='form':
        oldx=max(51,p['w']/2+p['side']+5)+(9 if t=='fingeredge' else 0)
        p.update(revision='form',trim=.91,throw=1,outline=['strata','ribbon','petal','tower'][p['style']],X=oldx,B=44,pin_x=round(oldx*.65,2),pin_y=-15)
    p.update(soft_ends=True,end_relief=True,blend_scale=.50)
    p['B']={'jug':34.0,'finish':34.0,'sloper':35.5,'rail':33.5,'minijug':32,'undercling':33.5,'fingeredge':33,'edge':32,'crimp':30.8}[t]
    if t=='jug':
        p.update(side=14,blend_scale=.52)
        if p['kind']=='recovery':
            p.update(r=10.15,roll=33,cheek=0,side=14.6)
        if p['kind']=='bucket':p.update(r=9.4,cheek=2,roll=26)
        if p['kind']=='palm':p.update(roll=36)
        p['X']=p['w']/2+17
    if t=='finish':
        p.update(side=13.0,r=9.6,roll=32,cheek=0,X=p['w']/2+14)
        if i==43:p.update(kind='twin saddle')
    if t=='minijug':
        p.update(side=11,r=8.1)
        if p['kind']=='open':p.update(a=max(6,p['a']-2),roll=24)
        if p['kind']=='positive':p.update(taper=.7*s)
        p['X']=max(46,p['w']/2+14)
    if t=='edge':
        p.update(side=9.6,X=p['X']-3.0)
        if i==75:p.update(kind='wide scoop',d=19.4,a=8,b=5.95,r=6.4,taper=1.7,base=8.5)
        if i in (57,83,53):p.update(d=p['d']+1.4,base=8.0,b=5.25)
        if i==77:p['taper']=3.6
    if t=='crimp':
        p.update(side=8.1,X=46.8+.6*(k%2),r=max(4.65,p['r']))
        if i==139:p.update(kind='fan',d=14.7,w=61,b=5.95,a=1,taper=1.15,cy=30.5)
        if i==111:p.update(d=15.7,a=7.5)
        if i in [117,123,131]:p.update(base=13.25,b=6.2)
    if t=='fingeredge':
        p.update(cheek=p['cheek']*.4,w=p['w']+3,side=11,X=49)
    if t=='undercling':
        p.update(side=11.3,X=51,taper=2.45*s,cheek=p['cheek']*.55,roll=21)
    if t=='rail':
        p.update(side=10,X=p['w']/2+12.7)
        if i in (101,105,109):p['taper']=[1.8,3.0,-2.4][(i-101)//4]
    if t=='sloper':
        p.update(side=15,X=59.8)
        if i==195:p.update(side=16.5,blend_scale=.56)
        if i==207:p.update(kind='palm traverse',a=30,P=39)
    
    # R2. Wider heel for long recovery levers and extra room at the bucket shoulder.
    if i in (1,2,5,13,45):p.update(B=43.5)
    if i in (3,11):p.update(side=11.8,blend_scale=.44,X=p['w']/2+20,cheek=1.25)
    if i==115:p.update(base=12.8,b=6.05,cy=30)
    if i==3:p.update(X=58.8,side=11.3,r=9.8,blend_scale=.40)
    if i==61:p.update(floor=13.5,B=35)
