"""Five still settings. X east, Y north and Z up. Metres."""
from math import cos, sin, pi
import numpy as np
from mesh import X,Y,Z,V,rz,ry,rx,unit
from wares import Place,light,jug,cup,herbs,flatbread,platter
from shell import shutter,stool,surround,door
from stone import SURF

SURF.update({'myrrh':('8c492b',.5,.081),'resin':('dda249',.32,.122),
    'wool':('d6ae79',.86,.151),'fibre':('dbb465',.91,.064),
    'seal':('b54528',.82,.12),'sealrim':('dd7244',.71,.14),
    'coal':('373031',.93,.42),'needles':('32403b',.85,1.15)})
LANE=V([-42.,-505.,-37.])
STONE=V([.1505,0.,.65])
def table(s,c,w,d):
    x,y,h=c
    s.node='boards'
    for i in range(5):
        s.B([x,y+(i-2)*d/5,h-.026],w,d/5-.002,.052,'pine',.003)
    for t in (-1,1):
        for a in (-1,1):
            s.B([x+a*(w/2-.088),y+t*(d/2-.092),(h-.052)/2],.089,.08,h-.052,'cedar')
        s.B([x+t*(w/2-.09),y,h-.091],.075,d-.033,.078,'oak')
        s.B([x,y+t*(d/2-.09),h-.106],w-.15,.059,.102,'cedar')

def room(seed=16):
    s=shutter(seed)
    s.pivots.update(barred=[-.615,2.424,0],bolt=[-.003,2.186,1.055])
    s.stand=[(.161,.796,90),(-.153,-.138,90)]
    table(s,[-.18,-.77,.436],1.43,.644)
    s.node='untouched'
    plate=platter(s,V([-.319,-.752,.437]),.177)
    flatbread(s,plate,.127)
    flatbread(s,plate+.009*Z,.113)
    for x,y in [(-.696,-.619),(.293,-.9)]:
        cup(s,V([x,y,.436]),.74)
    herbs(s,platter(s,V([.057,-.619,.437]),.117,True))
    light(s,V([-.713,-.968,.436]),-.56)
    return s

def pouch(s,c,turn,mat):
    a=np.linspace(0,2*pi,36)
    r,h=V([[.024,0],[.073,0],[.086,.025],[.079,.098],[.059,.138],
        [.018,.161],[.021,.173],[.046,.213],[.04,.208],[.014,.18],[.008,.146]]).T
    t,z=np.meshgrid(a,h)
    rad=r[:,None]*(1+np.sin(7*t+.48*turn+11*z)*(.052+z**2*2.7)+.046*np.sin(t*3))
    xy=np.stack([rad*np.cos(t),.88*rad*np.sin(t),z+.012*np.cos(6*t)*z**2/.045],2)
    s.panel(xy+c,mat,True)
    for z in (.163,.169):
        s.loop(c+z*Z,.022,.0033,'um')
    s.line(c+V([[.014,-.015,.163],[.047,-.028,.175],[.082,-.022,.148],[.048,-.036,.142],[.015,-.016,.163],[.04,-.041,.123],[.061,-.06,.09]]),.002,'um')

def herbs_board(seed=12):
    s=Place('preparation',seed)
    surround(s,2.51,-2.06,2.06,0,2.79,'cream',[(0,1.02,1.31,2.026)],
        [],[(.74,.779,1.263,2.115)])
    s.node='shutters'
    for i in range(3):
        s.B([-.365+.17*i,2.12,1.653],.161,.066,.69,'cedar')
    table(s,[0,.21,.814],1.879,.819)
    s.node='spices'
    p=V([-.227,-.008,.815])
    s.spin(p,Z,[(0,0),(0,.072),(.011,.077),(.022,.078),(.061,.115),(.136,.13),
        (.145,.122),(.148,.109),(.14,.097),(.09,.085),(.052,.056),(.049,0)],'stone',39)
    for u in (-1,1):s.round(p+Y*.126*u+Z*.089,[.049,.028,.026],'stone',q=.51)
    s.loop(p+Z*.129,.126,.004,'joint')
    s.spin(p+V([-.008,0,.066]),unit(V([-.57,.12,1.])),
        [(0,0),(.003,.022),(.04,.026),(.25,.017),(.296,.025),(.315,.021),(.319,0)],'pitcher',28)
    for i,(x,y) in enumerate([(.045,.301),(.207,.405),(.286,.226)]):
        pouch(s,V([x,y,.816]),i*2,['wool','dusk','flax'][i])
    for i,(x,y,mat) in enumerate([(-.69,.31,'slip'),(-.485,.206,'brine'),(.522,.334,'pitcher')]):
        c=V([x,y,.815])
        s.spin(c,Z,[(0,0),(0,.044),(.011,.052),(.023,.054),(.082,.081),(.141,.074),
            (.172,.043),(.184,.026),(.251,.021),(.265,.034),(.278,.031),(.279,.018),(.238,.016)],mat,31)
        for j in (.094,.119,.123):s.loop(c+Z*j,.081-(j-.094)*.2,.0028,'pale')
        s.rod(c+.254*Z,c+.298*Z,.016,'oak',n=12,end=.022)
        s.loop(c+.226*Z,.025,.002,'fibre')
    s.node='resin-tray'
    h=platter(s,V([.155,-.016,.815]),.134,True)
    for j in range(71):
        t=j*2.4;r=.01*np.sqrt(j)
        o=h+V([r*cos(t),r*sin(t),.024-r*.151])
        s.round(o,s.rng.uniform(.008,.019,3),'myrrh' if j%3 else 'resin',rz(t),.592,8)
    for j in range(8):
        t=j*2.14
        s.round([.315+.043*cos(t),-.068+.048*sin(t),.822],[.01,.011,.008],'resin',n=7)
    herbs(s,V([-.57,-.063,.815]))
    light(s,[.537,.003,.815],-.52)
    s.stand=[[-.28,-.676,90],[.412,-.677,90]];s.levels=[0.,0.]
    return s

def cypress(s,p,h):
    p=V(p)
    s.rod(p,p+h*Z*.88,h*.027,'cedar',7,end=h*.006)
    for j in range(7):
        a=j*2.4
        s.oval(p+h*V([.032*cos(a),.034*sin(a),.32+j*.083]),
            [(.086-j*.005)*h,h*.079,h*(.186 if j<6 else .185)],'needles' if j%3 else 'olive',n=8,b=5)

def tomb(seed=64):
    s=Place('forecourt',seed)
    s.B([4.196,0,-.253],8.38,13,.378,'soil',.028)
    for i in range(14):
        for j in range(18):
            s.B([.85+i*.556,(j-8.5)*.68,-.067],.548,.674,.132,'sandy' if (j+i)%5 else 'chalk',.019)
    s.B([-1.54,0,-.291],4.,12.45,.36,'joint',.012)
    s.B([-1.737,0,1.124],.242,10.81,2.78,'joint',.02)
    s.B([.29,0,-.217],.59,6.921,.234,'joint',.009)
    for k in (-1,1):
        s.B([-.434,k*1.66,.97],.868,2.69,2.276,'chalk',.023)
        for j in range(77):
            y=s.rng.uniform(1.435,5.43)*k
            s.round([-.627,y,s.rng.uniform(.13,3.1)],
                s.rng.uniform([.377,.301,.306],[.995,1.165,.791]),
                s.rng.choice(['stone','sandy','chalk']),ry(j*.102),.492,9)
    s.B([-.439,0,1.74],.878,.654,.88,'chalk',.006)
    for j in range(31):
        s.round([-.631,s.rng.uniform(-1.43,1.43),s.rng.uniform(2.47,3.482)],
                [.721,.75,.55],s.rng.choice(['stone','sandy','chalk']),ry(.231*j),.527,9)
    for y in [-4.62,-3.74,3.66,4.87]:cypress(s,[-.8,y,1.43],s.rng.uniform(2.7,4.42))
    s.node='garden'
    for k in range(112):
        t=1 if k%2 else -1
        p=V([s.rng.uniform(.34,3.55),t*s.rng.uniform(2.86,5.46),.001])
        s.round(p,s.rng.uniform(.035,.136,3),'stone',ry(.36*k),.699,8)
        for i in range(6):
            s.oval(p+.084*Z,[.013,.027,s.rng.uniform(.121,.247)],
                   'olive' if i%2 else 'green',rz(1.27*i)@ry(i*.167),n=6,b=3)
    for j in range(33):
        t=j*.318
        s.round([.461+.13*sin(t),-1.12-.056*j,.001],[.065,.076,.052],'stone',ry(t),n=9)
    # Replaceable wheel, axis and groove match the earlier garden.
    s.node='Wheel';s.pivots[s.node]=STONE
    s.spin(STONE,X,[(-.15,0),(-.15,.727),(-.141,.744),(-.121,.75),
                         (.114,.75),(.135,.747),(.15,.727),(.15,0)],'stone',96)
    s.node='Cord'
    for z in [.683,.694]:
        path=V([[.009,-1.091,z+.031],[.1,-.892,z+.011],[.306,-.744,z],
             [.308,.025,z-.054],[.305,.748,z],[.1,.892,z+.011],[.009,1.091,z+.031]])
        s.line(path,.0045,'um',9)
        for j in range(2):
            a=path[j+2];b=path[j+3];t=np.linspace(0,1,174)
            twist=a+t[:,None]*(b-a)+.004*(np.cos(144*t)[:,None]*X+np.sin(144*t)[:,None]*Z)
            s.line(twist,.00148,'fibre',6)
    for t in (-1,1):
        s.round([.017,t*1.091,.724],[.027,.048,.038],'myrrh',n=11)
    s.node='Seal';p=V([.313,.025,.635]);s.pivots[s.node]=p
    s.oval(p,[.017,.061,.056],'seal',ry(.03),31,16,.698)
    s.loop(p+.014*X,.037,.0033,'sealrim',axis=X,n=33)
    s.loop(p+.015*X,.029,.002,'myrrh',axis=X,n=33)
    for j in range(8):
        a=j*pi/4
        s.oval(p+V([.016,.016*cos(a),.016*sin(a)]),[.0023,.01,.0042],'myrrh',rx(a),11,6)
    s.rod(p+.017*X,p+.019*X,.006,'sealrim',13)
    s.node='relief-post'
    for i,y in enumerate([1.854,2.46]):
        stool(s,[2.212,y,0])
        s.seat.append([2.212,y,.438,180])
    s.B([2.666,1.821,.031],.14,.19,.059,'oak')
    s.rod([2.666,1.821,.06],[2.666,1.821,1.998],.027,'oak')
    for i in (-1,1):
        s.rod([2.666,1.821,1.97],[2.666+.008*i,1.821,2.17],.014,'iron',6,end=.002)
    s.node='coals'
    p=V([1.57,1.38,.008])
    for i in range(14):
        a=i*2*pi/14
        s.round(p+.358*(sin(a)*X+cos(a)*Y)+.06*Z,[.096,.084,.097],'basalt',n=9)
    for i in range(8):
        t=2.4*i
        v=(sin(t)*X+cos(t)*Y)
        s.rod(p+.26*v+.022*Z,p-.097*v+Z*(.137+.014*i),.039,'coal',7)
    s.node='flame-1';s.lights.append(p+.48*Z)
    for i in range(12):
        r=s.rng.uniform(.03,.097)
        s.spin(p+V([.092*cos(i*2),.091*sin(i*2),.042]),unit(V([-.36,.236*sin(i),1])),
              V([[0,0],[.4,1],[1,.93],[2,.45],[3.22+.21*i,0]])*r,'lamp',8)
    s.stand=[[1.212,-1.16,180],[2.56,.39,130]];s.levels=[-.001,-.001]
    return s

def shift(s,offset):
    for piece in s.parts:piece.p+=offset
    for key in s.pivots:s.pivots[key]=V(s.pivots[key])+offset
    s.lights=[q+offset for q in s.lights]
    return s

def lane(seed=35):
    s=Place('paving',seed)
    s.B([0,2,-.321],11,33,.49,'joint',.006,rx(np.arctan(.104)))
    for i in range(-27,39):
        for j in range(-3,4):
            x=.562*j
            y=i*.5
            s.B([x,y,.104*y-.075],.559,.501,.149,
                s.rng.choice(['worn','worn','stone','sandy']),.013,rx(np.arctan(.104)))
    for side in [-1,1]:
        edge=side*1.872
        for i in range(6):
            y=-10.5+5*i
            x=edge+side*1.72
            z=.104*y+.26
            h=s.rng.uniform(3.45,5.17)
            mat=s.rng.choice(['stone','cream','mud','chalk'])
            s.node='walls'
            s.B([x,y,z+h*.5-.39],3.424,4.981,h+.78,mat,.041)
            s.B([x,y,z+h],3.79,5.03,.176,'mud',.035)
            s.B([x-side*1.724,y,z+h+.248],.216,4.92,.375,mat,.033)
            for q in range(9):
                a=edge-side*.14
                yy=y+(q-4)*.535
                s.rod([a,yy,z+h-.146],[a+side*.342,yy,z+h-.146],.077,'oak',9)
            for k in range(2):
                for j in range(8):
                    base=y+.621*(j-3.5)
                    s.B([edge,base,z-.23+k*.252],.176,.614,.241,'chalk',.018)
            for j in range(12):
                yy=y+s.rng.uniform(-2.34,2.34)
                if abs(yy-y)<1.244:continue
                s.B([edge,yy,z+s.rng.uniform(.38,2.104)],.094,.345,.131,'sandy',.024)
            s.node='steps'
            s.B([edge-side*.245,y,z-.24],.572,2.477,.48,'stone',.028)
            s.B([edge-side*.624,y,z-.31],.209,1.994,.24,'chalk',.019)
            for t in [-1,1]:
                s.B([edge-side*.098,y+t*1.012,z+1.025],.23,.176,2.052,'chalk',.011)
            s.B([edge-side*.136,y,z+2.12],.29,2.332,.176,'cedar',.014)
            s.B([edge-side*.069,y,z+1.017],.082,1.89,2.031,'coal')
            for t in [-1,1]:
                name='Shutter-'+str(i)+'-'+('E' if side>0 else 'W')+('N' if t>0 else 'S')
                s.node=name
                s.pivots[name]=[edge-side*.151,y+t*.918,z]
                for j in range(6):
                    s.B([edge-side*.151,y+t*(j+.5)*.152,z+1.016],.063,.147,2.021,'cedar' if (i+t)%3 else 'pine')
                for zz in [.293,1.769]:
                    s.B([edge-side*.216,y+t*.458,z+zz],.067,.896,.119,'oak')
                    for j in range(3):
                        s.round([edge-side*.254,y+t*(j+.66)*.272,z+zz],[.009,.018,.018],'iron',n=7)
                s.loop(V([edge-side*.244,y+t*.194,z+1.01]),.064,.011,'iron',axis=X)
                s.node='alcove'
                yy=y+t*1.656
                s.B([edge-side*.044,yy,z+1.66],.14,.571,.952,'pitcher')
                for j in range(-2,3):
                    s.B([edge-side*.136,yy+j*.109,z+1.66],.052,.067,.95,'oak')
                for rh in [1.18,2.153]:
                    s.B([edge-side*.151,yy,z+rh],.351,.785,.083,'stone')
                if t==1:
                    light(s,[edge-side*.241,yy,z+1.223],pi if side>0 else 0)
            if (i==2 and side==-1) or (i==3 and side==1):
                s.node='rolled-cloth'
                for j in range(3):
                    s.rod([edge-side*.233,y-1.258,z+2.356+j*.078],
                          [edge-side*.233,y+1.258,z+2.356+j*.078],.059,'dye' if j!=1 else 'flax')
                for t in (-1,1):
                    s.rod([edge-side*.082,y+.99*t,z+1.955],[edge-side*.648,y+.99*t,z+2.414],.034,'oak',9)
                    s.loop(V([edge-side*.233,y+.91*t,z+2.435]),.145,.015,'fibre',axis=Y)
    for i,(x,y) in enumerate([(-1.39,-7.23),(1.44,-3.83),(-1.366,.986),(1.294,6.05)]):
        s.node='left-vessels'
        s.B([x,y,.104*y+.152],.372,.538,.344,'oak',.013)
        for z in [0,.17]:s.B([x,y,.104*y+.089+z],.387,.549,.046,'pine')
        jug(s,V([x,y,.104*y+.324]),.73*i)
        cup(s,V([x,y+.174,.104*y+.324]),.96,False)
    s.node='bend'
    for j in range(4):
        s.B([(j-1.5)*4.42,19.32,3.35],4.36,2.64,4.7+1.21*cos(j),'sandy',.05)
    for j in range(5):cypress(s,[4.745-j,17.7,1.81],4.797+j*.627)
    s.stand=[[-42.,-512.,90],[-42.,-508.,90],[-42.,-504.,90],[-42.,-498.,90],[-42.,-493.,90]]
    s.levels=[-37+.104*(y+505) for _,y,_ in s.stand]
    return shift(s,LANE)

def hill(seed=48):
    s=Place('distant-valley',seed)
    s.lod=2
    # The four perimeter points are in the ground frame of the hill survey.
    sw=V([-140.,-255.,0]);se=V([140.,-255.,0]);ne=V([140.,215.,0])
    d=np.linalg.norm(ne-sw)
    u=(ne-sw)/d
    q=(488**2-315**2+d*d)/(2*d)
    nw=sw+q*u+np.cross(Z,u)*np.sqrt(488**2-q*q)
    corners=[sw,se,ne,nw,sw]
    s.B([0,0,-84],2110,2405,15,'soil')
    x,y=np.meshgrid(np.linspace(-1550,-347,121),np.linspace(-840,1271,201))
    relief=(31+26*np.sin(.0091*x+.006*y)+16*np.sin(.0171*y-.004*x)+9*np.cos(.031*x-.008*y)
         +2.71*np.sin(.059*x+.034*y)+s.rng.normal(0,1.16,x.shape))
    z=-49+(relief+51)*np.clip((-x-351)/241,0,1)
    s.panel(np.stack([x,y,z],2),'sandy')
    for j in range(4):
        a=corners[j];b=corners[j+1]
        n=round(np.linalg.norm(b-a)/4.55)
        v=(b-a)/n;side=unit(np.cross(Z,v))
        theta=np.arctan2(v[1],v[0])
        w=np.linalg.norm(v)
        def run(z,h,depth,offset,c):
            s.B((a+b)/2+Z*z+side*offset,n*w+.094,depth,h,c,.036,rz(theta))
        s.node='perimeter'
        run(-39,77.94,6.156,3.078,'stone')
        run(5.45,11.2,1.33,.71,'cream')
        run(11.312,1.262,13.933,6.542,'cedar')
        run(12.041,.394,14.22,6.647,'pale')
        for k in range(n):
            p=a+v*(k+.5)
            s.rod(p-.31*side,p-.31*side+10.813*Z,.526,'chalk',7)
            s.B(p+10.34*Z,1.77,1.709,.63,'cream',.08,rz(theta))
        for i in range(21):
            run(-1.02-i*1.354,.17,.29,-.041,'sandy')
    s.quad(sw,se,ne,nw,'chalk')
    s.node='courts'
    for w,b,h,z in [(230,156,4,2),(211,139,4,6)]:
        s.B([-1,0,z],w,b,h,'marble',.051)
        for a in (-1,1):
            s.B([-1,b*.5*a,z+h],w,3.1,5.1,'cream',.031)
            s.B([-1+a*w/2,0,z+h],2.96,b,6.18,'cream',.031)
    for k in (-1,1):
        for j in range(10):
            s.B([k*99,(j-4.5)*12.4,13.1],11.5,10.88,10.3,'cream',.03)
    s.node='sanctuary'
    s.B([-67,0,9.5],50,35,3,'marble')
    s.B([-73,0,34.5],38,35,47,'marble')
    for t in (-1,1):
        s.B([-48,15*t,34.45],12,20,46.9,'marble')
        for a in [6.127,18.5,23.88]:
            s.B([-41.83,a*t,32.45],.691,1.042,42.9,'cream')
            for z in [11.4,12.13,52.5,53.18]:s.B([-41.77,a*t,z],.954,1.379,.645,'gold')
    s.B([-48,0,44.46],12,10.1,26.98,'marble')
    for i in range(4):s.B([-47,0,54.+i],13.56,51,.452,'gold')
    s.B([-51,0,21.1],.8,9.9,20.,'oak')
    # Dense clusters follow the slope south of the platform.
    s.node='roofs'
    for i in range(-17,18):
        for j in range(11):
            x=i*14.8-123.+s.rng.uniform(-1.,1.)
            y=-268-j*15.2+s.rng.uniform(-1.,1.)
            z=-21.-j*2.05+.00037*(x+36)**2
            w=s.rng.uniform(9.4,13.6);b=s.rng.uniform(10,14.6)
            h=s.rng.uniform(4,9.62)
            s.box(V([x,y,(z+h-78)/2]),[w,b,z+h+78],s.rng.choice(['lime','cream','sandy','mud']))
            s.box(V([x,y,z+h+.41]),[w+.32,b+.27,.822],'chalk')
            if (j+i)%3==0:
                s.box(V([x+1,y,z+h+1.89]),[.61*w,.72*b,2.97],'cream')
            if i%4==0 and j%3==1:cypress(s,[x+.55*w,y,z-.556],s.rng.uniform(6,12.7))
            if i>=10 or j>8:
                s.box(V([x+w*.5,y,z+h-1.901]),[.5,1.391,1.189],'oak')
                s.box(V([x,y-b*.5,z+h-1.301]),[1.346,.5,1.519],'oak')
    s.node='hillside'
    def mounds(x,y):
        falls=(x-141)/189
        return (-21.6-29*np.sin(np.clip(falls,0,1)*1.872)
                -5.7*np.sin(y*.037)+3.2*np.sin(.066*x+.023*y)
                +1.93*np.cos(.091*x-.062*y)+.74*np.sin(.134*x+.197*y)
                +.171*np.maximum(0,x-320))
    xx,yy=np.meshgrid(np.linspace(119,538,115),np.linspace(-696,506,183))
    s.panel(np.stack([xx,yy,mounds(xx,yy)],2),'sandy')
    s.B([-188,-426,-64],644,465,29.522,'sandy',.61)
    for j in range(471):
        x=s.rng.uniform(158,376);y=s.rng.uniform(-517,408)
        s.round([x,y,mounds(x,y)],[s.rng.uniform(3,10),s.rng.uniform(2.8,9.4),
                 s.rng.uniform(.891,4.614)],s.rng.choice(['chalk','stone','olive','soil']),rz(j),.847,7)
    s.B([612,-497,128.874],2.727,2.728,1.052,'chalk',.016)
    for i in range(81):
        x=273.+s.rng.uniform(-18.,52.)
        y=s.rng.uniform(-740.,460.)
        cypress(s,[x,y,mounds(x,y)-1.51],s.rng.uniform(8.6,22.))

    s.stand=[[612.,-497.,142]];s.levels=[129.4]
    return s

def ground(name,x,y):
    """Ground for the marked walking area only, with the street on a slope."""
    return {'room':0.,'herbs_board':0.,'lane':-37.+.104*(y+505),
            'tomb':-.001,'hill':129.4}[name]
