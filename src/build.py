"""Courtyard, portico and upper assembly. Run from any working directory."""
import time
from math import copysign,atan2
from mesh import *

start=time.perf_counter()
anchors=[]
lights=[]
F=V([-.93,-.46,0.])
upper=3.06

def mark(node,pos,angle,kind='standing'):
    anchors.append(dict(node=node,kind=kind,point_m=np.round(pos,5).tolist(),
                        forward=np.round([sin(angle),-cos(angle),0],7).tolist(),
                        rotation_z_radians=round(angle,8)))

def pieces(a,b,size,jitter=.32):
    n=max(1,int(round((b-a)/size+R(-.42,.42))))
    w=R(1-jitter,1+jitter,n)
    cuts=np.r_[a,a+np.cumsum(w)*(b-a)/sum(w)]
    return zip((cuts[:-1]+cuts[1:])*.5,np.diff(cuts))

def stone():
    x=R(-.075,.075)
    return V([.91+x,.9,.88-x])*R(.67,1.06)

def wall(name,a,b,y,z0,z1,depth=.46,side=False,row=.315,cap=False):
    def place(x,z):
        return (y,x,z) if side else (x,y,z)
    turn=pi/2 if side else 0
    sill=z0-.074 if z0<=0 else z0+.009
    block(name,'Mortar',place((a+b)/2,(z1+sill-.01)/2),(b-a-.084,depth-.082,z1-sill-.01),(.54,.52,.48),turn,.007,0)
    for z,h in pieces(z0,z1,row,.24):
        for x,w in pieces(a,b,.4+1.1*h):
            hue=stone()*min(1,.63+max(0,z-.1)*.56)
            block(name,'Lime',place(x,z),(w-.008,depth+R(-.014,.029),h-.009),hue,turn,R(.014,.034),.91,2)
    if cap:
        for x,w in pieces(a,b,1.12):
            block(name,'Paving',place(x,z1+.066),(w-.008,depth+.09,.134),stone(),turn,.019,.78,2)

def pave(name,a,b,l,r,z=0,sz=.82):
    block(name,'Mortar',((a+b)*.5,(l+r)*.5,z-.145),(b-a,r-l,.25),(.35,.32,.3),0,.003,0)
    for y,d in pieces(l,r,sz*.68,.27):
        for x,w in pieces(a,b,sz,.44):
            color=stone()*R(.64,.97) if z<1 else V([1,.96,.92])*R(.85,1.)
            if name=='Court':
                color*=np.clip(np.linalg.norm([x-F[0],y-F[1]])*.59+.31,.29,1)
                color*=min(1,.49+min(4.5-abs(x),3.5-abs(y)))
            block(name,'Paving',(x,y,z-.045+R(-.004,.004)),(w-.006,d-.006,.09),color,R(-.009,.009),
                  R(.009,.021),.92 if z<1 else .5,3)

def planks(name,x,y,z,w,h,side=0,shade=1,bolts=True):
    m=spin(side)
    def at(a,b,c):
        return m@V([a,b,c])+[x,y,z]
    for a,s in pieces(-w/2,w/2,.155,.18):
        block(name,'Timber',at(a,0,h/2),(s-.002,.065,h-R(.003,.011)),R(.36,.72)*shade,side,.004,.57,1)
    for t in (.16,.8):
        block(name,'Timber',at(0,-.05,h*t),(w-.015,.048,.1),.74*shade,side,.006,.44,2)
        if bolts:
            for u in [-.41,-.31,.31,.41]:
                pole(name,'Iron',at(w*u,-.073,h*t),at(w*u,-.088,h*t),.015,.23,8,.011)
    if bolts:
        center=at(w*.28,-.093,h*.46)
        pole(name,'Bronze',at(w*.28,-.032,h*.49),at(w*.28,-.096,h*.49),.02,(.63,.49,.26),12)
        tube(name,'Bronze',[center+m@[.054*cos(t),0,.054*sin(t)] for t in np.linspace(0,2*pi,24)],.007,(.53,.37,.16),7)

def surround(name,x,y,z,w,h,side=0):
    def at(a,b,c):
        return spin(side)@[a,b,c]+[x,y,z]
    for s in [-1,1]:
        for v,d in pieces(0,h,.48,.1):
            block(name,'Paving',at(s*(w/2+.121),0,v),(.245,.232,d-.004),R(.73,.98),side,.015,.51,1)
    for c,a,b,d in [(h+.134,w+.71,.31,.27),(h+.286,w+.82,.38,.056)]:
        block(name,'Lime',at(0,0,c),(a,b,d),.94,side,.011,.62,3)

def panels(name,a,b,y,z0,z1,side=False,rich=True):
    # Mineral painted dado, light fillets and recessed red panels.
    n=pi/2 if side else 0
    def at(x,v,z):
        return (y-v,x,z) if side else (x,y+v,z)
    xc=(a+b)/2
    w=b-a
    block(name,'Stucco',at(xc,0,(z0+z1)/2),(w,.39,z1-z0),.94,n,.012,.54,2)
    red=(.57,.108,.056)
    soot=(.24,.16,.115)
    cream=(.98,.88,.74)
    for h,t,col in [(.09,.18,soot),(.365,.37,red),(.56,.021,soot),(.63,.052,red),(.677,.013,soot),(z1-z0-.30,.078,red),(z1-z0-.21,.016,red)]:
        block(name,'Stucco',at(xc,-.202,z0+h),(w-.005,.024,t),col,n,.002,.14)
        if not side and not rich:
            block(name,'Stucco',at(xc,.202,z0+h),(w-.005,.024,t),col,n,.002,.14)
    if rich:
        h=z1-z0-1.34
        for x,d in pieces(a,b,1.47,.025):
            for i,(col,offset) in enumerate([(red,0),(cream,.043),(red,.057),(soot,.092),((.49,.085,.052),.11)]):
                block(name,'Stucco',at(x,-.198-i*.006,z0+.852+h*.5),
                      (d-.09-offset*2,.012,h-offset*2),col,n,.002,.17)

def stairs():
    # Cut each tread with a smooth depression deepest near the nose.
    x=3.58
    for i in range(17):
        y=-2.43+.29*i
        h=.18*(i+1)+.013*max(0,1-i/4)  # Keep the worn first rise above 160 mm.
        name='Tread_%02d'%(i+1)
        def dip(p):
            pos=p[:,:,0]
            p[2:,:,2]-=(.014+.012*np.exp(-((p[2:,:,1]+.125)/.095)**2))*np.exp(-((pos[2:]+.066)/.452)**2)
        block(name,'Paving',(x,y+.142,h-.091),(1.84,.305,.182),R(.64,.89),0,.017,.92,18,dip)
        if i:
            # Dressed cheek beneath the stair, bedded in a solid rubble core.
            block('StairCore','Mortar',(x+.029,y+.145,(h-.18)*.5),(1.685,.29,h-.18),.58,0,.004,0)
        if i>=1:
            for z,l in pieces(0,h-.18,.345,.26):
                block('StairCheek','Lime',(x-.771,y+.145,z),(.262,.284,l-.006),stone(),0,.017,.89,2)
        mark(name,(x,y+.146,h-.019),pi)
    wall('Landing',2.66,4.5,3.,0,2.88,.997)
    for y,d in pieces(2.5,3.98,.47):
        block('Landing','Paving',(x,y,2.969),(1.84,d-.004,.182),.8,0,.02,.64,4)
    mark('Landing',(x,2.98,upper),pi)

def portico():
    # Profiles follow the base, shaft, neck and square abacus.
    for x in [-4.21,-1.91,.39,2.69]:
        name='Colonnade'
        block(name,'Paving',(x,3.875,.105),(.588,.63,.21),.86,0,.017,.66,2)
        lathe(name,'Lime',(x,3.875,0),[(.245,.21),(.268,.235),(.27,.268),(.253,.29),(.212,.312),
             (.22,.337),(.197,.369),(.189,.43),(.179,1.23),(.163,2.14),(.172,2.169),(.174,2.20),
             (.16,2.212),(.188,2.275),(.231,2.311),(.234,2.353)],.94,56,rough=.009,flute=.023)
        block(name,'Chalk',(x,3.875,2.391),(.535,.563,.095),.83,0,.009,.5)
    for x in [-3.06,-.76,1.54]:
        block('Entablature','Lime',(x,3.875,2.613),(2.295,.56,.35),.86,0,.013,.5,3)
        block('Entablature','Chalk',(x,3.86,2.797),(2.298,.68,.061),.91,0,.007,.42,2)
    for x in np.arange(-4.18,4.42,.63):
        block('Joists','Timber',(x,6.58,2.824),(6.5,.191,.198),.53,pi/2,.008,.48)
    block('UpperDeck','Stucco',(0,6.78,2.899),(9.4,6.46,.135),.8)
    wall('GalleryBack',-4.66,4.66,5.91,0,2.81)
    block('Footing','Mortar',(0,3.16,-.169),(10.45,13.98,.205),.46)
    for x in [-2.7,.92]:
        planks('GalleryDoors',x,5.60,0,1.31,2.02)
        surround('GalleryDoors',x,5.595,0,1.3,2.015)
    wall('LowerEast',3.49,9.94,4.74,0,2.91,side=True)
    wall('LowerWest',3.49,9.94,-4.74,0,2.91,side=True)
    wall('Foundation',-4.52,4.52,9.72,0,2.91)
    pave('Gallery',-4.52,4.52,3.5,5.71)

def chamber():
    front='Cut_Facade'
    rear='Chamber'
    pave('UpperFloor',-4.72,4.72,3.53,9.9,upper,1.01)
    panels(rear,-4.99,4.99,9.73,upper,6.57)
    panels(rear,3.54,9.56,-4.69,upper,6.57,True)
    # The east wall carries an interior facing of red and pale lines.
    wall('EastGable',3.49,9.71,4.75,upper,6.57,side=True)
    for d,z,h,col in [(.05,4.817,3.513,.91),(.07,3.404,.65,(.55,.09,.052)),(.08,3.85,.036,(.38,.19,.13)),(.08,6.283,.057,(.51,.091,.048))]:
        block(rear,'Stucco',(4.472-d*.5,6.65,z),(6.13,d,h),col,pi/2,.004,.28)
    wall(front,-4.55,2.72,3.735,upper,4.12,.43)
    for a,b in [(-4.55,-3.87),(-2.76,-1.69),(-.58,.43),(1.54,2.72),(4.16,4.53)]:
        block(front,'Stucco',((a+b)/2,3.735,4.72 if b<4 else 4.195),
              (b-a,.444,1.203 if b<4 else 2.27),.94,0,.018,.52,2)
    panels(front,-4.56,4.54,3.735,5.318,6.57,rich=False)
    for x in [-3.315,-1.135,.985]:
        block(front,'Paving',(x,3.73,4.12),(1.37,.63,.118),.94,0,.012,.6,2)
        for s in (-1,1):
            block(front,'Timber',(x+s*.523,3.69,4.75),(.078,.5,1.158),.51,0,.005)
            a=s*R(.86,1.32)
            planks(front,x+s*(.486-.24*cos(a)),3.49-.24*abs(sin(a)),4.189,.481,1.12,a,.86,False)
        block(front,'Timber',(x,3.718,5.272),(1.45,.52,.104),.74)
    surround(front,3.44,3.483,upper,1.44,2.26)
    planks(front,4.20,4.665,upper,1.44,2.263,pi/2+.10)
    mark('UpperFloor',(3.47,4.265,upper),pi)
    for x in np.arange(-4.5,4.61,.746):
        block('Cut_Roof','Timber',(x,6.48,6.435),(6.91,.21,.272),.47,pi/2,.009,.47,3)
    for y,d in pieces(3.05,10.04,.185):
        block('Cut_Roof','Timber',(0,y,6.63),(10.051,d-.002,.127),R(.46,.73),0,.007,.38,2)
    block('Cut_Roof','Stucco',(0,6.57,6.794),(10.133,7,.21),.81,0,.023,.52,3)
    for y in [3.21,9.921]:
        wall('Cut_Roof',-5.01,5.01,y,6.87,7.19,.295)
    for x in [-4.868,4.868]:
        wall('Cut_Roof',3.32,9.79,x,6.87,7.19,.295,True)

def street():
    f='Cut_Gate'
    for a,b in [(-15,-2.94),(-1.28,15)]:
        wall(f,a,b,-3.88,-.06,2.64,.76,cap=True)
        wall(f,max(-4.,a),min(b,-.23),-4.81,-.06,2.65,1.16)
    wall(f,-2.94,-1.28,-3.88,2.068,2.645,.76,cap=True)
    wall(f,-2.94,-1.28,-4.81,2.068,2.645,1.15)
    for y in [-3.405,-5.496]:
        surround(f,-2.11,y,0,1.66,2.057,pi if y>-4 else 0)
    for i in range(7):
        block(f,'Timber',(-2.11,-5.31+i*.253,2.048),(1.691,.252,.063),.36)
    planks(f,-2.881,-4.54,.008,1.59,1.983,-pi/2,.86)
    for x in [.12,2.04]:
        block(f,'Paving',(x,-4.584,.355),(1.898,.585,.178),.8,0,.022,.64,4)
        for u in (-.703,.703):
            block(f,'Lime',(x+u,-4.584,.136),(.275,.48,.286),.71,0,.018,.71,1)
        mark(f,(x,-4.584,.444),0,'seat')
    pave('Threshold',-3.36,-.89,-5.81,-3.5)
    mark(f,(-2.063,-4.22,.001),pi)
    block('Street','Road',(0,-7.507,-.183),(38.,8.47,.295),.72,0,.032,.58,4)
    for y,d in pieces(-8.94,-5.836,.695):
        for x,w in pieces(-14,14,1.14,.42):
            block('Street','Lime',(x,y,-.091+R(-.012,.009)),(w-.018,d-.015,.138),stone()*.81,R(-.014,.014),.029,.98,2)
    wall('FarSide',-14,14,-9.32,-.09,2.34,.55,cap=True)
    for x in [-8.4,-.68,5.3]:
        planks('FarSide',x,-8.978,0,1.41,1.95,pi)
        surround('FarSide',x,-8.941,0,1.43,1.97,pi)
        block('FarSide','Stucco',(x,-9.94,3.214),(5.52,1.76,1.632),.74)
        for u in (-1.,.938):
            planks('FarSide',x+u,-9.02,2.7,.76,1.05,pi,.82,False)
    for s in (-1,1):
        wall('CourtSides',-3.505,3.56,s*4.735,0,2.32,.467,True,cap=True)
        for y in ([-2.31,1.97] if s<0 else []):
            planks('CourtDoors',s*4.462,y,0,1.28,1.96,-s*pi/2)
            surround('CourtDoors',s*4.41,y,0,1.28,1.96,-s*pi/2)
    for x in (-8.18,8.18):
        block('Flank','Stucco',(x,-.491,1.392),(6.48,5.95,2.8),.86,0,.028,.73,4)
        block('Flank','Lime',(x,-.46,2.875),(6.66,6.12,.18),.86,0,.017,.46)
    # The lane returns at each end. Abutting masonry screens the horizon.
    for x in [-13.61,13.61]:
        wall('LaneEnd',-9.12,-4.07,x,-.091,3.87,.58,True,cap=True)
        a=pi/2 if x<0 else -pi/2
        u=x-copysign(.357,x)
        planks('LaneEnd',u,-6.97,-.03,1.32,2.12,a)
        surround('LaneEnd',u,-6.97,-.03,1.32,2.12,a)
        for v in (-7.75,-6.26):
            planks('LaneEnd',u,v,2.648,.845,.853,a,.67,False)
            block('LaneEnd','Paving',(u,v,2.607),(1.12,.32,.11),.8,a)
        block('LaneEnd','Stucco',(x,-6.68,4.255),(1.34,4.54,.81),.77)
    for y in (-5.15,-8.64):
        for x in [-6.32,-5.61,-4.86,4.8,5.37]:
            urn('LaneJars',(x,y,-.03),R(.39,.76))
    # Small stone-lined runnel and drain at the perimeter.
    for y,d in pieces(-3.5,3.48,.68):
        block('Channel','Chalk',(-4.03,y,.045),(.094,d-.009,.094),.66,0,.014,.83)
    for i in range(7):
        block('Channel','Paving',(-4.224,-.16+i*.061,.033),(.29,.04,.082),.43,0,.005,.48)

def oil(part,x,y,z,angle=0,power=1):
    def at(u,v,h):
        return spin(angle)@[u,v,h]+[x,y,z]
    clay=(.68,.38,.216)
    lathe(part,'Terracotta',(x,y,z),[(.001,0),(.033,0),(.056,.018),(.059,.031),(.054,.042),(.033,.05),(.034,.055),(.029,.057),(.026,.056),(.025,.042),(.029,.02)],clay,36,rough=.014)
    lathe(part,'Terracotta',at(0,-.056,0),[(.006,.01),(.023,.029),(.026,.039),(.02,.046),(.01,.043),(.01,.03)],clay,22,spin(angle),.015,stretch=(1,1.46))
    lathe(part,'Water',(x,y,z+.046),[(.026,0),(.0001,0)],(.039,.015,.009))
    base=at(0,-.074,.048)
    pole(part,'Carbon',at(0,-.058,.04),base,.0055,.071)
    lathe(part,'WickLight',base,[(.002,0),(.008,.008),(.0082,.015),(.004,.029),(.00025,.046)],1,12,frame((.126,.01,1)))
    lights.append(dict(part=part,xyz=(base+[0,0,.043]).round(5).tolist(),power=power))

def standard(x,y,z,angle,h,name):
    lathe(name,'Chalk',(x,y,z),[(.001,0),(.177,0),(.179,.07),(.134,.09),(.091,.13),
          (.078,.19),(.059,h-.16),(.068,h-.139),(.085,h-.133),(.087,h-.088),(.153,h-.063),
          (.162,h-.012),(.148,h),(.001,h)],.79,24,rough=.009)
    oil(name,x,y,z+h,angle,1.05)

def hall_props():
    cx,cy=-.26,5.28
    for j,(radius,n) in enumerate([(1.72,8),(2.63,12),(3.54,16)]):
        for i in range(n):
            a=pi*((i+.5)/n-.5)
            x,y=cx-radius*sin(a),cy+radius*cos(a)
            name='Seat_%d_%02d'%(j+1,i+1)
            def at(u,v,z):
                return spin(a)@[u,v,z]+[x,y,upper]
            # Woven pads over a slab carried by a pair of stone feet.
            w=radius*pi/n-.112
            for dx in [-.31*w,.31*w]:
                block(name,'Chalk',at(dx,0,.177),(.099,.329,.354),.78,a,.011,.46)
                block(name,'Lime',at(dx,0,.037),(.149,.365,.076),.78,a,.008,.37)
            block(name,'Chalk',at(0,0,.383),(w,.442,.094),.87,a,.012,.59,2)
            fabric=V([.69,.32,.188]) if j==1 else V([.57,.136,.081])
            block(name,'Wool',at(0,0,.454),(w-.026,.424,.064),fabric*R(.74,1),a,.016,.39,3)
            for s in [-1,1]:
                block(name,'Wool',at(s*(w/2-.081),0,.483),(.018,.393,.009),(.838,.549,.245),a,.003,.47)
            mark(name,at(0,0,.486),a,'seat')
    for i,(x,y,h) in enumerate([(-3.78,4.84,.86),(-2.556,4.82,.79),(1.86,4.82,.79),(2.32,6.96,1.04),
               (-3.511,7.646,1.02),(-1.934,8.94,1.08),(.022,9.259,1.12),(1.968,8.81,1.09),
               (3.744,5.98,.93),(-.268,6.482,.77)]):
        standard(x,y,upper,R(-1,1),h,'OilStand_%02d'%i)
    desk='Desk'
    x,y=-.36,5.013
    for u in [-.526,.526]:
        block(desk,'Lime',(x+u,y,upper+.323),(.157,.485,.646),.86,0,.014,.36,2)
        block(desk,'Chalk',(x+u,y,upper+.055),(.264,.552,.11),.77)
        block(desk,'Chalk',(x+u,y,upper+.643),(.236,.526,.092),.82)
    z=upper+.761
    block(desk,'Chalk',(x,y,z-.049),(1.55,.709,.098),.94,0,.013,.42,3)
    for s in [-1,1]:
        block(desk,'Wool',(x,y+s*.124,z+.004),(.636,.25,.005),(.96,.88,.575),0,.002)
        pole(desk,'Wool',(x+s*.318,y-.249,z+.03),(x+s*.318,y+.249,z+.03),.031,(.95,.807,.525),24)
        rim=V([x+s*.318,y-.2498,z+.03])
        spiral=np.linspace(0,10*pi,144)
        rr=np.linspace(.003,.03,len(spiral))
        tube(desk,'Wool',np.stack([rr*np.cos(spiral),0*rr,rr*np.sin(spiral)],1)+rim,.0009,(.58,.446,.22),5)
    lathe(desk,'Bronze',(x+.5,y-.073,z),[(.002,0),(.053,0),(.056,.058),(.042,.091),(.031,.099),(.031,.074)],(.36,.207,.094))
    for u in [-.063,.055]:
        pole(desk,'Reed',(x+.5,y-.073,z+.061),(x+.5+u,y-.035,z+.286),.004,.81)
    oil(desk,x-.55,y+.066,z,0,.65)
    block('DeskStool','Timber',(x,y-.597,upper+.434),(.55,.36,.079),.57)
    for u in [-.21,.21]:
        block('DeskStool','Timber',(x+u,y-.597,upper+.203),(.071,.31,.406),.61)
    mark('DeskStool',(x,y-.597,upper+.474),pi,'seat')
    standard(2.939,4.393,upper,-.37,1.116,'EntryOil')
    standard(2.49,3.09,upper,.56,.842,'DoorLight')
    block('DoorBracket','Lime',(2.493,3.187,upper-.097),(.5,.715,.215),.79,0,.017,.57,2)
    block('DoorBracket','Lime',(2.511,3.36,upper-.343),(.343,.556,.335),.77)
    for i,(x,y,z) in enumerate([(-3.727,3.721,.965),(-.75,4.98,.77)]):
        standard(x,y,0,.25,z,'GalleryLamp_%d'%i)

def urn(name,pos,h,mat='Terracotta',tint=(.77,.335,.175),water=False):
    profile=[(.001,0),(.245,0),(.261,.038),(.261,.084),(.303,.128),(.369,.25),
             (.421,.53),(.425,.638),(.403,.755),(.363,.821),(.289,.892),(.277,.938),
             (.294,.949),(.305,.972),(.302,.994),(.271,1),(.248,.986),(.241,.943),(.266,.861),(.328,.77),(.362,.638),(.001,.111)]
    lathe(name,mat,pos,V(profile)*h,tint,56,rough=.008)
    for a in [0,pi]:
        tube(name,mat,[V(pos)+h*spin(a)@[.37+.102*cos(t),0,.712+.178*sin(t)] for t in np.linspace(-1.48,1.883,16)],.032*h,tint,9)
    for z,r in [(.194,.344),(.228,.363),(.816,.37),(.841,.349)]:
        lathe(name,mat,pos,V([(r-.004,z-.014),(r+.002,z),(r-.006,z+.008)])*h,V(tint)*.69,52,rough=.004)
    if water:
        lathe(name,'Water',V(pos)+[0,0,.92*h],[(.261*h,0),(.00001,0)],(.081,.142,.13),48)

def court_props():
    urn('WaterJar',(-3.392,1.431,0),1.026,'Chalk',(.797,.786,.734),True)
    for i,(x,y,h,t) in enumerate([(-3.48,2.113,.518,.81),(-2.993,1.955,.376,.69),(-2.71,3.992,.638,.91),
                                (2.082,-2.885,.797,.79),(1.553,-2.893,.53,.87),(-3.611,-3.022,.815,.826)]):
        urn('Earthenware_%d'%i,(x,y,0),h,'Terracotta',V([.88,.423,.248])*t)
    for name,x,y,a,w,h in [('EmptyStone',.197,-.268,-1.163,.838,.428),
                          ('LowBlock',-2.02,.333,.946,.71,.366),
                          ('WoodBench',-.971,.893,.156,1.29,.453),
                          ('LowBench',-3.489,-1.417,1.372,1.626,.425)]:
        mat='Timber' if name=='WoodBench' else 'Lime'
        def at(u,v,z):
            return spin(a)@[u,v,z]+[x,y,0]
        thick=.095 if mat=='Timber' else .199
        for s in (-1,1):
            block(name,mat,at(s*.325*w,0,(h-thick)/2),(.148 if mat=='Timber' else .191,.378,h-thick+.009),.63,a,.014,.83,3)
        block(name,mat,at(0,0,h-thick/2),(w,.467,thick),(.83,.796,.765),a,.024,.97,7)
        if mat=='Timber':
            block(name,mat,at(0,0,.22),(w*.82,.089,.096),.46,a,.007,.6)
            for s in [-1,1]:
                for v in [-.136,.136]:
                    p=at(s*.325*w,v,h+.002)
                    pole(name,'Timber',p-[0,0,.014],p,.014,.34,10)
        mark(name,at(0,0,h),a,'seat')
    for pos in [(-1.883,-1.41,0),(-.224,-1.523,0),(1.984,.789,0),(.914,2.431,0),(2.311,-2.37,0),(-2.718,-.786,0)]:
        mark('Court',pos,atan2(F[0]-pos[0],pos[1]-F[1]))

def lump(part,mat,p,r,col):
    # A fracture hull with a jagged edge and mostly flat faces.
    s=R(.54,.96,3)
    angle=R(0,pi*2)
    a=np.linspace(0,2*pi,6)[:-1]+R(-.22,.22,5)
    ring=np.stack([np.cos(a),np.sin(a),np.zeros(5)],1)
    poly=np.concatenate([ring*[1,1,0]-[.02,.06,.61],ring*[.79,.73,0]+[.096,.08,.64]])
    poly+=R(-.24,.24,(10,3))
    poly=np.vstack((poly,[.19,.05,.99],[0,0,-.82]))*(s*r)
    f=[]
    for i in range(5):
        j=(i+1)%5
        f.extend([(i,j,j+5),(i,j+5,i+5),(i+5,j+5,10),(j,i,11)])
    rotation=spin(angle)@frame([R(-.6,.6),R(-.5,.5),1.])
    if part in ('Coals','Hod'):
        # Project each fracture onto its most face-on plane. A single
        # projection collapses near-vertical faces into streaks.
        tri=poly[V(f)]
        normal=unit(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]))
        axis=np.abs(normal).argmax(axis=1)
        u=np.take_along_axis(tri,((axis+1)%3)[:,None,None],axis=2)
        v=np.take_along_axis(tri,((axis+2)%3)[:,None,None],axis=2)
        uv=np.concatenate([u,v],axis=2)
        averaged=np.zeros_like(poly)
        for j in range(3):
            np.add.at(averaged,V(f)[:,j],normal)
        n=unit(unit(averaged)[V(f)]+normal[:,None,:]*1.48)
        add(part,mat,tri,np.arange(tri.shape[0]*3).reshape(-1,3),uv,col,n.reshape(-1,3),rotation,p)
    else:
        uv=poly[:,[0,1]]+poly[:,2,None]*[.17,.52]
        add(part,mat,poly,f,uv,col,rot=rotation,pos=p)

def fuel():
    # Charcoal hamper with alternating over-under cane and a bound lip.
    o=V([1.32,.476,.002])
    base='Hod'
    lathe(base,'Timber',o,[(.001,0),(.17,0),(.185,.047),(.245,.376),(.232,.389),(.15,.018)],.166,32)
    for i in range(36):
        a=i*pi/18
        pole(base,'Reed',o+[.179*cos(a),.179*sin(a),0],o+[.257*cos(a),.257*sin(a),.394],.009,R(.57,.94),6)
    for j in range(24):
        z=.018+j*.01565
        a=np.linspace(0,2*pi,109)
        r=.185+.199*z+.0095*np.cos(18*a+j*pi)
        path=np.stack([np.cos(a)*r,np.sin(a)*r,z+.003*np.sin(a*3+j*.194)],1)+o
        tube(base,'Reed',path,.0087,R(.66,1.07),5)
    for z in [.028,.368,.386]:
        tube(base,'Reed',[o+[(.194+z*.18)*cos(a),(.194+z*.18)*sin(a),z] for a in np.linspace(0,2*pi,65)],.0125,.87,7)
    for s in (-1,1):
        tube(base,'Reed',[o+[s*(.266+.031*sin(a)),.081*cos(a),.338+.136*sin(a)] for a in np.linspace(-.28,pi+.28,26)],.014,.54,8)
    for i in range(116):
        a=R(0,pi*2)
        r=R(0,.237)
        lump(base,'Carbon',o+[r*cos(a),r*sin(a),R(.33,.431)-.064*(r/.23)**2],R(.031,.064),.53)
    # Unevenly split branches laid on the paving.
    o=V([1.514,1.42,.202])
    m=spin(-.235)
    for i in range(31):
        t=i*2.39996
        r=.176*(i/31)**.5
        x,z=r*cos(t),r*sin(t)
        y=R(-.082,.082)
        d=R(.33,.511)
        rad=R(.024,.048)*(1.-r)
        q=o+m@[x,y-d,z]
        p=o+m@[x+R(-.032,.032),y+d,z+R(-.027,.027)]
        center=(q+p)*.5+m@R(-.026,.026,3)
        for a,b in [(q,center),(center,p)]:
            pole('Kindling','Timber',a,b,rad,R(.185,.365),8,rad*.9)
        pole('Kindling','Reed',q,q+unit(q-center)*.004,rad*.89,R(.41,.91),9)
        if i%4==2:
            pole('Kindling','Timber',center,q+m@[x*.42,.07,z*.48],rad*.46,.28,6,rad*.23)
    for s in (-1,1):
        for i in range(3):
            tube('Kindling','Reed',[o+m@[.199*cos(a),s*.19+.014*i,.198*sin(a)] for a in np.linspace(0,2*pi,43)],.009,.944,6)

def hearth():
    def surface(r):
        return .009+.118*np.maximum(0,1-(r/.513)**2)**1.74
    a,r=np.meshgrid(np.linspace(0,2*pi,78),np.linspace(.001,.524,21))
    r=r*(1+.057*np.sin(7*a)+.036*np.sin(11*a)+.025*np.sin(17*a))+R(-1,1,r.shape)*.012*r
    x,y=r*np.cos(a),r*np.sin(a)
    z=surface(r)+.016*np.sin(9*a)*r+.027*np.sin(49*r)*r+R(-.011,.012,r.shape)
    z[-1]=-.012
    p=np.stack([x,y,z],2)
    p[:,-1]=p[:,0]
    col=np.clip(.29+r+R(-.22,.14,r.shape),.11,.83)
    add('AshBed','Ash',p+F,grid(*r.shape)[:,::-1],p[:,:,:2],col.ravel()[:,None])
    for i in range(132):
        a=2.39996*i
        r=.379*(i/132)**.5+R(-.017,.017)
        xyz=F+[r*cos(a),r*sin(a),surface(r)+R(-.006,.032)]
        size=R(.044,.089)*(1-r*.69)
        hot=R()<.94-r*1.29
        mat='Ember' if hot else 'Carbon'
        if i%3:
            lump('Coals',mat,xyz,size,R(.36,.74))
        else:
            block('Coals',mat,xyz,(size*1.76,size,size*.96),R(.4,.76),spin(a)@frame([R(-.6,.6),R(-.6,.6),1]),size*.14,.96,1)
    for i in range(866):
        r=R(.26,.496) if i<454 else .39+.57*R()**2
        a=R(-pi,pi)
        h=surface(r) if r<.5 else .005
        s=R(.003,.033) if r<.51 else R(.004,.014)
        lump('Cinders','Ash' if R()<.67 else 'Carbon', F+[cos(a)*r,sin(a)*r,h],s,R(.31,.92))
    for i in range(775):
        x,y=R(-4.45,4.45),R(-3.43,3.43)
        if i<275:
            x=R(-4.33,-3.86)
        elif i<512:
            x=R(2.38,2.699)
        lump('Grit','Mortar' if R()<.7 else 'Paving',(x,y,.003),R(.003,.021),R(.28,.78))

def tree(name,p,height):
    def branch(a,b,r,depth):
        if depth>=3:
            profile=[(r*(1.-.383*v+.15*cos(v*15)),v*np.linalg.norm(b-a)) for v in np.linspace(0,1,13)]
            lathe(name,'Timber',a,profile,R(.153,.28),44,frame(b-a),.087,.127)
        else:
            pole(name,'Timber',a,b,r,R(.18,.36),7 if depth>1 else 5,r*.6)
        if depth>0:
            step=R(0,pi*2)
            for j in range(3 if depth<4 else 4):
                t=step+(2.18 if depth<4 else 1.57)*j
                e=height*R(.105,.207)*(.745**(4-depth))
                branch(b,b+(b-a)*.31+V([cos(t),sin(t),R(-.22,.965)])*e,r*.606,depth-1)
        else:
            for t in np.arange(0,35.8,1.32):
                start=a+(b-a)*R(.2,1.2)
                d=V([cos(t),sin(t),R(-.75,.89)])*R(.105,.18)
                u=unit(np.cross(d,[0,0,1]))*R(.012,.023)
                pts=[start,start+d*.484+u,start+d*.448+[0,0,.009],start+d*.444-u,start+d]
                faces=[[0,2,1],[0,3,2],[2,4,1],[2,3,4]]
                add(name,'Leaf',pts,faces,[[0,0],[.048,.015],[.044,.002],[.049,-.015],[.111,0]],V([.265,.383,.151])*R(.59,1.82))
    branch(V(p),V(p)+[.19,.097,height*.375],height*.035,4)

def build():
    pave('Court',-4.5,4.5,-3.5,3.5)
    street()
    stairs()
    portico()
    chamber()
    hall_props()
    court_props()
    fuel()
    hearth()
    tree('Olive',(-3.738,-.28,0),3.68)
    tree('StreetOlive',(3.73,-5.443,-.04),4.11)
    # Small fragments of windblown leaves and detached lime plaster.
    for i in range(792):
        x,y=R(-4.5,4.5),R(-3.49,3.5)
        if i<347:
            x=-4.43+2.22*R()**2
        if i>576:
            x=R(-8,8)
            y=R(-5.807,-4.409)
        z=-.027 if y< -4 else .008
        if i%4:
            a=R(0,6.28)
            k=R(.026,.083)
            pts=V([[0,0,0],[.59,.14,.035],[.49,0,.11],[.51,-.119,.041],[1,0,.052]])*k
            add('LaneDrift' if y<-4 else 'Drift','Leaf',pts,[[0,2,1],[0,3,2],[2,4,1],[2,3,4]],pts[:,:2],
                V([.37,.254,.066])*R(.26,1.23),rot=a,pos=(x,y,z))
        else:
            lump('LaneDrift' if y<-4 else 'Drift','Stucco',(x,y,z-.005),R(.005,.026),R(.39,.91))
    (ROOT/'places.json').write_text(json.dumps(anchors,indent=2)+'\n')
    (ROOT/'lamps.json').write_text(json.dumps(lights,indent=2)+'\n')
    save(ROOT/'House.glb')
    print('build seconds',round(time.perf_counter()-start,2))

if __name__=='__main__':
    build()
