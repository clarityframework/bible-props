"""A pull, return and release cycle. Tracks and attachment points share one clock."""
from builders import *
from scipy.spatial.transform import Rotation
from scipy.interpolate import CubicSpline
import csv
t=np.arange(193)/24
def curve(a,b):
    v=np.clip((t-a)/(b-a),0,1)
    return v*v*(3-2*v)
slide=-.96*(1-curve(2,2.93)+curve(5,5.94))
turn=1.84*(curve(3,3.91)-curve(4.11,4.95))
stroke=turn*.14/(2*pi)
hinge=np.deg2rad(110)*(1-curve(1.03,1.96)+curve(6,6.84))
peel=curve(7.542,7.99)
wet=curve(3.81,4.1)
deck=xyz(0,slide,0)
pivot=xyz(.22,slide,.971)
rot=Rotation.from_rotvec(hinge[:,None]*Y)
handle=Rotation.from_rotvec(-turn[:,None]*Z)
down=-stroke[:,None]*Z
attack=V([cos(-.651),sin(-.651),0])
def track(m,n,d,r=None,w=None):
    a=dict(translation=gl(d))
    if r is not None:
        q=r.as_quat()
        a['rotation']=q[:,[0,2,1,3]]*[1,1,-1,1]
    if w is not None:a['weights']=w
    m.tracks[n]=a

def press(m):
    m.tracks={}
    hands={}
    B=m.brick
    # Cheeks, wedged head, diagonal braces, guided platen.
    for i in [-1,1]:
        x=i*.46
        B('sleeper',[x,-.162,.091],[.217,1.56,.182],walnut,OAK)
        B('cheek',[x,0,1.275],[.19,.267,2.55],oak,OAK)
        for z in [.26,.534,1.12,1.82,2.262,2.394]:
            B('straps',[x,0,z],[.201,.278,.052],iron*.37,BRONZE)
            m.ball('bolts',[x,-.143,z],[.017,.011,.017],iron,10,BRONZE)
        for s in [-1,1]:
            m.beam('brace',[x,.105*s,.588],[x,.523*s-.06,.142],.116,.115,cedar)
            B('keys',[i*.62,s*.045,2.048],[.044,.066,.39],cedar,OAK,.08*s)
        B('followers',[i*.323,0,1.475],[.052,.125,.806],cedar,OAK)
        B('rails',[i*.251,-.418,.804],[.068,2.001,.091],iron*.45,BRONZE)
        B('feet',[i*.31,-1.279,.403],[.125,.179,.803],cedar,OAK)
        m.beam('truss',[i*.31,-1.253,.27],[i*.289,-.68,.756],.074,.076,oak)
    B('head',[0,0,2.055],[1.436,.241,.356],oak,OAK)
    B('crown',[0,0,2.217],[1.464,.286,.066],cedar,OAK)
    for z in [1.93,1.99,2.124,2.162]:
        B('incision',[0,-.123,z],[.704,.005,.007],walnut)
    for x in np.arange(-.302,.36,.075):
        B('carving',[x,-.124,2.06],[.042,.007,.042],pine,OAK,axes=V([X+Z,Y*1.414,Z-X])*.7071)
    B('frame',[0,0,.664],[1.243,.215,.196],cedar,OAK)
    B('frame',[0,-.419,.729],[.739,1.986,.102],oak,OAK)
    B('frame',[0,-1.279,.32],[.681,.089,.104],cedar,OAK)
    m.profile('nut',[0,0,1.843],[(.153,0),(.164,.024),(.17,.076)],walnut,OAK,24)
    # Right-handed helix and hardwood spindle. One revolution travels 140 mm.
    m.profile('spindle',[0,0,0],[(.001,1.181),(.069,1.186),(.081,1.235),(.112,1.287),
          (.105,1.338),(.107,1.552),(.132,1.58),(.128,1.613),(.082,1.65),(.082,2.421),(.001,2.421)],oak,OAK,40)
    u,v=np.meshgrid(lin(0,5.48*2*pi,290),[-.051,-.027,.027,.051])
    rad=V([.08,.119,.119,.08])[:,None]
    m.grid('spindle',OAK,xyz(rad*cos(u),rad*sin(u),1.665+.14*u/(2*pi)+v),u*.124,v,pine)
    for z in [1.32,1.51,1.552]:
        m.profile('spindle',[0,0,z],[(.103,0),(.115,.007),(.113,.028),(.103,.031)],black,BRONZE,24)
    a=attack
    m.bar('spindle',a*(-.143)+Z*1.425,a*.648+Z*1.425,.035,iron*.51,BRONZE,16,.021)
    m.bar('spindle',a*.569+Z*1.425,a*1.007+Z*1.425,.03,pine,OAK,16,.039)
    for x in [.564,1.013]:
        m.ball('spindle',a*x+Z*1.425,[.048]*3,cedar,16,OAK)
    track(m,'spindle',down,handle)
    hands['bar']=handle.apply(a*.861+Z*1.425)+down
    B('platen',[0,0,1.086],[.526,.564,.094],oak,OAK)
    B('platen',[0,0,1.029+.018],[.471,.536,.024],walnut,OAK)
    B('platen',[0,0,1.162],[.628,.22,.092],cedar,OAK)
    for x in [-.289,.289]:
        B('platen',[x,-.146,1.16],[.102,.073,.062],iron,BRONZE)
        B('platen',[x,.146,1.16],[.102,.073,.062],iron,BRONZE)
    track(m,'platen',down)
    # Stone bed, screws and individual lead sorts, image reads in reverse.
    B('bed',[0,0,.884],[.617,.714,.07],oak,OAK)
    B('bed',[0,0,.929],[.541,.63,.02],stone*.43,CUT)
    for i in [-1,1]:
        B('bed',[i*.214,0,.952],[.025,.54,.026],iron)
        B('bed',[0,i*.258,.952],[.417,.023,.026],iron)
        B('bed',[i*.182,0,.952],[.035,.475,.026],pine,OAK)
        m.bar('bed',[i*.16,-.316,.907],[i*.16,-.44,.907],.019,black,BRONZE)
    m.bar('bed',[-.16,-.44,.907],[.16,-.44,.907],.021,pine,OAK,12)
    for j in range(10):
        for i in range(24):
            B('bed',[(j-4.5)*.028,(i-11.5)*.016,.954],[.0276,.0154,.031],lead*m.r.uniform(.33,.67))
    m.paper('bed',[-.14,.192,.970],-Y*.384,X*.28,17)
    track(m,'bed',deck)
    hands['bed']=deck+[0,-.44,.907]
    # Keep the hinge along +Y. The thin impression becomes visible on its paper side
    # only when pressure has been applied beneath the opaque tympan.
    for s in [-1,1]:
        B('tympan',[-.22,s*.222,.011],[.44,.022,.024],pine,OAK)
        B('tympan',[-.22+s*.208,0,.011],[.024,.432,.024],oak,OAK)
    B('tympan',[-.22,0,.018],[.397,.424,.01],vellum,FLAX)
    B('tympan',[-.22,0,.0074],[.37,.417,.011],vellum*.93,FLAX)
    m.bar('tympan',[-.445,-.082,.011],[-.445,.082,.011],.011,iron,BRONZE,14)
    track(m,'tympan',pivot,rot)
    hands['tympan']=pivot+rot.apply([-.445,0,.011])
    # Thin independently hinged frisket, cut around the forme. Open it before peeling.
    for a in [-1,1]:
        B('frisket',[.17,.201*a,0],[.36,.017,.0022],black,BRONZE)
        B('frisket',[.17+.155*a,0,0],[.021,.401,.0022],black,BRONZE)
    m.bar('frisket',[0,-.21,0],[0,.21,0],.004,iron,BRONZE,10)
    ra=Rotation.from_rotvec((-2.97*(1-curve(.02,1.01)+curve(6.79,7.544)))[:,None]*Y)
    at=pivot+rot.apply([-.39,0,.00021])
    track(m,'frisket',at,rot*ra)
    hands['frisket']=at+(rot*ra).apply([.328,-.19,0])
    u,v=np.meshgrid(lin(0,1,12),lin(0,1,28))
    def sheet(s):
        # Integrate the changing tangent to keep the length of the leaf fixed.
        h=np.maximum(0,s*1.36-.33*v)
        beta=h*(.62+.25*cos(v*3.1)+.052*(u-.5))
        tangent=xyz(-cos(beta),0,-sin(beta))
        q=np.zeros_like(tangent)
        q[:-1]=np.cumsum(((tangent[1:]+tangent[:-1])*.005)[::-1],axis=0)[::-1]
        return q+xyz(-.08-.10*s,.384*(.5-u),-.104*s*s)
    n=16
    w=CubicSpline(lin(0,1,n),np.vstack([np.zeros(n),np.eye(n)]),bc_type='natural')(peel)
    for label,k in [('impression',15),('leaf',FLAT)]:
        def part(s):
            return surface(sheet(s),np.stack([u,v],-1)*.999+.0005,1 if k==15 else vellum)
        m.add(label,k,part(0))
        m.targets[label,k]=[part(j/n)[0] for j in range(1,n+1)]
        z=(wet-.5)*.00088 if k==FLAT else wet*0
        track(m,label,pivot+rot.apply(z[:,None]*Z),rot,w)
    hands['leaf']=pivot+rot.apply(V([sheet(s)[0,5] for s in peel]))
    for j in [-1,1]:
        name='dauber'+str(j)
        m.profile(name,[0,0,0],[(.002,0),(.067,0),(.086,.025),(.087,.054),(.072,.074),
                (.044,.084),(.002,.084)],black,FLAT,24)
        m.profile(name,[0,0,0],[(.084,.051),(.088,.069),(.062,.092),(.026,.10),(.015,.135),
                (.019,.217),(.027,.233),(.026,.247),(.002,.252)],cedar,OAK,24)
        m.profile(name,[0,0,0],[(.086,.056),(.09,.063),(.087,.068)],pine,FLAX,24)
        a=curve(.58,1.30)
        d=xyz(-.068+.138*curve(0,.55)-.811*a,slide*(1-a)-.96*a+j*.099+.064*sin(t*10)*(1-a),
              .971+.016*sin(t*10)**2*(1-a)+.233*sin(pi*a)-.064*a)
        track(m,name,d)
        hands[name]=d+[0,0,.172]
    # Rounce and barrel. Positive carriage motion winds the strap around the drum.
    m.bar('drum',[-.641,0,0],[.345,0,0],.169,walnut,OAK,24)
    m.bar('drum',[-.641,0,0],[-.641,.164,0],.022,iron,BRONZE,10)
    m.bar('drum',[-.641,.164,0],[-.814,.164,0],.024,pine,OAK,14)
    rd=Rotation.from_rotvec((slide/-.169)[:,None]*X)
    drum=np.broadcast_to([0.,-.465,.502],(193,3))
    track(m,'drum',drum,rd)
    hands['rounce']=drum+rd.apply([-.66,.164,0])
    B('ink-table',[-.741,-.96,.872],[.444,.616,.068],black,TAR)
    for x in [-.91,-.586]:
        for y in [-1.184,-.706]:B('ink-table',[x,y,.423],[.071,.071,.847],walnut,OAK)
    with open(ROOT/'grips.csv','w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['frame','seconds','target','x','y','z'])
        for i,s in enumerate(t):
            for key,pos in hands.items():writer.writerow([i,round(s,6),key,*pos[i].round(6)])
if __name__=='__main__':
    m=Model(53);press(m);m.save('press')
