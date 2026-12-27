"""Octagonal support and circular dome. Local X is tangential, +Y radially outward."""
from atelier import *
from surfaces import marble,pavement,vault

def polar(m,a,r):
    m.pose((-r*sin(a),r*cos(a),0),a)

def arch(m,x,y,z,r,thick,limit,depth,mat='Pale_marble',small=False):
    # A solid soffit, decorated archivolt, and spandrels to the level of the ledge.
    n=25 if small else 39
    q=np.linspace(pi,0,n,dtype='f')
    front=y-depth/2
    origin=rand(0,1,2)
    def arc(radius,offset):
        return np.stack([x+radius*np.cos(q),np.full_like(q,front+offset),z+radius*np.sin(q)],1)
    def band(name,profile,c,scale=2.3):
        p=vec([arc(r+d,o) for d,o in profile])
        v=np.cumsum([0]+[np.linalg.norm(i-j) for i,j in zip(p[:-1,0],p[1:,0])])
        uv=np.stack(np.meshgrid((pi-q)*r/scale,-v/scale),2)+origin
        m.skin(name,p,uv,c)
    p0=arc(r,0);p1=p0.copy();p1[:,2]=limit
    for offset in [0,depth]:
        p=np.stack([p0,p1])+vec([0,offset,0])
        m.skin(mat,p,p[:,:,[0,2]]/3.6+origin,rand(.66,.93),offset>0)
    band('Limestone',[(0,depth),(0,.012)],.69)
    band('Pale_marble',[(0,.014),(0,-.04),(.013,-.058),(thick,-.058),(thick+.017,-.034),(thick+.024,.007)],.94)
    band('Tesserae',[(.027,-.06),(thick*.62,-.06)],.93,1.17)
    band('Verde',[(thick*.73,-.061),(thick*.94,-.061)],.81)
    # Tapered key block.
    m.box((x,front-.063,z+r+.48*thick),(.148,.041,thick+.067),'Pale_marble',.8,.007)

def mould(m,r,z,profile,mat='Pale_marble',col=.86,N=128):
    profile=vec(profile)
    a,k=np.meshgrid(np.linspace(0,2*pi,N+1,dtype='f'),np.arange(len(profile)))
    radius=r+profile[k,0]
    p=np.stack([radius*np.cos(a),radius*np.sin(a),z+profile[k,1]],2)
    arc_length=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(profile,axis=0),axis=1))]
    uv=np.stack([a*round(r*2*pi/3.53)/(2*pi),arc_length[k]/2.38],2)+rand(0,1,2)
    m.skin(mat,p,uv,col)

def post(m,x,y,stone):
    m.box((x,y,.091),(.775,.775,.188),'Pale_marble',.84,.019)
    m.turn((x,y,0),[(.371,.164),(.371,.22),(.344,.249),(.29,.252),(.292,.323),(.342,.358),
        (.352,.402),(.315,.422),(.278,.424),(.277,.483)],'Pale_marble',.88,32,span=2.05)
    m.turn((x,y,0),[(.262,.465),(.254,.6),(.246,1.33),(.223,3.55),(.245,3.607),(.245,3.652)],
        stone,rand(.69,1.03),36,distort=.002,span=rand(3.8,4.93))
    m.turn((x,y,0),[(.254,3.554),(.268,3.58),(.268,3.612),(.246,3.623)],'Bronze',.93,29)
    # The folded stone spreads to a square abacus. No foliage, masks or inscriptions.
    a,z=np.meshgrid(np.linspace(-pi,pi,73),np.linspace(0,1,9))
    outer=.36/np.maximum(abs(np.cos(a)),abs(np.sin(a)))
    r=.251+(outer-.251)*z**1.58+.026*np.sin(16*a+.33*z)*np.sin(pi*z)
    p=np.stack([x+r*np.cos(a),y+r*np.sin(a),3.609+.44*z],2)
    m.skin('Pale_marble',p,np.stack([a*.25,1-z*.53],2)+rand(0,1,2),.96)
    m.box((x,y,4.088),(.801,.801,.11),'Pale_marble',.97,.017)
    m.box((x,y,4.165),(.712,.714,.054),'Porphyry',.73,.008)
    m.box((x,y,4.229),(.827,.817,.086),'Pale_marble',.82,.012)

def cross(m,x,y,z,size,mat='Tesserae'):
    # Four splayed arms meet a single centre. Do not overlap coplanar triangles.
    for i in range(5):
        angle=i*pi/2
        shape=[(-.071,.071),(.071,.071)] if i==4 else [(.071,.071),(.34,.071),(.50,.12)]
        p=vec([[[sin(angle)*d+cos(angle)*off,0,cos(angle)*d-sin(angle)*off]
               for off in [-w,w]] for d,w in shape])*size
        p+=vec([x,y,z])
        m.skin(mat,p,p[:,:,[0,2]]*1.36,.95)

def outer(m):
    m.part='Wall'
    # Continuous lower revetments, shallow paneled recesses and a dark skirting.
    for k in range(16):
        polar(m,k*pi/8,11.27)
        m.box((0,.227,5),(4.65,.41,10.095),'Limestone',.856,.012,span=5.3)
        if k!=8:
            for h,height,name,c in [(.217,.426,'Verde',.79),(.493,.093,'Pale_marble',.72),
                    (1.72,2.34,'Pale_marble',.775),(2.892,.047,'Porphyry',.66),
                    (3.01,.17,'Pale_marble',.9),(5.25,.33,'Pale_marble',.74),(5.57,.19,'Verde',.86)]:
                m.box((0,-.074,h),(4.452,.182,height),name,c,.008,span=4.48)
            for i in range(-2,3):
                x=i*.87
                m.box((x,-.179,1.72),(.805,.042,1.964),'Porphyry' if (k+i)%3==0 else 'Verde',.7,.006,span=2.32)
                m.box((x,-.206,1.72),(.727,.019,1.865),'Pale_marble',rand(.536,.86),.006,span=2.16)
        else:
            # An unlit entrance reveal behind the camera.
            for s in [-1,1]:
                m.box((s*.805,-.073,2.32),(1.592,.21,4.65),'Timber',.42,.008,span=4.76)
                m.box((s*1.723,-.202,2.5),(.204,.308,5.07),'Pale_marble',.78,.009)
                for z in [.46,2.15,4.08]:
                    m.box((s*.805,-.208,z),(1.598,.06,.11),'Iron',.68,.008)
            m.box((0,-.19,4.831),(3.69,.306,.37),'Pale_marble',.81,.017)
        m.box((0,-.016,7.828),(3.6,.203,3.22),'Pale_marble',rand(.58,.84),.012,span=4.6)
    m.pose()
    m.part='Ceiling'
    mould(m,8.3,9.42,[(0,.08),(4,.08),(4,.27),(0,.27)],'Limestone',.72)
    m.part='Wall'
    for k in range(8):
        polar(m,(k+.5)*pi/4,8.66)
        m.box((0,0,4.67),(1.063,1.399,9.42),'Pale_marble',rand(.67,.88),.021,span=5.81)
        for height,thickness,mat,extent in [(.33,.68,'Verde',.12),(.722,.131,'Pale_marble',.21),
              (4.171,.21,'Pale_marble',.15),(5.33,.187,'Verde',.16),(6.001,.21,'Pale_marble',.25)]:
            m.box((0,0,height),(1.063+extent,1.399+extent,thickness),mat,.83,.018)
        for h,th in [(2.46,3.023),(7.589,2.668)]:
            m.box((0,-.711,h),(.819,.059,th),'Verde',.75,.012,span=3.42)
            m.box((0,-.75,h),(.7,.035,th-.12),'Porphyry',.63,.008,span=3.27)
            m.box((0,-.781,h),(.612,.037,th-.22),'Pale_marble',rand(.62,.99),.008,span=3.27)
    m.pose()

def galleries(m):
    s=8.*np.tan(pi/8)
    for k in range(8):
        polar(m,k*pi/4,8.)
        m.part='Marble_columns'
        for side in [-1,1]:post(m,side*s/3,0,['Verde','Porphyry'][(k//2)%2])
        m.part='Arcades'
        # Lower bays of three arches. Upper gallery lies behind a single wider span.
        z=4.264
        for j in range(3):
            xx=(j-1)*2*s/3
            arch(m,xx,0,z,.861,.153,5.35,.518,small=True)
        for side in [-1,1]:
            m.box((side*s/3,0,4.807),(.492,.518,1.088),'Pale_marble',.77,.002,span=3)
            m.box((side*3.26,.12,4.816),(.402,.62,1.102),'Pale_marble',.76,.003)
        for h,thick,d,mat,col in [(5.396,.173,.638,'Pale_marble',.864),(5.527,.102,.723,'Porphyry',.81),
                  (5.611,.089,.846,'Pale_marble',.91),(5.818,.348,.512,'Verde',.91),
                  (6.017,.108,.726,'Pale_marble',.99)]:
            m.box((0,0,h),(2*s+.134,d,thick),mat,col,.009,span=6.79)
        m.box((0,1.8,5.456),(6.65,3.25,.182),'Limestone',.74,.008,span=4.2)
        arch(m,0,.152,6.037,2.721,.266,9.506,.9,'Limestone')
        for side in [-1,1]:
            m.box((side*3.01,.15,7.784),(.589,.90,3.467),'Limestone',.81,.006,span=3)
        for j in range(7):
            x=(j-3)*.731
            m.box((x,.291,6.113),(.717,.192,.567),'Pale_marble',.642,.006)
            m.box((x,.191,6.114),(.608,.025,.409),'Verde',.83,.004)
            m.box((x,.174,6.114),(.534,.013,.344),'Pale_marble',rand(.6,.8),.004)
        m.box((0,.282,6.441),(5.498,.395,.128),'Pale_marble',.88,.015,span=5.5)
    m.pose()

def drum(m):
    m.part='Window'
    r=8.24
    half=r*np.tan(pi/16)
    for k in range(16):
        polar(m,k*pi/8,r)
        # Deep, round-headed openings. The centre has an unobstructed line of sight to sky.
        for side in [-1,1]:
            m.box((side*(half+.716)/2,.313,10.834),(half-.715,.64,2.778),'Pale_marble',rand(.71,.9),.009,span=3.4)
            m.box((side*.773,-.047,10.46),(.106,.148,1.619),'Pale_marble',.92,.007)
            m.box((side*.766,-.128,10.46),(.029,.022,1.618),'Tesserae',.912,.002)
        arch(m,0,.313,11.267,.716,.136,12.229,.64,'Pale_marble',True)
        m.box((0,.283,9.567),(half*2+.12,.901,.294),'Pale_marble',.94,.021,span=3.43)
        m.box((0,.323,12.22),(half*2+.12,.89,.197),'Limestone',.88,.009,span=3.6)
        m.box((half-.044,.203,10.854),(.338,1.11,2.728),'Pale_marble',.823,.017,span=3.4)
    m.pose()
    # Projecting circular cornices cover the corners as the octagon meets the drum.
    m.part='Ceiling'
    mould(m,8.,9.071,[(1.05,.544),(-.462,.544),(-.463,.445),(-.38,.368),(-.38,.255),(-.235,.168),(-.235,.045),(1.13,.045)])
    mould(m,8.,9.30,[(-.391,.18),(-.414,.048)],'Tesserae',.86)
    mould(m,8.,9.132,[(-.408,.094),(-.408,.008)],'Verde',.86)
    mould(m,8.,12.01,[(1.01,.365),(.104,.365),(.059,.313),(.059,.125),(.183,.032),(.183,-.021),(.951,-.021)])
    mould(m,8.,12.152,[(.052,.123),(.052,.017)],'Tesserae',.86)
    for k in range(16):
        a=(k+.5)*pi/8
        line=[(-8.378*sin(t)*sin(a),8.378*sin(t)*cos(a),12.154+5.239*cos(t)) for t in np.linspace(.282,pi/2,29)]
        m.tube(line,.047,'Tesserae',.93,8)
    m.pose()
