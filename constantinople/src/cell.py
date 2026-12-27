"""Small cell. Coordinates in metres. The lamp remains cold in all lighting states."""
from atelier import *
from codex import book
TOP=.757
def timber(m):
    m.part='Desk'
    m.pose((-.09,.874,0))
    for i,width in enumerate([.173,.204,.181,.17]):
        y=sum([.173,.204,.181,.17][:i])-.364+width/2
        m.box((0,y,TOP-.024),(1.446+rand(-.003,.005),width-.00135,.048),'Timber',rand(.648,.87),.003)
        for k in [-1,1]:
            for yy in [-.048,.038]:
                m.turn((.619*k,y+yy,TOP),[(.004,.0001),(0,.0002)],'Timber',rand(.3,.76),12)
    for x in [-.617,.617]:
        for y in [-.291,.291]:
            m.box((x,y,.35),(.083,.079,.715),'Timber',rand(.47,.76),.008)
            m.box((x,y,.633),(.086,.085,.028),'Timber',.64,.005)
            for z in [.634,.178]:
                m.rod((x,y,z),(x,y+np.sign(y)*.041,z),.009,'Timber',.32)
        m.box((x,0,.672),(.059,.573,.099),'Timber',.55)
        m.box((x,0,.158),(.045,.527,.067),'Timber',.45)
    for y in [-.288,.288]:m.box((0,y,.668),(1.24,.048,.09),'Timber',.45)
    m.box((0,.003,.158),(1.245,.047,.074),'Timber',.55)
    m.pose((-.132,.157,0),-.17)
    m.part='Stool'
    for x in [-.162,.162]:
        for y in [-.141,.141]:
            m.turn((x,y,0),[(.015,-.004),(.024,.012),(.023,.041),(.020,.049),(.019,.12),
                (.023,.151),(.023,.17),(.018,.205),(.022,.31),(.025,.38),(.024,.407)],'Timber',rand(.5,.75),15)
        m.box((x,0,.35),(.041,.30,.066),'Timber',.6)
        m.rod((x,-.15,.16),(x,.15,.16),.014)
    for y in [-.141,.141]:
        m.box((0,y,.35),(.329,.041,.066),'Timber',.51)
        m.rod((-.17,y,.128),(.17,y,.128),.016)
    for j in range(2):
        m.box((0,(j-.5)*.177,.413),(.417,.176,.054),'Timber',.82,.012)
    m.pose((-1.653,.323,0),pi/2)
    m.part='Book_cupboard'
    for i in [-1,1]:
        m.box((.458*i,0,.833),(.055,.396,1.648),'Timber',.39)
        m.box((.446*i,-.172,.866),(.079,.06,1.674),'Timber',.68)
    for i in range(6):
        m.box(((i-2.5)*.15,.186,.88),(.149,.026,1.54),'Timber',.32)
    for z in [.127,.497,.867,1.237,1.616]:
        m.box((0,-.006,z),(.94,.368,.042),'Timber',.63)
        m.box((0,-.189,z-.011),(.834,.028,.032),'Timber',.41)
    m.box((0,0,1.683),(1.035,.485,.054),'Timber',.73,.008)
    m.box((0,-.225,1.642),(.986,.018,.029),'Timber',.49,.005)
    for i in [-1,1]:
        m.box((i*.203,-.219,.492),(.404,.03,.713),'Timber',rand(.43,.55))
        for k in [-1,1]:
            m.box((i*.203+k*.165,-.24,.485),(.067,.024,.694),'Timber',.66)
            m.box((i*.203,-.24,.485+k*.304),(.284,.024,.069),'Timber',.66)
            m.box((i*.34,-.257,.485+k*.295),(.183,.01,.026),'Iron',.92)
        m.rod((i*.064,-.245,.63),(i*.064,-.27,.63),.013,'Bronze',.7)
        m.tube([(i*.064+.025*cos(t),-.273,.605+.029*sin(t)) for t in np.linspace(0,2*pi,22)],.0034,'Bronze',.71)
    m.part='Stored_codices'
    for row in range(2):
        for side in [-1,1]:
            z=.89+.37*row
            for i in range([[3,2],[2,3]][row][side==1]):
                a=rand(-.072,.092)
                x=.198*side+rand(-.016,.025);y=rand(-.04,.04)
                w=rand(.218,.294);d=rand(.177,.24);h=rand(.044,.082)
                mat=rng.choice(['Leather','Timber'])
                c=rand(.32,.85)
                for s in [0,h-.01]:
                    m.box((x,y,z+s+.005),(w,d,.01),mat,c,.003,a)
                m.box((x,y,z+h/2),(w-.018,d-.013,h-.02),'Fibre',rand(.45,.78),.003,a)
                m.box((x+d*.492*sin(a),y-d*.492*cos(a),z+h/2),(w,.021,h),mat,c,.009,a)
                for k in [-1,1]:
                    m.box((x+k*w*.325*cos(a)+d*.545*sin(a),y-d*.545*cos(a)+k*.325*w*sin(a),z+h/2),
                          (.012,.006,h*.97),'Leather',c*1.08,.002,a)
                z+=h+.001
    m.pose()

def vessels(m):
    m.part='Water_jug'
    m.pose((.437,1.056,TOP),-.48)
    m.turn((0,0,0),[(0,0),(.049,0),(.052,.003),(.052,.013),(.049,.015),(.083,.046),(.097,.082),
        (.103,.123),(.097,.15),(.081,.179),(.058,.196),(.043,.21),(.036,.224),(.033,.253),(.034,.267),
        (.044,.275),(.045,.28),(.042,.286),(.033,.285),(.029,.276),(.027,.234),(.04,.202),(.084,.15),
        (.07,.065),(0,.027)],'Red_clay',.83,64,distort=.007)
    m.tube([(.03+.105*sin(t)**.71,0,.192+.067*cos(t)+.019*sin(2*t)) for t in np.linspace(.045,2.67,31)],.0128,'Red_clay',.865,15)
    for z,r in [(.201,.054),(.211,.044),(.224,.036),(.251,.034)]:
        m.turn((0,0,z),[(r-.001,-.002),(r+.0018,0),(r-.0008,.002)],'Red_clay',.76,61)
    m.pose((.156,.874,TOP))
    m.part='Inkwell'
    m.turn((0,0,0),[(0,0),(.026,0),(.028,.004),(.028,.01),(.031,.014),(.033,.029),(.03,.038),
        (.021,.046),(.019,.048),(.022,.052),(.022,.056),(.019,.058),(.014,.057),(.013,.051),(.019,.036),(.02,.02),(0,.018)],
        'Red_clay',vec([.26,.26,.32]),55,distort=.014)
    m.turn((0,0,0),[(.016,.043),(0,.041)],'Ink','150f0b',44)
    for i in range(3):
        m.turn((0,0,.011+i*.0021),[(.027,-.001),(.031+i*.0006,0),(.027,.001)],'Bronze',.49)
    m.pose((-.533,1.01,TOP),-.53)
    m.part='Clay_lamp'
    # Flattened pear-shaped reservoir, filling hole, pointed nozzle and charred wick.
    m.turn((0,0,0),[(0,0),(.017,0),(.018,.003),(.027,.009),(.032,.015),(.031,.018),(.026,.025),
        (.022,.027),(.019,.0284),(.012,.027),(.01,.03),(.008,.03),(.007,.025),(.009,.017),(.021,.013),(0,.005)],
        'Red_clay',.92,96,(1.12,1),.009,span=.137)
    m.turn((-.026,0,.022),[(.007,0),(.005,.012),(.003,.016),(0,.016)],'Red_clay',.8,32)
    m.turn((.034,0,.004),[(.003,0),(.013,.004),(.014,.012),(.013,.016),(.01,.019),(.005,.018),(.004,.009),(0,.008)],
            'Red_clay',.72,63,(1.41,1),.009,span=.123)
    for r in [.014,.019]:
        m.turn((0,0,.028),[(r-.001,-.001),(r,.0008),(r+.001,-.001)],'Red_clay',.88,42,(1.12,1))
    for a in np.linspace(.45,2*pi-.45,31):
        base=vec([.022*cos(a),.0195*sin(a),.0262])
        end=vec([.0312*cos(a),.0276*sin(a),.0215+.00038*cos(11*a)])
        d=np.linalg.norm(end-base)
        m.turn(base,[(0,0),(.00068,.001),(.00109,d*.51),(.00071,d-.0009),(0,d)],
               'Red_clay',.92+.064*sin(41*a),11,R=frame(end-base),span=.134)
    # Char at the tip. Fibre ends narrow and curl over the lip.
    for k in range(9):
        t=np.linspace(0,1,15)
        a=t*2.3+k*2*pi/9
        x=.035+.013*t+.0016*t*t*sin(k*5)
        y=.00131*np.cos(a)
        z=.015+.011*np.sin(1.85*t)+.00123*np.sin(a)+.00032*t*sin(43*k)
        m.tube(np.stack([x,y,z],1),.00115*(1-t**7*.99),'Charcoal',
               ['221912','492c17','201916','37251a'][k%4],6)
    m.pose()

def reed(m):
    m.part='Reed_pen'
    m.pose((.102,.756,TOP+.00304),.274)
    # Long axis starts at the nib. Hollow at the other end, with a thin epidermis.
    R=vec([[0,0,1],[1,0,0],[0,1,0]])
    m.turn((0,0,0),[(.00284,.017),(.003,.021),(.00298,.084),(.00304,.086),
        (.00291,.087),(.00293,.1148),(.00283,.115),(.00213,.115),(.002,.114),(.0021,.017)],
        'Fibre',.9,36,distort=.014,R=R,span=.119)
    for i in range(28):
        a=2*pi*i/28
        m.rod((.018,.00292*cos(a),.00291*sin(a)),(.114,.0029*cos(a),.0029*sin(a)),
              rand(.000037,.000096),'Fibre',rand(.31,.8),count=4)
    for k in [0,.0015]:
        m.turn((.085+k,0,0),[(.00291,0),(.00312,.00045),(.003,.0009)],'Fibre',.44,24,R=R)
    for side in [-1,1]:
        t,a=np.meshgrid(np.linspace(0,1,24),np.linspace(.023,pi,17))
        phi=a*(.073+.927*t**.85)
        p=np.stack([t*.017,side*.00286*np.sin(phi),-.00286*np.cos(phi)],2)
        c=linear(tint('ddad66'))*np.clip((t-.12)*5,.015,1)[...,None]
        m.skin('Charcoal',p,None,c,side>0)
    m.pose()

def olives(m):
    m.part='Olive_wood'
    tree=vec([(-1.252,2.77,-.51),(-1.27,2.83,.34),(-1.07,2.81,.77),(-1.156,2.79,1.13),(-1.035,2.72,1.29)])
    # A deeply ribbed bole. Build UVs in arc length around each cross-section.
    t,v=np.meshgrid(np.linspace(0,2*pi,89),np.linspace(0,4,92))
    cent=np.stack([np.interp(v,np.arange(5),c) for c in tree.T],2)
    r=np.interp(v,np.arange(5),[.18,.143,.123,.111,.086])
    r*=1+.096*np.sin(8*t+v*.87)+.074*np.cos(13*t-v*1.4)+.035*np.sin(32*t+v)
    cent[:,:,0]+=r*np.cos(t);cent[:,:,1]+=r*np.sin(t)
    m.skin('Limestone',cent,np.stack([t/(2*pi),v*.8],2),vec([.156,.138,.111])*(1+.21*np.cos(13*t-v*1.4))[...,None])
    blades=[];colors=[];indices=[]
    def leafy(a,b,rad=.0048):
        m.rod(a,b,rad,'Timber',.35,.0008,count=5)
        d=unit(b-a)
        t=frame(d)
        phase=rand(0,pi*2)
        for it in range(8):
            A=a+(b-a)*(it+.6)/8
            for j in [-1,1]:
                angle=phase+it*1.41+rand(-.23,.23)
                axis=(t[:,0]*cos(angle)+t[:,1]*sin(angle))*j
                B=A+unit(.67*d+axis)*rand(.055,.104)
                U=unit(np.cross(B-A,unit(vec([rand(-.9,.9),rand(-.9,.9),.87]))))
                wide=rand(.006,.012)*U
                mid=.52*(A+B)+vec([0,0,.004])
                n=len(blades)
                blades.extend([A,A*.48+mid*.52+wide*.77,mid+wide,B,mid-wide,.48*A+mid*.52-wide*.77,mid+vec([0,0,.003])])
                col=linear(tint(rng.choice(['667433','627037','708046','89935a','93a070','556735'])))*rand(.66,1.1)
                colors.extend([col]*6+[col*1.16])
                indices.extend((n+l,n+(l+1)%6,n+6) for l in range(6))
    for k,tip in enumerate([(-1.27,2.56,2.59),(-.053,2.49,1.82),(-.50,2.49,2.81),(.78,2.52,2.28),(-1.72,2.45,1.54),(-.46,2.37,1.22)]):
        a=tree[-1] if k!=5 else tree[2]
        end=vec(tip)
        b=a*.4+end*.6+vec([.061,0,rand(-.22,.09)])
        m.tube([a,b,end],[.058,.031,.009],'Limestone',vec([.182,.156,.13]))
        for i in range(12):
            g=rand(.13,1.02)
            x=a+(b-a)*2*g if g<.5 else b+(end-b)*(2*g-1)
            y=x+rand(-1,1,3)*[.435,.35,.298]
            m.rod(x,y,.009,'Timber',.376,.003,7)
            for j in range(4):
                p=x+(y-x)*rand(.41,1)
                q=p+rand(-1,1,3)*[.211,.122,.19]+vec([0,0,.084])
                leafy(p,q)
    # Near twigs crossing the morning ray from the folio.
    m.rod(tree[-1],(-1.227,2.529,1.55),.023,'Limestone',.146,.011,12)
    for tip in [(-.758,2.09,1.472),(-.928,2.16,1.391),(-1.12,2.136,1.556)]:
        x=vec([-1.227,2.529,1.55])
        m.rod(x,tip,.007,'Timber',.38,.0015)
        for l in range(4):
            p=.27*x+.73*vec(tip)
            leafy(p,vec(tip)+rand(-.124,.124,3))
    # Smaller secondary canopy beyond the foremost branches.
    for branch in range(6):
        foot=vec([1.55,3.35,-.46])
        b=vec([rand(.06,1.21),rand(2.985,3.73),rand(.84,2.35)])
        a=foot*.39+b*.61+rand(-.18,.18,3)
        m.tube([foot,a,b],[.056,.031,.009],'Limestone',.15,10)
        for k in range(12):
            base=b+(a-b)*rand(0,.88)
            tip=base+rand(-.274,.38,3)
            m.rod(base,tip,.006,'Limestone',.11,.0018,7)
            for l in range(4):leafy(tip,tip+rand(-.236,.236,3))
    m.part='Olive_leaves'
    m.add('Leaf',blades,indices,c=colors)
    m.part='Ground_outside'
    m.box((0,8,-.47),(26,13,.03),'Limestone',.352)
    for k in range(5):
        x=rand(-3,2)
        m.box((x,rand(6.3,10),-.5),(rand(.95,3.35),rand(1,2),rand(.86,1.6)),'Limestone',rand(.48,.86),.042)

def furnish(m):
    timber(m)
    vessels(m)
    reed(m)
    book(m,(-.117,.791,TOP),.084)
    olives(m)
