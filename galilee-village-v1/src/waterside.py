from common import *

def shore():
    s=Land('quay')
    # Heavy dry stone facing with a concealed core underneath the uneven courses.
    for j in range(12):
        y=1.5+j*.987
        base=min(-.15,.12-.103*y)
        s.brick('Jetty_core',[0,y,(.421+base)*.5],[1.48,1.,.421-base],BASALT)
        for x in [-.673,.673]:
            n=ceil((.47-base)/.339)
            d=(.474-base)/n
            for i in range(n):
                s.boulder('Mole',[x,y,base+(i+.5)*d],[.456,.996,d*1.061],c=BASALT*1.78)
        for k in range(2):
            s.dressed('Quay',[(-1+2*k)*.45,y,.532],[.9,.986,.174],BASALT*s.r.uniform(.91,1.99))
    for i in range(3):
        s.dressed('Rise',[0,.771-i*.41,.496-i*.125],[1.8,.449,.231],BASALT*1.68)
    for y in [3.4,7.4,11.4]:
        for x in [-.79,.79]:
            s.bar('Mooring',[x,y,-.48],[x,y,1.081],.091,cedar,WOOD,10)
            s.ball('Mooring',[x,y,1.08],[.092,.092,.036],cedar,10)
            s.band('Binding',[x,y,0],.111,.942,.071,STRAW,FLAT)
    # 5 m work boat, shallow floor and bent ribs. Each sheer rises at the ends.
    o=V([2.31,8.64,.063])
    for k in [-1,1]:
        u,t=np.meshgrid(lin(-1,1,40),lin(0,1,7))
        q=xyz(k*(.377+.483*np.sqrt(t))*(1.-.983*u*u),2.63*u,-.301+t*.691+.36*u**4)+o
        s.grid('Skiff',WOOD,q,u*2.71,t*.81,(cedar*(.823+.17*cos(t*17))[...,None]))
        for j in [3,6]:
            for a,b in zip(q[j],q[j,1:]):s.bar('Rails',a,b,.024,HONEY*.6,WOOD,5)
    u,t=np.meshgrid(lin(-1,1,40),[-1,1])
    s.grid('Strake',WOOD,xyz(.377*t*(1.-.983*u*u),2.63*u,-.301+.36*u**4)+o,u,t,cedar*.7)
    for y in [-1.41,0,1.41]:s.brick('Thwarts',o+[0,y,.286],[1.41*(1-y*y/7.8),.293,.062],cedar,WOOD)
    for j in [-1,1]:s.bar('Line',o+[0,2.63*j,.586],[.79,7.4+(4 if j>0 else 0),.978],.016,STRAW)
    for k in [-1,1]:
        for j in range(81):
            x=k*s.r.uniform(2.4,21.7);y=s.r.uniform(2.54,5.41)
            z=ground(x,y,'quay')
            s.boulder('Shingle',[x,y,z],s.r.uniform([.18,.19,.12],[.74,.5,.36]),x,c=BASALT*1.35)
    s.jar('Amphora')
    for x in [-5.84,-1.68]:
        s.bar('Rack',[x,.41,-.11],[x,.41,2.72],.062,cedar,WOOD,10,.057)
    s.bar('Rack',[-5.99,.41,2.514],[-1.52,.41,2.514],.052,cedar,WOOD,10)
    def net(u,v):
        return V([-5.78+u*4,.41-.229*v+.119*sin(3*pi*u)*v,
                  2.477-1.86*v-(.206+.14*v)*sin(pi*u)**2+.071*v*sin(u*19)])
    for j in range(35):
        for i in range(23):
            for k in (-1,1):
                if 0<=j+k<=34 and not (i==14 and j in (8,9)):
                    a,b=net(j/34,i/23),net((j+k)/34,(i+1)/23)
                    s.bar('Net',a,b,.0068,STRAW*.82,FLAT,4)
        if not j%2:
            s.ball('Floats',net(j/34,0),[.051,.06,.094],STRAW,7)
            s.ball('Weights',net(j/34,1),[.037,.046,.055],dark,7)
    for i in range(4):
        s.at('Amphora',[-5.42+.444*i,-.306,.355],i*.42,.87)
    # Four plaster-lined pools with a clear internal 0.50 x 0.50 footprint.
    for j in range(4):
        o=V([2.68+.71*j,.65,.321])
        s.brick('Pool_base',o+[0,0,.046],[.69,.69,.094],LIME,CUT)
        for i in [-1,1]:
            s.brick('Pool',o+[.293*i,0,.442],[.086,.674,.70],LIME,CUT)
            s.brick('Pool',o+[0,.293*i,.442],[.50,.086,.70],LIME,CUT)
        s.brick('Salt',o+[0,0,.594],[.499,.499,.112],marble,CUT)
        for i in range(6):
            p=o+[-.154+(i%3)*.145,-.098+.208*(i//3),.66+.011*i]
            s.ball('Catch',p,[.052,.133,.042],V([.225,.263,.246]),9)
            s.bar('Fin',p+[0,-.085,0],p+[-.038,-.166,0],.019,BASALT,FLAT,4,.003)
            s.bar('Fin',p+[0,-.085,0],p+[.038,-.166,0],.019,BASALT,FLAT,4,.003)
            s.bar('Skin',p+[0,.084,.032],p+[0,-.101,.028],.009,V([.09,.12,.156]),FLAT,5)
            s.ball('Eye',p+[.014,.081,.034],[.008]*3,void,6)
    for i in range(2):
        s.at('Amphora',[5.49,-.29+i*.73,.375],0,1.37)
    s.lamp('Quay_lamp',[-.614,2.182,.622])
    s.lamp('Salting_lamp',[4.84,.342,1.115])
    s.tree();s.at('Olive',[-8.,-.94,.24],.43,.94)
    figure(s);s.at('Scale_170',[.08,5.62,.617],-1.31)
    s.scatter(670,(-16,16,-5.3,4.1));s.horizon()
    s.lamp('Drying_light',[-2.223,-.114,.357])
    return s

def panel(s):
    # An interrupted rosette pavement along the eastern passage.
    for x in [-.49,.49]:
        for i in range(44):
            s.brick('Meander',[3.49+x,-2.43+i*.113,.102],[.109,.107,.011],red if (i//2)%2 else dark)
    for y in [-1.68,0,1.68]:
        s.ball('Rosette',[3.49,y,.106],[.39,.39,.008],dark,n=24)
        s.ball('Rosette',[3.49,y,.113],[.358,.358,.006],LIME,n=24)
        for j in range(8):
            t=pi*j/4
            s.brick('Rosette',[3.49+.176*cos(t),y+.176*sin(t),.123],[.265,.078,.012],red,FLAT,t)
        s.ball('Rosette',[3.49,y,.137],[.08,.08,.009],ochre,14)

def monument(s):
    for x in [-.232,.232]:
        for y in [-.18,.18]:s.dressed('Four_feet',[x,y,.064],[.118,.126,.128])
    s.dressed('Relief_stone',[0,0,.251],[.60,.50,.294],marble*.88)
    s.dressed('Relief_stone',[0,0,.382],[.604,.509,.046],marble)
    for i in range(3):
        u=np.linspace(-pi/2,pi/2,19)
        p=xyz((.043+i*.039)*sin(u),-.255,.324-(.063+i*.034)*cos(u))
        for a,b in zip(p,p[1:]):s.bar('Seven',a,b,.0073,LIME,CUT,6)
    for a,b in [((0,-.254,.146),(0,-.254,.343)),((-.067,-.254,.139),(0,-.254,.173)),((0,-.254,.173),(.067,-.254,.139))]:
        s.bar('Seven',a,b,.0084,LIME,CUT,8)
    for x in [-.192,.192]:
        s.ball('Flanking_jar',[x,-.252,.226],[.034,.014,.043],LIME,12)
        s.bar('Flanking_jar',[x,-.254,.243],[x,-.254,.305],.015,LIME,CUT,6)
    for j in range(12):
        t=2*pi*j/12
        s.brick('Petals',[.117*cos(t),.117*sin(t),.408],[.161,.032,.012],LIME,CUT,t)

def seated(s):
    name='Seated_170'
    # Faces -Y, seated at the rear wall. Seat bearing plane is z = .54 m.
    p=V([1.27,3.85,.54]);robe=V([.213,.103,.035])
    s.profile(name,p,[(.181,.003),(.164,.227),(.192,.531),(.159,.634),(.075,.658)],robe,CLOTH,14,.075)
    s.ball(name,p+[0,-.058,.774],[.102,.11,.137],cedar,12)
    s.ball(name,p+[0,-.041,.84],[.121,.108,.081],LIME,10)
    s.ball(name,p+[0,-.198,.079],[.183,.278,.079],robe,16,CLOTH)
    s.profile(name,p+[0,-.403,0],[(.199,-.347),(.166,-.111),(.159,.083),(.103,.126)],robe,CLOTH,14,.064)
    for j in [-1,1]:
        s.bar(name,p+[j*.08,-.394,.052],p+[j*.116,-.468,-.391],.096,robe,CLOTH)
        s.ball(name,p+[j*.115,-.524,-.401],[.071,.127,.044],dark,10)
        s.bar(name,p+[j*.167,0,.559],p+[j*.187,-.062,.235],.076,robe,CLOTH)
        s.bar(name,p+[j*.187,-.062,.235],p+[j*.118,-.284,.158],.049,cedar)
        s.ball(name,p+[j*.118,-.284,.158],[.057,.061,.046],cedar,8)

def hall():
    s=Land('hall');b=s.site()
    # Reading room to east, narrow side chamber and western vestibule.
    for y in [-4.65,4.65]:
        b.wall(-7.22,4.78,y,0,4.14,[(x,.91,2.59,3.57) for x in (-5.71,-2.46,.18,2.71)],d=.70,role='Basalt_shell')
    for x in [-6.87,-4.45,4.43]:
        holes=[opening(0,1.53,2.31)] if x<0 else [(-1.65,.69,2.57,3.49),(1.65,.69,2.57,3.49)]
        b.wall(-4.3,4.3,x,0,4.14,holes,d=.70,along=True,role='Hall')
    for x in [-2.47,2.47]:
        b.block([x,0,.057],[.619,7.12,.165],'basalt')
        for y in [-2.71,0,2.71]:b.column(x,y,.136,3.762,.218,'basalt')
    s.fit(b,'Synagogue',True)
    s.brick('Centre_floor',[-1.14,0,-.079],[11.44,9.01,.153],V([.94,.903,.84]),SOIL)
    for j in [-1,1]:
        s.brick('Raised',[j*3.28,0,.036],[1.61,8.54,.119],LIME,CUT)
        s.brick('Raised',[0,3.802*j,.036],[5.17,1.02,.119],LIME,CUT)
        s.brick('Seating_core',[0,3.928*j,.277],[7.099,.51,.358],BASALT)
        for i in range(10):
            s.dressed('Seat',[-3.24+i*.72,3.928*j,.473],[.714,.58,.134],BASALT*2.71)
        for i in range(12):
            if j<0 and 4<=i<=7:continue
            s.dressed('Seat',[3.764*j,-3.906+i*.71,.318],[.586,.704,.443],BASALT*2.24)
    # Fresco register on four walls. Leave the west threshold entirely clear.
    for j in [-1,1]:
        for axis in [0,1]:
            for i in range(8):
                if axis and j<0 and i in (3,4):continue
                u=(i-3.5)*.989
                def plaque(w,h,z,thick,c):
                    at=[u,(4.261-thick*.5)*j,z] if axis==0 else [(4.044-thick*.5)*j,u,z]
                    s.brick('Painted_plaster',at,[w,thick,h] if axis==0 else [thick,w,h],c)
                plaque(.987,1.681,1.385,.046,marble)
                plaque(.918,1.572,1.385,.052,dark*.28)
                plaque(.862,1.526,1.385,.058,LIME)
                plaque(.812,1.451,1.385,.063,[red,V([.071,.159,.206]),ochre,red][i%4]*.71)
                plaque(.984,.088,2.274,.042,red)
    for x in [-2.47,2.47]:
        s.brick('Architrave',[x,0,4.01],[.346,9.01,.264],cedar,WOOD)
        for y in [-2.71,0,2.71]:
            for z in [.43,2.921,3.007]:s.band('Pier_band',[x,y,0],.238,z,.046,red,FLAT,20)
    for i in range(13):
        s.brick('Ceiling',[-1.22,-4.56+i*.76,4.164],[12.1,.224,.246],cedar,WOOD)
    s.brick('Flat_roof',[-1.22,0,4.413],[12.12,10.11,.319],LIME,CUT)
    s.brick('Small_room',[-5.666,-2.88,1.493],[1.74,.27,3.019],BASALT)
    panel(s);monument(s);seated(s)
    figure(s,c=V([.092,.19,.187]));s.at('Scale_170',[-3.38,1.45,.096],2.86)
    for x,y in [(2.91,3.95),(-3.79,-2.62),(3.73,-2.212)]:
        s.lamp('Lamp',[x,y,.541])
    s.horizon();s.tree();s.at('Olive',[-11,-4,-.1],.7,1.14)
    return s
