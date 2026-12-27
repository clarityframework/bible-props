"""Shared walls and furniture. Common coordinates in metres, Z up."""
import time
from mesh import *
ivory=(.87,.806,.694)
blue=(.157,.278,.303)
umber=(.29,.159,.103)
olive=(.319,.368,.235)
grey=(.438,.437,.421)
ink=(.043,.046,.043)
iron=(.51,.528,.509)
brass=(.65,.391,.14)
anchors=[]
def mark(room,name,x,y,angle,z=0,kind='stand'):
    anchors.append(dict(room=room,part=name,kind=kind,point_m=[x,y,z],forward=[round(sin(angle),6),round(-cos(angle),6),0]))

def box(name,p,size,col,mat='Enamel',b=.004,rot=0,w=.24,d=1):
    block(name,mat,p,size,col,rot,b,w,d)
def ring(name,mat,center,r,tint,thick=.004,rot=0):
    matx=spin(rot) if np.isscalar(rot) else rot
    tube(name,mat,[matx@[cos(a)*r,sin(a)*r,0]+V(center) for a in np.linspace(0,2*pi,49)],thick,tint,8)
def axis(a):
    return V([[1.,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]])
def roll(a):
    return V([[cos(a),0,sin(a)],[0,1,0],[-sin(a),0,cos(a)]])
def fabric(id,p,mat,tint,density=1,edge=0,stripe=None):
    m,n=p.shape[:2]
    u=np.zeros((m,n,2))
    u[:,1:,0]=np.cumsum(np.linalg.norm(np.diff(p,axis=1),axis=2),axis=1)
    u[1:,:,1]=np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=2),axis=0)
    c=np.ones((m,n,3))*tint
    if stripe:
        k,col=stripe
        c[k]=col
    add(id,mat,p,grid(m,n),u*density,c.reshape(-1,3))
    if edge:
        for line in (p[0],p[-1],p[:,0],p[:,-1]):
            tube(id,mat,line,edge,V(tint)*.795,6)
def rounded(name,mat,p,dims,tint,rot=0,ex=.36,dimple=0):
    # Seamed cushion with slight asymmetric compression.
    t,a=np.meshgrid(np.linspace(-pi,pi,61),np.linspace(-pi/2+.0000001,pi/2-.0000001,33))
    def sp(y):
        return np.sign(y)*np.abs(y)**ex
    x,y,z=sp(np.cos(a))*sp(np.cos(t)),sp(np.cos(a))*sp(np.sin(t)),sp(np.sin(a))
    z-=dimple*np.exp(-((x+.08)**2+(y-.17)**2)*3.6)*(z>0)
    z+=.051*np.sin(x*21+y*6)*np.sin(x*9-y*3)+.023*np.sin(y*31-x*8)
    pts=np.stack([x,y,z],2)*V(dims)/2
    m=spin(rot) if np.isscalar(rot) else rot
    pts=pts@m.T+p
    fabric(name,pts,mat,tint)
    tube(name,mat,pts[16],.0029,V(tint)*.79,6)
    # Close both polar rings of the soft box. A small angular gap can still
    # leave a wide hole when a fractional exponent produces a nearly flat top.
    state=rng.bit_generator.state
    for row,side in [(0,-1),(-1,1)]:
        rim=pts[row,:-1]
        center=np.mean(rim,axis=0)
        cap=np.vstack((rim,center))
        count=len(rim)
        tri=V([[count,i,(i+1)%count] for i in range(count)])[:,::side]
        add(name,mat,cap,tri,((cap-center)@m)[:,:2],tint,n=side*m[:,2])
    rng.bit_generator.state=state

def planked(name,a,b,l,h,tile=False):
    box(name,((a+b)/2,(l+h)/2,-.081),(b-a,h-l,.118),.18,'Earth')
    w=.428 if tile else .161
    for i,x in enumerate(np.arange(a,b-.0001,w)):
        dx=min(w,b-x)
        cuts=np.arange(l,h+.49,.426) if tile else np.r_[l,np.arange(l+R(.51,1.6),h-.13,1.62),h]
        for j,y in enumerate(cuts[:-1]):
            d=min(cuts[j+1],h)-y
            if d<.01:
                continue
            c=V([.738,.781,.749])*R(.83,1.05) if tile else V([.71,.684,.662])*R(.65,1.05)
            box(name,(x+dx/2,y+d/2,-.018),(d-.002,dx-.002,.036),c,'Earth' if tile else 'Oak',.0026,pi/2,.72,2)
def wall(id,a,b,u,side=False,z0=-.01,z1=2.64,tint=ivory,base=True,thick=.154):
    def pos(q,z):
        return (u,q,z) if side else (q,u,z)
    angle=pi/2 if side else 0
    c=(a+b)/2
    box(id,pos(c,(z0+z1)/2),(b-a,thick,z1-z0),tint,'Wall',.003,angle,.13)
    if z0<.04 and base:
        box(id,pos(c,.053),(b-a,thick+.044,.106),V(tint)*.715,'White',.003,angle,.48)
        box(id,pos(c,.011),(b-a,thick+.058,.021),.37,'Oak',.002,angle)
def partition(id,x,y0,y1):
    for l,r in [(-2.68,y0),(y1,2.39)]:
        wall(id,l,r,x,True)
    wall(id,y0,y1,x,True,2.065)
    for y in [y0,y1]:
        box(id,(x,y,1.042),(.234,.075,2.084),ivory,'White',.006)
    box(id,(x,(y0+y1)*.5,2.076),(.232,y1-y0+.098,.078),ivory,'White')
    box(id,(x,(y0+y1)*.5,.01),(.15,y1-y0,.021),.66,'Oak',.006,pi/2)
def window(id,x,a,b,side,lo,hi,frost=False):
    angle=pi/2 if side else 0
    def loc(y,z,v=0):
        return (x-v,y,z) if side else (y,x+v,z)
    mid=(a+b)/2
    tone=(.712,.705,.641)
    for k in [a,b,mid]:
        box(id,loc(k,(hi+lo)/2),(.069,.171,hi-lo+.044),tone,'White',.004,angle)
        for s in [-1,1]:
            box(id,loc(k+s*.033,(hi+lo)/2),(.012,.058,hi-lo),grey,'Enamel',.001,angle)
    for z in [lo,hi]:
        box(id,loc(mid,z),(b-a+.144,.214,.061),tone,'White',.005,angle)
    box(id,loc(mid,lo-.053,-.038),(b-a+.27,.29,.058),.94,'Oak',.006,angle,.86)
    if frost:
        for j,k in [(a,mid),(mid,b)]:
            # A continuous surface with denser, blue-grey frost at the edges.
            u,v=np.meshgrid(np.linspace(j,k,65),np.linspace(lo,hi,87))
            distance=np.minimum.reduce([u-j,k-u,v-lo,hi-v])
            flecks=.012*np.sin(v*54+u*71)+.018*np.sin(v*11+u*15)+.049*np.sin(u*8.1)
            feature=np.clip(1.02-4.67*(distance+flecks),0,1)
            c=V([.875,.936,.97])*(.72+.28*feature[:,:,None])
            p=np.stack([u,np.zeros_like(u)+x,v],2)
            fabric(id,p,'Pane',c,1.08)
def rooms():
    l,r=-2.68,2.39
    west=-4.78
    for a,b,room in [(-4.78,-1.,'Bed'),(-1.,1.467,'Hall'),(1.467,4.714,'Kitchen')]:
        planked(room+'Floor',a,b,l,r,room=='Kitchen')
        box(room+'Ceiling',((a+b)/2,(l+r)/2,2.71),(b-a+.002,r-l+.15,.146),.935,'Wall')
    partition('WestPartition',-1.,-.487,.61)
    partition('EastPartition',1.467,.112,1.214)
    wall('BedWall',-4.84,-1.,r)
    wall('BedWall',-4.84,-1.,l)
    wall('BedWall',l,-1.89,west,True)
    wall('BedWall',2.045,r,west,True)
    wall('BedWall',-1.89,2.045,west,True,z1=.378)
    wall('BedWall',-1.89,2.045,west,True,z0=2.281)
    window('WestWindow',west,-1.89,2.045,True,.378,2.281)
    wall('HallWall',-1.,1.467,r)
    wall('HallWall',-1.,-.447,l)
    wall('HallWall',.632,1.467,l)
    wall('HallWall',-.447,.632,l,z0=2.109)
    wall('KitchenWall',1.467,2.14,r)
    wall('KitchenWall',4.046,4.77,r)
    wall('KitchenWall',2.14,4.046,r,z1=1.084)
    wall('KitchenWall',2.14,4.046,r,z0=2.293)
    window('FrostWindow',r,2.14,4.046,False,1.084,2.293,True)
    wall('KitchenWall',l,r,4.714,True)
    wall('KitchenWall',1.467,4.77,l)
    for name,x,y in [('Bed',-1.615,-.63),('Bed',-3.218,-.974),('Hall',.093,-1.774),
                     ('Hall',.113,.828),('Kitchen',2.82,1.181),('Kitchen',3.544,-.54)]:
        rug=name=='Hall' and y<0
        mark(name,'Rug' if rug else name+'Floor',x,y,pi if name!='Hall' else 0,.014 if rug else 0)

def glass(id,x,y,z,r=.037,h=.117):
    lathe(id,'Glass',(x,y,z),[(.001,0),(.84*r,0),(.88*r,.009),(r,h),(.912*r,h),(.77*r,.013),(.001,.013)],(.51,.628,.652),44)
    ring(id,'Steel',(x,y,z+h),r*.97,(.659,.729,.793),.00125)
    ring(id,'Steel',(x,y,z+.007),r*.86,.62,.0021)
    lathe(id,'Glass',(x,y,z+h*.44),[(r*.881,0),(.001,0)],(.314,.461,.511))
    ring(id,'Glass',(x,y,z+h*.44),r*.86,iron,.0014)
def shoe(id,p,angle,col=ink):
    def loc(a,b,c):
        return spin(angle)@[a,b,c]+p
    lathe(id,'Ink',p,[(.001,0),(.052,.001),(.054,.006),(.056,.024),(.056,.028),(.001,.031)],.13,30,spin(angle),.023,stretch=(1.,2.46))
    lathe(id,'Knit',p,[(.052,.026),(.052,.047),(.046,.067),(.037,.078),(.005,.087)],col,30,spin(angle),.031,stretch=(1.,2.52))
    lathe(id,'Coat',loc(0,.046,.036),[(.049,0),(.049,.038),(.046,.068),(.041,.074),(.034,.071),(.031,.024),(.001,.015)],col,30,spin(angle),.013,stretch=(1.,1.48))
    for s in [-1,1]:
        tube(id,'Cotton',[loc(s*.023*(-1)**i,-.046+i*.013,.079+.003*i) for i in range(5)],.002,grey,6)
def aperture(id,x,y,z,r,col,ang=0):
    pole(id,'Steel',[x,y,z],[x,y-.037,z],r*.31,iron)
    pole(id,'Oak',[x,y-.031,z],[x,y-.054,z],r,col,16)
def handwear(id,p,rot):
    # Low contrast rubbed-through spots around the places touched most.
    m=spin(rot)
    for i in range(9):
        x,z=R(-.116,.116),R(-.132,.139)
        u,v=np.meshgrid(np.linspace(-1,1,11),np.linspace(-1,1,18))
        f=np.clip(1.32-u*u*1.3-v*v+R(-.15,.15,u.shape),0,1)
        pts=np.stack([x+u*R(.012,.034),-.0003*(i+1)+0*u,z+v*R(.043,.131)],2)@m.T+p
        c=(1-f[:,:,None]*R(.065,.212))*ivory
        fabric(id,pts,'Wall',c)
