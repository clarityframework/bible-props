"""Architecture in local east, north, up coordinates. Front faces look to -Y."""
from forms import *
WATER=15
BRICK,LIME,TILE,CALCITE,CHIPS=range(17,22)
MILK=V([.935,.874,.726])
WHITE=V([.962,.933,.873])
TUFA=V([.476,.368,.291])
TEAL=V([.041,.173,.158])
INK=V([.027,.021,.019])
POMPEII=V([.569,.064,.039])
AZURE=V([.026,.071,.101])
YELLOW=V([.929,.553,.207])
PURPLE=V([.186,.048,.065])
TERRA=V([.578,.194,.101])
BRASS=V([.754,.482,.178])
PATINA=V([.229,.312,.233])
PINE=V([.083,.162,.066])
OLIVE=V([.293,.352,.167])


class Site(Model):
    def __init__(self,year,seed=5):
        super().__init__(seed)
        self.year=year
        self.late=year==312
        self.lights=[]
        self.haze=[]
        self.lines=[]
        self.sections={}
        self.floor=0.
        self.spots=[]
        self.tags=set()
        self.shots={}

    def shot(self,key,title,eye,look,fov,hour=1,inside=False):
        assert key not in self.shots
        self.shots[key]=[title,eye,look,fov,hour,inside]

    def piece(self,label,make,p,angle=0,scale=1):
        if label not in self.sections:
            part=Site(self.year,int(self.r.integers(1000000)))
            make(part)
            tags=set()
            for text,k,v,f,poses in part.items():
                assert len(poses)==1
                key=label+' / '+text
                self.add(key,k,(v,f))
                tags.add(key)
            self.sections[label]=(tags,part.lights,part.lines)
        tags,lights,lines=self.sections[label]
        for key in tags:self.at(key,p,angle,scale)
        for src in lights:self.lights.append((V(src)*scale@yaw(angle)+p).tolist())
        for text,centre,width,h in lines:self.lines.append([text,(V(centre)*scale@yaw(angle)+p).tolist(),width,h])

    def b(self,name,p,size,c=MILK,k=CALCITE,a=0,R=None):
        self.brick(name,p,size,c,k,a,R)

    def ledges(self,name,p,w,d,steps,c=MILK,k=CALCITE):
        x,y,z=p
        for span,t in steps:
            self.b(name,[x,y,z+t*.5],[w+2*span,d+2*span,t+.002],c*(1-max(-span,0)*.4),k)
            z+=t
        return z

    def flame(self,p,tall=0):
        p=V(p)
        if tall:
            self.profile('Candelabrum',p,[(.21,0),(.21,.045),(.132,.067),(.062,.139),(.046,tall*.31),(.031,tall*.86),(.098,tall-.08),(.18,tall-.03),(.18,tall),(.018,tall+.004)],BRASS,BRONZE,16)
            for z in [.24,.29,tall-.187,tall-.139]:self.band('Fillets',p,.069,z,.035,BRASS,BRONZE,16)
            p=p+Z*tall
        self.profile('Oil lamp',p,[(.072,0),(.128,.049),(.143,.087),(.087,.105),(.049,.088),(.01,.081)],TERRA,CUT,18)
        self.profile('Light',p,[(.012,.081),(.025,.127),(.016,.16),(.001,.221)],[1,.44,.044],WICK,11)
        self.lights.append((p+Z*.183).tolist())

    def vase(self,p,h,amphora=False,c=TERRA):
        p=V(p)
        if amphora:
            shape=[(.086,0),(.108,.064),(.21,.484),(.221,.632),(.105,.704),(.089,.92),(.113,.93),(.113,.995),(.066,1),(.071,.805)]
            for sign in (-1,1):
                q=p+h*V([.087*sign,0,.871])
                for x,z in [( .176,.859),(.189,.811),(.193,.702),(.176,.637)]:
                    a=p+h*V([x*sign,0,z])
                    self.bar('Handles',q,a,.024*h,c,CUT)
                    q=a
        else:
            shape=[(.22,0),(.218,.064),(.342,.175),(.407,.507),(.37,.71),(.213,.87),(.209,.943),(.244,.948),(.244,1),(.18,.994),(.18,.8)]
        self.profile('Ceramics',p,V(shape)*h,c,CUT,22)
        self.ball('Vessel interior',p+.806*h*Z,[h*(.076 if amphora else .19)]*2+[h*.021],INK,k=DARK)

    def planks(self,p,w,h,n=8,k=WOOD,c=cedar,hinge=True):
        x,y,z=p
        for i in range(n):
            self.b('Timber boards',[x+w*((i+.5)/n-.5),y,z+h*.5],[w/n-.009,.066,h],c*self.r.uniform(.61,1.26),k)
        if hinge:
            for level in [.206,.784]:
                self.b('Straps',[x,y-.047,z+h*level],[w*.983,.05,min(.113,h*.093)],c*.781,WOOD)
                for i in [1,-1]:
                    self.ball('Studs',[x+i*w*.397,y-.076,z+h*level],[.019,.019,.019],BRASS,9,BRONZE)

    def opening(self,p,w,h,trim=.14,top=True):
        x,y,z=p
        for sign in [-1,1]:
            self.b('Jambs',[x+sign*(w+trim)*.5,y,z+h*.5],[trim,.285,h],MILK,CUT)
        if top:self.b('Lintel',[x,y,z+h+.088],[w+2.44*trim,.362,.176],WHITE,CUT)

    def barrel(self,name,centre,r,length,n=32,c=MILK,k=CUT):
        a,y=np.meshgrid(lin(0,pi,n),[-length/2,length/2])
        self.grid(name,k,xyz(r*cos(a),y,r*sin(a))+centre,a*r,y,c)

    def portal(self,p,r,h,d,thick=.32,c=MILK,k=CUT):
        x,y,z=p
        self.arch('Voussoir',[x,y,z+h],X,r,thick,d,c,k,23)
        for i in [-1,1]:
            self.b('Pier',[x+i*(r+thick*.5),y,z+h*.5],[thick,d,h],c,k)
            self.b('Impost',[x+i*(r+thick*.5),y,z+h-.093],[thick+.155,d+.135,.188],c,CALCITE)

    def column(self,p,h,r,c=WHITE,order=1,label='Order'):
        p=V(p)
        self.b(label,p+.161*r*Z,[r*2.88,r*2.88,r*.323],c,CALCITE)
        self.profile(label,p,[(1.39*r,.31*r),(1.37*r,.46*r),(1.17*r,.57*r),(1.24*r,.69*r),(1.27*r,.79*r),(1.11*r,.9*r),(r,1.18*r),(.991*r,.36*h),(.831*r,h-1.66*r),(.91*r,h-1.53*r),(.824*r,h-1.44*r),(.876*r,h-1.27*r),(1.27*r,h-.612*r),(1.33*r,h-.528*r)],c,CALCITE,64 if order else 24,.018 if order else 0)
        self.b(label,p+(h-.261*r)*Z,[2.654*r]*2+[.529*r],c,CALCITE)
        if not order:return
        for j in range(10):
            angle=j*pi/5
            axis=V([cos(angle),sin(angle),0])
            b=np.cross(Z,axis)
            t,u=np.meshgrid(lin(-1,1,6),lin(0,1,7))
            x=(.89+.129*u+.363*u**3+.04*cos(10*t))*r
            y=.295*r*t*(1-.38*u**4)
            z=h+r*(-1.53+1.064*u-.217*u**6-.066*t*t)
            self.grid(label,CALCITE,p+x[...,None]*axis+y[...,None]*b+z[...,None]*Z,r*t,r*u,c*.891)
        if order==2:
            for i in [-1,1]:
                for j in [-1,1]:
                    self.bar(label,p+r*V([1.137*i,1.27*j,-.64])+Z*h,p+r*V([1.137*i,1.377*j,-.64])+Z*h,.268*r,c,CALCITE,16)

    def gable(self,p,w,d,rise,c=TERRA):
        x,y,z=p
        for sign in [-1,1]:
            a=sign*np.arctan2(rise,w/2)
            R=V([[cos(a),0,-sin(a)],Y,[sin(a),0,cos(a)]])
            self.b('Tile roof',[x+sign*w/4,y,z+rise*.5],[np.hypot(w*.5,rise)+.23,d+.24,.162],WHITE,TILE,R=R)
            for end in [-1,1]:
                self.b('Raking cornice',[x+sign*w/4,y+end*(d/2+.138),z+rise*.5-.086],[np.hypot(w*.5,rise)+.216,.25,.261],c,CALCITE,R=R)
                u,v=np.meshgrid([0.,.999], [0.,.999])
                self.grid('Tympanum',LIME,xyz(x+sign*w*.5*u,y+end*d/2,z+rise*(1-u)*v),u*w,v*rise,c*.742)
        self.bar('Ridge',[x,y-d/2-.162,z+rise+.056],[x,y+d/2+.162,z+rise+.056],.126,TERRA,CUT,12)

def tree(s):
    s.bar('Trunk',[0,0,-.12],[.16,-.09,4.45],.223,cedar*.47,WOOD,9,.123)
    r=s.r
    for j in range(13):
        angle=r.uniform(0,2*pi)
        reach=r.uniform(.82,2.83)
        end=V([reach*cos(angle),reach*sin(angle),5.54-.238*reach+r.uniform(-.36,.44)])
        s.bar('Bough',[.141,-.066,r.uniform(2.81,3.8)],end,.076,cedar*.381,WOOD,7,.022)
        for k in range(5):
            s.ball('Canopy',end+r.uniform([-.61,-.59,-.18],[.695,.617,.273]),[.797,.941,.431],PINE*r.uniform(.37,1.44),7,LEAF)

def people(s,points):
    for j,p in enumerate(points):
        name='Walker '+str(j%7)
        if j<7:figure(s,name,[TERRA,WHITE,PURPLE,TEAL,ochre,MILK,POMPEII][j]*.797,False)
        s.at(name,p,s.r.uniform(0,2*pi),s.r.uniform(.919,1.076))
