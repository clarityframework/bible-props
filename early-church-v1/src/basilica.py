from forms import *
from math import atan2
wine=(.613,.147,.113)
onyx=(.083,.164,.146)
def beam(a,b,w):
    a,b=V(a),V(b)
    block('TieBeams','Timber',(a+b)/2,(w,w,np.linalg.norm(a-b)+.075),.51,frame(b-a),.021)

def make():
    terrain(0,0,-.384,133,132)
    pave('Pavement',-9.12,9.12,-19.44,16.43,0,1.47)
    pave('ApseFloor',-5,5,16.31,21.77,-.014,1.21)
    for i in range(3):
        slab('EntrySteps',0,-20.414+i*.39,-.39,18.51,.484,.129*(i+1),'Paving',.99)
        slab('ChancelSteps',0,12.39+.356*i,-.034,8.974,.392,.164*(i+1),'Paving')
    slab('Chancel',0,14.76,-.054,9.01,3.077,.515,'Chalk')
    t,h=np.meshgrid(np.linspace(-pi/2,pi/2,80),[-.04,.46])
    curve=np.stack((4.469*np.sin(t),16.206+4.469*np.cos(t),h),2)
    add('Bema','Chalk',curve,grid(2,80),np.stack((4*t,h),2),.91)
    points=np.vstack([curve[1],[[0,16.206,.46]]])
    add('Bema','Chalk',points,[[80,i+1,i] for i in range(79)],points[:,:2],.97)
    for x in [-9.08,9.08]:
        for y in np.arange(-15.1,16,3.16):
            slab('Buttress',x,y,-.16,.57,.491,6.209,'Brick',.89)
            slab('Plinth',x,y,-.34,.766,.741,.947,'Paving')
        slab('Coping',x,0,5.879,32.8,.94,.35,'Chalk',.87,pi/2)
        slab('Plinth',x,0,-.389,32.553,.58,.828,'Lime',.699,pi/2)
    section('Facade',-9.145,9.145,-16,6.13,[(-7.147,-5.759,0,3.05),(-1.683,1.683,0,4.227),(5.759,7.147,0,3.05)],mat='Brick')
    section('FrontGable',-5.15,5.15,-16,11.21,[(-3.25,-2.103,7.129,9.73),(-.649,.649,7.129,9.73),(2.103,3.25,7.129,9.73)],z0=6.1,mat='Brick')
    face('Gable','Brick',(-5.1,-16.028,11.2),(10.2,0,0),(0,0,.04))
    for y in (-16,16):
        p=V([[-5,y,11.16],[5,y,11.16],[0,y,13.204]])
        add('Gable','Brick',p,[[0,1,2]],p[:,[0,2]],.82)
    for i in (-1,1):
        for y in [-16.24,-15.77]:
            for x,w,h in [(1.81,.249,4.261),(5.651,.206,3.115),(7.241,.206,3.115)]:
                slab('Portal',i*x,y,0,w,.235,h,'Paving')
        planks('Doors',i*1.763,-14.462,0,2.989,4.203,-pi/2*i,.83,False)
        slab('Portal',i*6.45,-16.287,3.034,1.88,.191,.211,'Chalk')
        for x in [2.31,5.25,8.46]:column('Narthex',i*x,-19.042,.309,4.587,fluted=True)
        section('OuterWall',-16.23,16.24,i*9,6.106,side=True,mat='Brick')
        section('East',4.53*i if i==1 else -9.15,9.15 if i==1 else -4.53,16,6.169,mat='Brick')
        for y in np.arange(-14.4,16,3.2):
            column('Colonnade',i*4.904,y,.411,5.251,tint=(.804,.865,.971),fluted=True)
            slab('Pilasters',i*8.746,y,0,.346,.891,5.9,'Paving',.826)
            slab('Base',i*8.675,y,.04,.529,1.085,.42,'Paving')
        for z,d,h,m,c in [(5.21,1.12,.227,'Chalk',1),(5.415,.951,.429,'Paving',.98),
                         (5.796,.981,.241,'Stucco',wine),(6.018,1.199,.21,'Chalk',1),
                         (6.229,.923,.228,'Stucco',onyx),(6.455,1.043,.18,'Chalk',1),
                         (10.543,.984,.291,'Chalk',.94),(10.814,1.09,.407,'Timber',.57)]:
            slab('Frieze',i*4.909,0,z,32.1,d,h,m,c,pi/2)
        windows=[]
        for j in range(10):
            y=-14.4+3.2*j
            windows.append((y-.799,y+.799,7.368,10.755))
            arch('WindowHead',i*4.904,y,9.625,.798,.863,.21,pi/2,fill=True)
            slab('Sill',i*4.904,y,7.258,1.156,1.848,.126,'Paving')
            for q in [-1,1]:
                slab('Reveal',i*4.55,y+q*.899,7.331, .19,.197,2.3,'Paving')
            slab('LightBar',i*4.907,y,7.368,.062,.056,3.051,'Timber',.57)
        section('Clerestory',-16.02,16.02,i*4.904,10.653,windows,True,.788,'Stucco',.948,6.6)
        # Clear the half circles above the window jambs in the wall below.
        slab('AisleRoof',i*6.96,0,5.995,4.531,32.81,.232,'Timber',.82)
        for y in np.arange(-15.63,16,.918):
            slab('Rafters',i*6.98,y,5.803,4.211,.18,.211,'Timber',.61)
        # The boards and ridge tiles follow the pitch of the trusses.
        tilt=atan2(2.201,5.521)*i
        m=V([[cos(tilt),0,sin(tilt)],[0,1,0],[-sin(tilt),0,cos(tilt)]])
        block('Tiles','Brick',(i*2.755,0,12.279),(6.003,33.216,.219),1,m)
        for j in range(10):
            x=(j+.54)*.549
            block('Purlins','Timber',(i*x,0,13.159-.399*x),(.159,33.122,.183),.639,m)
        for x,w,c in [(1.12,.114,onyx),(1.381,.178,wine),(3.994,.132,onyx)]:
            slab('Opus',i*x,-1.8,.012,27.66,w,.016,'Chalk',c,pi/2,.002)
    for y in np.arange(-14.4,16,3.2):
        beam((-5.129,y,10.729),(5.129,y,10.729),.28)
        beam((0,y,10.665),(0,y,12.9),.22)
        for i in (-1,1):
            beam((0,y,12.9),(i*5.162,y,10.819),.24)
            beam((0,y,10.717),(i*2.464,y,11.923),.184)
    for j in range(13):
        y=-14.64+j*2.124
        slab('Opus',0,y,.013,1.301,1.301,.012,'Paving',wine,pi/4,.002)
        slab('Opus',0,y,.025,.998,.998,.008,'Chalk',.974,pi/4,.002)
        lathe('Opus','Chalk',(0,y,.034),[(.393,.003),(.001,.003)],onyx,36)
    slab('Entablature',0,-19.046,4.51,18.343,.799,.619,'Chalk')
    slab('Entablature',0,-19.046,4.77,18.389,.829,.175,'Stucco',wine)
    slab('Porch',0,-17.679,5.103,18.68,4.067,.291,'Brick')
    slab('Portal',0,-16.31,4.196,4.051,.296,.35,'Chalk')
    arch('EastArch',0,16.009,5.617,4.51,.95,.53,mat='Paving',k=37,fill=True)
    section('EastGable',-5.12,5.12,16,11.26,z0=10.75,mat='Brick')
    for s in [-1,1]:
        slab('EastPier',s*4.766,16,0,.533,1,5.766,'Paving')
    for s in (-1,1):
        for x in (1.375,4.112):
            slab('GablePier',s*x,-16.225,5.526,.389,.267,5.51,'Brick',.945)
            slab('GablePier',s*x,-16.226,10.615,.612,.44,.273,'Chalk')
        beam((0,-16.32,13.242),(s*5.21,-16.32,11.182),.317)
    slab('GablePier',0,-16.221,10.907,10.511,.449,.292,'Chalk')
    # Curved wall with independent mosaic UVs and an exterior half dome.
    for r,z0,z1,m,c in [(4.655,0,9.46,'Brick',.926),(4.549,0,2.518,'Stucco',wine),(4.556,2.43,8.659,'ArtMosaic',1.06),
                          (4.526,2.288,2.472,'Chalk',1),(4.531,8.64,8.892,'Chalk',.889)]:
        t,h=np.meshgrid(np.linspace(-pi/2,pi/2,80),[z0,z1])
        uv=np.stack((t/pi+.5,1-(h-z0)/(z1-z0)),2) if m=='ArtMosaic' else np.stack((r*t,h),2)
        add('Apse',m,np.stack((r*np.sin(t),16.14+r*np.cos(t),h),2),grid(2,80),uv,c)
    t,a=np.meshgrid(np.linspace(-pi/2,pi/2,80),np.linspace(0,1.568,17))
    p=np.stack((4.74*np.cos(a)*np.sin(t),16.133+4.74*np.cos(a)*np.cos(t),8.895+2.927*np.sin(a)),2)
    add('ApseRoof','Brick',p,grid(17,80),np.stack((4*t,3*a),2),.81)
    slab('Table',0,14.14,1.309,2.534,1.186,.206,'Chalk')
    for i in [-1,1]:
        for j in [-1,1]:column('Table',i*.991,14.14+j*.364,.121,.86,.46)
        standard(i*2.4,14.09,.463,-i*.779,1.464,'SanctuaryOil')
    return [[[0,-22,-.384],[0,-20.46,-.26],[0,-20.05,-.131],[0,-19.67,0],[0,-13,.038],[0,11.92,.038],[0,12.36,.13],[0,12.73,.294],[0,13.08,.458]],
            [[0,-9.6,.04],[6.68,-9.6,0],[6.68,14,0]]]
