"""Section-driven Set 08 surfaces. Coordinates x across, y toward the lip, z outward, mm."""
import math
import numpy as np
from math import sin,cos,tan,radians
from scipy.spatial import ConvexHull
from skimage.measure import marching_cubes
import fast_simplification as fs
from mesh_io import *
import hardware as hw
import rules as R
from catalog import SPEC
import ninth

def blend(a,b,r):
    return np.minimum(-r,np.maximum(a,b))+np.sqrt(np.maximum(a+r,0)**2+np.maximum(b+r,0)**2)
def fillet(a,b,c,r):
    """Circular support function at a dihedral whose normals have dot product c."""
    u,v=a+r,b+r
    v2=(v-c*u)
    return np.where((v2>0)&(u>c*v), np.sqrt(u*u+v2*v2/(1-c*c))-r,np.maximum(a,b))
def smoother(x):
    t=np.clip(x,0,1)
    return t*t*(3-2*t)
class Shape:
    def __init__(self,i):
        p=self.p=dict(SPEC[i])
        self.i=i
        self.t=t=p['type']
        self.cls='L' if t in ('jug','finish','sloper','rail') else 'M'
        self.shift=np.zeros(2)
        self.so=p['screwon']=t in R.SCREWON_TYPES
        self.P=P=p['P']
        self.w=w=p['w']
        self.Y=p['cy']
        self.sign=p['wave']; self.style=p['style']
        self.th=radians(p['a'])
        self.side=p.get('side',9)
        self.hw=[]
        self.B=51
        self.X=max(51,w/2+self.side+5)+(9 if t=='fingeredge' else 0)
        if t=='pinch':self.X=w/2+12;self.B=59
        if t=='micro':self.B=48; self.X=49
        if t=='chip':self.B=29; self.X=34+p['no']%3
        if t=='smear':self.B=26;self.X=42
        self.X=p.get('X',self.X)
        self.B=p.get('B',self.B)
        self.floor=R.FLOOR[self.cls]+(1.5 if i in {7} else 0)
        self.floor=p.get("floor",self.floor)
        self.L=0
        if not self.so:
            self.L=next(j for j in R.BOLT_LENGTHS if 2<=j-2.5-self.floor-18<=8)
            self.hw=[dict(t='bolt',x=0,y=0,zs=self.floor)]
        if t=='pinch': sx,sy=0,38
        elif t=='smear': sx,sy=25,-10
        elif t=='chip': sx,sy=(17,-7.5) if i in {221,237} else ((16.5,-5) if i==251 else (19,-2))
        elif t=='micro':sx,sy=33,-4
        else: sx,sy=round(self.X*.65,2),-15
        if 'pin_x' in p:sx,sy=p['pin_x'],p['pin_y']
        for sign in [-1,1]:
            self.hw.append(dict(t='screw',x=sx*sign,y=sy*sign if t=='pinch' else sy,
                             r=2.75 if self.so else 3.25,rh=5 if self.so else 6,fixing=self.so))
    def curve(self,x):
        p=self.p; m=self.style; s=self.sign; u=x/(self.w/2)
        amp=0.42 if self.t in ('micro','chip','smear') else 1
        q=np.clip(u,-1.35,1.35)
        if p.get('soft_ends'):
            q=np.sign(u)*(np.minimum(np.abs(u),.77)+.49*np.tanh(np.maximum(np.abs(u)-.77,0)/.49))
        if p.get('edition')==9: return ninth.line(self.i,q)
        if m==0: y=-2.25*q*q+s*1.2*np.sin(3*q)
        elif m==1:y=3.4*s*np.sin(q*2.3)+1.15*q*q
        elif m==2:y=2.55*q*q+s*1.15*q
        else:y=-1.25*q*q+s*2.6*q
        if self.t=='sloper':
            # A noticeably dished palm bed, a domed crown, or a biased compression ramp.
            if p['kind']=='dish':y+=7.0*q*q
            elif p['kind']=='dome':y-=6.0*q*q
            elif p['kind']=='opposition':y+=6*s*q
            else:y-=2.4*q*q
        if self.t=='rail': y*=1.65
        if p['cheek']:
            # Rounded flared shoulders, no pocket roof.
            y+=p['cheek']*smoother((np.abs(x)-self.w/2+5)/15)
        if p.get('revision') in ('form','fin'):
            if self.t=='edge':
                y+=((4.4*q*q,-5*q*s,4*np.sin(q*3)*s,-3.4*q*q)[p['no']%4])
            if self.t=='crimp':y+=1.95*q*s
            if self.t=='jug':
                if p['kind']=='directional':y+=(4.8 if self.i==153 else 6)*q*s
                if p['kind']=='palm':y-=4.2*q*q
                if p['kind']=='bucket':y+=2.25*q*q
            if self.t=='rail':y+=(-6*q*q if self.i==109 else 2.8*s*np.sin(4*q))
            if self.i==105:y+=3.8*np.exp(-((q-.4)/.29)**2)-2.8*np.exp(-((q+.45)/.31)**2)
            if self.i in (49,107):y+=4*(np.cos(2*np.pi*q)-1)*.5
            if self.t=='micro':y+=8*q*s if self.i==151 else -7*q*q
            if self.t=='undercling':y+=4*q*s
        if self.t=='finish' and self.i==43:
            y+=3.4*(np.cos(2*np.pi*q)-1)*.5
        if self.t=='rail':y+=2.7*s*np.sin(2.4*q)
        if self.t=='jug' and p['kind']=='recovery':y-=2.6*q*q
        if self.t=='minijug':y+=s*1.6*q if p['kind']=='open' else -1.3*q*q
        if self.t=='undercling':y+=2.1*q*q+2*s*q
        if self.t=='edge' and self.i==75:y+=3.1*q*q
        if self.t=='crimp' and self.i==139:y+=3.15*q*q-4*s*q
        if self.t=='chip':y+=[-2.3*q*q,4*s*q,1.5*q*q,-4*s*q,-1.4*q*q][p['no']%5]
        if p.get('rest'):
            # Raised thumb stop on one side and a shallow hand station on the other.
            u1=q*(1 if self.i in (101,105,147) else -1)
            y+=3.35*np.exp(-((u1-.64)/.22)**2)-2.7*np.exp(-((u1+.32)/.36)**2)
        if self.i in (43,49):
            y+=1.8*(np.cos(2*np.pi*q)-1)*.5
        if self.t=='crimp' and p['revision8']=='short scalloped body':
            y+=(-2.0*q*q if self.i%4==1 else 1.65*q*q)
        return amp*y
    def ledge(self,x,y,z):
        p=self.p; a=self.th; r=p['r']; b=p['b']; sa,ca=sin(a),cos(a)
        # At x=0 a circular root of radius b is tangent to the finger bed at z=base+b*(1+sin a).
        # The lip starts exactly d mm from the virtual back at z=base. Roll continues at larger radius.
        tt=p['taper']*np.clip(x/(self.w/2),-1,1)
        zb=p['base']-tt
        g=(y-self.Y-self.curve(x)-b)*ca-(z-zb-b)*sa+b
        # Back ramp takes the fillet to the wall with no reentrant tip.
        c=radians(51)
        rear=(y-self.Y-self.curve(x)-b)*cos(c)+(z-zb-b)*sin(c)+b
        bed=-fillet(-g,-rear,cos(a+c),b)
        phi=radians(33)
        h=(z-self.P)*cos(phi)+(y-self.Y-self.curve(x))*sin(phi)
        # Center of the lip circle from tangent point and measured incut
        zc=p['base']+p['d']+r*sa
        yc=b+((p['d']+tt-b+r*sa)*sa-(b+r))/ca
        tangent=h+(self.P-zc)*cos(phi)-yc*sin(phi)-r
        top=fillet(bed,tangent,sin(phi-a),r)
        return fillet(top,z-self.P,cos(phi),p['roll'])
    def field(self,x,y,z):
        t=self.t;p=self.p; w=self.w;P=self.P; B=self.B; k=self.style; u=x/self.X; v=y/B; s=self.sign
        small=self.so
        if t=='pinch':
            # Width is measured at z=P-12, midway along the blade. Thumb swell is local to one face.
            bow=(4.1 if k==1 else 1.9)*s*np.sin(3.1*v)
            r=p['r']
            # A broad base below the thumb spreads the lever load. It dies out before the grip datum.
            width=w/2+(z-(P-12))*tan(self.th)+max(4.5,36-w/2)*np.maximum(1-z/21,0)**2
            relief=p['thumb']*np.exp(-((y+8)/19)**2)*smoother((z-4)/24)
            if p.get('revision')=='pinch':
                # Independent longitudinal width changes leave the mid-span datum measurable.
                if p['kind']=='drop':width=width+(5.4*s*np.tanh(v*2.15)+3.3*v*v)
                if p['kind']=='blade':bow=5*s*np.tanh(v*1.6)
                if p['kind']=='waist':width=width+7*np.sin(v*1.78)**2
                if p['kind']=='orb':width=width-p.get('ovaltaper',8.2)*v*v
                if p['kind']=='key':bow=4.6*s*np.tanh(v*2.4)
                if p['kind']=='spindle':width=width-6*v*v
            if p['kind']=='mantle':
                bow=4*s*np.tanh(2.1*v)
                width=width+(4.5*s*np.tanh(2.05*v)-1.5*v*v if p.get('calm') else 4.85*s*np.tanh(2.8*v)-2.4*v*v)
                relief=relief+1.2*np.exp(-((y-8)/12)**2)*smoother((z-4)/25)
            elif p['kind'] not in ('orb','compression'):
                relief=relief+.9*np.exp(-((y+11)/14)**2)*smoother((z-6)/18)
            if not s:
                width=width+relief*.5; relief=0.
            lr=np.maximum(x-bow-width-relief,bow-x-width)*cos(self.th)
            end=np.abs(y)-B+z*.14
            rim=blend(lr,end,p.get('rim8',[16,12,19,10][k]))
            crown=P-[6,4,7,3][k]*v*v
            if k==3:crown=crown-2.1*smoother((np.abs(y)-19)/16)
            if k==0:crown=crown+1.25*np.cos(y/10)
            if p.get('revision')=='pinch':
                if p['kind']=='orb':crown=P-p.get('crown8',10)*v*v-8*((x-bow)/(w/2))**2
                if p['kind']=='drop':crown=P-5*v*v+1.2*s*v
                if p['kind']=='blade':crown=P-5*v*v
            if p['kind']=='mantle':crown=P-6.0*v*v-3.5*((x-bow)/(w/2))**2+2*s*v
            f=blend(rim,z-crown,r)
        else:
            q=0.45 if small else 1
            # The four silhouettes carry the movement line outward into the shoulders.
            xl=x-(s*q)*[2.1*np.sin(v*3),6.5*np.sin(v*2.8),4*v,1.4*np.tanh(v*5)][k]
            vn=np.clip(v,-1.5,1.5)
            wa=[2.2*np.cos(5*vn)+1.3*np.cos(8*vn), -4*vn+2*np.cos(4*vn),
                1.7-5*np.sqrt(vn**2+.03)+1.5*np.cos(6*vn), 2.8*(smoother((vn+.35)/.4)-.5)][k]
            side=np.abs(xl)-self.X-wa*q+z*(.07 if small else .095)
            # Backs have a large radiused transition into both sides.
            under=(-y-B+z*(.23 if not small else .16)+q*[4,9,7,2][k]*u*u)
            under=under+q*(s*2.0*u+([1.5*np.cos(x/10),s*3*np.sin(x/15),-3*np.cos(x/13),2.4*np.cos(x/12)][k]))
            rad=([26,20,22,14][k] if not small else (12 if t!='micro' else 16))
            if p.get('revision')=='form':
                m=p['throw']; trim=p['trim']
                # Rounded, asymmetric bases are shaped independently of the ledge.
                if k==0:
                    side=np.abs(x-2.2*s*np.sin(3*vn))-self.X+z*.108+7*vn*vn-2.1*np.cos(6.4*vn)
                    under=-y-B+z*.19+9*u*u+2*np.cos(8*u)
                    rad=22
                elif k==1:
                    side=np.abs(x-s*(6*np.sin(2.35*vn)+3*vn))-self.X+z*.09+4*vn*vn-3.0*vn
                    under=-y-B+z*.16+9*u*u+s*(4.4*np.sin(4*u)+1.8*u)
                    rad=21
                elif k==2:
                    side=np.abs(x-s*4.5*vn)-self.X+z*.1+7.5*(np.sqrt(vn*vn+.018)-.32)+1.75*np.cos(6*vn)
                    under=-y-B+z*.19+12*u*u+3.8*np.cos(5*u)+2.5*s*u
                    rad=18
                else:
                    side=np.abs(x-2.5*s*np.tanh(vn*4))-self.X+z*.08+6.4*np.tanh(-vn*3.2)+2*vn*vn
                    under=-y-B+z*.16+7.4*smoother((np.sqrt(u*u+.02)-.28)/.46)+2.4*s*u
                    rad=14
                if t=='crimp':
                    side=side+4.0*vn*vn-2*vn
                    under=-y-B+.18*z+11*u*u+2.3*s*u
                    rad=20
                if t=='edge':
                    under=under+4.5*m*u*u+2.6*np.cos(4*u)
                    side=side+1.2*vn*vn
                if t in ('jug','sloper','finish','rail'):
                    under=under+3*m*u*u+1.2*s*u
                if t=='sloper' and p['kind']=='dome':
                    side=np.abs(x-s*3*np.sin(vn*2))-self.X+.13*z+9*vn*vn
                    under=-y-B+.23*z+17*u*u
                    rad=26
                under=under*trim
            if t in ('jug','finish','rail'):
                side=side+2.2*smoother((z-12)/28)*smoother((y+14)/42)
            if p['revision8']=='short scalloped body':
                under=under-1.9*np.cos(4.1*u)*np.exp(-2*u*u)
                side=side+3.5*smoother((-y+5)/25)+2.3*vn*vn
            if p['revision8']=='elongated shelf':
                side=side-1.45*(1+np.tanh((y-6)/17.)) if self.i in (52,55,57,63,65,69,73,77,81) else side-2.5*smoother((y+10)/29)
            if p.get('edition')==9 and t=='smear':
                # Broad toe platform. The lower shoulder follows the screw land.
                side,under,upper9,rad=ninth.outline(self.i,x,y,z,self.X,B)
            wall=blend(side,under,rad)
            if not small:
                # Two local supports use a smooth union with the trimmed skirt.
                ax,ay=self.hw[-1]['x'],self.hw[-1]['y']
                rr=np.sqrt((np.abs(x)-ax)**2+(y-ay)**2)-13.0+.023*z
                wall=np.minimum(wall,rr)-3.2*np.log1p(np.exp(-np.abs(wall-rr)/3.2))
            if t=='sloper':
                a=self.th
                tip=(y-self.Y-self.curve(x))*cos(a)+(z-P)*sin(a)
                if p['kind']=='dish':tip+=1.55*np.exp(-((z-18)/10)**2)*np.exp(-(x/33)**2)
                if p['kind']=='dome':tip-=1.2*np.exp(-((z-20)/14)**2)*np.exp(-(x/37)**2)
                front=z-P+(.038*np.minimum(y,0)*(-1))+2.5*u*u
                if p.get('revision')=='form':
                    if p['kind']=='dome':front=z-P+9*u*u+5*((y-7)/45)**2
                    elif p['kind']=='opposition':front=front+4.5*u*s
                    else:front=front+2.0*u*u+2.1*np.sin(3*u)*s
                if p['kind']=='dish':
                    front=front+2.0*np.exp(-((x-8*s)/32)**2-((y-13)/23)**2)
                elif p['kind']=='palm traverse':
                    front=z-P+4.3*(u-.19*s)**2+2.4*((y-4)/36)**2
                else:
                    front=front+1.9*((y-6)/35)**2+1.1*s*np.sin(3.5*u)
                profile=fillet(tip,front,sin(a),p['r'])
            elif t=='smear':
                a=self.th
                tip=(z-P)*cos(a)+(y-self.Y-self.curve(x))*sin(a)
                front=z-P
                profile=fillet(tip,front,cos(a),p['r'])
                if p.get('edition')==9:
                    # Continuous crown, without the hidden corner of a three-way fillet.
                    # A smooth maximum also avoids an abrupt change where the toe bed meets the rim.
                    upper=upper9
                    rb,ru=p['bed_blend'],p['upper_blend']
                    bed=z-P+rb*np.logaddexp(0,(y-self.Y)*np.tan(a)/rb)
                    bed=bed+ninth.ramp(self.i,x,y)*smoother((y+5)/13)
                    profile=ru*np.logaddexp(bed/ru,upper/ru)
                else:
                    profile=blend(profile,y-32,5)
                if p.get('revision')=='contact':
                    # Concavity in the approach ramp itself. The fixing seats stay outside it.
                    depression=p['dish']*np.exp(-((x/17)**2+((y-12)/11)**2))
                    crossfall=p['bias']*np.tanh(x/16)*smoother((y+6)/19)*smoother((40-np.abs(x))/17)
                    profile=profile+depression+crossfall
                if p['kind']=='friction':
                    profile=profile-1.35*np.exp(-((x/20)**2+((y-13)/14)**2))
                elif p['kind']=='dish':
                    profile=profile+.36*np.exp(-((x/19)**2+((y-11)/13)**2))
            else:
                profile=self.ledge(x,y,z)
                if p.get('end_relief'):
                    # The inward offset of a lip has a tight ridge near the circle center.
                    # Smooth that buried field locally where it crosses the outer shoulder.
                    xx,yy,zz=np.broadcast_arrays(x,y,z)
                    mask=(profile<-.6)&(np.abs(xx)>.36*w)&(np.abs(zz-p['base']-p['d']-p['r']*sin(self.th))<6)
                    qx,qy,qz=xx[mask],yy[mask],zz[mask]
                    f=profile[mask]
                    avg=f.copy()*2
                    for theta in np.arange(12)*(np.pi/6):
                        avg+=self.ledge(qx,qy+1.9*sin(theta),qz+1.9*cos(theta))
                    wgt=smoother((-f-.6)/2.5)*smoother((np.abs(qx)-.36*w)/(.16*w))*smoother((6-np.abs(qz-p['base']-p['d']-p['r']*sin(self.th)))/2)
                    profile[mask]=f+wgt*(avg/14-f)
            # Sculpt only the lower face. This mask keeps the lip curve independent of decoration.
            low=smoother((12-y)/26)*smoother((z-P+9)/7)
            ph=p['phase'] if s else 0
            if k==0:
                ornament=.55*np.cos(.41*y+.65*np.cos(.10*x)+.45*s*np.sin(.15*x))+.64*np.cos(.22*y+.11*s*x)
            elif k==1:
                ornament=1.2*np.exp(-((y+26+8*np.sin(x*.065)*s)/5.6)**2)+.6*np.cos(.09*x)
            elif k==2:
                ornament=1.7*np.sqrt((u*.8+v*.54*s)**2+.06)+.65*np.cos(.16*x)*np.cos(.13*y)
            else:
                ornament=1.4*smoother((np.cos(.23*x+ph)+.85)/1.7)*smoother((-y+3)/18)
            if p['revision8']!='comparison control':
                # Broader relief on the lower face. Stand off from the contact bed.
                relief8=[.85*np.cos(.30*y+1.2*np.cos(.09*x)),
                         1.15*np.exp(-((y+13+s*6*np.sin(x*.075))/6.5)**2),
                         .85*np.cos(.124*x)*np.cos(.165*y),
                         .95*smoother((np.cos(.21*x)+.72)/1.45)][k]
                ornament=(.18*ornament if self.i in (207,209) else .67*ornament+.4*relief8 if self.i in (5,9) else ornament+relief8)
            if p.get('edition')==9:
                # Keep ornament away from the approach ramp and fingertip exit.
                low=smoother((-y-3)/16)*smoother((z-P+9)/7)
                ornament=ornament*.32
            profile=profile+q*low*(ornament+2.2*v*v+1.45*u*u)
            if p.get('revision')=='form':
                # Thin only the outside skirt. Keep the fastener area and lip intact.
                relief=smoother((-y-12)/25)*smoother((z-P+13)/10)
                profile=profile+relief*(3.6+2.2*np.cos(4*u)**2)
            if not small:
                # Relax the lower shoulder for the proximal fingers without shortening the lip.
                margin=smoother((11-y)/36)*smoother((z-8)/(P-12))
                trim=4.4 if t in ('jug','finish','sloper','rail') else 2.45
                if t=='undercling':trim=4.3
                profile=profile+margin*(trim+3.5*u*u)
            if t=='micro' and p['B']>=37:
                # Retain the long seating footprint. A gradual relief stops before the screw regions.
                profile=profile+6.6*smoother((-y-12)/(B-16))*smoother((z-5)/8)
                if p.get('edition')==9:
                    profile=profile+1.7*smoother((-y-13)/14)*smoother((z-5)/8)
            if p.get('soft_ends'):
                # Reduce crest-to-side curvature amplification where the bearing surfaces intersect.
                scale=self.side*p.get('blend_scale',.48)
                f=np.maximum(profile,wall)+scale*np.log1p(np.exp(-np.abs(profile-wall)/scale))
            else:
                f=blend(profile,wall,self.side)
            # Softened front rim of each recess, leaving the precision seats to the cutter.
        return f
    def shell(self,x,y,z):
        f=self.field(x,y,z)
        for a in self.hw:
            r=15.5 if a['t']=='bolt' else a['rh']+.2
            # Recess closes lower in the solid. Exact shank and cones are cut after meshing.
            if not 'zs' in a:continue
            q=r-np.sqrt((x-a['x'])**2+(y-a['y'])**2)
            z0=a['zs']+(4.1 if a['t']=='bolt' else .3)
            # A small overlap avoids coincident faces during the final exact boolean.
            f=blend(f,np.minimum(q-.32,z-z0),1.7 if a['t']=='bolt' else .93)
        return f
    def fit(self):
        angles=np.arange(32)*np.pi/16
        def scan(a,r,zz):
            x=a['x']+r*np.cos(angles); y=a['y']+r*np.sin(angles)
            return self.field(x,y,zz[:,None]).max(1)
        if not self.so:
            f=scan(self.hw[0],20,np.arange(0,self.floor+9.1,.5))
            if f.max()>-.1:raise ValueError(('ring',f.max()))
        for a in self.hw[-2:]:
            zz=np.arange(0,58,.25)
            heights=zz[scan(a,a['rh']+2.4,zz)<-.15]
            if not len(heights):raise ValueError('no seat')
            h=heights[-1]
            emb=15
            options=[j for j in (R.SCREW_LENGTHS if self.so else R.PIN_LENGTHS) if j-emb<=h-1.5]
            if not options:raise ValueError(('seat',h))
            if self.p.get('edition')==9:
                # Retain the original model's recess depth on BOTH sides.
                keep={'micro':30,'smear':25}[self.t]
                if keep not in options: raise ValueError('insufficient land for unchanged countersink')
                options=[keep]
            a['L']=max(options);a['zs']=a['L']-emb
            a['shoulder_clear_mm']=float(h-a['zs'])
    def make(self,h=.68):
        self.fit()
        X=math.ceil(self.X+(23 if 'revision' in self.p else 18));Y=math.ceil(max(self.B+4,self.Y+(57 if 'revision' in self.p else 43)));Z=math.ceil(self.P+6)
        lo=np.array([-X-.052,-self.B-15-.023,-2.135])
        step=h if not self.so else h*.78
        x,y,z=[np.arange(lo[i],val,step,dtype=np.float32) for i,val in enumerate([X,Y,Z])]
        V=np.empty((len(x),len(y),len(z)),dtype=np.float32)
        for j in range(0,len(z),16):
            V[:,:,j:j+16]=self.shell(x[:,None,None],y[None,:,None],z[None,None,j:j+16])
        assert min(V[0].min(),V[-1].min(),V[:,0].min(),V[:,-1].min(),V[:,:,-1].min())>0,'bad bounds'
        V[:,:,0]=2
        v,t,_,_=marching_cubes(V,0,allow_degenerate=False)
        v=v.astype(float)*step+lo
        target=int(np.clip(len(t)*.18,15500,36500))
        v,t=fs.simplify(v,t.astype(np.int32),target_count=target,agg=5)
        m=to_manifold(v,t)
        if m.volume()<0:m=to_manifold(v,t[:,::-1].copy())
        assert m.status()==m3.Error.NoError,m.status()
        m=m.trim_by_plane((0,0,1),0)
        for a in self.hw:
            cut=self.cutter(a)
            m=m-cut
        assert m.status()==m3.Error.NoError,m.status()
        assert len(m.decompose())==1 and m.genus()==len(self.hw),(len(m.decompose()),m.genus())
        m=clean(m)
        v,t=mesh_arrays(m);pts=v[v[:,2]<.01,:2];self.hull=pts[ConvexHull(pts).vertices]
        return m
    def cutter(self,a):
        z=a['zs']; top=self.P+15
        if a['t']=='bolt':
            r=R.BORE_R
            pts=[(0,-3),(r+3.6,-3),(r+.6,0),(r,.6),(r,z),(14.9,z),(15.15,z+.25),(15.15,z+3.5),(15.5,z+3.85),(15.5,top),(0,top)]
        else:
            r=a['r'];rh=a['rh']
            pts=[(0,-3),(r+3.5,-3),(r+.5,0),(r,.5),(r,z-(rh-r)),(rh,z),(rh+.2,z),(rh+.2,top),(0,top)]
        return m3.Manifold.revolve(m3.CrossSection([pts]),96 if a['t']=='bolt' else 64).translate((a['x'],a['y'],0))
    def patches(self):
        p=self.p; w=self.w; a=self.th
        def patch(c,h,n,dirs):
            return dict(c=np.array(c,float),half=np.array(h,float),n=np.array(n,float),dirs=[np.asarray(d)/np.linalg.norm(d) for d in dirs])
        down=[0,-cos(radians(20)),sin(radians(20))]
        if self.t=='pinch':
            return [patch((s*w/2,0,self.P-12),(9,32,11),(s,0,0),[(-s*.94,0,.34),(-s*.35,-.9,.25)]) for s in [-1,1]]
        if self.t=='smear':
            return [patch((0,14,self.P-5),(w*.36,14,7),(0,0,1),[(0,-.6-sin(a),-cos(a))])]
        hx=min(40,.5*w);out=[]
        for s in [0,-1,1]:
            hw=hx if not s else min(w/2,max(w*.25,20))
            xc=s*(w/2-hw)
            if self.t=='sloper':
                zc=self.P-.75*p['r']; yc=self.Y+(self.P-zc)*tan(a)-3; dz=.72*p['r']
            else:
                zc=p['base']+p['d']*.66;yc=self.Y+tan(a)*(.66*p['d']-p['b']);dz=min(p['d']*.52,13)
            yc+=self.curve(xc)
            direction=[-s*.7,-.66,.27] if s else down
            if self.t=='chip':direction=[-s*.5,-.866,0] if s else [0,-1,0]
            out.append(patch((xc,yc,zc),(hw,7,dz),(0,1,0),[direction]))
        return out
