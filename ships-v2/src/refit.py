"""Second-pass shipwright operations. Original unaffected batches stay frozen."""
from builders import *
from math import sqrt

DARKWOOD=V([.166,.078,.032])
TOW=V([.66,.462,.226])
SAND=V([.745,.631,.433])
BLACK=V([.069,.045,.03])
HOUSES=[
 (-18.42,6.43,3.67,1.84,1,.042),
 (-11.31,6.88,5.88,1.95,3,.103),
 (-4.46,6.18,4.31,1.8,2,.065),
 (3.09,8.18,6.82,1.99,5,.028),
 (10.78,6.53,4.97,1.91,4,.084),
 (18.11,7.41,6.32,1.86,6,.121)]

def delete(m,*labels):
    for pair in list(m.parts):
        if pair[0] in labels:del m.parts[pair]

def frames(m):
    # Both edges and both faces follow waterlines, even at the turn of the bilge.
    delete(m,'frames')
    for side in (-1,1):
        for x in np.linspace(-.914,.912,int(m.L/.51)):
            du=.127/m.L
            rim=V([[-1,0],[1,0],[1,1],[-1,1],[-1,0]])
            u,t=np.meshgrid(x+du*rim[:,0],lin(.048,.982,24))
            p=m.point(u,t,side)
            depth=np.minimum(.134,.58*(abs(p[...,1])-.052))
            p[...,1]-=side*(.042+depth*rim[:,1])
            col=m.timber(.67)
            m.grid('frames',OAK,p,np.arange(5)*.131,t*(m.h+m.d),col)
            for ring in (p[0],p[-1]):
                m.grid('frames',OAK,ring[[0,1,3,2]].reshape(2,2,3),V([0,.14]),V([[0],[.12]]),col)

def sack(m,origin,h,rx,ry,label,detail=1):
    # Section samples include a flat sole, low belly, creased shoulder,
    # compressed tie, flared cut edge and a depressed return inside the neck.
    r=m.r
    a=r.uniform(0,2*pi)
    skew=r.uniform(-.082,.082,2)
    profile=V([[.021,0],[.64,.002],[.91,.046],[1,.145],[.988,.34],
      [.904,.566],[.747,.714],[.39,.784],[.196,.83],[.192,.882],
      [.308,.977],[.245,.972],[.14,.898],[.025,.838]])
    if detail==0:profile=profile[[0,2,3,5,6,8,9,10,11,13]]
    n=20 if detail else 12
    u,v=np.meshgrid(lin(0,2*pi,n),profile[:,1])
    folds=np.sin(7*u+a-.8*v)*.094+np.sin(11*u+2*v)*.078
    bulge=1+.038*np.cos(u*3+a)+.031*np.sin(2*u-.25*a+v*6.3)+folds*(.105+.83*v**4)
    radius=profile[:,0,None]*bulge
    z=h*(v+.02*np.sin(5*u+a)*v**4-.065*np.exp(-((v-.714)/.118)**2)*np.maximum(0,cos(u-a)))
    shift=np.stack([skew[0]*v*v,skew[1]*v*v,np.zeros_like(v)],2)
    p=xyz(rx*radius*cos(u),ry*radius*sin(u),z)+origin+shift
    c=SAND*r.uniform(.67,1.06)*[1,.99,r.uniform(.89,1.06)]
    dye=c*(.902+.088*np.sin(u*3+v*3+a)+.09*folds)[...,None]
    m.grid(label,FLAX,p,u*(rx+ry)*.5,v*h,dye)
    band=V(origin)+V([*skew,0])*.733+Z*(.848*h)
    t=lin(0,2*pi*(2.16 if detail else 1.1),31 if detail else 13)
    path=band+xyz(.213*rx*cos(t),.216*ry*sin(t),.0021*t-.009)
    m.string(label+'-tie',path,.0098,DARKWOOD,n=5)
    if detail:
        knot=path[-1]
        m.string(label+'-tie',V([knot,knot+[.032,.018,0],knot+[.074,.06,-.045],
            knot+[.12,.074,-.076]]),.0086,DARKWOOD,n=5)
        m.string(label+'-tie',V([knot,knot+[.034,.11,.04],knot+[-.025,.068,.067],knot]),.0087,TOW,n=5)
        m.string(label+'-seam',p[1:9,n//4*3]+V([0,-.0015,0]),.0038,c*.71,n=4)

def freight(m):
    delete(m,'grain-sacks')
    for row in range(7):
        for i in range(12):
            x=-10.51+i*.642+m.r.uniform(-.009,.009)
            y=(row-3)*.61+m.r.uniform(-.011,.011)
            sack(m,[x,y,m.deck-1.13],m.r.uniform(.659,.862),
                 m.r.uniform(.267,.287),m.r.uniform(.242,.268),'grain-sacks')

def crates(m):
    delete(m,'cases','bindings')
    for anchor in (-12.,.05,7.4,16):
        for row in range(2):
            for col in range(2):
                x=anchor-3.39+col*1.11+row*.104
                y=3.28+row*1.17
                w=m.r.uniform(.879,1.021);d=m.r.uniform(.745,.913)
                h=m.r.uniform(.601,.804);z=1.41
                for j in range(5):
                    for s in [-1,1]:
                        m.brick('cases',[x,y+s*(d-.04)/2,z+(j+.5)*h/5],[w,.04,h/5-.004],m.timber(.63),OAK)
                        m.brick('cases',[x+s*(w-.04)/2,y,z+(j+.5)*h/5],[.04,d-.082,h/5-.004],m.timber(.7),OAK)
                for j in range(5):
                    m.brick('cases',[x,y+d*((j+.5)/5-.5),z+h+.018],[w,d/5-.004,.034],m.timber(1),OAK)
                for s in [-1,1]:
                    u=x+s*w*.381
                    for t in [-1,1]:m.brick('bindings',[u,y+t*(d/2+.019),z+h*.5],[.086,.037,h],DARKWOOD,OAK)
                    m.brick('bindings',[u,y,z+h+.054],[.086,d+.076,.036],DARKWOOD,OAK)

def homes(m):
    delete(m,'sheds','roof','door','window')
    wall_tones=[(.76,.58,.402),(.723,.664,.55),(.66,.469,.315),(.87,.793,.642),(.743,.61,.52),(.715,.559,.37)]
    for i,(x,w,h,dh,count,damage) in enumerate(HOUSES):
        c=V(wall_tones[i])
        o=7.16+.23*sin(i*4.24);base=1.409
        dx=x+(-.216 if i%2 else .154)*w
        span=.947+.052*(i%4)
        # Front wall in three sections so there is actual depth at the door.
        for x0,x1,b in [(x-w/2,dx-span/2,0),(dx-span/2,dx+span/2,dh+.112),(dx+span/2,x+w/2,0)]:
            m.brick('sheds',[(x0+x1)/2,o+1.44,base+(h+b)/2],[x1-x0,2.88,h-b],c,CUT)
        for j in range(6):
            m.brick('door',[dx+span*((j+.5)/6-.5),o+.076,base+dh/2+.11],[span/6-.008,.14,dh-.008],m.timber(1.45),OAK)
        for z in (.365,dh-.162):
            m.brick('crosspiece',[dx,o-.021,base+z],[span,.058,.103],DARKWOOD,OAK)
        m.brick('sill',[dx,o-.049,base+.055],[span+.397,.599,.11],stone*.78,CUT)
        for s in (-1,1):
            m.brick('jamb',[dx+s*(span/2+.081),o-.057,base+.11+dh/2],[.16,.21,dh],c*.64,CUT)
        m.brick('lintel',[dx,o-.084,base+dh+.218],[span+.573,.243,.216],m.timber(1.2)*.59,OAK)
        m.ball('door-grip',[dx+span*.35,o-.044,base+.942],[.055,.042,.058],DARKWOOD,8)
        for j in range(count):
            xx=x+(j+.5-count*.5)*min(1.68,(w-.48)/count)
            if count==1:xx=x-1.55
            ww=.367+.189*(1+.72*sin(j+i*2))
            wh=.56+.179*(1+cos(j*.937+i))
            z=base+h-.93-.166*(j%2)
            m.brick('window',[xx,o-.033,z],[ww,.069,wh],void)
            for a in (-1,1):
                m.brick('window-frame',[xx,o-.098,z+a*(wh+.105)/2],[ww+.26,.231,.105],c*.72,CUT)
                m.brick('window-frame',[xx+a*(ww+.083)/2,o-.071,z],[.088,.154,wh],DARKWOOD,OAK)
            if (i+j)%3:
                for d in [-1,0,1]:
                    m.brick('slats',[xx+ww*d*.26,o-.11,z],[.034,.046,wh],DARKWOOD,OAK)
        for j in range(round(w/.54)):
            p=x-w/2+(j+.5)*w/round(w/.54)
            m.bar('roof-beam',[p,o-.29,base+h-.087],[p,o+.54,base+h-.087],.094,DARKWOOD,OAK,n=8)
        m.brick('roof',[x,o+1.43,base+h+.107],[w+.29,3.363,.204],c*.777,CUT)
        for b in (-1,1):
            m.brick('parapet',[x,o+1.43+b*1.489,base+h+.339],[w,.23,.26+.21*(i%3)],c,CUT)
        if i in (0,3,5):
            m.brick('roof-room',[x+w*.148,o+1.68,base+h+.873],[w*.486,2.15,1.36],c*.872,CUT)
            m.brick('roof-cap',[x+w*.148,o+1.68,base+h+1.61],[w*.486+.24,2.38,.152],DARKWOOD,OAK)
        # Short exposed masonry patches, nonuniform chipped corners.
        for j in range(round(damage*184)):
            xx=x+m.r.uniform(-.458,.458)*w
            if abs(xx-dx)<span*.5+.35:xx=x+(-1 if dx>x else 1)*w*.39
            z=base+m.r.uniform(.184,1.201)
            m.solid('patch-'+str(i),CUT,[xx,o-.012,z],[m.r.uniform(.18,.56),.073,m.r.uniform(.13,.25)],rough=damage,n=2,c=c*m.r.uniform(.52,.86))
        if i in (2,4):
            u,v=np.meshgrid(lin(-1,1,19),lin(0,1,8))
            m.grid('door-shade',FLAX,xyz(dx+u*1.15,o-1.073*v,base+dh+.331-v*.29-.17*(1-u*u)+.023*cos(21*u)),u,v,[.38,.166,.065] if i==2 else [.27,.347,.336])
            for s in (-1,1):m.bar('door-braces',[dx+s*1.143,o-.02,base+dh-.051],[dx+s*1.143,o-1.072,base+dh+.018],.034,DARKWOOD,OAK)

def revise(m):
    m.r=np.random.default_rng(920+['trader','grain','quay','box'].index(m.key))
    if m.key in ('trader','grain'):
        frames(m)
        if m.key=='grain':freight(m)
    elif m.key=='quay':
        homes(m);crates(m)
        for mark in m.people:
            if mark['place']=='paving' and mark['xyz_m'][0]==4.75:
                mark['xyz_m'][:2]=[3.33,2.94]
    elif m.key=='box':
        ark(m)
    m.flush()

def ark(m):
    # Preserve the existing deck openings. Bring the high truss within the new roof.
    delete(m,'open-side','far-side','ends','cover','bins')
    for label in ('joists','uprights'):
        for v,f in m.parts[label,OAK]:
            top=v[:,2]>7.7
            if label=='joists':
                v[top,2]-=1.387
                v[top,1]*=.942
            else:
                v[top,2]=8.136-.134*abs(v[top,1])
    for s in (-1,1):
        # Ridge parallel to the long dimension. The lips extend beyond the walls.
        for x in np.linspace(-67.03,67.03,197):
            m.beam('roof-boards',[x,s*11.166,6.806],[x,0,8.243],.682,.163,m.timber(.9)*.96)
        m.brick('eave',[0,s*11.155,6.67],[134.89,.19,.254],DARKWOOD,OAK)
        for x in np.linspace(-66.7,66.7,47):
            m.beam('tie',[x,s*11.136,6.654],[x,s*.09,8.074],.16,.171)
        # Tapered end wall and rake.
        for i in range(25):
            y=(i-12)*.864
            z=8.157-abs(y)*.129
            m.brick('gable',[s*66.914,y,(6.072+z)*.5],[.186,.859,z-6.072],m.timber(.97)*.68,OAK)
        for t in [-1,1]:
            m.beam('rake',[s*67.33,.001*t,8.238],[s*67.33,t*11.192,6.707],.24,.25,DARKWOOD)
        for j in range(25):
            z=-5.1+(j+.5)*11.17/25
            tint=m.r.uniform(.32,.53) if z>.1 else .24
            for k in range(4):
                m.brick('ends',[s*66.912,(k-1.5)*5.349,z],[.198,5.344,.439],m.timber(.9)*tint,TAR)
        for y in np.linspace(-10.73,10.73,9):
            top=8.1-.13*abs(y)
            m.brick('stems',[s*67.099,y,(top-5.1)*.5],[.193,.283,top+5.1],DARKWOOD,OAK)
        for z in (.006,3.88,6.082):
            m.brick('end-wales',[67.251*s,0,z],[.14,21.98,.187],BLACK,TAR)
        # Flush dark planking on each long side. Recess the door.
        for bottom,top,n in [(-5.1,.86,14),(.86,5.22,11),(5.22,6.03,2)]:
            dz=(top-bottom)/n
            for j in range(n):
                z=bottom+(j+.5)*dz
                spans=[(-66.96,15.67),(21.33,66.96)] if s<0 and bottom==.86 else [(-66.96,66.96)]
                for a,b in spans:
                    cuts=np.linspace(a,b,round((b-a)/6.2)+1)
                    cuts[1:-1]+=m.r.uniform(-1.54,1.54,len(cuts)-2)
                    for x1,x2 in zip(cuts[:-1],cuts[1:]):
                        m.brick('tarred-side',[(x1+x2)*.5,s*10.817,z],[x2-x1-.009,.234,dz-.006],
                                m.timber(1.25)*(.26 if z<.2 else .483)*[.765,.901,1.18],TAR)
        for x in np.linspace(-66.5,66.5,39):
            if s<0 and 15.2<x<21.8:continue
            m.brick('fender',[x,s*10.99,.445],[.238,.096,11.09],m.timber(1.61)*.634,TAR)
            for z in (-3.,-1.27,.42,1.94,3.63,5.38):
                m.brick('peg-head',[x,s*11.056,z],[.106,.057,.11],BLACK)
        for z in (.082,4.035,5.926,6.568):
            spans=[(-67.18,15.39),(21.61,67.18)] if s<0 and .85<z<5.3 else [(-67.18,67.18)]
            for x1,x2 in spans:
                m.brick('wale',[(x1+x2)*.5,s*11.099,z],[x2-x1,.147,.30 if z==4.035 else .208 if z<6 else .176],DARKWOOD,OAK)
        for x in np.linspace(-66.86,66.86,102):
            m.brick('light-post',[x,s*10.88,6.255],[.123,.306,.61],m.timber(.83),OAK)
        for z in (5.969,6.541):
            m.brick('window-edge',[0,s*10.864,z],[133.94,.302,.122],DARKWOOD,OAK)
    m.brick('ridge',[0,0,8.305],[135,.468,.19],DARKWOOD,OAK)
    for s in (-1,1):
        x=18.5+s*1.418
        for i in range(8):
            m.brick('gate',[x+(i-3.5)*.35,-10.643,3.04],[.341,.151,4.35],m.timber(1),OAK)
        m.brick('gate-jamb',[18.5+s*2.907,-10.995,3.034],[.266,.345,4.523],cedar,OAK)
        for z in (1.176,4.895):
            m.brick('gate-rail',[x,-10.798,z],[2.76,.141,.257],DARKWOOD,OAK)
        m.beam('gate-brace',[x-s*1.26,-10.783,1.309],[x+s*1.26,-10.783,4.762],.135,.192,cedar)
    m.brick('gate-lintel',[18.5,-10.979,5.369],[6.52,.468,.274],cedar,OAK)
    for j in range(14):
        m.brick('gangplank',[18.5+(j-6.5)*.235,-11.055,2.966],[.231,.181,4.212],m.timber(.79),OAK)
    for j in range(14):
        m.brick('gangplank',[18.5,-10.936,.968+j*.308],[3.268,.067,.094],DARKWOOD,OAK)
    m.bar('hinge',[16.65,-11.055,.86],[20.35,-11.055,.86],.116,BLACK,TAR,16)
    stow(m)


def stow(m):
    for j,z in enumerate((-4.87,-.37,4.13)):
        for i,x in enumerate(np.linspace(-64,64,22)):
            if -7<x<7:continue
            for s in [-1,1]:
                for k in range(5):
                    m.brick('bins',[x,s*6.51,z+.164+.294*k],[.148,7.99,.263],m.timber(1),OAK)
                m.brick('stall-post',[x,s*2.586,z+.849],[.209,.203,1.698],DARKWOOD,OAK)
                if i==21:continue
                for k in (0,1,2):
                    m.brick('rails',[x+2.08,s*2.53,z+.317+k*.449],[4.11,.122,.139],m.timber(.88),OAK)
                m.brick('stall-post',[x+4.115,s*2.532,z+.715],[.201,.177,1.43],DARKWOOD,OAK)
            if i in (21,12) or abs(x)<19:continue
            s=(-1)**(i+j)
            m.jar([x+.602,2.02*s,z],1.026)
            m.jar([x+1.221,2.04*s,z],.788)
            for k in range(3):
                sack(m,[x+2.038+k*.667,s*2.087,z],m.r.uniform(.71,.88),.285,.282,'feed',0)
            # Loose straw picked out along the top, two cords bind each sheaf.
            for k in range(2):
                p=V([x+.762+k*1.24,-2.006*s,z+.295])
                m.bar('sheaf',p-.52*X,p+.539*X,.289,TOW,FLAX,12,.317)
                for t in (-1,1):
                    a=lin(0,2*pi,13)
                    m.string('straw-cord',p+xyz(.28*t,.314*sin(a),.311*cos(a)),.022,DARKWOOD,n=5)
                    m.ball('straw-end',p+.518*t*X,[.099,.302,.292],TOW*.81,8,FLAX)
                for u in range(18):
                    a=m.r.uniform(-1.7,1.7)
                    q=p+V([0,.284*sin(a),.296*cos(a)])
                    m.bar('straw',q-X*m.r.uniform(.45,.62)+Z*m.r.uniform(0,.123),
                       q+X*m.r.uniform(.39,.626)+Z*m.r.uniform(0,.104),
                       m.r.uniform(.008,.017),TOW*m.r.uniform(.714,1.33),FLAT,4)
            if i%3==0:
                h=3.83 if j!=2 else 2.818
                a=V([x+3.53,-1.89*s,z+.014])
                b=a+V([.7,0,h])
                for t in [-1,1]:
                    m.beam('ladder',a+.348*t*Y,b+.348*t*Y,.102,.106,m.timber(.4))
                for k in np.arange(.3,h,.33):
                    mid=a+(b-a)*(k/h)
                    m.bar('rungs',mid-.382*Y,mid+.382*Y,.043,DARKWOOD,OAK)
