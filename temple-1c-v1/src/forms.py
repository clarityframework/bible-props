"""Author in metres, X to the east, Y to the north, Z up."""
from form import *
from math import atan2
X,Y,Z=np.eye(3)
q=.50
CUT,LEDGE,SOIL,FLAX,FLAT,LEAF,WICK,DARK,GOLD,WOOD,CLAY,BRONZE,SHADE,CLOTH,RED=range(15)
stone=V([.79,.72,.612])
marble=V([.982,.973,.94])
gold=V([.984,.625,.188])
cedar=V([.24,.102,.042])
roof=V([.44,.218,.117])
ochre=V([.712,.36,.101])
void=V([.041,.023,.016])
verd=V([.13,.178,.061])
dark=V([.142,.112,.087])
red=V([.349,.039,.018])
# Unit box with seam-split normals, ordered so its faces are front-facing outside.
D=np.array([[X,Y,Z],[X,-Y,-Z],[Y,Z,X],[-Y,Z,-X],[-X,Z,Y],[X,Z,-Y]])
cc=np.array([[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]])
B=(cc@D).reshape(-1,3)*.5
N=np.repeat(D[:,2,:],4,axis=0)
F=(np.arange(6)[:,None,None]*4+np.array([[0,1,2],[0,2,3]])).reshape(-1,3)
class Model(Scene):
    def __init__(self,seed=28):
        super().__init__(seed)
        self.batch=defaultdict(list)
    def brick(self,label,o,dim,c=stone,k=FLAT,ang=0,axes=None):
        self.batch[label,k].append((o,dim,np.broadcast_to(c,(3,)),yaw(ang) if axes is None else axes))
    def flush(self):
        for (name,k),batch in self.batch.items():
            o,d,c,a=map(np.asarray,zip(*batch));assert d.min()>0
            local=B*d[:,None,:];p=local@a+o[:,None,:]
            n=N@a
            uv=np.sum(local[:,:,None,:]*np.repeat(D[:,:2,:],4,axis=0)[None,:,:,:],axis=3)/SPAN[k]
            uv+=self.r.uniform(0,3,(len(c),1,2))
            col=c[:,None,:]*np.ones((1,24,1))
            v=np.concatenate([p,n,uv,col],axis=2).reshape(-1,11)
            f=F+24*np.arange(len(c))[:,None,None]
            self.add(name,k,(v,f.reshape(-1,3)))
        self.batch.clear()
    def items(self):
        self.flush()
        yield from super().items()
    def ball(self,label,o,radii,c=stone,n=14,k=FLAT):super().ball(label,k,o,radii,c,n=n)
    def profile(self,name,o,rz,c,k=FLAT,n=16,flute=0,offset=0):
        r,z=V(rz).T
        a,h=np.meshgrid(lin(0,2*pi,n)+offset,z)
        radius=r[:,None]*(1+flute*cos(16*a))
        self.grid(name,k,xyz(radius*cos(a),radius*sin(a),h)+o,a*r.max(),np.broadcast_to(np.arange(len(z))[:,None],a.shape)*.082,c)
    def bar(self,name,start,end,r,c,k=FLAT,n=8,r2=None):
        e=unit(V(end)-start)
        u=unit(np.cross(e,Y if abs(e[2])>.7 else Z))
        a,z=np.meshgrid(lin(0,2*pi,n),[0.,1.])
        p=V(start)+z[...,None]*(V(end)-start)
        radius=r if r2 is None else (r+(r2-r)*z)[...,None]
        p=p+(cos(a)[...,None]*u+sin(a)[...,None]*np.cross(e,u))*radius
        self.grid(name,k,p,a*r,z*np.linalg.norm(V(end)-start),c)
    def band(self,name,o,r,z,t,c,k=GOLD,n=12):
        self.profile(name,o,[(r*.96,z),(r,z+.08*t),(r,z+.92*t),(r*.96,z+t)],c,k,n)
    def row(self,name,anchor,along,num,spacing,ang=0):
        for i in range(num):self.at(name,V(anchor)+along*spacing*i,ang)
    def arch(self,label,o,dx,rad,thick,depth,c=stone,k=FLAT,n=13):
        dy=np.cross(Z,dx)
        for j in range(n):
            a=(j+.5)*pi/n;u=cos(a)*dx+sin(a)*Z
            self.brick(label,V(o)+u*(rad+thick*.5),[pi*(rad+thick*.46)/n,depth,thick],c*self.r.uniform(.84,1),k,
                   axes=V([np.cross(dy,u),dy,u]))
    def mat(self,kind=0):
        return [stone,marble,roof][kind]*self.r.uniform(.68,1.)
    def pave(self,o,w,d,label='Flagstones',edge=1.56):
        x,y,z=o;rx=round(w/(edge*1.429));ry=round(d/edge)
        for j in range(ry):
            l=-w/2
            for i in range(rx):
                r=-w/2+(i+1+self.r.uniform(-.22,.22))*w/rx if i<rx-1 else w/2
                self.brick(label,[x+(l+r)/2,y-d/2+(j+.5)*d/ry,z-.044+self.r.uniform(-.002,.002)],
                           [r-l-.011,d/ry-.011,.088],self.mat(),CUT)
                l=r
        self.brick(label,[x,y,z-.106],[w,d,.14],dark)
    def ashlar(self,name,p,u,w,h,depth=.21,kind=CUT):
        e=np.cross(u,Z);R=V([u,-e,Z]);c=self.mat(1)
        self.brick(name,V(p)-e*depth/2,[w-.012,depth,h-.011],c*.876,kind,axes=R)
        m=self.r.uniform(.069,.107)
        self.brick(name,V(p)+e*.0105,[w-m*2,.024,h-m*2],c,kind,axes=R)

def figure(s,name='Scale_170',c=V([.312,.143,.057]),small=False):
    n=7 if small else 12
    s.profile(name,[0,0,0],[(.17,.064),(.205,.165),(.139,.93),(.182,1.285),(.158,1.382),(.064,1.433)],c,CLOTH,n,.058)
    s.ball(name,[-.009,0,1.55],[.105,.106,.150],V([.294,.134,.069]),n=n)
    s.profile(name,[-.009,0,1.546],[(.111,.025),(.112,.083),(.082,.136),(.019,.154)],c*.6,FLAT,n)
    if small:
        s.band(name,[0,0,0],.155,.912,.083,c*.49,CLOTH,n)
        for a in [-1,1]:
            s.bar(name,[0,a*.123,1.32],[-.11,a*.193,.936],.078,c*.8,CLOTH,5,.061)
            s.ball(name,[-.127,a*.193,.891],[.053,.051,.087],cedar,n=5)
    if not small:
        s.band(name,[0,0,0],.156,.921,.071,cedar,WOOD,16)
        for a in [-1,1]:
            s.bar(name,[0,a*.123,1.338],[-.043,a*.211,1.111],.071,c*.91,CLOTH)
            s.bar(name,[-.043,a*.211,1.111],[-.221,a*.119,1.025],.061,c*.86,CLOTH)
            s.ball(name,[-.224,a*.113,1.013],[.057,.044,.041],cedar,n=8)
            s.ball(name,[-.027,a*.091,.052],[.127,.064,.052],dark,n=8)

def column(s,label,height=12.5,r=.70,rich=False):
    h=height
    if rich:
        c=marble
        s.brick(label,[0,0,.14],[2.88*r,2.88*r,.28],stone,CUT)
        s.profile(label,[0,0,0],[(r*1.41,.26),(r*1.41,.318),(r*1.29,.411),(r*1.22,.441),(r*1.12,.51),(r*1.21,.573),
                 (r*1.23,.632),(r*1.08,.71),(r,.793),(r*.974,h*.44),(r*.831,h-1.436),(r*.92,h-1.35),
                 (r*.921,h-1.275),(r*.868,h-1.211),(r*1.02,h-.681),(r*1.384,h-.29)],c,CUT,28)
        s.brick(label,[0,0,h-.149],[r*2.91,r*2.91,.30],c,CUT)
        for tier in range(2):
            for j in range(12):
                a=pi*(j+.5*tier)/6;u=V([cos(a),sin(a),0]);v=np.cross(Z,u)
                z=h-1.236+tier*.329;arm=r*(.877+.127*tier)
                w,t=np.meshgrid(lin(-1,1,4),lin(0,1,5))
                p=(arm+.201*t**3+.047*(1-abs(w)))[...,None]*u+v*(.133*w*(.97-t*t*.55))[...,None]
                p+=Z*(z+.57*t-.087*abs(w)-.06*t**4)[...,None]
                s.grid(label,CUT,p,w,t,marble*(.843+.14*t[...,None]))
        for j in range(4):
            v=V([cos(j*pi/2+.7854),sin(j*pi/2+.7854),0])
            s.ball(label,v*r*1.41+Z*(h-.406),[.19,.19,.146],stone,n=8)
    else:
        s.profile(label,[0,0,0],[(r*1.32,0),(r*1.31,.49),(r,.69),(r*.81,h-1.39),(r*1.4,h-.369),(r*1.4,h)],marble,FLAT,9)
        s.brick(label,[0,0,h-.14],[2.87*r,2.87*r,.28],stone)
