from forms import *

red=(.712,.118,.083)
black=(.132,.154,.149)
def foliage(x,y,z,h,n):
    for _ in range(n):
        p=V([x+R(-.135,.135),y+R(-.156,.156),z])
        m=spin(R(0,6.28))
        length=R(.51,1.08)*h
        width=R(.069,.164)*h
        out=R(.31,.81)*h
        q=[]
        for t in np.linspace(0,1,8):
            for s in (-1,0,1):
                q.append([t**1.7*out,width*s*(.008+sin(pi*t)),length*(t*(1.3-.61*t))-.031*abs(s)*h])
        add('Herbs','Leaf',q,grid(8,3),np.array(q)[:,[1,2]],V([.18,.427,.105])*R(.43,1.3),rot=m,pos=p)

def codex(x,y,z):
    fine=np.random.default_rng(63)
    # Slightly bowed leaves and dry ink strokes, no transcribed text.
    for s in [-1,1]:
        slab('OpenBook',x+s*.116,y,z,.237,.33,.019,'Timber',.56)
        for i in range(11):
            a,b=np.meshgrid(np.linspace(.001,.222,18),[-.15,.15])
            h=z+.025+i*.0027+.013*np.sin(a*13.4)+.003*np.sin(a*25)
            v=np.stack((x+a*s,y+b,h),2)
            add('OpenBook','Wool',v,grid(2,18),v[:,:,:2],(.98,.924,.726))
        for y0 in np.linspace(-.115,.112,15):
            for i in range(4):
                lo=.029+i*.041
                hi=lo+R(.019,.039)
                for u in np.arange(lo,hi,.0052):
                    if fine.random()<.103:continue
                    length=fine.uniform(.0035,.0081)
                    for j in range(fine.integers(1,4)):
                        px=x+u*s
                        h=z+.053+.013*sin(u*13.4)+.003*sin(u*25)
                        x0,y1=px+.002*j,y+y0
                        d=fine.uniform(-.0025,.0025)
                        v=np.array([[x0,y1,h],[x0+.0014,y1,h],[x0+d,y1+length,h],[x0+d+.0014,y1+length,h]])
                        add('Ink','Carbon',v,grid(2,2),v[:,:2],.416 if i or y0<.11 else (1,.088,.061))

def make():
    terrain(0,0,-.315,65,71)
    pave('Floor',-6.045,6.045,-6.24,6.195,0,1.078)
    pave('Library',-3.292,3.291,6.209,11.189,0,.87)
    section('Street',-6.44,6.44,-6.2,4.327,[(-.83,.83,0,2.6)],mat='Brick')
    section('ReadingWall',-6.358,6.358,6.222,4.284,[(-1.536,1.536,0,2.875)])
    for s in (-1,1):
        section('CourtWall',-6.17,6.17,s*6.213,4.082,side=True)
        section('ReadingWall',6.137,11.387,s*3.399,4.354,[(7.18,9.098,1.085,2.954)] if s==1 else [],True)
        for z,w,m,c in [(.094,1.171,'Stucco',red),(1.29,.103,'Stucco',black),(1.425,.036,'Stucco',(.991,.576,.166)),(3.124,.191,'Stucco',red)]:
            slab('Paint',s*5.994,0,z,12.081,.061,w,m,c,pi/2)
        for y in range(-5,6,2):
            slab('Paint',s*5.954,y,1.45,.081,.063,1.709,'Stucco',red)
        ceiling('Walk',s*4.92-1.35,s*4.92+1.35,-6.26,6.26,3.811,True)
        ceiling('Walk',-3.565,3.565,s*4.927-1.35,s*4.927+1.35,3.811)
        for j in range(4):
            column('Peristyle',-3.75+j*2.5,s*3.75,.256,3.453,tint=.983,fluted=True)
        for y in [-1.25,1.25]:
            column('Peristyle',s*3.75,y,.256,3.453,fluted=True)
        for z,h,m,c in [(3.435,.262,'Timber',.589),(3.697,.141,'Stucco',red),(3.833,.287,'Brick',.997)]:
            slab('Lintels',0,3.75*s,z,8.016,.57,h,m,c)
            slab('Lintels',3.75*s,0,z,7.485,.55,h,m,c,pi/2)
        slab('StreetDoor',s*.927,-6.37,-.308,.244,.32,3.08,'Lime')
        slab('Door',s*1.668,6.114,0,.3,.263,2.974,'Timber',.613)
        slab('Garden',s*2.955,0,-.006,1.145,5.612,.183,'Lime')
        slab('Garden',s*2.955,0,.173,.951,5.414,.033,'Mortar',.572)
        for j in range(12):
            foliage(s*R(2.881,3.046),-2.496+.443*j,.181,R(.41,.989),25)
        for j in range(4):
            slab('Border',s*(1.79+.051*j),0,.011,.041,6.37,.011,'Chalk',red if j%2 else black)
        # Basin in the court, two routes on either side.
        slab('Impluvium',s*1.324,0,0,.192,3.148,.223,'Chalk')
        slab('Impluvium',0,s*1.47,0,2.527,.213,.223,'Chalk')
        planks('Shutters',3.654,8.152+s*1.435,1.091,.939,1.838,-pi/2,.96)
    slab('Pool',0,0,.035,2.49,2.77,.11,'Water',(.013,.083,.081))
    slab('StreetDoor',0,-6.412,2.584,2.39,.392,.211,'Chalk')
    slab('Door',0,6.125,2.86,3.865,.279,.192,'Timber',.616)
    for i in range(2):
        slab('DoorStep',0,-6.993+.398*i,-.32,2.631,.464,.159*(i+1),'Paving')
    slab('Threshold',0,-6.267,-.313,1.704,.753,.327,'Paving')
    slab('Threshold',0,6.224,-.169,3.162,.58,.182,'Paving')
    planks('StreetDoor',.983,-5.318,0,1.559,2.542,-pi/2,.725)
    for i in range(8):
        slab('WindowBars',3.439,7.385+i*.217,1.089,.064,.054,1.873,'Timber',.71)
    section('ReadingWall',-3.585,3.585,11.302,4.358)
    ceiling('LibraryRoof',-3.613,3.625,6.231,11.398,4.061,True)
    for z,h,c in [(.13,1.08,red),(1.235,.108,black),(1.406,.045,(.95,.59,.21)),(3.16,.174,red)]:
        slab('Paint',0,11.086,z,6.53,.051,h,'Stucco',c)
        slab('Paint',-3.194,8.647,z,4.727,.055,h,'Stucco',c,pi/2)
    for x in (-1.68,.683,2.878):
        slab('Paint',x,11.055,1.411,.123,.061,1.816,'Stucco',red)
    table('Desk',1.57,9.376,0,2.145,1,.785)
    table('Stool',1.452,8.562,0,.62,.476,.421)
    codex(1.62,9.253,.785)
    scroll('Books',2.25,9.493,.785,.605,.462)
    urn('InkPot',(.964,9.334,.786),.123,'Bronze',(.644,.448,.171))
    pole('Pen','Reed',(.976,9.341,.856),(.89,9.399,1.108),.006,.757)
    oil('Oil',1.198,9.642,.788,.517,1.02)
    # A cupboard for rolls and small stacks of wooden covers.
    for x in (-2.78,-.947):
        slab('Case',x,10.599,0,.091,.595,2.295,'Timber',.49)
    slab('Case',-1.86,10.849,.128,1.799,.089,2.11,'Timber',.46)
    for j in range(6):
        z=.17+j*.413
        slab('Shelf',-1.87,10.567,z,1.839,.59,.072,'Timber',.64)
        if j<5:
            for i in range(8):
                x=-2.595+i*.201
                if i>4 and j%2:
                    for r in range(3):
                        slab('Bindings',x,10.563,z+.078+r*.087,.094,.363,.086,'Timber',red if i%2 else .34,R(-.13,.13))
                elif R()<.817:
                    scroll('Rolls',x,10.578,z+.074,R(1.44,1.72),R(.31,.44))
    urn('Jar',(-2.717,9.708,0),.962)
    urn('Jar',(-2.128,9.885,0),.473)
    standard(-1.144,9.798,0,.265,1.28,'ShelfOil')
    for i in [-1,1]:
        slab('Coping',i*3.551,-6.443,0,5.064,.232,.41,'Lime')
        slab('Post',i*5.813,-6.478,0,.642,.373,4.353,'Brick',.794)
        for x in [1.645,3.07,4.495]:
            slab('StreetPaint',i*x,-6.436,.4,1.389,.073,1.281,'Stucco',red)
        slab('StreetPaint',i*3.219,-6.447,1.68,4.627,.114,.109,'Stucco',black)
    slab('Eaves',0,-6.352,4.074,13.066,.738,.263,'Paving')
    for x in np.arange(-6,6,.66):slab('Joists',x,-6.526,3.91,.151,.524,.195,'Timber',.679)
    for j in range(3):urn('Jars',(-2.518+.591*j,-6.984+R(-.14,.138),-.312),R(.51,.766))
    return [[[0,-8,-.315],[0,-7,-.161],[0,-6.61,0],[0,-3.144,0],[-1.739,-2.185,0],[-1.739,2.191,0],[0,3.19,0],[0,5.04,0],[0,8.1,0],[.519,8.174,0]]]
