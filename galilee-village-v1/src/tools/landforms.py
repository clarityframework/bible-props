"""Analytic 6 km reference tiles. x east, y north, height above a local datum."""
import numpy as np
from scipy.ndimage import map_coordinates
from dataclasses import dataclass
V=np.asarray
exp=np.exp
sin=np.sin
cos=np.cos

def clip(t):
    return np.clip(t,0.,1.)
def ramp(a,b,t):
    u=clip((t-a)/(b-a))
    return u*u*(3-2*u)
def mix(a,b,k):
    return a+(b-a)*k
def color(a,b,k):
    return mix(V(a),V(b),k[...,None])
def bell(x,y,u,v,width,depth):
    return exp(-(((x-u)/width)**2+((y-v)/depth)**2))
def line(d,w,bank):
    return 1-ramp(w,w+bank,abs(d))
def stair(h,step,edge=.16):
    t=h/step
    return (np.floor(t)+ramp(.5-edge,.5+edge,t%1))*step

@dataclass
class Region:
    label:str
    soil:tuple
    rock:tuple
    meadow:tuple
    water:tuple
    rain:float
    grain:float
    height:float
    tilt:float
    relief:float
    haze:float
    clouds:float
    family:str

PLACES={
 'judean_desert':Region('ユダの荒れ野と枯れ谷',(191,145,98),(217,184,145),(136,124,56),None,.05,.0,3.2,-.094,11.,.91,.14,'desert'),
 'dead_sea':Region('死海の岸',(207,166,112),(227,196,154),(143,130,65),(38,141,153),.03,0,2.8,-.128,9.,1.29,.08,'lake'),
 'jericho':Region('エリコの緑',(157,111,63),(198,155,121),(82,114,42),(57,122,93),.8,.89,3.9,-.104,4.,1.24,.21,'plain'),
 'galilee':Region('ガリラヤ湖と丘',(163,121,73),(140,129,111),(113,136,58),(32,101,147),.84,.55,3.1,-.156,9.,1.08,.48,'lake'),
 'carmel':Region('カルメル山',(146,110,74),(181,162,137),(60,95,55),(31,101,137),.94,.19,4.,-.121,10.,1.14,.53,'mountain'),
 'jordan':Region('ヨルダン川の岸',(178,128,81),(203,166,118),(107,125,55),(68,121,110),.51,.3,3.6,-.138,5.,1.15,.36,'plain'),
 'samaria':Region('サマリアの段々畑',(156,103,63),(202,171,133),(129,145,60),None,.76,.64,3.4,-.103,7.,1.04,.37,'mountain'),
 'sinai':Region('シナイの岩山',(174,107,72),(150,88,66),(115,98,56),None,.012,0,2.65,.113,21.,.54,.09,'desert'),
 'nile':Region('ナイルの岸',(104,78,56),(197,164,107),(82,129,53),(61,110,112),.92,.95,3.25,-.122,3.,1.42,.12,'plain'),
 'babylon':Region('バビロンの平野',(187,141,89),(203,164,116),(142,146,64),(81,110,90),.39,.97,3.95,-.109,1.6,1.54,.26,'plain'),
 'asia_minor':Region('小アジアの海沿い',(170,127,82),(194,176,156),(79,108,65),(28,113,153),.67,.32,3.7,-.097,14.,.83,.42,'lake'),
 'rome':Region('ローマ近郊の丘',(157,97,55),(146,119,93),(132,140,68),None,.72,.86,3.4,-.099,5.,1.12,.44,'plain'),
 'alps':Region('アルプスのふもと',(132,103,73),(117,121,125),(82,125,68),(51,117,135),.97,.07,3.7,.101,21.,.67,.62,'mountain'),
 'north_germany':Region('北ドイツの平野',(102,78,62),(156,144,132),(92,124,66),(61,99,108),.97,.58,2.9,-.062,2.,1.27,.81,'plain')
}
SAMPLES='judean_desert dead_sea galilee jordan samaria sinai nile alps'.split()
SEASONS='spring summer autumn winter'.split()

class World:
    def __init__(self,name,km=6,season='spring',hour=17,seed=4):
        self.name=name
        self.region=PLACES[name]
        self.km=km
        self.unit=km/6.
        self.seed=seed
        self.season=season
        self.hour=float(hour)
        self.rng=np.random.default_rng(seed*73+19)
        self.phase=seed+17*list(PLACES).index(name)
        self.noisemap=np.random.default_rng(seed).standard_normal((311,311)).astype('f')
    def n(self,x,y,w,k=0):
        # Continuous value noise, phase shared by terrain, drainage and colour.
        return map_coordinates(self.noisemap,[y/w+k*31.919,x/w+k*67.391],order=1,mode='grid-wrap')
    def h(self,x,y,detail=True):
        n=self.n
        name=self.name
        x=x/self.unit
        y=y/self.unit
        u=x+92*n(x,y,380,5)+24*n(x,y,94,3)
        v=y+91*n(x,y,570,4)+19*n(x,y,137,9)
        a=n(u,v,547,7)
        b=n(u,v,197,11)
        c=n(u,v,77,18)
        d=n(u,v,31,51)
        rough=.5*a+.26*b+.133*c+.057*d
        ridge=1.39-abs(a)-.43*abs(b)-.184*abs(c)-.076*abs(d)
        # Long low foreground shoulder. The southern fringe is the viewing ledge.
        def shelf(h,slope=220):
            return h*exp(-np.maximum(0,y+22)**1.21/slope**1.21)*(.931+.058*n(x,y,130,16))
        if name=='judean_desert':
            canyon=x-243*sin(y/293+.16)-119*cos(y/111)-26*n(x,y,85,13)
            tributary=y-392-x*.71-78*sin(x/131)
            floor=11-.006*y+2.8*n(x,y,101,23)
            mesa=154+93*rough+28*ridge+129*ramp(900,3140,y)
            dist=np.minimum(abs(canyon),abs(tributary)*1.37)
            z=mix(floor,mesa,ramp(20,374,dist)**.413)+shelf(52,167)
            z=mix(z,stair(z+.018*x,13,.28)-.018*x,.296)
        elif name=='dead_sea':
            shore=322-.56*x+89*sin(x/211)+43*rough-y
            cliffs=ramp(178,528,shore-138*rough)*(.56+rough*.311)*438
            far=ramp(2630,3750,v)*(397+158*rough+96*ridge)
            z=np.maximum(shore*.106+rough*9+cliffs,-29)+far
            z+=shelf(4.8,109)
        elif name=='jericho':
            w=x+154+118*sin(y/141)+23*sin(y/61)
            z=8+3.7*rough+2*c-15*line(w,13,38)
            z+=shelf(53,201)+ramp(832,2114,v+.41*u)*(389+147*rough+103*ridge)
        elif name=='galilee':
            coast=541+133*sin(x/218)+133*rough-y-.31*x
            back=v-2598-.32*u+173*sin(x/415)
            z=np.maximum(-42,coast*.272)+ramp(67,301,coast)*(.146*coast+26*rough)
            z+=ramp(-117,698,back)*(332+168*rough+37*ridge)
            z+=249*bell(u,v,-1130,1335,636,822)+178*bell(u,v,1691,2070,471,706)
        elif name=='carmel':
            edge=u+.637*v-49
            z=49+121*rough+41*ridge+.049*v
            z+=323*bell(u,v,586,1487,746,1172)+185*bell(u,v,1289,2161,527,663)
            z+=shelf(184,372)
            z=mix(-74,z,ramp(-421,61,edge))
        elif name=='jordan':
            w=x-56-177*sin(y/126-.37)-59*sin(y/51+.4)-10*n(x,y,76,3)
            z=4.7+1.1*rough-10*line(w,20,24)+.034*np.maximum(abs(w)-63,0)
            z+=shelf(36,103)*(1-line(w,20,48))+ramp(741,2203,v)*(159+74*rough+39*ridge)
        elif name=='samaria':
            z=115+83*rough+54*sin(u/187+.71*sin(v/143))*sin(v/222+1.21)
            z+=shelf(63,137)+141*bell(u,v,359,915,362,321)+ramp(791,2760,v)*148
            z=mix(z,stair(z,5.26,.135),.836)
        elif name=='sinai':
            mass=271+158*rough+249*ridge
            for mx,my,mw,mh,amp in [(-779,1615,461,786,533),(384,2604,621,548,796),(892,1331,430,639,363),(-1512,3423,512,932,702)]:
                mass+=amp*bell(u,v,mx,my,mw,mh)
            bed=32+.046*v+13*rough
            z=mix(bed,mass,ramp(124,1033,np.hypot(u*.67,v)))+shelf(36,192)
            z=np.maximum(bed,z)
        elif name=='nile':
            w=y-419-.371*x-123*sin(x/478+.32)-21*n(x,y,361,7)
            z=5.3+rough*1.58-17*line(w,117,43)+shelf(39,141)
            z+=ramp(1206,1982,v)*(97+21*rough+44*ridge)
        elif name=='babylon':
            w=np.minimum(abs(x-.35*y+111),abs(y+.35*x-571))
            z=4.1+1.19*rough-7*line(w,8,11)+shelf(17,104)
            z+=14*bell(u,v,341,1176,129,123)+27*bell(u,v,-107,1841,316,245)
        elif name=='asia_minor':
            z=np.maximum(-43,.506*(165-.542*u-v+.33*abs(u)+72*c))+shelf(123,211)
            for mx,my,mw,mh,amp in [(-795,1289,296,462,272),(394,1512,278,203,89),(1197,2290,493,441,394)]:
                z+=(amp+61*ridge)*bell(u,v,mx,my,mw,mh)
            z+=ramp(2547,4311,v)*(542+192*ridge+201*rough)
        elif name=='rome':
            z=79+51*rough+36*sin((u+.41*v)/227+.7)*cos(v/178)
            z+=shelf(64,194)+106*bell(u,v,-468,1391,578,419)+153*ramp(1522,3351,v)
        elif name=='alps':
            g=x-125*sin(v/316)
            z=48+21*rough+28*ramp(514,2303,v)-61*line(g,25,78)
            mass=ramp(264,1709,abs(u-.3*v+121))*(876+341*ridge+215*rough)
            peaks=ramp(1158,3623,v)*(1127+467*ridge+202*rough)
            z+=np.maximum(mass,peaks)+shelf(162,323)
            z+=655*bell(u,v,-517,2826,381,682)+498*bell(u,v,912,3205,519,461)
        else:
            ditch=y-358-.225*x-53*sin(x/144)
            z=7.6+4.5*rough-13*line(ditch,18,27)+shelf(11,107)
            z+=8*sin(u/579)*sin(v/373)+ramp(495,2562,v)*21
        if detail:
            # Relief of exposed rock is strongest on the steep shoulders.
            r=self.region.relief
            z+=r*(.051*n(x,y,21,9)+.017*n(x,y,8,4)+.006*n(x,y,2.7,27))
            z+=.016*n(x,y,.7,18)+.007*n(x,y,.23,32)
        return z*self.unit
