"""Furniture for the meeting. Local -Y is forward. Cursor anchors use Blender Z up."""
import json
from atelier import *
from codex import book
from arcade import cross

def chairs(m):
    anchors=[]
    for side,sgn in [('L',1),('R',-1)]:
        for row,(rad,count) in enumerate([(3.62,11),(4.862,13),(6.093,16)],1):
            stop=np.arcsin(1.67/rad)
            for j,a in enumerate(np.linspace(stop,pi-stop,count)):
                a=sgn*(a+rand(-.009,.009))
                r=rad+rand(-.041,.041)
                x=-sin(a)*r;y=cos(a)*r
                face=a+rand(-.056,.056)
                m.part=f'Seat_{side}{row}_{j+1:02}'
                m.pose((x,y,0),face)
                anchors.append(dict(node=m.part,side=side,row=row,
                    seat_center_m=[round(x,5),round(y,5),.46],
                    forward=[round(sin(face),6),round(-cos(face),6),0.],
                    rotation_z_radians=round(face,6)))
                # Back uprights continue to the ground. The mortised seat is 46 cm high.
                wood=vec([.391,.371,.339])*rand(.56,1.19)
                for dx in [-.223,.223]:
                    m.turn((dx,-.182,0),[(.022,-.004),(.025,.023),(.02,.046),
                        (.017,.112),(.025,.139),(.025,.19),(.019,.214),(.019,.275),(.027,.322),
                        (.029,.408)],'Timber',wood,12,span=.54)
                    m.box((dx,.188,.464),(.051,.053,.932),'Timber',wood,.006)
                    m.box((dx,0,.366),(.033,.366,.071),'Timber',wood*.8,.004)
                    m.rod((dx,-.17,.17),(dx,.193,.17),.016,'Timber',wood,count=8)
                    m.turn((dx,.188,.92),[(.032,0),(.032,.016),(.027,.025),(0,.025)],'Timber',wood*1.17,10)
                for dy in [-.181,.186]:m.box((0,dy,.366),(.445,.042,.081),'Timber',wood,.005)
                m.box((0,-.006,.405),(.512,.436,.031),'Timber',wood*1.1,.006)
                m.box((0,-.009,.439),(.47,.381,.042),'Leather',
                      vec([.534,.529,.421])*rand(.61,1.12),.019)
                m.box((0,.187,.82),(.449,.041,.151),'Timber',wood*1.11,.009)
                for dx in [-.223,.223]:
                    m.rod((dx,.16,.819),(dx,.215,.819),.0067,'Timber',wood*.51,count=8)
                m.box((0,.188,.602),(.441,.033,.053),'Timber',wood,.005)
                m.box((0,.189,.89),(.48,.053,.023),'Timber',wood*1.23,.004)
    m.pose()
    (ROOT/'hall'/'seats.json').write_text(json.dumps(anchors,ensure_ascii=False,indent=1)+'\n')

def dais(m):
    m.pose((0,7.179,0))
    m.part='Imperial_dais'
    for i in range(3):
        m.box((0,-.458+.17*i,.0775+.152*i),(3.69-i*.71,2.18-i*.452,.155),'Pale_marble',.86,.018,span=3.78)
        m.box((0,-.458+.17*i,.026+.152*i),(3.72-i*.71,2.196-i*.452,.041),'Porphyry',.68,.009,span=3.82)
    m.part='Imperial_seat'
    dark=vec([.413,.277,.196])
    purple=vec([.455,.197,.78])
    m.box((0,0,.593),(1.021,.792,.286),'Timber',dark,.029)
    for z,mat in [(.481,'Bronze'),(.707,'Timber'),(.789,'Bronze')]:
        m.box((0,0,z),(1.101,.876,.065),mat,.71,.013)
    m.box((0,0,.887),(1.08,.819,.148),'Timber',dark,.012)
    m.box((0,-.016,1.017),(.869,.71,.116),'Leather',purple,.047)
    m.box((0,.349,1.448),(.986,.101,1.39),'Timber',dark,.016)
    for s in [-1,1]:
        for d,h in [(-.324,.911),(.345,1.72)]:
            m.turn((s*.493,d,.599),[(.066,0),(.066,h-.222),(.072,h-.213),(.072,h-.191),
                (.056,h-.158),(.052,h-.077),(.07,h-.061),(.07,h-.024),(0,h)],'Timber',dark*1.44,24)
            for z in [.353,h-.155,h-.057]:
                m.turn((s*.493,d,z+.599),[(.048,0),(.076,0),(.076,.043),(.048,.043)],'Bronze',.81,23)
        m.box((s*.49,0,1.318),(.13,.857,.09),'Timber',dark*1.15,.021)
        m.box((s*.493,.022,1.362),(.105,.741,.039),'Bronze',.76,.015)
        m.box((s*.431,.28,1.602),(.037,.043,1.048),'Bronze',.75,.008)
    m.box((0,.244,1.6),(.803,.109,1.051),'Leather',purple,.038)
    for z in [1.127,2.086]:
        m.box((0,.233,z),(.869,.124,.047),'Bronze',.92,.008)
    m.box((0,.332,2.177),(1.074,.16,.105),'Timber',dark,.014)
    m.box((0,.332,2.229),(1.116,.169,.035),'Bronze',.87,.008)
    cross(m,0,.178,1.811,.298,'Bronze')
    m.pose()

def stand(m):
    m.part='Gospel_stand'
    for z,w,d,h,mat in [(.052,1.24,1.01,.107,'Verde'),(.136,1.105,.92,.079,'Pale_marble'),
        (.196,1.031,.84,.041,'Bronze'),(.547,.816,.67,.678,'Porphyry'),
        (.895,.931,.816,.107,'Pale_marble'),(.963,1.2,.958,.041,'Bronze'),(1.032,1.279,.976,.102,'Pale_marble')]:
        m.box((0,0,z),(w,d,h),mat,.88,min(.015,.33*h),span=2.13)
    for x in [-.402,.402]:
        for y in [-.333,.333]:
            m.turn((x,y,.199),[(.056,0),(.066,.057),(.054,.092),(.039,.105),
                     (.036,.598),(.061,.61),(.061,.672)],'Pale_marble',.894,23,span=1.36)
    m.part='Stand_cloth'
    path=[(-.505,.224),(-.497,.758),(-.497,1.03),(-.492,1.075),(-.478,1.089),
          (-.444,1.089),(.449,1.089),(.477,1.085),(.494,1.067),(.497,.975),(.495,.268)]
    x,t=np.meshgrid(np.linspace(-.462,.462,95),np.arange(len(path)))
    y,z=vec(path).T[:,t]
    u=smooth((1.092-z)*2.3)
    p=np.stack([x,y+np.sign(y)*u*(.022+.018*np.cos(37*x)+.006*np.sin(54*x)),z+.018*np.sin(21*x)*u],2)
    uv=np.stack([x,z+.472*y],2)
    m.skin('Leather',p,uv,vec([.679,.283,.327]))
    for i in [3,87]:
        m.skin('Tesserae',p[:,i:i+4]+vec([0,-.002,.002]),uv[:,i:i+4],.935)
    # Apply gold threads directly to the folds of the hanging cloth.
    for z0,z1,half in [(.662,.748,.017),(.748,.789,.116),(.789,.892,.017)]:
        X,Z=np.meshgrid(np.linspace(-half,half,27),np.linspace(z0,z1,9))
        d=.022+.018*np.cos(37*X)+.006*np.sin(54*X)
        # For the lower portion, map against the straight span between two cloth rows.
        old=(Z-.224)/(.758-.224)
        v=np.where(Z<.758,1-old*(1-smooth((1.092-.758)*2.3)),(1.03-Z)/.272*smooth((1.092-.758)*2.3))
        P=np.stack([X,-.501-v*d,Z+.018*np.sin(21*X)*v],2)
        m.skin('Tesserae',P,np.stack([X,Z],2),1.)
    book(m,(0,0,1.091),0,1.99,True)

def meeting(m):
    chairs(m)
    dais(m)
    stand(m)
