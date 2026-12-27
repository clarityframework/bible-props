from rooms import *
def duvet():
    # Mattress top at .544. Irregular perimeter curling under its own weight,
    # depressed channel and a doubled-back upper edge.
    a,b=np.meshgrid(np.linspace(-1,1,179),np.linspace(0,1,157))
    def folds(x,y):
        long=0
        for cx,cy,width,length,angle,h in ridges:
            dx,dy=x-cx,y-cy
            u=(dx*cos(angle)+dy*sin(angle)+.01*np.sin(dy*17+dx*8))/width
            v=(-dx*sin(angle)+dy*cos(angle))/length
            long+=h*np.exp(-v*v)*(np.exp(-u*u)-.48*np.exp(-((u-1.56)*1.347)**2))
        return long+.005*np.sin(23*y+15*x+.57*np.sin(36*x))+.0041*np.sin(y*41-8*x)+.0023*np.sin(x*66-y*31)
    ridges=[(R(-.81,.78),R(-.37,1.39),R(.018,.079),R(.12,.53),R(-1.45,1.57),R(.012,.067)) for _ in range(47)]
    lip=1.031-.357*a+.054*np.sin(a*4.3-.88)+.036*np.sin(a*8.8)
    x=a*.991+.054*np.sin(3*b-1.2)+.029*np.sin(9*b+a*2)
    y=-.499+b*(lip+.499)+.016*np.sin(8*a+2*b)
    sx,sy=np.maximum(0,np.abs(x)-.689),np.maximum(0,-.119-y)
    depth=np.hypot(sx,sy)
    h=np.exp(-((x-.187)**2/.143+(y-.683)**2/.212))
    end=np.exp(-((1-b)/.111)**2)
    raised=.079*end*(.76+.38*np.sin(a*6))+.025*np.sin(9*x+2*y)*np.sin(2*y+3*x)
    crease=folds(x,y)
    z=.669-.067*h+raised+.015*np.sin(13*y+x*7)+.74*crease-.893*depth
    xx=x-np.sign(x)*sx*(.827+.162*np.sin(y*24))+depth*.035*np.sin(y*44+3*x)
    yy=y+sy*(.79+.158*np.sin(x*22))
    p=np.stack([xx-2.96,yy,z],2)
    cotton=V([.744,.691,.553])
    fabric('Quilt',p,'Cotton',cotton,.92,.007)
    # Rolled-back pale underside with an irregular stitched hem.
    k=53
    q=p[-k:][::-1].copy()
    u=np.linspace(0,1,k)[:,None]
    q[:,:,1]+=np.sin(pi*u)*(.063+.042*np.cos(a[:k]*4))
    q[:,:,0]+=.059*np.sin(u*1.88)*np.cos(a[:k]*2.94+u)
    q[:,:,2]+=np.sin(pi*u**.71)*(.072+.019*np.cos(10*a[:k]))+.02*u
    q[:,:,2]+=.006*np.sin(11*a[:k]+4*u)*u+.012*np.sin(13*a[:k]-5*u)*np.sin(u*pi)
    fabric('Turnback',q,'Cotton',(.968,.924,.816),1,.0047,([-4,-8],(.366,.475,.417)))
    for seam in [p[:,0],p[:,-1],p[0]]:
        shell=seam[None,:,:].copy()
        down=np.linspace(0,1,6)[:,None]
        q=shell+np.stack([.004*np.sin(down*pi)+0*seam[:,0],-.008*np.sin(down*pi)+0*seam[:,0],
                                   -.032*down+0*seam[:,0]],2)
        fabric('Quilt',q,'Cotton',cotton)
    # Worn blanket pulled diagonally at the foot.
    f=p[6:35].copy()
    i,j=np.meshgrid(np.linspace(-1,1,f.shape[1]),np.linspace(0,1,len(f)))
    f[:,:,2]+=.03+.014*np.sin(i*22+j*6)+.006*np.cos(i*17-j*2)
    f[:,:,1]+=.011*np.sin(i*5)+.012*i-.045
    f[:,:,0]+=.043
    fabric('FootThrow',f,'Knit',(.184,.333,.336),1,.004,([2,4,-5,-7],(.72,.689,.49)))
    for k in range(2,len(f)-2,2):
        tip=f[1,k]
        tube('FootThrow','Knit',[tip,tip+[.004,-.009,-.015],tip+[R(-.013,.014),-.014,R(-.082,-.046)]],.0029,grey,4)

def curtains():
    pole('Rod','Oak',[-4.462,-2.041,2.38],[-4.462,2.167,2.38],.021,.64,24)
    for sign in (-1,1):
        edge=.116+1.914*sign
        for i in range(9):
            ring('Rod','Steel',(-4.462,edge-sign*i*.063,2.38),.038,brass,.005,axis(pi/2))
        a,b=np.meshgrid(np.linspace(0,1,97),np.linspace(0,1,76))
        wave=a*46+.518*np.cos(5*b+3*a)+.64*b*np.sin(13*a)
        tuck=.055+.036*b+.031*np.sin(b*4)
        x=-4.462+tuck*np.sin(wave)+.009*np.sin(wave*2+2)+.086*b**3
        y=edge-sign*(a*(.39+.257*b)+.057*b*np.sin(4.71*b)+.014*np.sin(wave-.41))
        z=2.354-2.248*b+.011*b*np.cos(wave)+.044*a*np.sin(b*6.28)
        p=np.stack([x,y,z],2)
        fabric('Sheers',p,'Veil',(.748,.746,.659),1.19,.004,([-3,-5],(.534,.506,.429)))
def bed():
    c=-2.96
    for x in [c-.581,c+.581]:
        for y in [-.039,1.844]:
            box('Bedstead',(x,y,.152),(.083,.083,.304),.41,'Oak')
    box('Bedstead',(c,.884,.291),(1.484,2.151,.178),.65,'Oak',.015,0,.83,3)
    for i in range(5):
        box('Bedstead',(c,1.994,.344+.15*i),(1.498,.065,.146),R(.49,.729),'Oak',.008,0,.75,3)
    rounded('Sheet','Cotton',(c,.897,.455),(1.421,2.083,.222),(.844,.838,.755),ex=.167)
    rounded('Pillow','Cotton',(c-.38,1.586,.683),(.709,.517,.229),(.836,.812,.702),.106,.53,.23)
    rounded('Pillow','Cotton',(c+.306,1.553,.653),(.7,.524,.203),(.93,.912,.778),-.157,.47,.58)
    duvet()
    curtains()
    mark('Bed','Sheet',-2.313,1.128,pi/2,.559,'seat')
    # Understated colour patches inside the wall frame.
    box('Frame',(-2.838,2.272,1.644),(.517,.044,.382),.44,'Oak',.005,.007)
    box('Frame',(-2.838,2.243,1.644),(.472,.017,.342),ivory)
    u,z=np.meshgrid(np.linspace(-1,1,28),np.linspace(-1,1,24))
    a=np.exp(-((u-.49)**2+(z-.26)**2)*2.6)
    c=V([.285,.347,.326])+a[:,:,None]*[.449,.246,.024]+(z+.219*np.sin(3*u))[:,:,None]*[.08,.126,.118]
    p=np.stack([-2.838+u*.184,0*u+2.233,1.644+z*.128],2)
    fabric('Frame',p,'Cotton',c)
def table():
    x,y,z=-1.727,1.491,.617
    id='Bedside'
    for s in (-1,1):
        box(id,(x+s*.286,y,z*.5),(.038,.489,z),.57,'Oak',.006,0,.74)
    box(id,(x,y,.146),(.571,.456,.035),.66,'Oak')
    box(id,(x,y+.222,.359),(.55,.022,.498),.48,'Oak')
    box(id,(x,y,z-.024),(.648,.549,.048),.91,'Oak',.009,0,.86,4)
    box(id,(x,y-.352,.472),(.528,.034,.196),.81,'Oak',.007,0,.83,3)
    box(id,(x,y-.147,.39),(.501,.376,.029),.49,'Oak')
    for s in [-1,1]:
        box(id,(x+s*.245,y-.147,.45),(.023,.378,.144),.59,'Oak')
    aperture(id,x,y-.369,.473,.026,brass)
    # A face-down phone rests with one end a few millimetres above the oak.
    a=-.317
    m=spin(a)@axis(.069)
    center=V([x+.052,y-.132,z+.014])
    box('Phone',center,(.078,.154,.011),(.042,.049,.059),'Ink',.0048,m,.096,2)
    box('Phone',center+m@[0,0,-.00568],(.072,.146,.001),(.08,.121,.167),'Screen',.00029,m)
    for dx in [-.021,.0]:
        p=center+m@[dx,.053,.0048]
        pole('Phone','Steel',p,p+m@[0,0,.0029],.0081,.057,24)
        pole('Phone','Glass',p+m@[0,0,.0029],p+m@[0,0,.0034],.0062,.08,24)
    glass('Water',x+.194,y+.102,z,.045,.139)
    for h,t,col in [(.004,.006,blue),(.021,.031,ivory),(.038,.006,blue)]:
        box('Book',(x-.157,y+.091,z+h),(.178,.231,t),col,'Cotton',.0016,-.17)
    box('Book',(x-.158,y-.047,z+.003),(.015,.067,.003),umber,'Knit',.001)
    # Wire spectacles, lenses, bridge and folded arms.
    o=V([x-.139,y-.121,z+.011])
    m=spin(.193)@axis(.229)
    for s in (-1,1):
        t=np.linspace(0,2*pi,41)
        path=[o+m@[s*.034+.029*cos(q),.021*sin(q),0] for q in t]
        tube('Specs','Steel',path,.00192,(.53,.278,.097),8)
        lathe('Specs','Glass',o+m@[s*.034,0,0],[(.0275,0),(.00001,-.0015)],.82,36,m,stretch=(1,.711))
        tube('Specs','Steel',[o+m@[s*.061,.005,0],o+m@[s*.059,.011,.009],o+m@[-s*.037,.025,.004],o+m@[-s*.052,.021,.002]],.0018,.254,7)
    tube('Specs','Steel',[o+m@[-.007,.002,0],o+m@[0,.005,.003],o+m@[.007,.002,0]],.002,.31,8)
def chair():
    o=V([-4.019,-1.67,0])
    m=spin(2.73)
    def pt(*a):
        return m@V(a)+o
    id='Chair'
    for x in [-.192,.192]:
        for y in [-.189,.189]:
            pole(id,'Oak',pt(x*1.12,y*1.11,0),pt(x,y,.439),.021,.66,11,.032)
        pole(id,'Oak',pt(x,.19,.347),pt(x,.243,.912),.027,.81)
    box(id,pt(0,0,.446),(.474,.468,.059),.85,'Oak',.019,m,.93,3)
    for z in [.726,.858]:
        box(id,pt(0,.239,z),(.463,.038,.104),.72,'Oak',.007,m,.78)
    a,b=np.meshgrid(np.linspace(-1,1,85),np.linspace(-1,1,113))
    h=.963-.076*a**2
    x=a*(.279+.057*b)+.015*np.sin(b*6)
    z=h-np.sqrt(.0036+(.73*b)**2)+.064+.021*np.sin(a*18)*b
    y=.226+.083*np.tanh(21*b)+(.026+.012*b)*np.sin(12*a+.97*np.sin(4*b+a))+.009*np.sin(27*a+4*b)
    back=b<-.581
    y[back]+=.68*(b[back]+.581)
    z=np.where(back,.492+.013*np.cos(a*17+4*b)+.007*np.sin(9*b+a),z)
    pts=np.stack([x,y,z],2)@m.T+o
    coat=(.31,.374,.388)
    fabric('Jacket',pts,'Coat',coat,1,.005,([4,-5],(.062,.088,.117)))
    for sign in [-1,1]:
        a,b=np.meshgrid(np.linspace(0,2*pi,35),np.linspace(0,1,52))
        r=.086-.033*b+.006*np.sin(a*5+b*8)+.007*np.sin(37*b+2*a)
        p=np.stack([sign*(.222+.107*np.sin(b*2)+r*np.cos(a)),.226-.139*b+r*np.sin(a),.913-.67*b+.021*np.cos(a)],2)@m.T+o
        fabric('Sleeves',p,'Coat',coat,1.2,.0028,([-2,-5],(.052,.087,.104)))
    shoe('BedShoes',[-3.702,-1.087,.001],-.45,(.28,.159,.103))
    shoe('BedShoes',[-3.487,-1.146,.001],-.86,(.28,.159,.103))
