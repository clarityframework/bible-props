from common import *

def cereals(s):
    for k in range(3):
        name='Barley%d'%k
        for i in range(9):
            q=V([*s.r.uniform(-.215,.215,2),-.061])
            tip=q+V([s.r.uniform(-.101,.134),.024,s.r.uniform(.623,.85)])
            tone=STRAW*s.r.uniform(.76,1.42)
            s.bar(name,q,tip,.0066,tone,LEAF,4,.0035)
            s.bar(name,tip,tip+[.029,0,.11],.019,tone,LEAF,5,.004)
            for j in (-1,1):
                a=tip+.008*j*X
                s.bar(name,a,a+[.023+j*.021,0,.133],.0026,HONEY,LEAF,3,.001)
                s.bar(name,q+.37*(tip-q),q+.63*(tip-q)+.141*j*X,.012,PLANT,LEAF,3,.001)
    for j in range(280):
        x,y=s.r.uniform([1.22,-6.22],[10.63,-2.42])
        s.at('Barley%d'%(j%3),[x,y,-.012],x,1.)
    for j in range(318):
        x,y=s.r.uniform([-10.43,3.85],[3.51,7.34])
        s.at('Barley%d'%(j%3),[x,y,1.436],y,.95)
    for i in range(13):
        p=V([*s.r.uniform(-.3,.3,2),0])
        d=unit(s.r.normal([0,0,1],[1,.86,.4]))*.746
        s.bar('Thorns',p,p+d,.018,dark,WOOD,5,.006)
        for j in range(5):
            u=p+d*s.r.uniform(.25,.85)
            v=u+unit(s.r.normal(size=3))*.317
            s.bar('Thorns',u,v,.01,cedar,WOOD,4,.002)
            s.bar('Thorns',v,v+[.012,.011,.088],.012,STRAW,WOOD,4,.001)
            s.ball('Thorns',u*.37+.63*v,[.059,.073,.046],PLANT*.63,5,LEAF)
    for j in range(21):
        x,y=s.r.uniform([-3.08,-6.11],[.002,-2.65])
        s.at('Thorns',[x,y,0],y,s.r.uniform(.74,1.35))
    for i in range(124):
        x,y=s.r.uniform([-7.15,-6.23],[-3.73,-2.32])
        s.boulder('Stony',[x,y,.019],s.r.uniform([.157,.21,.096],[.395,.45,.279]),x)
    s.brick('Wayside',[-8.51,-4.52,-.026],[1.62,4.92,.082],LIME*.87,SOIL)
    for j in range(72):
        s.ball('Seed',[-8.72+s.r.uniform(-.32,.36),-5.65+s.r.uniform(-.47,.75),.020],[.006,.009,.005],HONEY,5)
    # Branching, head-trained vines and close bunches.
    s.bar('Vine',[0,0,-.11],[.096,0,.812],.052,cedar,WOOD,7,.031)
    for j in range(6):
        a=j*2.399;v=V([cos(a),sin(a),0])
        p=v*.533+Z*.952
        s.bar('Vine',[.08,0,.65],p,.024,cedar,WOOD,6,.009)
        for i in range(9):
            r=p+s.r.uniform(-.18,.18,3)
            s.ball('Vine',r,[.179,.116,.093],PLANT*s.r.uniform(.66,1.78),6,LEAF)
        if j%2==0:
            for i in range(12):
                r=p+V([.054*cos(2.4*i),.053*sin(2.4*i),-.064-i*.016])
                s.ball('Vine',r,[.037]*3,V([.065,.022,.054]),5)
    for x in np.arange(-9.4,10.7,1.85):
        for y in [-.93,1.1,9.34,11.48]:
            if y<3 and x>2.3:continue
            s.at('Vine',[x,y,ground(x,y,'farm')],x+y,s.r.uniform(.79,1.17))

def presses(s):
    o=V([4.55,.26,.687])
    s.dressed('Wine_floor',o+[0,0,.19],[2.96,2.31,.391])
    for x in [-1,1]:
        s.dressed('Wine_rim',o+[x*1.448,0,.472],[.179,2.28,.217])
    s.dressed('Wine_rim',o+[0,1.07,.472],[2.8,.188,.217])
    for j in [-1,1]:s.dressed('Wine_rim',o+[j*.746,-1.07,.473],[1.31,.185,.216])
    for i in range(58):
        x,y=s.r.uniform([-.98,-.72],[.8,.59])
        base=o+[x,y,.432]
        s.bar('Stem',base,base+[.134,.072,.007],.003,PLANT,LEAF,4)
        for j in range(15):
            b=base+V([.075*cos(2.4*j),.061*sin(2.4*j),s.r.uniform(-.014,.033)])
            s.ball('Fruit',b,[.026,.026,.028],V([.074,.012,.031])*s.r.uniform(.41,1.51),6)
    s.ball('Must',o+[0,-.36,.396],[.918,.622,.01],V([.115,.016,.022]),32)
    for j in [-1,1]:
        s.dressed('Runoff',o+[j*.093,-1.242,.389],[.047,.503,.134])
    s.dressed('Runoff',o+[0,-1.255,.34],[.154,.502,.055])
    c=o+[0,-1.59,0]
    s.profile('Vat',c,[(.449,0),(.449,.28),(.397,.28),(.369,.103),(.012,.087)],LIME,CUT,24)
    s.ball('Juice',c+[0,0,.137],[.378,.378,.014],V([.219,.018,.037]),22)
    o=V([8.92,.29,.693])
    s.profile('Crushing_basin',o,[(.826,.007),(.894,.182),(.894,.396),(.786,.396),(.751,.257),(.084,.243)],LIME,CUT,32)
    # Durable stone wheel with a through shaft.
    a,v=np.meshgrid(lin(0,2*pi,36),np.arange(5))
    radius=V([.092,.417,.454,.417,.092])[v]
    q=V([-.157,-.155,0,.155,.157])[v]
    s.grid('Mill_wheel',LEDGE,xyz(q+.311,radius*cos(a),.711+radius*sin(a))+o,a*.391,v*.129,BASALT*1.75)
    s.bar('Axle',o+[-.47,0,.703],o+[1.699,0,.703],.078,cedar,WOOD)
    s.bar('Hub',o+[0,0,.14],o+[0,0,.811],.083,cedar,WOOD)
    for j in range(48):
        p=s.r.uniform(-.57,.57,2)
        if np.linalg.norm(p)<.682 and abs(p[0]-.31)>.21:s.ball('Olives',o+[*p,.275],[.026,.026,.021],PLANT*.54,6)
    o=V([8.71,4.84,1.412])
    s.dressed('Oil_slab',o+[0,0,.148],[2.56,1.41,.314])
    for i in range(6):
        s.profile('Press_mats',o,[ (.376,.31+i*.069),(.439,.347+i*.069),(.377,.38+i*.069)],STRAW*(.83+.17*(i%2)),FLAX,24)
    for y in [-.267,.267]:
        s.brick('Press_upright',o+[-1.12,y,.879],[.241,.249,1.698],cedar,WOOD)
    s.bar('Lever',o+[-1.29,0,.926],o+[2.63,0,.735],.15,cedar,WOOD)
    s.bar('Lever_pin',o+[-1.12,-.538,.923],o+[-1.12,.538,.923],.068,dark,WOOD)
    s.dressed('Press_weight',o+[2.36,0,.253],[.614,.497,.474])
    s.bar('Lashing',o+[2.36,0,.417],o+[2.36,0,.831],.046,STRAW)

def fields():
    s=Land('farm')
    for i in range(5):
        y=-2+5*i
        for a,b in [(-12.5,-9.5),(-7.5,13.5)]:s.fence('Terrace',[a,y,0],[b,y,0],i*.72-.091,.852,.514)
        for j in range(4):s.dressed('Field_step',[-8.5,y-.96+j*.308,i*.72+j*.09+.046],[1.94,.331,.21+.18*j])
    cereals(s);presses(s)
    # Hollow watchtower with an approachable opening, an upper floor and shade.
    for j in range(15):
        for i in range(18):
            if j<7 and i in (0,1,17):continue
            t=(i+.46*(j%2))*pi/9
            r=1.58-.013*j
            s.boulder('Lookout',[8+r*sin(t),10-r*cos(t),2.29+.254*j],[r*.351,.497,.273],t)
    s.brick('Lookout_floor',[8,10,6.041],[2.99,2.99,.18],cedar,WOOD)
    for i in [-1,1]:
        for j in [-1,1]:
            s.bar('Shade',[8+i*1.19,10+j*1.19,5.99],[8+i*1.19,10+j*1.19,8.09],.068,cedar,WOOD)
    for i in range(26):s.bar('Shade',[6.19,8.38+i*.131,8.074],[9.81,8.38+i*.131,8.161],.087,STRAW,WOOD)
    figure(s);s.at('Scale_170',[7.86,9.36,6.14],pi/2);s.at('Scale_170',[-8.5,-2.48,.517],-pi/2)
    s.tree()
    for i in range(10):s.at('Olive',[-11.76,1.68*i-4.71,i//3*.69-.18],i,1.2)
    s.scatter(395);s.horizon();s.lamp('Oil',[8.79,8.86,6.141])
    return s

def fold():
    s=Land('fold')
    for a,b in [((-1,-4),(-6,-4)),((-6,-4),(-8,0)),((-8,0),(-7,5)),((-7,5),(-3,7)),
                ((-3,7),(2,6)),((2,6),(4,3)),((4,3),(3,-4)),((3,-4),(.35,-4))]:
        s.fence('One_gate',[*a,0],[*b,0],-.116,1.32,.65)
    s.tree()
    for x,y in [(-7.4,-4.68),(-5.4,4.68),(-8.1,4.37),(-8.4,-2.4)]:
        s.at('Olive',[x,y,-.145],x)
    figure(s);s.at('Scale_170',[-.32,-3.89,0],pi*.36)
    s.lamp('Oil',[.56,-3.948,1.219])
    for i in range(2):
        label='Fleece'+str(i)
        cream=LIME*(.71+.21*i)
        s.ball(label,[0,0,.495],[.473,.242,.314],cream,12)
        for k in range(16):
            a=2.4*k;p=V([.361*cos(a),.184*sin(a),.586+.137*sin(3*a)])
            s.ball(label,p,[.125,.084,.114],cream*.923,6)
        for j in [-1,1]:
            for h in [-1,1]:s.bar(label,[.272*j,.121*h,-.03],[.289*j,.133*h,.44],.051,dark,FLAT,7,.069)
            s.ball(label,[.53,.147*j,.715],[.078,.076,.043],dark,7)
            s.ball(label,[.585,.087*j,.696],[.019]*3,void,6)
        s.ball(label,[.54,0,.636],[.139,.114,.161],dark,10)
        s.ball(label,[.636,0,.549],[.095,.09,.084],dark,8)
    for i in range(19):
        s.at('Fleece'+str(i%2),[-5.26+1.496*(i%5),-2.63+(i//5)*1.96+s.r.uniform(-.31,.31),0],s.r.uniform(-pi,pi),s.r.uniform(.74,1.14))
    # Stone threshing floor set into a second crest.
    o=V([9.47,1.2,.014])
    v,t=np.meshgrid(lin(0,2*pi,80),[.002,4.37,4.52])
    p=xyz(cos(v)*t,sin(v)*t,np.where(t<4.4,.018,-.41))
    s.grid('Threshing',SOIL,p+o,p[...,0],p[...,1],LIME*.94)
    for j in range(56):
        a=2*pi*j/56
        s.boulder('Threshing_edge',o+V([4.49*cos(a),4.49*sin(a),.028]),[.338,.491,.207],a)
    for i in range(596):
        v=s.r.uniform(-3.16,3.16,2)
        if np.linalg.norm(v)>3.2:continue
        p=o+[*v,.037+s.r.uniform(0,.062)]
        s.bar('Chaff',p,p+s.r.uniform([-.289,-.181,0],[.182,.241,.031]),.009,HONEY*s.r.uniform(.57,1.04),WOOD,4)
    for j in range(18):
        p=o+[1.42+.873*cos(j),1.86+.84*sin(j),.021]
        for i in range(6):
            s.bar('Sheaves',p+s.r.uniform(-.13,.13,3),p+[.1*cos(i),.1*sin(i),.967],.038,STRAW,LEAF,5)
        s.band('Binding',p,.138,.539,.057,dark,WOOD)
    s.at('Scale_170',o+[.1,-.376,.042],-1.)
    s.scatter(221);s.horizon()
    return s
