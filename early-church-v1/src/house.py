from forms import *

ox=(.744,.187,.103)
def make():
    # Courtyard between y=-3.85 and 3.85. A simple entrance faces north.
    for s in (-1,1):
        terrain(s*16.02,0,-.022,18,47)
    terrain(0,15.52,-.026,14.4,16.14)
    terrain(0,-16.54,-.024,14.4,13.71)
    pave('Court',-6.77,6.88,-4.02,4.02,0,1.05)
    section('North',-6.84,6.84,7.595,4.03,[(1.74,3.06,0,2.46)],mat='Brick')
    section('Vestibule',-6.84,6.84,4.046,3.96,[(-2.1,-.93,0,2.18),(-.41,.213,1.36,2.37),(1.5,3.3,0,2.79)])
    section('Division',4.201,7.5,.742,3.83,side=True)
    arch('Entry',2.4,3.806,1.92,.9,.32,.224,fill=True)
    for i in (-1,1):
        slab('Entry',2.4+i*1.019,3.804,0,.238,.34,1.93,'Paving')
        slab('Gate',2.4+i*.741,7.799,0,.183,.19,2.54,'Timber',.56)
    slab('Gate',2.4,7.78,2.44,1.938,.22,.182,'Timber',.613)
    planks('Gate',3.13,6.82,0,1.28,2.34,-pi/2)
    for x in [-6.824,6.851]:
        section('Flank',-9.8,7.81,x,4.14,side=True,mat='Brick')
    section('West',-4,4.02,-4.21,4.06,[(-2.79,-1.61,0,2.26)],side=True)
    ceiling('SideRoof',-6.89,-4.15,-4.12,4.1,3.77,True)
    for y in (-1.349,1.349):
        column('Portico',3.847,y,.375,3.77)
    slab('Portico',3.85,0,3.73,8.07,.436,.269,'Timber',.44,pi/2)
    ceiling('PorticoRoof',3.56,6.91,-4,4,3.969,True)
    ceiling('NorthRoof',-6.92,6.91,4.04,7.73,3.593)
    for a,b in [(-3.87,-2.29),(-.713,1.26)]:
        slab('CourtSeat',(a+b)/2,3.58,0,b-a,.51,.42)
    for y in [-1.64,1.47]:
        slab('CourtSeat',y, -3.61,0,1.32,.48,.42)
    for j in range(4):
        urn('Pitchers',(5.09+.71*j%1.38,-2.96+j*.47,0),R(.43,.76))
    # Long meeting chamber, platform and narrow courtyard window.
    section('Assembly',-6.76,6.76,-4.045,5.31,[(-.81,.81,0,2.55),(1.932,3.46,1.61,3.39)])
    section('Assembly',-6.78,6.78,-9.583,5.31,mat='Stucco')
    for s in (-1,1):
        section('Assembly',-9.6,-4.04,s*6.646,5.31,side=True)
        for x in np.arange(-5.88,6,1.23):
            slab('Dados',x,-9.37,.174,1.204,.047,1.09,'Stucco',(.595,.325,.213))
        slab('Dados',0,-9.327,1.263,12.9,.042,.069,'Stucco',ox)
        slab('Dados',s*6.428,-6.801,.14,5.12,.048,1.118,'Stucco',(.633,.314,.181),pi/2)
    ceiling('HallRoof',-6.866,6.884,-9.794,-3.921,5.07)
    slab('AssemblyFloor',0,-6.76,-.194,13.7,5.55,.195,'Stucco',(.662,.644,.561))
    slab('Platform',5.572,-6.91,0,1.74,3.55,.289)
    slab('Platform',4.555,-6.91,0,.34,3.56,.143)
    table('Lectern',5.683,-6.82,.289,.727,.632,1.021)
    scroll('Reading',5.69,-6.89,1.31,1.455)
    standard(4.936,-5.372,.29,-1.27,1.11,'OilStand')
    for s in (-1,1):
        for x in np.arange(-4.64,3.87,2.45):
            if s==1 and abs(x)<1:continue
            table('Benches',x,-6.84+s*1.809,0,2.213,.49,.43)
    oil('DeskOil',5.567,-6.592,1.32,-1.5,.34)
    for x in np.arange(2.168,3.455,.248):
        slab('Grille',x,-4.094,1.607,.041,.074,1.79,'Timber',.621)
    for x in [-.899,.899]:
        slab('Jamb',x,-3.8,0,.192,.211,2.59,'Lime')
    slab('Jamb',0,-3.79,2.549,2.23,.259,.224,'Timber')
    urn('BasinJar',(-3.417,3.055,0),.882,water=True)
    # Floor opening is independent from the shallow water surface.
    for a,b,l,r in [(-6.66,-6.343,4,7.56),(-5.131,6.77,4,7.56),(-6.343,-5.131,4,5.009),(-6.343,-5.131,6.639,7.56)]:
        slab('FontFloor',(a+b)/2,(l+r)/2,-.465,b-a,r-l,.465,'Paving',.91)
    for i in (-1,1):
        slab('Font',-5.714,5.824+i*.93,-.46,1.82,.234,.96)
        slab('Rim',-5.73,5.824+i*.93,.49,1.793,.25,.037,'Paving')
        slab('Font',-5.737+i*.71,5.824,-.46,1.63,.215,.96,'Stucco',.97,pi/2)
        slab('Rim',-5.737+i*.71,5.824,.487,1.636,.24,.04,'Paving',.88,pi/2)
        column('Baldachin',-4.948,5.824+i*.974,.104,1.548,.531)
        slab('Baldachin',-6.39,5.824+i*.974,.48,.24,.242,1.61)
        slab('Baldachin',-5.647,5.824+i*.974,2.057,1.785,.294,.129,'Paving')
        slab('PaintedBorder',-5.72,5.824+i*1.05,.18,1.651,.021,.19,'Stucco',ox)
        for z,h in [(.434,.42),(.94,.06),(2.469,.138),(2.814,.052)]:
            slab('FrescoGround',-2.95,7.37,z,6.835,.057,h,'Stucco',ox)
    face('Vines','ArtFish',(-4.42,7.324,1.011),(1.405,0,0),(0,0,1.404))
    face('Vines','ArtSea',(-2.94,7.324,1.011),(1.405,0,0),(0,0,1.404))
    slab('Font',-5.731,5.824,-.563,1.628,2.06,.116)
    u,v=np.meshgrid(np.linspace(-.621,.621,91),np.linspace(-.827,.827,115))
    h=.36+.0021*np.sin(46*np.hypot(u-.19,v+.39))+.0018*np.cos(28*u+np.sin(25*v))+.0011*np.sin(38*v+12*u)
    add('Bath','Water',np.stack((u-5.741,v+5.824,h),2),grid(*u.shape),np.stack((u,v),2),(.018,.096,.081))
    t,l=np.meshgrid(np.linspace(pi,0,36),[-6.5,-4.735])
    p=np.stack((l,5.824+.848*np.cos(t),2.148+.848*np.sin(t)),2)
    add('Vault','ArtStars',p,grid(2,36),np.stack((t*.58,l*.695),2))
    for a in np.arange(5.068,6.708,.24):
        slab('Rosettes',-4.909,a,.295,.056,.127,.106,'Stucco',ox,pi/4)
    slab('PaintedBorder',-4.905,5.824,.125,.038,1.64,.072,'Stucco',ox)
    slab('Backdrop',-6.404,5.824,.51,.1,1.66,1.68,'Stucco',.773)
    face('Pastoral','ArtPastor',(-6.348,6.614,.558),(0,-1.58,0),(0,0,1.58))
    for i in (-1,1):
        wall('Footings',-6.85 if i<0 else 3.102,1.707 if i<0 else 6.83,7.819,0,.38,.18,False,.25)
        slab('StreetWall',2.4+i*6.19,7.935,0,.44,.359,3.97,'Brick',.74)
    for j in range(8):
        pole('Eaves','Timber',(-5.509+j*1.541,7.39,3.561),(-5.509+j*1.541,8.019,3.561),.118,.6,10)
    for z in [3.86,4.01]:slab('Cornice',0,7.75,z,13.86,.35,.12,'Brick',.774)
    for j in range(3):
        urn('Crocks',(3.877+.364*j,8.057+R(-.058,.18),0),R(.37,.69))
    slab('Step',-4.588,5.824,0,.68,2.29,.207,'Paving')
    for j in range(6):
        arch('Baldachin',-4.879-j*.278,2+3.824,2.148,.859,.287,.209,pi/2,'Brick',.956,17)
    face('NightSky','ArtStars',(-6.595,4.151,3.365),(7.185,0,0),(0,3.4,0),repeat=(4,2))
    for j in range(4):
        slab('Bench',.269,4.735+j*.747,0,.54,.724,.269)
    table('Vessels',-2.475,6.861,0,.97,.471,.71)
    urn('Vessels',(-2.73,6.802,.71),.407,water=True)
    oil('BaptismOil',-2.259,6.752,.711,-.61,.863)
    standard(-4.169,4.631,0,.4,1.278,'FontOil')
    return [[[2.4,9,0],[2.4,0,0],[0,0,0],[0,-6.93,0],[4.17,-6.93,0],[4.55,-6.93,.143],[4.917,-6.93,.289]],
            [[0,0,0],[-1.52,1,0],[-1.52,5.82,0],[-4.03,5.82,0],[-4.57,5.82,.207]]]
