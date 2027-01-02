from seventh import sculpt
import ninth
"""Set 08. Original Z4 numbers are location references, not interchangeable parts."""
from pathlib import Path
import csv, math
from collections import Counter
from names import NAMES
from revision import refine
ROOT=Path(__file__).resolve().parents[1]
THEMES=['limestone','calligraphy','desertrose','skyline']
TITLE=['Zekreet Limestone','Calligraphy','Desert Rose','Doha Skyline']
CENTRE=[1,2,15,16,51,52,165,166]
def key(i):return ('Z9-' if i in ninth.IDS or i-1 in ninth.IDS else 'Z8-')+f'{i:03}'
def masters(): return [n for n in range(1,265) if n in CENTRE or n%2]
def family(i):
    change={129:'jug',153:'jug',147:'rail',169:'rail',261:'chip'}
    return change.get(i,next(t for n,t in [(14,'jug'),(42,'minijug'),(50,'finish'),(84,'edge'),(100,'undercling'),(110,'rail'),(144,'crimp'),(156,'micro'),(164,'fingeredge'),(194,'pinch'),(212,'sloper'),(252,'chip'),(264,'smear')] if i<=n))
def wall():
    rows={}
    swaps={95:17,99:67,87:179,201:209,129:71,71:129}
    turn={17:-6,67:18,179:14,209:22,129:-8,71:48,85:162,89:137,91:186,93:211,107:-62,169:-50,
          43:0,45:3,47:-2,49:0,195:24,197:-14,199:10,203:-42,205:22,207:35,211:-34,23:-14,
          145:12,149:-8,151:22,155:0,147:9,153:-13,157:8,163:-45,55:-28}
    for r in csv.DictReader(open(Path(__file__).with_name('baseline.csv'))):
        if r['hand']=='R': continue
        old=int(r['id'][3:]); i=swaps.get(old,old)
        x,y,ang=map(float,[r['x_mm'],r['y_mm'],r['turn_deg']])
        if i in [147,153]: x,y=(-400 if i==147 else -600),1345
        if i in [217,261,223]:y=400
        if i==239:y=185
        shifts={221:(-284,216,-9),239:(-698,194,-16),241:(-348,361,-2.3),
                145:(-1090,1860,45),149:(-72,1218,-8),151:(-65,2680,80),155:(-55,2405,80)}
        rows[i]=(*shifts.get(i,(x,y,turn.get(i,ang))),old)
    for a,b,aa,ab in [(5,25,-7,6),(17,107,-9,2),(47,69,-11,0)]:
        x,y,_,o=rows[a];xx,yy,_,oo=rows[b]
        rows[a]=(xx,yy,aa,oo);rows[b]=(x,y,ab,o)
    # The eight moved pairs retain their origin IDs only for traceability.
    feet={225:(-63,615,7),231:(-325,865,-45),239:(-880,1070,45),263:(-1125,1241,0),
          243:(-720,1470,-45),227:(-63,2004,35),235:(-725,2065,-45),249:(-675,2870,35)}
    for i,loc in feet.items():rows[i]=(*loc,rows[i][3])
    return rows
ORIGINAL=wall()
from eighth import evolve, relayout
WALL=relayout(ORIGINAL)
def spec(i):
    t=family(i); center=i in CENTRE
    order=sorted([j for j in masters() if family(j)==t],key=lambda j:j not in ORIGINAL)
    k=order.index(i); m=masters().index(i); th=m%4
    if t=='rail':th=[1,0,3,2,1,0,1][k]
    if t=='jug':th=[0,3,2,0,1,0,3,2,0,2][k]
    if t=='pinch':th=[3,0,1,3,2,1,3,2,0,1,3,2,1,0,3][k]
    if t=='sloper':th=[2,0,2,1,3,2,0,3,1][k]
    def pick(*items):return items[k%len(items)]
    p=dict(id=i,type=t,theme=TITLE[th],style=th,no=k,center=center,phase=(i*2.39996)%6.28318,
           wave=0 if center else (1 if k%2 else -1),taper=0,cheek=0)
    def edge(kind,d,a,w,r,b,roll,side,base=6,cy=31,taper=0,cheek=0):
        p.update(kind=kind,d=d,a=a,w=w,r=r,b=b,roll=roll,side=side,base=base,cy=cy,taper=taper,cheek=cheek)
    if t=='jug':
        d,a,w=[(34,23,93),(33,20,96),(28,16,80),(33,24,88),(26,12,83),(31,18,86),(30,17,79),(32,21,91),(29,16,89),(26,11,82)][k]
        edge('recovery' if a>=20 else ('technical' if a<=13 else 'all-angle'),d,a,w,9.2,10.6,29,11,cy=34,cheek=4 if k in [2,4,7] else 0)
    elif t=='minijug':
        d,a,w=[(26,18,66),(24,14,62),(27,20,69),(21,10,54),(25,19,57),(24,15,62),(22,18,59),(23,14,67),(26,20,65),(22,11,54),(23,15,60),(21,8,61),(25,18,63),(24,12,58),(21,13,65)][k]
        edge('positive' if a>=17 else ('open' if a<=12 else 'directional'),d,a,w,7.6,8.3,23,9,taper=2 if a in [13,15] and not center else 0)
    elif t=='finish':
        d,a,w=[(30,20,132),(33,22,89),(25,14,94),(30,18,134)][k]
        edge(['match','deep','technical','match'][k],d,a,w,9,10,30,10,cy=34)
    elif t=='edge':
        d,a=pick((23,6),(21,14),(17,10),(15,7),(19,13),(22,3),(20,2),(18,15),(19,11),(23,8),(14,6),(16,0),(21,3),(17,9),(15,12),(22,9),(19,5))
        edge('positive' if a>=10 else ('flat' if a<5 else 'rounded'),d,a,pick(68,61,56,64,58),5.5,round(d*.33,1),12,7.5,taper=0 if center else pick(0,0,1,2))
    elif t=='undercling':
        d,a,w=pick((24,19,67),(22,15,64),(26,21,70),(19,8,57),(21,11,63),(25,17,70),(23,15,64),(22,14,60))
        edge('scoop' if a>=17 else 'diagonal',d,a,w,6.6,8,18,9,cheek=3 if k%2 else 0)
    elif t=='rail':
        kind,d,a,w,dt=[('match',24,15,124,0),('taper',19,8,114,4),('deep',25,17,124,1),('opposition',21,12,111,3),('open',18,1,119,1),('wave',22,10,118,3),('slope',20,-5,105,2)][k]
        edge(kind,d,a,w,6.6,7,19,8,base=6+dt,cy=33,taper=dt)
    elif t=='crimp':
        d,a=pick((16,6),(15,9),(14,4),(17,12),(13,5),(14.5,2),(16,11),(15,7),(12.5,4),(17,0),(14,8),(13.5,5),(16,3),(14,9),(15.5,7),(13,6))
        edge('half' if a>=5 else 'open',d,a,pick(55,60,58,64,53),4.5,round(d*.36,2),9,6.5,base=10,cy=29,taper=pick(0,0.6,0,0.9))
    elif t=='micro':
        edge('precision',pick(10.5,11.5,10,11),pick(4,7,1,5),pick(66,68,64,70),3.9,3.9,6,5,base=5.4,cy=16)
    elif t=='fingeredge':
        w=pick(58,43,47,62)
        edge('three' if w>=55 else 'two',pick(19,20,17,16),pick(10,7,4,8),w,5.8,6.8,14,8,base=8,cy=32,cheek=pick(5,4,3,4))
    elif t=='pinch':
        w,tilt,thumb=[(51,5,0),(55,-4,0),(45,1,0),(52,-4,2),(58,4,4),(65,2,4),(46,3,2),(56,-5,1),(62,-3,0),(44,0,3),(53,4,2),(70,-5,0),(65,1,2),(63,2,3),(52,1,3)][k]
        p.update(w=w,a=tilt,thumb=thumb,kind='catch' if thumb else ('flare' if tilt>0 else 'compression' if tilt<0 else 'parallel'),P=pick(37,40,36,39),r=7.5,cy=0)
    elif t=='sloper':
        a,kind=pick((12,'dish'),(16,'dome'),(22,'open'),(18,'opposition'),(27,'open'),(36,'friction'),(10,'dish'),(14,'dome'),(33,'friction'))
        p.update(a=a,kind=kind,P=pick(39,43,38,41),r=pick(18,21,16,19),w=pick(88,90,80,94),cy=34,side=13)
    elif t=='chip':
        d=pick(11.5,10,9.5,12,11,9,10.5)
        edge(pick('positive','inside','rounded','outside','slope'),d,pick(10,5,2,6,-5),pick(38,35,41,37,39),3.2,3.6,5,4.5,base=6,cy=14,taper=pick(0,1,0,1.2,0))
    else:
        p.update(a=pick(14,18,20,15,23),P=pick(15,16,16,15,17),w=pick(66,70,72),r=4,cy=7,side=5,kind=pick('friction','dish','directional'))
    # Extended shoulder roll for narrower grips flagged by lateral contact scans.
    if i in (17,23,25,33,41,63,71,87,125,133,141):
        p['soft_ends']=True
        p['side']+=2.2
    if i in (17, 25, 33, 41, 52, 63, 71, 87, 89, 111, 113, 121, 125, 127, 131, 133, 135, 137, 141, 213, 215, 217, 219, 221, 223, 225, 227, 229, 231, 233, 237, 239, 241, 243, 247, 249, 251, 261):
        p['end_relief']=True
    if i in (221,237): p.update(base=3.75)
    if i==139: p.update(b=5.6,cy=32,d=14,base=11)
    refine(p)
    sculpt(p)
    evolve(p)
    ninth.update(p)
    if 'd' in p:
        p['P']=p['base']+p['d']+p['r']*(1+math.sin(math.radians(p['a'])))+(p['roll']-p['r'])*(1-math.cos(math.radians(33)))
    return p
SPEC={i:spec(i) for i in masters()}
for th in range(4):
    ids=[i for i,p in SPEC.items() if p['style']==th]
    for j,i in enumerate(ids):
        SPEC[i]['name']=NAMES[THEMES[th]][j%len(NAMES[THEMES[th]])]+' '+SPEC[i]['kind'].title()
if __name__=='__main__':
    print(len(SPEC),len(WALL),Counter(family(i) for i in WALL for _ in range(1 if i in CENTRE else 2)))
