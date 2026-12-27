from forms import *

def arena():
    # Angular bays around a circular outer gallery.
    count=26
    a=2*pi/count
    radius=20
    w=2*radius*np.tan(a/2)
    r=(w-1.411)/2
    for j in range(count):
        t=j*a
        def loc(x,y,z=0):return spin(t)@[x,y-radius,z]+[8,10,0]
        p=loc(0,0)
        def box(n,x,y,z,b,d,h,mat,c):
            slab(n,*loc(x,y,z),b,d,h,mat,c,t,.021)
        for i in range(2):
            z=5.837*i
            c=.918 if i==0 else .823
            box('Piers',-w*.5,0,z,1.47,1.404,3.157,'Lime',c)
            box('Impost',-w*.5,0,z+2.852,1.73,1.656,.264,'Paving',.95)
            arch('Arcade',*p[:2],z+3.061,r,1.29,.544,t,'Paving',c,15,True)
            x,y,z1=loc(-w/2-.073,-.686,z)
            lathe('Engaged','Chalk',(x,y,z1),[(.01,0),(.463,0),(.459,.396),(.341,.448),(.326,.617),(.27,4.86),(.418,5.081),(.419,5.296),(.001,5.303)],c,16)
            box('Band',0,-.175,z+5.289,w+.421,1.929,.286,'Paving',.987)
            box('Band',0,-.214,z+5.581,w+.426,2.062,.259,'Lime',.74)
            box('GalleryDeck',0,2.223,z+5.296,w,4.671,.532,'Brick',.719)
            box('InnerRing',0,4.721,z,w*.834,.82,5.447,'Brick',.739)
            box('InnerRib',-w*.396,4.141,z,.74,.498,4.497,'Lime',.754)
            box('InnerRib',-w*.396,4.118,z+4.417,.836,.581,.327,'Paving',.964)
            box('ArchFoot',-w*.486,.746,z+3.32,.367,.722,2.02,'Lime',.936)
            x1,y1,_=loc(-w*.426,2.393)
            arch('CrossVault',x1,y1,z+3.099,1.67,.387,.317,t+pi/2-a*.5,'Brick',.837,13,True)
        box('Parapet',0,0,11.667,w+.212,1.125,1.651,'Lime',.836)
        box('Crown',0,0,13.302,w+.284,1.482,.23,'Paving',.84)
        box('Corbel',-w*.46,-.611,11.729,.63,.458,1.639,'Paving',.979)
        box('Rim',0,4.509,11.627,w*.801,.616,1.291,'Brick',.884)
        for l in range(4):
            u,v=np.meshgrid(np.linspace(t-a/2,t+a/2,5),[14.994+1.55*l,16.541+1.55*l])
            p=np.stack((8+v*np.sin(u),10-v*np.cos(u),v*0-.004),2)
            add('Underfoot','Paving',p,grid(2,5),p[:,:,:2],R(.561,.84))
        if j%3==0:
            x,y,_=loc(0,3.893)
            slab('Brackets',x,y,1.422,.32,.914,.134,'Lime',.613,t)
            oil('Lamps',x,y,1.557,t,.614)

def rail(x,y,w):
    for a in range(10):
        u=x+w*(a/9-.5)
        pole('Balaustrade','Timber',(u,y,.042),(u,y,1.081),.049,.52,8)
    for z in (.094,1.013):slab('Rail',x,y,z,w+.211,.153,.126,'Timber',.557)

def tribunal():
    x=-31
    pave('Court',-37.351,-24.68,-6.147,8.142,.015,1.235)
    for s in [-1,1]:
        section('ForumSide',-4,8.31,x+s*6.17,6.086,[(-2.87,-.82,2.53,5.298),(.864,2.959,2.53,5.298),(4.533,6.196,2.53,5.298)],True,.461,'Brick')
        for y in [-5.596,-2.289,1.023,4.334,7.642]:
            column('Tribunal',x+s*4.129,y,.375,5.551,fluted=True)
        slab('Entablature',x+s*4.138,1.174,5.521,13.96,.969,.437,'Paving',1,pi/2)
        slab('SideAisle',x+s*5.247,1.128,5.897,14.31,2.635,.32,'Brick',.764,pi/2)
        for a in [1.495,5.474]:
            column('Front',x+s*a,-5.621,.366,5.519)
        rail(x+s*2.33,1.253,2.713)
        for y in [-3.061,-1.893,-.67]:
            table('PublicBench',x+s*2.532,y,.016,2.24,.437,.476)
        for y in [4.66,5.71]:
            column('DaisPost',x+s*2.981,y,.119,.961,.604)
        slab('RailTop',x+s*2.981,5.187,1.561,1.431,.36,.146,'Chalk',.949,pi/2)
        table('ClerkDesk',x+s*2.996,3.63,.016,1.26,.82,.841)
        scroll('Roll',x+s*3.081,3.56,.857,.29,.561)
        standard(x+s*2.301,4.372,.603,.21,1.594,'CourtOil')
    slab('Front',x,-5.627,5.467,12.937,1.051,.671,'Paving')
    slab('Front',x,-5.636,5.754,13.12,1.141,.17,'Stucco',(.68,.16,.1))
    section('CourtBack',-37.352,-24.648,8.176,6.36,mat='Stucco')
    slab('CourtPanel',x,7.929,.37,6.756,.09,4.448,'Stucco',(.643,.141,.094))
    for i in [-1,1]:
        slab('Moulding',x+i*2.037,7.864,.625,.079,.104,3.996,'Chalk',(.86,.606,.326))
    ceiling('CourtRoof',-35.17,-26.83,-6.195,8.271,6.104,True)
    slab('TribunalDais',x,5.991,0,6.689,3.422,.604,'Paving')
    for j in range(3):
        slab('TribunalSteps',x,3.27+.424*j,.015,4.43,.453,.155*(j+1),'Paving')
    table('Seat',x,5.974,.609,1.272,.753,.529)
    slab('SeatBack',x,6.308,1.107,1.142,.117,.847,'Timber',.673)
    for i in [-1,1]:
        slab('Arm',x+i*.562,5.966,1.116,.1,.657,.248,'Timber',.501)
        lathe('Boss','Bronze',(x+i*.516,6.286,1.924),[(.099,0),(.068,.183),(.001,.218)],(.979,.784,.453))
    table('Table',x,4.96,.603,2.29,.72,.825)
    scroll('Record',x+.68,4.937,1.428,.167)

def stone_cell():
    for s in (-1,1):
        wall('Gaol',-4.32,3.86,-18+s*2.947,0,3.467,.516,True,.383)
        wall('Wall',-18+(.708 if s>0 else -2.776),-18+(2.776 if s>0 else -.708),-4.037,0,3.47,.49)
        wall('Wall',-18+(.693 if s>0 else -2.776),-18+(2.776 if s>0 else -.693),3.654,0,3.47,.49)
        slab('Jamb',-18+s*.831,-4.316,0,.22,.27,2.411,'Lime')
        wall('Partition',-18+(.784 if s>0 else -2.725),-18+(2.725 if s>0 else -.784),-1.66,0,3.452,.464)
    wall('Lintel',-18.73,-17.27,3.654,0,2.023,.49)
    wall('Lintel',-18.73,-17.27,3.654,2.984,3.457,.49)
    wall('Lintel',-18.73,-17.27,-4.037,2.34,3.462,.49)
    wall('Lintel',-18.82,-17.18,-1.66,2.52,3.462,.464)
    slab('Cap',-18,-4.364,2.38,2.119,.251,.227,'Paving')
    for i in range(7):
        pole('WindowBars','Iron',(-18.625+.203*i,3.589,1.969),(-18.625+.203*i,3.589,3.056),.032,.222,9)
    for i in range(9):
        pole('OpenGate','Iron',(-17.219,-1.38+.172*i,.043),(-17.219,-1.38+.172*i,2.491),.036,.268,9)
    for z in [.092,.922,2.314]:
        slab('Bands',-17.218,-.695,z,.107,1.56,.126,'Iron',.357)
    slab('Roof',-18,-.274,3.431,6.687,8.466,.311,'Brick')
    slab('Bunk',-20.033,1.69,0,1.204,2.822,.355,'Lime',.655)
    slab('Bedding',-20.027,1.71,.347,1.157,2.798,.122,'Wool',(.35,.23,.163),.017,.047)
    urn('Jar',(-15.92,2.815,0),.591)
    slab('TorchShelf',-16.723,-1.182,1.329,.41,.614,.141,'Lime')
    oil('CellOil',-16.725,-1.041,1.474,pi,.943)
    oil('EntryOil',-19.924,-2.1,.029,.226,.464)

def make():
    terrain(-1,0,-.019,143,140)
    arena()
    tribunal()
    stone_cell()
    return [[[8,-13,0]]+[[8+17.514*sin(t),10-17.514*cos(t),0] for t in np.linspace(0,2*pi,105)],
            [[-31,-8,0],[-31,2.914,.019],[-31,3.281,.17],[-31,3.692,.32],[-31,4.12,.48],[-31,4.41,.604]],
            [[-18,-6,0],[-18,2.777,0]]]
