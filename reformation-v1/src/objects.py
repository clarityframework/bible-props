"""Place books, tools and household furniture with their base at Z=0."""
from builders import *

def paste(m,obj,o,a=0,s=1):
    for name,k,v,f,places in obj.items():
        for p,b,d in places:
            q=v.copy()
            q[:,:3]=((v[:,:3]*d)@yaw(b)+p)*s@yaw(a)+o
            q[:,3:6]=v[:,3:6]@yaw(b+a)
            m.add(name,k,(q,f))

def book(m,o=(0,0,0),w=.147,h=.21,d=.057,c=burg,k=15):
    o=V(o)
    for j in [0,1]:
        m.brick('binding',o+[0,0,(.06+j*.88)*d],[w,h,.12*d],c,TAR)
    m.brick('leaves',o+[0,0,.5*d],[w*.962,h*.935,d*.79],vellum,FLAX)
    m.brick('spine',o+[-.467*w,0,d/2],[w*.081,h,d*.938],c,TAR)
    for y in [-.4,-.22,.22,.4]:
        m.bar('raised-bands',o+[-.51*w,y*h,.11*d],o+[-.51*w,y*h,.91*d],.014*w,c*1.32,TAR,10)
    for x in [-1,1]:
        for y in [-1,1]:
            m.brick('fillet',o+[.427*w*x,.428*h*y,d+.00024],[w*.091,h*.068,.001],gold,GOLD,.785)
            m.ball('boss',o+[.427*w*x,.428*h*y,d+.00089],[.031*w]*3,gold,12,GOLD)
        m.brick('fillet',o+[.413*w*x,0,d+.00011],[.009*w,.8*h,.00022],gold,GOLD)
        m.brick('fillet',o+[0,.388*h*x,d+.00011],[.825*w,.008*h,.00022],gold,GOLD)
    m.brick('foil',o+[0,0,d+.00024],[.22*w,.22*w,.00042],gold,GOLD,pi/4)
    m.brick('foil',o+[0,0,d+.00052],[.18*w,.18*w,.00019],c,FLAT,pi/4)
    for dx,dy in [(.113,.013),(.016,.127)]:
        m.brick('foil',o+Z*(d+.00076),[dx*w,dy*h,.0002],gold,GOLD)
    for y in [-.217,.217]:
        m.brick('fore-edge',o+[w*.49,y*h,d/2],[.071*w,.071*h,1.058*d],gold,BRONZE)
    if k:
        m.paper('front-leaf',o+[-.47*w,.461*h,.899*d],.93*w*X,-.922*h*Y,k)

def opened(m,o,w=.2,h=.29,d=.053):
    for j in [-1,1]:
        u,v=np.meshgrid(lin(0,1,18),lin(0,1,12))
        x=u if j==1 else 1-u
        pos=V(o)+xyz(j*w*x,h*(.5-v),d+.017*sin(pi*x*.934)**.7+.004*x+.001*sin(v*6+x)*x)
        m.grid('text',15 if j==-1 else 16,pos,u*.999+.0005,v*.999+.0005,1.,False)
        m.brick('binding',V(o)+X*j*w/2+Z*.005,[w*1.024,h*1.034,.01],burg,TAR)
        m.brick('leaves',V(o)+X*j*w/2+Z*(d+.009)/2,[w,h,d-.0092],vellum,FLAX)
        for a in range(7):
            pr=pos.copy();pr[...,2]=.012+(pr[...,2]-.011)*(.12+.12*a)
            m.grid('edge',FLAT,pr,u,v,vellum*(1-.043*a))

def object_model(name):
    m=Model(300)
    B=m.brick
    if name=='pocket':
        book(m)
    if name=='chain':
        book(m,w=.283,h=.406,d=.107,c=walnut,k=16)
        m.loop('ring',[.149,0,.056],X*.023,Z*.023,.0048,iron,BRONZE)
        for i in range(19):
            a=i/18
            pos=[.17+.603*a,.034*sin(2*pi*a),.014+.041*max(0,1-a*3)**2]
            m.loop('chain',pos,X*.023,(Y if i%2 else Z)*.011,.0036,iron,BRONZE,18,6)
        m.loop('terminal',[.803,0,.033],X*.032,Z*.028,.005,iron,BRONZE)
        B('anchor',[.842,0,.034],[.012,.086,.068],iron,BRONZE)
    if name=='spectacles':
        for x in [-1,1]:
            p=V([.032*x,0,.004])
            m.loop('frame',p,X*.026,Y*.026,.0023,oak*.86,OAK,64,9)
            m.loop('wire',p,X*.0238,Y*.0238,.00083,gold,BRONZE,64)
            m.ball('lens',p,[.024,.024,.00296],marble,40,18)
            m.beam('bridge',p+[-x*.011,.023,.001*x],[0,.046,.004+.001*x],.0058,.0022,pine,OAK)
        m.ball('rivet',[0,.046,.007],[.0039,.0039,.003],gold,18,GOLD)
    if name=='glass':
        for z in [.008,.265]:
            m.profile('disc',[0,0,z],[(.0001,-.008),(.093,-.008),(.096,-.002),(.096,.006),(.088,.011),(.0001,.011)],walnut,OAK,40)
            m.profile('inlay',[0,0,z],[(.0962,-.001),(.0962,.003)],gold,GOLD,40)
        for a in np.arange(4)*pi/2+pi/4:
            m.profile('post',[.078*cos(a),.078*sin(a),0],[(.012,.013),(.011,.034),(.008,.045),(.006,.2),(.012,.232),(.012,.261)],oak,OAK,16)
        m.profile('bulb',[0,0,0],[(.002,.02),(.044,.021),(.053,.037),(.056,.06),(.048,.088),(.007,.128),
              (.005,.137),(.007,.146),(.048,.184),(.056,.212),(.054,.238),(.042,.254),(.002,.255)],marble,18,42)
        m.profile('sand',[0,0,0],[(.049,.03),(.052,.043),(.048,.055),(.0013,.085),(.0013,.146),(.033,.173),(.041,.181),(.001,.182)],ochre*1.83,FLAT,38)
    if name=='quill':
        m.profile('pot',[0,0,0],[(.032,0),(.045,.006),(.048,.037),(.026,.058),(.025,.073),(.018,.073),(.019,.054)],moss,BRONZE,20,flute=.045)
        m.ball('ink',[0,0,.064],[.0175,.0175,.003],black*.133)
        axis=unit(V([.37,.076,1.]))
        side=unit(np.cross(Y,axis))
        m.bar('shaft',Z*.041,Z*.041+axis*.323,.00264,vellum,FLAT,10,.0004)
        for j in [-1,1]:
            for i in range(55):
                a=i/55
                root=Z*.041+axis*(.104+.215*a)
                r=.0226*(.58+.42*sin(a*3))*(1-a**7)
                end=root+side*j*r+axis*(.004+.021*sin(pi*(a*.85+.015)))*(1-a**8)
                p=V([[root,root+(end-root)*.52-Y*.002,end],[root+.0041*axis,(end+root)*.5+.0045*axis-Y*.002,end+.0042*axis]])
                m.grid('vanes',FLAT,p,*np.meshgrid([0,1,2],[0,1]),marble*m.r.uniform(.67,1.))
    if name=='candle':
        m.profile('base',[0,0,0],[(.001,.001),(.083,0),(.093,.011),(.09,.02),(.079,.022),(.026,.012),(.016,.062),(.027,.084),(.032,.10)],gold,BRONZE,42)
        m.loop('loop',[.089,0,.038],X*.028,Z*.029,.005,gold,BRONZE,29)
        m.profile('wax',[0,0,0],[(.024,.097),(.021,.251),(.022,.267),(.005,.258)],vellum,FLAT,32,flute=.053)
        for i in range(7):
            a=i*2*pi/7
            m.ball('drip',[.021*sin(a),.021*cos(a),.249],[.003,.003,.01+.031*sin(2*a)**2],vellum*.82)
        m.bar('wick',[0,0,.257],[.003,0,.279],.0016,black)
        m.profile('light',[0,0,0],[(.001,.27),(.008,.284),(.007,.292),(.0002,.311)],ochre,WICK,18)
    if name=='seal':
        m.profile('handle',[0,0,0],[(.019,0),(.021,.023),(.014,.034),(.011,.047),(.023,.076),(.018,.088),(.003,.096)],walnut,OAK,28,flute=.089)
        m.profile('die',[0,0,0],[(.001,0),(.026,0),(.026,.013),(.016,.022)],gold,GOLD,28)
        m.profile('ferrule',[0,0,0],[(.014,.034),(.015,.041)],gold,GOLD,28)
    if name=='letter':
        B('fold',[0,0,.002],[.213,.142,.004],vellum,FLAX)
        for s in [-1,1]:
            m.beam('crease',[0,-.024,.0046],[s*.106,.071,.0046],.0016,.0007,pine,FLAT)
        for a in [.013,-.013]:
            B('cord',[a,0,.0048],[.003,.143,.002],burg)
        m.profile('wax',[0,-.02,0],[(.024,.005),(.023,.011),(.016,.009),(.001,.009)],red,FLAT,42,.122)
        m.loop('stamp',[0,-.02,.011],X*.016,Y*.016,.001,red*.56)
        for a in np.arange(6)*pi/3:
            m.bar('stamp',[0,-.02,.01],[.012*cos(a),-.02+.012*sin(a),.01],.0016,red*1.47)
    return m

ITEMS=['spectacles','glass','quill','candle','seal','letter','pocket','chain']
if __name__=='__main__':
    for key in ITEMS:object_model(key).save(key)
