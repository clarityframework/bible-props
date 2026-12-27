"""Rebuild the three independent sets from metric construction parameters."""
from form import *
import sys,os

R=.75
CX=.1505
CY=-1.36
CZ=.65
DOOR=.315
SILL=1.30
FRONT=-.52
ARCH=-1.84
RAD=1.025
SLAB=.375
LAMP=V([-2.64,.213,.464])
def door(s,x,inside):
    # One cut-out surface, with shared coordinates all the way around the opening.
    a,b,lo,hi=(-1.92,.475,-.21,1.76) if inside else (-2.50,1.68,-.12,2.14)
    def knots(ks):
        return np.unique(np.concatenate([lin(l,h,ceil((h-l)/.031)) for l,h in zip(ks,ks[1:])]))
    y=knots([a,-DOOR,DOOR,b]);z=knots([lo,0,SILL,hi])
    y,z=np.meshgrid(y,z)
    d=np.maximum(abs(y)-DOOR,abs(z-.65)-.65)
    e=np.clip(d/.115,0,1)
    w=np.maximum(abs(y)-.47,abs(z-.65)-.79)
    rng=s.r
    def sculpt():
        cuts=np.maximum(0,1.-abs(w)*65)
        relief=(.004*sin(15*y+2*z)+.003*cos(z*44+y)+rng.normal(0,.002,y.shape))
        if inside:return x+relief*1.7*e
        face=(relief-.005)*e-.011*cuts
        face-=(.019+.04*rng.random(y.shape)**4)*np.maximum(0,1-(hi-z)*13)
        return x+np.minimum(0,face)
    u=sculpt()
    chip=rng.random(y.shape)**4*.026
    bevel=(1-np.clip(abs(d)*30,0,1))*(chip+.006)
    u+=bevel*(1 if inside else -1)
    p=xyz(u,y,z)
    tone=.98-.30*np.exp(-np.abs(w)*65)-.27*np.exp(-abs(z)*4)+.05*sin(y*5+z*8)
    if not inside:
        runoff=.5+.21*sin(y*17)+.16*sin(y*73)+.12*sin(y*199+z)
        tone-=(.13+.315*runoff)*np.exp(-abs(hi-z)*2.45)
        tone-=.08*np.clip((z-1.2)*runoff*3-1.,0,1)
    v,f=surface(p,xyz(y,z)/1.7,tone[...,None])
    f=f[d.ravel()[f].min(1)>-1.e-6]
    if inside:
        v[:,3:6]*=-1;f=f[:,::-1]
    used,ix=np.unique(f.ravel(),return_inverse=True)
    s.add('Inner jamb' if inside else 'Scarp',0,(v[used],ix.reshape(-1,3)))
def wheel(s):
    # Parallel faces, slightly eased rim. The axle is the local X axis.
    for sign in [-1,1]:
        a,t=np.meshgrid(lin(0,2*pi,176),lin(.0000005,.727,36))
        y=t*cos(a);z=t*sin(a)
        x=sign*(.149+(.001*cos(13*y)*sin(25*z)+.001*sin(32*y+5*z))*(1-t/.73))
        if sign<0:x=-.15+0*y
        tone=(.763+.089*cos(7*y+3*z)-.145*np.exp(-abs(t-.719)*52))
        v,f=surface(xyz(x,y,z),xyz(y,z)/1.7+.3,tone[...,None]*[1,.988,.951])
        if sign==1:f=f[:,::-1];v[:,3:6]*=-1
        s.add('Wheel',0,(v,f))
    a,x=np.meshgrid(lin(0,2*pi,176),[-.15,-.143,-.13,-.105,-.05,0.,.09,.125,.145,.149])
    r=np.interp(x,[-.15,-.142,-.13,.125,.145,.149],[.727,.743,.75,.75,.74,.727])
    r-=.0018*(.8+.5*cos(38*a)+.3*cos(119*a))*(abs(x)<.149)
    r-=.012*np.maximum(0,cos(15*a+.7)+sin(47*a)-1.36)*np.exp(-(.147-abs(x))*40)*(abs(x)<.149)
    r[x==0]=R
    s.grid('Wheel',0,xyz(x,r*cos(a),r*sin(a)),a*.75,x,.76)
    s.at('Wheel',(CX,CY,CZ))
def exterior():
    s=Scene(132)
    door(s,0,False);wheel(s)
    for y in [-DOOR,DOOR]:
        s.plane('Reveal',0,(FRONT-.044,y,-.003),(.564,0,0),(0,0,1.309),.021,.003,.88)
    for z in [0,SILL]:
        s.plane('Reveal',0,(FRONT-.044,-DOOR-.007,z),(.564,0,0),(0,2*DOOR+.014,0),.018,.003,.93)
    # The header and rebate are cut from the cliff, not masonry.
    s.plane('Channel',0,(-.008,-2.29,-.1),(.40,0,0),(0,3.24,0),.029,.001,.56)
    s.plane('Channel',0,(.353,.96,-.11),(0,-3.28,0),(0,0,.127),.029,.003,.68)
    for y in [-2.29,.95]:
        s.plane('Channel',0,(-.023,y,-.12),(.414,0,0),(0,0,.162),.029,.004,.65)
    s.plane('Apron',0,(.353,-2.46,.007),(1.6,0,0),(0,3.82,0),.035,.011,.69,.005)
    s.plane('Lip',0,(1.942,-2.47,-.18),(0,3.84,0),(0,0,.191),.023,.006,.68)
    for y in [-2.444,1.349]:
        s.plane('Lip',0,(.334,y,-.18),(1.616,0,0),(0,0,.19),.033,.008,.74)
    for y,w in [(-2.54,.249),(.955,.795)]:
        s.plane('Apron',0,(-.005,y,.014),(.48,0,0),(0,w,0),.027,.015,.87)
    # Spalled kerbs on both sides of the guide slot.
    for y,d in [(-1.142,1.53),(.7,.59)]:
        s.solid('Runner',0,(.417,y,.046),(.139,d,.103),0,.72,.14,.032,6)
    crag(s)
    garden(s)
    return s

def room():
    s=Scene(9917);door(s,FRONT,True)
    s.plane('West',0,(-3.23,-1.95,-.205),(0,3.41,0),(0,0,2.03),.034,.022,.82)
    s.plane('South',0,(-3.28,-1.89,-.21),(2.81,0,0),(0,0,2.01),.033,.016,.84)
    s.plane('Floor',0,(-3.29,-1.98,-.18),(2.79,0,0),(0,2.52,0),.031,.009,.706)
    s.plane('Ceiling',0,(-3.27,-1.93,1.729),(2.81,0,0),(0,3.3,0),.033,.017,.74)
    s.plane('Step',0,(FRONT-.011,-.349,-.204),(0,.699,0),(0,0,.21),.015,.006,.76)
    for x,L in [(-3.26,.395),(-.815,.345)]:
        s.plane('Spandrel',0,(x,.453,-.21),(L,0,0),(0,0,1.99),.021,.009,.88)
    a,h=np.meshgrid(lin(0,pi,130),lin(0,1,60))
    # Carry the arch into a rectangle, avoiding pole singularities.
    x=ARCH+RAD*(cos(a)*(1-h)+h*(1-2*a/pi)*1.027)
    z=SLAB+(1-h)*RAD*sin(a)+h*(1.78-SLAB)
    y=.453+s.r.normal(0,.002,a.shape)+.009*sin(24*x+z*2)
    s.grid('Spandrel',0,xyz(x,y,z),-x,z,.89)
    a,y=np.meshgrid(lin(0,pi,133),lin(.437,1.153,40))
    rad=RAD+.004*cos(y*30+3*a)+.008*cos(a*17)+s.r.normal(0,.002,a.shape)
    s.grid('Arcosolium',0,xyz(ARCH+rad*cos(a),y,SLAB+rad*sin(a)),a*RAD,y,.81)
    s.plane('Recess',0,(-2.91,1.118,.34),(2.155,0,0),(0,0,1.13),.026,.015,.77)
    for x in [-2.862,-.818]:
        s.plane('Bench',0,(x,.086,-.21),(0,.39,0),(0,0,.585),.017,.006,.8)
    s.plane('Bench',0,(-2.868,.101,-.21),(2.058,0,0),(0,0,.584),.02,.014,.86,.004)
    s.plane('Bench',0,(-2.875,.085,SLAB),(2.073,0,0),(0,1.065,0),.014,.004,.98,.007)
    # Solid leading edge below the threshold.
    s.plane('Sill',0,(FRONT-.018,-.353,-.20),(0,.707,0),(0,0,.207),.014,.002,.69)
    s.plane('Sill',0,(FRONT-.02,-.35,.006),(.046,0,0),(0,.70,0),.012,.002,.74)
    linen(s);lamp(s)
    return s

def linen(s):
    r=s.r
    u,v=np.meshgrid(lin(0,1,272),lin(0,1,145))
    def folds(u,v):
        q=v*27+1.7*sin(7*u)+.9*sin(13*u+3*v)
        f=.008*sin(q*2.3-3*u)+.012*cos(q+.4*sin(10*v))+ .006*cos(13*u-8*v)
        f+=.028*np.exp(-3*(sin(26*u+6*v+2*sin(10*u))*1.5)**2)*(.55+.45*sin(q*.5))
        return f+.002*sin(83*u+122*v)+.0015*cos(134*v-34*u)
    # The selvage curls over a rounded turn. A strip is woven in at each end.
    x=-2.51+1.578*u+.022*sin(11*v-4*u)+.007*sin(v*32)
    d=-.16+.937*v+.044*sin(13*u)+.025*sin(20*u)
    f=folds(u,v)
    y=.071+np.maximum(d,0)+.012*np.exp(-abs(d)*32)
    y-=np.clip((-d+.02)*15,0,1)*(.037+f+.034*sin(52*u+1.1*sin(12*u)+v*2))
    z=SLAB+.042+np.minimum(d,0)+f*np.clip(1+d*9,0,1)
    z+=.027*np.exp(-((u-.84-.039*sin(v*12))/.033)**2)*(.7+.3*sin(v*16))
    z+=.012*np.exp(-abs(v-.984)*98)+.004*np.exp(-abs(v-.02)*120)
    tone=1.-.18*(np.minimum(abs(u-.022),abs(u-.978))<.003)-.11*(abs(v-.029)<.005)
    s.grid('Linen',3,xyz(x,y,z),u*1.58,v*.94,tone[...,None])
    # A narrow, folded head cloth lying across the larger one.
    u,v=np.meshgrid(lin(0,1,94),lin(0,1,96))
    for j in range(3):
        x=-2.48+.319*u+.014*sin(8*v)+.013*j+.016*sin(u*7+v*4)
        y=.246+.44*v+.03*u+.025*sin(u*4)+j*.008
        z=.433+.009*j+.023*sin(pi*u)+.005*cos(18*v+u*3)+.004*sin(19*u+9*v)+.006*cos(5*pi*u+2*v)
        z-=.032*np.exp(-np.minimum(u,1-u)*20)
        s.grid('Linen',3,xyz(x,y,z),u*.319,v*.44,[.94,.92,.88])
def lamp(s):
    base=LAMP+V([0,.032,-.084])
    a,r=np.meshgrid(lin(0,2*pi,48),[.021,.039,.056,.058,.053,.041,.038,.035,.031,.026])
    z=V([0,.006,.023,.037,.048,.054,.058,.055,.042,.028])[:,None]
    lip=np.maximum(0,-sin(a))**12
    p=xyz(r*cos(a),r*(sin(a)-.79*lip),z+.008*lip)
    s.grid('Lamp',4,p+base,a,r,[.39,.136,.051])
    s.ball('Oil',4,base+V([0,-.021,.033]),[.038,.061,.006],[.061,.024,.009])
    s.ball('Wick',4,base+V([0,-.061,.056]),[.004,.023,.006],[.034,.019,.009])
    a,t=np.meshgrid(lin(0,2*pi,18),lin(.00001,.99999,12))
    r=.0107*sin(t*pi)**.49*(1-.72*t)
    s.grid('Flame',6,xyz(cos(a)*r,sin(a)*r-.074+.01*t**3,.055+.044*t)+base,a,t,[1,.44,.065])

def crag(s):
    r=s.r
    # A scar where the foot of the bluff was squared back.
    for ya,yb in [(-8.7,-2.46),(1.629,8.7)]:
        y,z=np.meshgrid(lin(ya,yb,137),lin(-.21,2.19,59))
        setback=np.minimum(abs(y-(-2.46 if yb<0 else 1.629)),1)
        profile=.36+.13*sin(y*3)+.07*cos(y*6-z)+.08*sin(z*8-2*y)+.034*cos(22*z+3*y)
        x=.08+setback**.37*profile+.20*np.tanh((abs(y)-3.36)*4)+.41
        x+=.04*sin(13*y+7*z)+r.normal(0,.016,x.shape)
        for h in [.27,.82,1.19,1.84]:
            x-=.095*np.exp(-abs(z-h+.052*sin(y*3)-y*.031)*29)
        p=xyz(x,y,z)
        s.grid('Outcrop',1,p,y,z,(.87+.086*cos(10*z+4*y)-.2*np.exp(-abs(z)*4))[...,None])
        edge=p[:,-1 if yb<0 else 0]
        t=lin(0,1,14)[None,:,None]
        p=(1-t)*edge[:,None,:]+t*xyz(-.11,edge[:,1],edge[:,2])[:,None,:]
        p[:,:,1]+=sin(t[:,:,0]*pi)*r.normal(0,.017,p.shape[:2])
        s.grid('Returns',0,p,p[:,:,0],p[:,:,2],.87)
    y,v=np.meshgrid(lin(-9,9,294),lin(0,1,65))
    top=2.74+.41*sin(y*1.36+.5)+.23*sin(2.74*y+.2)+.3*cos(.46*y-1)+.044*cos(14*y)
    top=np.maximum(top,2.29+.062*cos(y*6))
    x=.077+.985*np.clip((abs(y+.31)-1.66)*1.56,0,1)+.15*sin(y*2.3)*v-v**5*.7
    z=2.055+(top-2.055)*v
    x+=.081*cos(8*z-1.94*y)+.073*sin(19*z+y)+.05*cos(33*z+y*3)+.031*sin(31*y)+r.normal(0,.022,x.shape)
    x-=.20*np.exp(-abs(z-2.27+.073*sin(y*3))*21)
    z+=.051*cos(6*y)+.025*sin(21*y+8*x)+r.normal(0,.013,x.shape)
    p=xyz(x,y,z)
    s.grid('Bedding',1,p,y,z,(.86+.096*cos(13*z-y)-.22*np.exp(-abs(z-2.09)*8))[...,None])
    for k,base in [(-1,(-6.,0,.24)),(0,(-.26,0,-.159))]:
        a=lin(0,1,38 if k else 7)[:,None,None]
        b=p[k][None,:,:]
        q=b+V(base)*a
        q[:,:,2]+=a[...,0]*(.2*cos(q[:,:,1]*2+q[:,:,0]*5)+.4) if k else 0
        s.grid('Cap',1,q,q[:,:,1],q[:,:,0],.85)
    for i in range(41):
        y0=r.uniform(-7,7)
        h=np.interp(y0,y[0],z[-1])
        s.solid('Shale',1,(-.48+r.uniform(-.65,.26),y0,h-.04),
                (r.uniform(.62,1.5),r.uniform(.44,1.45),r.uniform(.15,.58)),
                r.uniform(-.33,.33),r.uniform(.65,1.),.28,.133,6)

def plant(s,species,pos,height,angle,seed=7):
    """Cache one code-grown tree or group of stems. Reuse via glTF nodes."""
    name=species+str(seed)
    if (name,5) not in s.parts:
        import plant as trees
        meshes,nodes,scale=trees.generate(species,seed=seed,height=1,lod='near' if species=='spring_grass' else 'far',wind=0)
        for index,(m,o,a,z,_) in enumerate(nodes):
            v,f=meshes[m]
            if not len(f):continue
            if 'grass' in species and index>10:break
            q=np.zeros((len(v),11),'f')
            q[:,:3]=v[:,:3]@yaw(a)*z+o
            q[:,3:6]=v[:,3:6]@yaw(a)
            q[:,8:]=v[:,6:9]
            s.add(name,5,(q,f[:,:3]))
    s.at(name,pos,angle,height)

def trail(x):return -.52*sin((x-1.6)*.7)+.16*(x-2.)
def soil(x,y):
    return -.011+np.clip((x-1.5)*.42+np.maximum(0,abs(y)-2.62),0,1)*(
      .079*sin(1.15*x+.34*y)+.069*cos(y*1.3-.79*x)+.023*sin(4*x+2*y)+.015*cos(7*y+5*x)+
      .14*np.clip(abs(y-trail(x))-.52,0,1))
def pebbles(s,samples):
    r=s.r
    for j in range(24):
        s.solid('Flake%02d'%j,1,(0,0,0),(1,r.uniform(.44,.94),r.uniform(.28,.71)),0,
             V([1,.95,.87])*r.uniform(.45,1.),.59,.16,2 if j%4 else 3)
    for j,(x,y,z,size) in enumerate(samples):
        s.at('Flake%02d'%(j%24),(x,y,z),r.uniform(-pi,pi),size)
def masonry(s):
    r=s.r
    for side in [-1,1]:
        for course in range(3):
            x=1.16+.14*course
            while x<11.7:
                w=r.uniform(.32,.67);d=r.uniform(.32,.45)
                y=side*(2.44+.15*sin(x*1.5)) + trail(x)
                if side==1:y-=.28
                h=soil(x,y)
                if x>6.3 and x<7.6 and side<0:x+=w;continue
                s.solid('Enclosure',1,(x+w/2,y,h+.062+.174*course), (w+.01,d,.224+r.uniform(-.018,.027)),
                        .15-.29*cos(x*.7)+r.uniform(-.16,.16),r.uniform(.62,1),.30,.087,4)
                x+=w
def garden(s):
    r=s.r
    x,y=np.meshgrid(np.unique(np.r_[lin(-.58,.35,10),lin(.35,15,171),lin(15,43,27)]),
                    np.unique(np.r_[lin(-31,-7,16),lin(-7,7,153),lin(7,31,16)]))
    z=soil(x,y)
    z-=.23*(x<=.35)
    c=(.64+.28*np.exp(-abs(y-trail(x))**4)+.068*cos(x*3-y))
    s.grid('Path',2,xyz(x,y,z),x,y,c[...,None]*[1,.99,.974])
    masonry(s)
    for i,(x,y,h) in enumerate([(1.84,3.18,3.65),(2.81,-3.56,4.23),(6.2,-4.6,3.47),(6.61,3.83,4.33),
                                  (10.21,-3.56,3.85),(12,4.35,4.13),(-1.94,-3.04,3.14),(-2.84,4.1,3.65)]):
        plant(s,'olive' if i in (0,1,4,7) else 'fig',(x,y,soil(x,y)-.065 if x>0 else 2.65),h,1.25*i)
    for i in range(288):
        x,y=r.uniform([.84,-5.5],[12,6.8])
        if abs(y-trail(x))<r.uniform(.65,1.53) or (x<2.1 and -2.42<y<1.32):continue
        plant(s,'spring_grass' if i%4==0 else 'dry_grass',(x,y,soil(x,y)-.017),
              r.uniform(.116,.39),r.uniform(0,6.28))
    for i in range(59):
        x,y=r.uniform([.89,-2.6],[4.15,2.36])
        if abs(y-trail(x))<.88 or (x<2. and -2.42<y<1.32):continue
        plant(s,'spring_grass',(x,y,soil(x,y)-.018),r.uniform(.17,.30),r.uniform(0,6.28))
    for i in range(50):
        y0=r.uniform(-6,6)
        x0=r.uniform(-1.2,-.63)
        z0=2.74+.41*sin(y0*1.36+.5)+.23*sin(2.74*y0+.2)+.3*cos(.46*y0-1)+.044*cos(14*y0)
        plant(s,'dry_grass',(x0,y0,max(2.29,z0)-.035),r.uniform(.18,.4),r.uniform(0,6.28))
    def scatter():
        for i in range(1420):
            x,y=r.uniform([.64,-4.45],[9,4.46])
            if x<1.96 and -2.48<y<1.38 and abs(y)<1.:continue
            d=abs(y-trail(x))
            h=soil(x,y) if x>1.95 or y<-2.46 or y>1.36 else .004
            yield x,y,h,r.uniform(.01,.08)*(.56 if d<.94 else 1.44)
    pebbles(s,scatter())
    distant(s,False)

def ridge(x,y):
    d=np.hypot(x/7.6,y/5.1)
    r=np.exp(-d*d)
    h=2.74*r+.32*cos(x/3.7)*sin(y/4.1)+.003*x
    return h +(.21+.51*(1-r))*(.099*sin(x*3.5+y)*sin(x*.73-1.44*y)+.072*sin(x*7-y*4)+.03*cos(y*15+x*8))
def distant(s,city):
    r=s.r
    for i in range(3):
        a,t=np.meshgrid(lin(0,2*pi,320),lin(0,1,22))
        d=70+i*65+55*t
        z=-1.+t*(7+i*6+3.6*sin(8*a+i*7)+2.2*sin(25*a+i)+1.3*sin(53*a-i)+.75*sin(94*a)+r.normal(0,.22,a.shape))
        if not city:d*=.49;z*=.59
        s.grid('Valley',1,xyz(d*cos(a),d*sin(a),z-1),d*.26,a*24,[.68,.65,.57])
def city_wall(s):
    r=s.r
    # Horizon city seen looking west, broken skyline and a recessed gate.
    for j in range(147):
        x=r.uniform(-61,-40);y=r.uniform(-80,80)
        w=r.uniform(2.8,6.3);h=r.uniform(5,10)+(-x-39)*.19+2.4*cos(y/12)
        s.solid('Roofscape',1,(x,y,h*.5),(w,w*.88,h),r.uniform(-.17,.17),r.uniform(.68,.96),.06,.009,2)
        if j%3==0:s.solid('Roofscape',1,(x,y,h+.73),(w*.65,w*.69,1.62),0,.88,.04,.009,2)
    for j in range(-14,14):
        y=j*6
        if j==1:continue
        h=7.05+.38*sin(y*.19)
        s.solid('Rampart',0,(-35,y,h*.5),(3,6.06,h),0,.89,.023,.004,3)
        for i in range(4):
            s.solid('Merlon',0,(-33.89,y+i*1.5-2.25,h+.34),(.87,.85,.82),0,.84,.03,.009,1)
        if j%4==0 or j==2:
            s.solid('Bastion',0,(-33.,y,4.62),(5.08,5.64,9.71),0,.91,.025,.004,3)
            s.solid('Coping',0,(-33.,y,9.15),(5.3,5.88,.35),0,.72,.025,.004,2)
            for i in range(4):
                s.solid('Merlon',0,(-30.86,y+i*1.42-2.16,9.72),(.83,.782,.86),0,.89,.036,.007,1)
                s.solid('Merlon',0,(-31.89-i*1.32,y-2.36,9.72),(.83,.782,.86),0,.89,.036,.007,1)
    # Split limestone courses on the sunward face. Slight setbacks break up grazing shadows.
    for j in range(-6,13):
        if j==1:continue
        tower=(j%4==0 or j==2)
        for row in range(15 if tower else 11):
            for col in range(4):
                w=1.394 if tower else 1.495
                x=-30.422 if tower else -33.49
                y=j*6+(col-1.5)*w
                z=.272+row*.592
                s.solid('Courses',0,(x,y,z),(.214,w-.018,.58),0,r.uniform(.662,.95),.083,.021,2)
    for side in [-1,1]:
        s.solid('Gate',0,(-35,6+side*2.42,3.71),(3,1.75,7.52),0,.96,.04,.004,2)
    u,h=np.meshgrid(lin(0,pi,31),lin(0,1,8))
    y=6+1.61*cos(u);z=3.81+(1-h)*1.61*sin(u)+h*3.67
    s.grid('Gate',0,xyz(-33.49,y,z),y,z,.96)
    s.grid('Gate',0,xyz(-33.48-3*h,y,3.81+1.61*sin(u)),u*1.61,h*3,.57)
    s.plane('Gate',0,(-36.7,4.31,0),(0,3.5,0),(0,0,5.51),.5,0,.06)

def hill():
    s=Scene(763);r=s.r
    xx=np.unique(np.r_[lin(-88,-11,69),lin(-11,9,204),lin(9,88,41)])
    yy=np.unique(np.r_[lin(-88,-9,41),lin(-9,9,195),lin(9,88,41)])
    x,y=np.meshgrid(xx,yy)
    z=ridge(x,y)
    t=.67+.093*cos(x*4+y*3)+.088*sin(x*.64-y*1.1)+.058*cos(y*6-x*2)
    s.grid('Rise',1,xyz(x,y,z),x,y,t[...,None]*[1,.96,.88])
    for i in range(218):
        x,y=r.uniform([-9,-6],[8,7])
        if abs(x)<1.63 and abs(y)<1.72:continue
        d=np.hypot(x*.8,y)
        w=r.uniform(.41,2.43)
        s.solid('Strata',1,(x,y,ridge(x,y)-.071),
           (w,r.uniform(.6,1.8),r.uniform(.31,.77)),.37+r.normal(0,.22),
           r.uniform(.49,.90),.37,.088,9 if i%3 else 10)
        # Let strata follow the rise partway. Chips break the broad planar faces.
        chunks=s.parts['Strata',1]
        chunks[-6:]=[merge(chunks[-6:])]
        v,_=chunks[-1]
        X,Y,H=v[:,0].copy(),v[:,1].copy(),v[:,2].copy()
        dH=ridge(X,Y)-ridge(x,y)
        v[:,2]+=.65*dH
        chip=.011*sin(28*X+5*Y)*sin(39*Y+17*H)+.006*cos(52*X-56*Y)*sin(23*H)
        v[:,2]+=chip
        v[:,8:]*=(.893+.06*cos(6*X+4*Y)+.045*sin(14*Y-2*H)+.074*sin(35*H+Y))[:,None]
        m=10 if i%3 else 11
        p=v[:,:3].reshape(6,m,m,3)
        n=unit(np.cross(np.gradient(p,axis=2),np.gradient(p,axis=1)))
        v[:,3:6]=n.reshape(-1,3)
        # Parameterise by the actual local distances, including the battered edges.
        uv=v[:,6:8].reshape(6,m,m,2)
        for axis in [1,2]:
            arc=np.linalg.norm(np.diff(p,axis=axis),axis=-1)
            offset=np.zeros_like(uv[...,0])
            if axis==1:offset[:,1:]=arc.cumsum(axis)
            else:offset[:,:,1:]=arc.cumsum(axis)
            uv[...,2-axis]=uv[:,0:1,0:1,2-axis]+offset/2.1
    def samples():
        for j in range(1913):
            x,y=r.uniform([-8,-6],[7,6])
            yield x,y,ridge(x,y)+.002,r.uniform(.022,.176)
    pebbles(s,samples())
    for j in range(275):
        x,y=r.uniform([-9,-7],[9,7])
        if abs(x)<1.52 and abs(y)<1.7:continue
        plant(s,'dry_grass',(x,y,ridge(x,y)-.028),r.uniform(.20,.46),r.uniform(0,6.28))
    city_wall(s)
    for name,k in list(s.parts):
        if name in ['Roofscape','Rampart','Merlon','Bastion','Coping','Gate','Courses']:
            for v,_ in s.parts[name,k]:
                v[:,0]-=22
                v[:,1]+=6
                v[:,8:]*=[.76,.727,.70]
    distant(s,True)
    return s

if __name__=='__main__':
    sys.path.insert(0,os.environ.get('PLANTS','../plants'))
    for key,fun in [('garden',exterior),('hill',hill),('chamber',room)]:
        if len(sys.argv)==1 or key in sys.argv:fun().save(key)
