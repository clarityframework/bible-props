from rooms import *

def counter():
    # One continuous low worktop with a real cut-out for the bowl.
    id='Counter'
    for a,b in [(1.59,2.514),(3.361,4.591)]:
        box(id,((a+b)/2,1.971,.889),(b-a,.672,.048),(.591,.54,.448),'White',.006,0,.529)
    for y,d in [(1.684,.098),(2.253,.117)]:
        box(id,(2.937,y,.889),(.863,d,.048),(.591,.54,.448),'White',.006)
    box(id,(3.076,1.992,.351),(2.997,.584,.696),.531,'Oak')
    for i in range(6):
        x=1.838+i*.496
        box(id,(x,1.679,.478),(.491,.059,.764),(.409,.546,.495),'White',.005,0,.519)
        for s in [-1,1]:
            box(id,(x+s*.19,1.64,.482),(.06,.022,.682),(.407,.553,.507),'White')
        for z in [.155,.793]:
            box(id,(x,1.64,z),(.377,.022,.06),(.407,.553,.507),'White')
        pole(id,'Steel',(x,1.655,.715),(x,1.608,.715),.013,brass)
        pole(id,'Oak',(x,1.607,.715),(x,1.59,.715),.027,.83,16)
    id='Sink'
    x,y=2.937,1.962
    box(id,(x,y,.72),(.841,.463,.042),.49,'Steel',.018)
    for s in [-1,1]:
        for z,w in [(.82,.022),(.907,.064)]:
            h=.184 if w<.03 else .023
            box(id,(x+s*.417,y,z),(w,.489,h),iron,'Steel',.009)
            box(id,(x,y+s*.227,z),(.862,w,h),iron,'Steel',.009)
    pole(id,'Steel',(x,2.161,.917),(x,2.161,1.178),.019,.81,24)
    tube(id,'Steel',[(x,2.044+.117*cos(t),1.175+.117*sin(t)) for t in np.linspace(0,pi,28)],.018,.718,16)
    pole(id,'Steel',(x,1.927,1.133),(x,1.927,1.177),.022,.351,24)
    for dx in [-.139,.139]:
        pole(id,'Steel',(x+dx,2.152,.911),(x+dx,2.152,.974),.018,iron)
        pole(id,'Steel',(x+dx,2.152,.964),(x+dx*1.531,2.152,1.019),.014,iron)
    pole(id,'Steel',(x,1.962,.744),(x,1.962,.745),.047,.177,32)
    for i in range(5):
        m=spin(i*.21)@axis(.022+.004*i)
        pos=V([2.805+R(-.004,.004),1.96+R(-.004,.004),.751+.022*i])
        lathe('Plates','Enamel',pos,[(.001,0),(.084,0),(.101,.006),(.121,.015),(.144,.041),(.14,.046),(.117,.024),(.087,.011),(.001,.01)],ivory if i!=3 else blue,52,m)
        ring('Plates','Enamel',pos+m@[0,0,.04],.137,blue,.002,m)
        if i==4:
            for j in range(21):
                a,r=R(0,6.28),R(.022,.096)
                p=pos+m@[cos(a)*r,sin(a)*r,.0116]
                pole('Crumbs','Cotton',p,p+.002*m[:,2],R(.001,.007),umber,5)
    glass('Rinse',3.209,2.049,.746,.043,.163)
    pos=V([3.139,1.86,.75])
    lathe('Cup','Enamel',pos,[(.001,0),(.039,0),(.058,.129),(.052,.131),(.034,.011),(.001,.011)],blue,37)
    tube('Cup','Enamel',[pos+[.039+.048*cos(t),0,.069+.046*sin(t)] for t in np.linspace(-1.61,1.537,19)],.009,blue,8)
    pole('Cup','Enamel',pos+[0,0,.012],pos+[0,0,.027],.034,umber,28)
    for x in [2.587,2.973]:
        tube('Spoons','Steel',[(x,1.843,.807),(x+.031,1.953,.796),(x+.026,2.063,.788)],.005,iron,9)
        lathe('Spoons','Steel',(x+.026,2.066,.788),[(.001,-.013),(.021,0)],iron,24,stretch=(1,1.494))
def kettle():
    x,y,z=3.971,1.929,.914
    id='Kettle'
    box('Hob',(x,y,.927),(.614,.507,.026),(.084,.087,.082),'Steel',.006)
    for k in [.156,.183]:
        ring('Hob','Steel',(x,y,.946),k,.354,.004)
    lathe(id,'Enamel',(x,y,.951),[(.001,0),(.114,0),(.137,.011),(.153,.056),(.149,.118),(.127,.175),(.083,.202),(.081,.219),(.063,.219),(.001,.212)],(.628,.709,.676),56)
    ring(id,'Steel',(x,y,1.166),.082,.467,.005)
    lathe(id,'Steel',(x,y,1.173),[(.084,0),(.061,.014),(.01,.023)],.719,46)
    pole(id,'Oak',(x,y,1.186),(x,y,1.222),.026,.285,18)
    tube(id,'Steel',[(x+.136*cos(t),y,1.061+.283*sin(t)) for t in np.linspace(0,pi,36)],.011,iron,10)
    tube(id,'Oak',[(x+.138*cos(t),y,1.061+.283*sin(t)) for t in np.linspace(.86,pi-.86,28)],.021,.332,13)
    base=V([x-.111,y,1.012])
    m=frame([-.78,0,.86])
    lathe(id,'Enamel',base,[(.048,0),(.045,.058),(.024,.173),(.028,.184),(.023,.187),(.02,.149)],(.675,.746,.712),28,m)
    pole(id,'Steel',base+m@[0,0,.176],base+m@[0,0,.179],.0215,ink,20)
def sill():
    x,y,z=3.617,2.223,1.061
    lathe('HerbPot','Earth',(x,y,z),[(.001,0),(.081,0),(.109,.159),(.123,.16),(.122,.184),(.103,.188),(.1,.146)],(.773,.294,.123),48)
    pole('HerbPot','Earth',(x,y,z+.139),(x,y,z+.158),.102,.102,42)
    for i in range(19):
        a=2.39996*i
        m=spin(a)
        length=R(.11,.341)
        base=V([x,y,z+.156])+m@[R(.003,.079),0,0]
        top=base+m@[R(.037,.104),0,length]
        pole('Herb','Leaf',base,top,.0028,olive,7,.0015)
        for j in range(6):
            c=base+(top-base)*(.27+j*.142)
            a,b=np.meshgrid(np.linspace(-1,1,5),np.linspace(0,1,10))
            p=np.stack([.068*b,(1-a*a)*.002+a*np.sin(b*pi+.031)*R(.012,.027),.028*np.sin(b*pi)+.019*b-.006*a*a],2)
            fabric('Herb',p@(m@spin(2.4*j)).T+c,'Leaf',V([.207,.37,.14])*R(.43,1.31))
    # Round dial, no numerals.
    x,y,z=4.291,2.281,1.883
    pole('Dial','Oak',(x,y+.038,z),(x,y-.011,z),.145,.491,56)
    pole('Dial','Enamel',(x,y-.012,z),(x,y-.019,z),.132,ivory,56)
    for i,a in enumerate(np.linspace(-2.53,2.53,31)):
        q=V([sin(a),0,cos(a)])
        p=V([x,y-.023,z])
        pole('Dial','Ink',p+q*(.095 if i%5==0 else .112),p+q*.121,.002,ink,6)
    pole('Dial','Enamel',p,p+[-.101,-.003,.025],.005,(.686,.065,.028))
    pole('Dial','Steel',p,p+[0,-.019,0],.014,.441,12)
    x,y,z=1.921,2.29,1.726
    box('Calendar',(x,y,z),(.349,.019,.516),(.756,.709,.586),'Cotton')
    box('Calendar',(x,y-.011,z+.177),(.343,.004,.146),(.26,.382,.377),'Cotton')
    for i in range(7):
        for j in range(5):
            # Abstract marks below reading size.
            box('Calendar',(x+(i-3)*.044,y-.013,z+.037-.054*j),(.015,.004,.009),umber if i==0 else grey,'Cotton',.001)
    for i in range(14):
        ring('Calendar','Steel',(x-.15+i*.023,y-.004,z+.26),.011,.353,.001,roll(pi/2))
def kitchen():
    counter()
    kettle()
    sill()
    # Wrinkled cloth hung over the end of the counter.
    a,b=np.meshgrid(np.linspace(-1,1,45),np.linspace(0,1,62))
    x=2.193+.172*a-.035*b
    y=1.628+.217*np.maximum(0,1-3*b)+.016*np.sin(a*13+b*4)
    z=.929+.01*np.cos(a*11+b)-.53*np.maximum(0,b-.33)
    fabric('Towel',np.stack([x,y,z],2),'Cotton',(.747,.73,.586),1,.002,([-4,-7,2],blue))
    for y in [.341,1.186]:
        box('Pantry',(4.396,y,1.846),(.477,.822,1.089),(.61,.632,.545),'White')
        pole('Pantry','Steel',(4.141,y-.271,1.478),(4.141,y-.271,1.63),.011,.57,12)
    box('Pantry',(4.387,.723,.448),(.492,1.82,.894),(.47,.593,.533),'White')
    box('Pantry',(4.351,.723,.905),(.611,1.845,.048),.939,'Earth')
