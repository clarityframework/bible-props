"""Common landscape, masonry, orchard and vessels. All dimensions in metres."""
from forms import *
import sys
sys.path.insert(0,str(ROOT/'src/tools'))
from buildings import Site,setting,opening,vent,stair,make as dwelling
from stone import SURF
from landforms import World,ramp

BASALT=V([.134,.122,.117]);LIME=V([.719,.626,.456])
HONEY=V([.88,.525,.198]);POT=V([.469,.167,.068])
PLANT=V([.169,.238,.045]);STRAW=V([.567,.339,.104])
SEA=15

def ground(x,y,kind):
    if kind=='quay':return .32-.084*y+.038*sin(x*1.8+y)+.035*sin(y*2.8-x*.52)
    if kind=='farm':
        return .72*np.floor(np.clip((y+6.999)/5,0,5))-.032+.017*sin(1.75*x)*sin(y)
    if kind=='fold':return -.028-.047*np.maximum(0,np.hypot(x,y)-10)
    return -.048+.019*sin(x*2.9+.26*y)*cos(2.6*y)

class Land(Model):
    def __init__(self,kind,seed=592):
        super().__init__(seed)
        self.kind=kind;self.lights=[]
        self.dark=kind in ('quay','basalt','hall')
        self.rock=BASALT if self.dark else LIME
        self.world=World('galilee',6,seed=seed)
        self.offset=529 if kind=='quay' else 67
        self.terrain()
    def h(self,x,y):
        r=np.hypot(x,y)
        near=ground(x,y,self.kind)
        rough=self.world.h(np.asarray(x),np.asarray(y)+self.offset,detail=False)
        if self.kind=='quay':
            far=.61*rough
            near=np.maximum(-11,near)
        else:
            far=.48*rough-55
            far=np.clip(far,-8,.097*r)+.004*r
        z=ramp(23,336,r)
        return near*(1.-z)+far*z
    def terrain(self):
        # Shared vertices through all distance bands. Extra pairs of rows at
        # field edges keep the break in slope immediately behind each revetment.
        a=np.unique(np.r_[np.arange(0,23.01,.4),np.arange(24,55,2.),np.geomspace(56,4350,46)])
        a=np.r_[-a[:0:-1],a]
        b=np.unique(np.r_[a,*[j+np.array([-.036,.036]) for j in [-2,3,8,13,18]]]) if self.kind=='farm' else a
        x,y=np.meshgrid(a,b);z=self.h(x,y)
        r=np.hypot(x,y)
        self.survey=(x,y,z)
        mix=ramp(20,179,r)
        tint=.83+.113*sin(x*.16)*sin(y*.3)+.073*sin(x*.049-y*.025)+.07*cos(y*.62+x*.13)
        shade=xyz(.94-.38*mix,.98-.083*mix,.95-.48*mix)
        if self.kind=='farm':
            fertility=ramp(-4,1,x)*ramp(4,-1,y)
            shade*=1-.55*fertility[...,None]*ramp(23,11,r)[...,None]
        if self.kind in ('basalt','quay'):shade*=V([.758,.79,.87])
        shade=shade*tint[...,None]
        self.grid('Continuous_land',SOIL,xyz(x,y,z),x,y,shade)
        if self.kind=='quay':
            x,y=np.meshgrid(a,np.r_[0.,a[a>0.]])
            r=np.hypot(x,y)
            z=(.013*sin(x*1.4+y*3.5)+.009*cos(y*5+x*.76)+.005*sin(9*x-11*y))*ramp(1,9,y)
            rgb=xyz(.019+.057*ramp(16,1,y),.153+.06*ramp(12,1,y),.187+.035*ramp(40,12,y))
            self.grid('Lake_surface',SEA,xyz(x,y,z),x,y,rgb)
    def site(self,lod=0):
        site=Site('house',int(self.r.integers(10**5)),.58,.27,lod)
        setting(site,'galilee' if self.dark else 'jerusalem',30)
        return site
    def fit(self,site,prefix,split=False):
        for b in site.parts:
            mat=b.mat
            c=(np.array(list(bytes.fromhex(SURF[mat][0])))/255)**2.2
            if mat in ('stone','basalt'):c=self.rock
            if mat=='ash':c=BASALT*.62
            if mat=='joint':c=LIME*.64
            if mat=='soil':c=V([.322,.204,.113])
            if mat=='lime':c=LIME
            c=c*b.tint*self.r.uniform(.78,1.14)
            tint=c*(.96+.037*sin(11*b.p[:,2:3]+3*b.p[:,:1]))
            n=unit(b.n)
            assert np.min(np.linalg.norm(n,axis=1))>.99
            v=np.column_stack([b.p,n,b.p[:,:2],tint])
            self.add(prefix+'_'+b.node if split else prefix,WOOD if mat in ('pine','cedar') else FLAT,(v,b.f))
    def lamp(self,name,p):
        x,y,z=p
        self.profile(name,p,[(.015,0),(.077,.01),(.112,.055),(.078,.078),(.024,.079)],POT,CLAY,16)
        self.ball(name,[x+.088,y,z+.056],[.065,.039,.032],POT,n=10)
        self.ball(name,[x+.13,y,z+.117],[.015,.013,.043],HONEY,n=10,k=WICK)
        self.lights.append([x+.13,y,z+.137])
    def scatter(self,n,area=(-19,19,-16,15)):
        for k in range(6):
            label='Scree%d'%k
            self.solid(label,LEDGE,[0,0,0],[.15,.094,.122],k,self.rock*self.r.uniform(.7,1.12),.61,.109,n=2)
        x0,x1,y0,y1=area
        pts=self.r.uniform((x0,y0),(x1,y1),(n,2))
        for j,((x,y),z) in enumerate(zip(pts,self.h(*pts.T))):
            scale=self.r.uniform(.15,1.96)
            if self.kind in ("basalt","chalk") and abs(x)<1.41 and -12.5<y<3:continue
            if self.kind=='farm' and y<3 and x>-.7:continue
            self.at('Scree%d'%(j%6),[x,y,z+.02*scale],j*2.4,scale)
    def horizon(self):
        self.tree('Far_olive',small=True)
        pts=self.r.uniform(-168,168,(490,2))
        for (x,y),z in zip(pts,self.h(*pts.T)):
            if np.hypot(x,y)<23 or (self.kind=='quay' and (y>0 or z<0)):continue
            self.at('Far_olive',[x,y,z-.4],x,.74+.41*sin(14*y))
    def tree(self,name='Olive',small=False):
        r=self.r;wood=cedar*.52
        self.bar(name,[0,0,-.38],[.139,0,1.32],.216,wood,WOOD,7,.139)
        for i in range(4 if small else 8):
            a=2*pi*i/(4 if small else 8)+r.uniform(-.25,.25)
            u=V([cos(a),sin(a),0]);tip=u*r.uniform(1.17,1.99)+Z*r.uniform(2.12,3.17)
            elbow=u*.72+Z*r.uniform(1.33,1.99)
            self.bar(name,[.097,0,1.08],elbow,.109,wood,WOOD,6,.072)
            self.bar(name,elbow,tip,.073,wood,WOOD,5,.025)
            for j in range(1 if small else 5):
                p=tip+r.uniform(-.57,.57,3)
                c=V([.126,.176,.071])*r.uniform(.63,1.59)
                self.ball(name,p,[.97,.84,.7] if small else [.41,.46,.353],c,n=6,k=LEAF)
                if not small:
                    for g in range(9):
                        t=p+unit(r.normal(size=3))*r.uniform(.23,.57)
                        self.ball(name,t,[.176,.158,.139],c*r.uniform(.56,1.33),n=5,k=LEAF)
    def jar(self,name,hue=POT):
        rings=[(.012,.003),(.097,.003),(.126,.045),(.174,.21),(.187,.337),(.172,.436),
               (.123,.498),(.066,.531),(.066,.591),(.084,.598),(.086,.615),(.065,.621),
               (.052,.614),(.049,.552),(.099,.489),(.146,.389),(.14,.324),(.013,.304)]
        self.profile(name,[0,0,0],rings,hue,CLAY,28)
        for z,h in [(.38,.009),(.402,.019),(.439,.009)]:
            self.band(name,[0,0,0],.187-.13*(z-.38),z,h,hue*.41,CLAY,28)
        for j in (-1,1):
            t=np.linspace(0,.92*pi,15)
            v=xyz(j*(.085+.062*t/pi+.123*sin(t)),0,.498+.083*cos(t))
            for a,b in zip(v,v[1:]):self.bar(name,a,b,.017,hue,CLAY,7)
        self.ball(name,[0,0,.337],[.139,.139,.014],void,n=14)
    def boulder(self,name,p,sz,ang=0,c=None,n=2):
        if c is None:c=self.rock
        self.solid(name,LEDGE,p,sz,ang,c*self.r.uniform(.81,1.23),.37,.076,n=n)
    def dressed(self,name,p,sz,c=None):
        self.solid(name,CUT,p,sz,0,LIME if c is None else c,.072,.009,n=3)
    def fence(self,name,a,b,z,h,depth=.49):
        d=(V(b)-a);angle=atan2(d[1],d[0]);length=np.linalg.norm(d)
        rows=round(h/.28)
        self.brick(name,(V(a)+b)*.5+(z+h*.45)*Z,[length,.63*depth,.9*h],self.rock*.67,FLAT,angle)
        for j in range(rows):
            count=ceil(length/self.r.uniform(.46,.595))
            t=np.linspace(0,1,count+1)
            t[1:-1]+=self.r.uniform(-.275,.275,count-1)/count
            for u,v in zip(t,t[1:]):
                p=V(a)+d*((u+v)*.5)+Z*(z+h*(j+.48)/rows)
                self.boulder(name,p,[length*(v-u)*1.04,depth*self.r.uniform(.85,1.17),1.055*h/rows],angle)
