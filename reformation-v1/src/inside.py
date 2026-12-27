from objects import *

ROOMS=['shop','cell','lecture','tower','supper','gaol']
def window(m,x,y,z,w,h,vertical=False):
    B=m.brick
    for a in [-1,1]:
        B('jamb',[x,y+a*w/2,z+h/2],[.341,.12,h+.19],stone,CUT)
        B('sill',[x+.04,y,z+h*(.5+a*.5)],[.455,w+.246,.125],stone,CUT)
    if vertical:
        for i in np.arange(-w*.4,w*.5,.16):
            m.bar('bar',[x,y+i,z],[x,y+i,z+h],.022,black,BRONZE,10)
        B('grille',[x,y,z+h*.54],[.034,w,.039],iron,BRONZE)
    else:
        B('mullion',[x,y,z+h*.5],[.164,.097,h],walnut,OAK)
        B('transom',[x,y,z+h*.57],[.127,w,.069],walnut,OAK)
        for side in [-1,1]:
            for j in np.arange(-w/2-h,w/2,.236):
                lo=max(0,-w/2-j);hi=min(h,w/2-j)
                if hi-lo>.027:
                    m.beam('lead',[x,y+side*(lo+j),z+lo],[x,y+side*(hi+j),z+hi],.011,.008,iron*.43,FLAT)

def interior(m,tag):
    r=m.r;B=m.brick
    c=tag in ['cell','gaol','tower']
    cold=tag in ['tower','gaol']
    x=1.99 if c else 3.17
    y=2.18 if c else 3.01
    h=3.15 if c else 3.88
    a=.745 if c else 1.05
    w=1.1 if c else 2.06
    z=1.78 if tag=='gaol' else 1.02
    tall=.827 if tag=='gaol' else (1.51 if c else 1.86)
    if cold:
        for j in range(17):
            for i in range(10):
                B('flags',[(i-4.5)*.45,(j-9.6)*.327,-.041],[.445,.322,.08],stone*r.uniform(.31,.69),CUT)
    else:
        for j in range(39):
            B('planks',[0,y-.125-.247*j,-.041],[x*2+.142,.244,.08],oak*r.uniform(.37,.88),OAK)
    B('floor',[0,0,-.131],[x*2+.23,2*y+1,.12],black)
    walls=[(V([0,y,0]),2*x,X),(V([x,0,0]),2*y,Y)]
    for p,b,u in walls:
        if cold:
            rows=round(h/.283)
            for j in range(rows):
                lo=-b*.5
                while lo<b*.5:
                    hi=min(b*.5,lo+r.uniform(.48,.91))
                    if hi>b*.5-.18:hi=b*.5
                    B('block',p+u*(lo+hi)/2+Z*(j+.5)*h/rows,[.206,.208,h/rows-.012]+u*(hi-lo-.221),stone*r.uniform(.32,.78),CUT)
                    lo=hi
            B('mortar',p+V([Y[0],Y[1],0])*.087+x*0+Z*h*.5+(X-Y)*.087*u[1],
              [.13,.13,h]+u*(b-.135),dark,CUT)
        else:
            B('lime',p+Z*h*.5,[.206,.206,h]+u*(b-.19),marble*.704,CUT)
            for height in [.12,1.,h-.285]:
                B('tie',p+Z*height,[.254,.254,.155]+u*(b-.204),cedar,OAK)
            for t in lin(-.48,.48,4):
                B('stud',p+u*t*b+Z*h*.5,[.242,.244,h],walnut,OAK)
            if tag in ['lecture','supper']:
                for v in np.arange(-b*.5+.116,b*.5,.21):
                    B('panelling',p+u*v+Z*.53,[.31,.31,.952]-u*.106,oak*r.uniform(.38,.71),OAK)
    for l,rgt in [(-y,a-w/2),(a+w/2,y)]:
        B('window-wall',[-x,(l+rgt)/2,h/2],[.244,rgt-l+.007,h],stone*(.53 if cold else .938),CUT)
    for lo,hi in [(0,z),(z+tall,h)]:
        B('spandrel',[-x,a,(lo+hi)/2],[.244,w,hi-lo],stone*(.66 if cold else .923),CUT)
    window(m,-x,a,z,w,tall,tag=='gaol')
    for v in np.arange(-y+.21,y,.86):
        B('beam',[0,v,h-.121],[2*x,.183,.247],walnut,OAK)
    B('ceiling',[0,0,h+.055],[2*x,2*y,.11],cedar,OAK)
    if not cold:
        for a0 in np.arange(-y+.21,y,.86):
            for side in [-1,1]:
                m.beam('knee',[side*(x-.138),a0,h-.809],[side*(x-.792),a0,h-.196],.121,.119,cedar)
        # Pegged panel rails, short braces and bevelled stops at the post feet.
        for u0 in np.linspace(-.48,.48,5):
            for a0 in [1.03,h-.286]:
                for b0 in [-.042,.042]:
                    m.ball('peg',[2*x*u0+b0,y-.134,a0],[.014,.01,.014],pine,8,OAK)
            B('skirting',[2*x*u0,y-.073,.137],[.274,.154,.249],oak,OAK)
        for x0 in [-x*.77,x*.764]:
            m.beam('knee',[x0,y-.14,h-.277],[x0+.486,y-.14,h-.916],.076,.09,walnut)
    if tag not in ['gaol','tower']:
        dx=x-.178;dy=-1.33 if not c else -.95
        for j in range(8):
            B('door',[dx,dy+.136*(j-3.5),1.064],[.108,.135,2.128],oak*m.r.uniform(.54,.81),OAK)
        for side in [-1,1]:
            B('frame',[dx,dy+side*.591,1.1],[.176,.102,2.2],cedar,OAK)
        B('frame',[dx,dy,2.191],[.201,1.292,.119],walnut,OAK)
        for height in [.371,1.71]:
            B('hinge',[dx-.068,dy+.189,height],[.024,.812,.048],black,BRONZE)
        m.loop('knocker',[dx-.096,dy-.311,1.121],Y*.073,Z*.073,.013,iron,BRONZE)
    if tag=='gaol':
        for j in range(7):B('door',[1.91,.178*j-.45,1.05],[.065,.173,2.11],walnut,TAR)
        for l in [.345,1.63]:B('bars',[1.856,.11,l],[.054,1.28,.095],black,BRONZE)

def table(m,x,y,w,d,z=.81,c=oak):
    for i in range(4):m.brick('board',[x,y+d*(i-1.5)*.25,z-.029],[w,d*.25-.002,.058],c*m.r.uniform(.78,1.04),OAK)
    for a in [-1,1]:
        for b in [-1,1]:
            m.profile('leg',[x+a*w*.398,y+b*d*.372,0],
                [(.056,0),(.068,.055),(.04,z*.31),(.042,z*.64),(.067,z*.72),(.069,z-.043)],cedar,OAK,12)
        m.brick('rail',[x,y+a*d*.38,z-.104],[w*.87,.064,.099],walnut,OAK)
        m.brick('rail',[x+w*a*.398,y,.152],[.057,d*.795,.079],cedar,OAK)
    m.brick('rail',[x,y,.162],[w*.79,.051,.075],oak,OAK)
def books(m,x,y,z,count=4):
    for i in range(count):
        q=Model(i)
        book(q,w=.204,h=.295,d=.065,c=[walnut,moss,burg,oak][i%4],k=None)
        paste(m,q,[x,y,z+i*.067],.14*sin(i*2))
def chair(m,x,y):
    table(m,x,y,.48,.448,.456,cedar)
    for i in [-1,1]:m.brick('back',[x+i*.193,y-.18,.698],[.044,.044,.701],oak,OAK)
    for z in [.68,.91]:m.brick('back',[x,y-.18,z],[.402,.05,.136],oak,OAK)
def case(m,x,y,z):
    B=m.brick
    B('type-case',[x,y,z+.017],[1.428,.72,.034],cedar,OAK)
    for i in range(13):
        B('long-divider',[x+(i-6)*.118,y,z+.055],[.011,.722,.076],pine,OAK)
    for j in range(7):
        B('short-divider',[x,y+(j-3)*.118,z+.055],[1.416,.012,.076],oak,OAK)
    for i in range(12):
        for j in range(6):
            x0=x+(i-5.5)*.118;y0=y+(j-2.5)*.118
            B('sorts',[x0,y0,z+.043],[.099,.096,.024],black)
            for a in range(3):
                for b in range(4):
                    if m.r.random()<.18:continue
                    X0=V([x0+(a-1)*.03,y0+(b-1.5)*.022,z+m.r.uniform(.061,.068)])
                    B('slug',X0,[.025,.017,.026],lead*m.r.uniform(.48,1),FLAT,m.r.uniform(-.11,.11))
                    B('face',X0+[0,0,.014],[.013,.004,.003],black,FLAT,m.r.uniform(-1,1))

def line(m,x0,y,z,n):
    a=lin(0,1,32);w=n*.409
    def cord(u):return xyz(x0+w*u,y,z-.12*sin(pi*u))
    for j in range(32):m.bar('line',cord(a[j]),cord(a[j+1]),.005,walnut)
    for side in [-1,1]:
        bound=(-3.101 if side==-1 else 3.101)
        p0=cord(float(side>0))
        m.bar('line',p0,[bound,y,z+.037],.005,walnut)
        m.ball('peg',[bound,y,z+.037],[.109,.021,.024],walnut)
    for i in range(n):
        xc=(i+.5)/n
        u,v=np.meshgrid(lin(0,1,12),lin(0,1,13))
        p=cord(xc+(u-.5)*.33/w)+xyz(0,.019*sin(u*8+i)*v+.08*v*v,-.46*v)
        m.grid('drying-paper',15+i%2,p,u,v,1.,False)
        for side in [-1,1]:
            m.brick('pin',cord(xc+side*.111/w),[.018,.029,.093],pine,OAK,.12*i)

def setup(key):
    m=Model(99+ROOMS.index(key));interior(m,key);B=m.brick
    if key=='shop':
        table(m,1.918,.32,1.94,1.,.932)
        case(m,1.807,.29,.932)
        table(m,-1.618,1.58,2.005,.801)
        case(m,-1.571,1.585,.81)
        table(m,.67,2.432,2.84,.705)
        for i in range(5):books(m,i*.471-.258,2.39,.81,2+i%3)
        for j in range(3):
            line(m,-2.783,2.38-1.058*j,3.072+j*.241,13)
        for i in range(4):
            B('ream',[2.688,.166,.946+i*.031],[.304,.263,.029],vellum,FLAX,.035*i)
        B('stock',[1.986,-1.418,.27],[.661,.575,.535],walnut,TAR)
        for j in range(3):B('ream',[2.003,-1.446,.597+j*.125],[.548,.446,.119],vellum,FLAX,.034*j)
        chair(m,-1.774,.84)
        # Bank of shallow sort drawers with turned pulls.
        for j in range(4):
            for i in range(4):
                x=-2.368+.388*i
                B('drawer',[x,1.59,.292+.124*j],[.376,.585,.119],oak*m.r.uniform(.37,.714),OAK)
                m.ball('pull',[x,1.269,.295+.124*j],[.029,.036,.029],walnut,n=9,k=OAK)
        for k in range(2):
            B('type-shelf',[1.221,2.681,1.606+.371*k],[2.836,.334,.038],oak,OAK)
            for j in range(8):
                B('ream',[-.028+j*.34,2.678,1.737+.371*k],[.304,.291,.221],vellum*m.r.uniform(.73,.98),FLAX,m.r.uniform(-.034,.034))
                B('binding-string',[-.028+j*.34,2.524,1.737+.371*k],[.018,.012,.22],cedar,OAK)
        for j in range(7):
            a=2*pi*j/7
            B('sort-pie',[-.727+.153*sin(a),-.924+.177*cos(a),.909],[.043,.015,.006],lead*.52,BRONZE,a)
        for j in range(3):
            B('paper-stack',[-1.151,2.718,.16+j*.312],[.884,.364,.304],walnut,OAK)
            B('panels',[-1.151,2.534,.161+j*.312],[.783,.041,.241],oak,OAK)
            m.ball('handle',[-1.151,2.487,.161+j*.312],[.035]*3,gold,12,BRONZE)

    if key in ['cell','gaol']:
        B('cot',[1.103,.852,.28],[.938,2.13,.167],cedar,OAK)
        for dx in [-.388,.388]:
            for dy in [-.903,.903]:B('cot',[1.103+dx,.852+dy,.283],[.11,.113,.566],walnut,OAK)
        m.solid('mattress',FLAX,[1.1,.85,.421],[.865,2,.122],c=stone*.724,n=8)
        u,v=np.meshgrid(lin(-1,1,36),lin(-1,1,44))
        m.grid('blanket',FLAX,xyz(1.1+.502*u,.556+.72*v,.534+.012*sin(u*19+v*4)-.235*u**32-.076*((1-v)*.5)**16),u,v,moss if key=='cell' else dark)
        if key=='cell':
            table(m,-1.025,.625,1.228,.666)
            opened(m,[-1.06,.615,.81],.146,.218)
            paste(m,object_model('candle'),[-.65,.765,.81])
            chair(m,-1.174,.038)
            B('cross',[0,2.04,1.873],[.09,.05,.926],walnut,OAK)
            B('cross',[0,2.038,2.047],[.602,.051,.088],walnut,OAK)
        else:
            for j in range(370):
                B('straw',[-.052+m.r.uniform(-1,1),.78+m.r.uniform(-1,1),m.r.uniform(.002,.012)],
                  [.134,.005,.003],pine*m.r.uniform(.53,.98),FLAT,m.r.uniform(0,pi))
            m.loop('ring',[-.474,1.98,1.026],X*.098,Z*.098,.018,iron,BRONZE)
            for j in range(13):
                m.loop('links',[-.47+.029*sin(j*.7),1.963-.007*j,.93-.073*j],
                    Z*.055,(X if j%2 else Y)*.034,.009,iron,BRONZE,20)
            m.profile('bowl',[-.89,.26,0],[(.07,.009),(.149,.11),(.138,.11),(.061,.022),(.001,.022)],roof,CLAY,24)
    if key=='lecture':
        B('stage',[0,1.993,.141],[4.993,1.698,.282],oak,OAK)
        B('stage',[0,1.051,.072],[2.29,.251,.144],cedar,OAK)
        B('lectern',[0,1.744,.836],[1.252,.636,1.11],walnut,OAK)
        for u in np.arange(-.566,.64,.139):
            B('panels',[u,1.405,.799],[.107,.037,.943],oak,OAK)
        B('ledge',[0,1.736,1.398],[1.412,.803,.069],oak,OAK)
        opened(m,[-.171,1.67,1.433],.198,.271)
        paste(m,object_model('glass'),[.443,1.65,1.435])
        for j in range(3):
            for x in [-1.42,1.42]:
                table(m,x,.46-j*1.077,2.116,.461,.834,cedar)
                table(m,x,-.015-j*1.077,2.064,.274,.453,oak)
                books(m,x+.494*cos(j),.427-j*1.077,.834,1)
        B('back-board',[0,2.811,2.066],[2.437,.135,2.099],cedar,OAK)
        for i in range(5):
            m.loop('orbits',[0,2.735,2.139],X*(.19+i*.161),Z*(.19+i*.161),.008,gold,GOLD)
            m.ball('orbs',[(.19+i*.161)*cos(i*1.47),2.73,2.139+(.19+i*.161)*sin(i*1.47)],[.041]*3,marble)
    if key=='tower':
        table(m,-.48,.566,2.371,1.12)
        opened(m,[-.675,.369,.81])
        for name,loc in [('letter',(.123,.356)),('spectacles',(-.594,.735)),('quill',(-.246,.57)),
            ('candle',(-1.412,.861)),('seal',(.142,.622)),('glass',(.431,.921))]:
            paste(m,object_model(name),[*loc,.81])
        books(m,-1.276,.395,.81,3)
        chair(m,-.633,-.346)
        for j in range(3):
            B('shelf',[.621,1.793,.698+j*.456],[2.16,.415,.05],oak,OAK)
            for i in range(6):books(m,-.272+i*.35,1.792,.724+j*.456,2+(i+j)%4)
        for x in [-.492,1.721]:B('post',[x,1.824,.985],[.076,.42,1.972],cedar,OAK)
    if key=='supper':
        table(m,0,.019,3.48,1.304)
        u,v=np.meshgrid(lin(-1,1,88),lin(-1,1,72))
        m.grid('cloth',FLAX,xyz(u*1.806,v*.754,.831-.35*u**74-.349*v**50+.004*sin(u*95+v)),u*1.831,v*.733,
               np.where((abs(v)>.637)[...,None]&(abs(v)<.713)[...,None],moss,vellum))
        for i in [-1,0,1]:
            chair(m,1.09*i,-.986)
            for j in [-1,1]:
                p=[i*1.09,.426*j,.834]
                m.profile('dish',p,[(.001,.003),(.109,0),(.182,.046),(.174,.052),(.106,.013),(.001,.013)],stone,BRONZE,36)
                m.ball('bread',V(p)+Z*.052,[.094,.066,.048],pine,16,OAK)
                m.profile('cup',V(p)+X*.265,[(.046,.001),(.03,.016),(.017,.067),(.053,.128),(.048,.129),(.01,.082)],iron,BRONZE,24)
        for x in [-.618,.589]:paste(m,object_model('candle'),[x,0,.832])
        table(m,0,2.389,3.72,.611)
        for x in [-1.41,-.94,1.,1.383]:
            m.profile('jug',[x,2.346,.81],[(.12,0),(.149,.106),(.152,.218),(.061,.321),(.048,.428),(.064,.446),(.047,.452),(.043,.391)],moss,BRONZE,26)
        paste(m,object_model('chain'),[-.294,2.336,.81])
    if key=='cell':
        m.brick('board',[1.126,1.729,.368],[.92,.086,.459],oak,OAK)
        m.solid('pillow',FLAX,[1.114,1.5,.544],[.689,.331,.169],c=stone,n=6)
        m.brick('stool',[-.856,1.924,.128],[.817,.26,.241],cedar,OAK)
    if key=='supper':
        for j in range(3):
            m.brick('dresser',[1.183,2.67,1.361+j*.382],[2.793,.292,.043],oak,OAK)
            for i in range(6):
                m.loop('lip',[.141+i*.416,2.616,1.557+j*.382],X*.134,Z*.134,.014,stone,FLAT)
                m.ball('bowl',[.141+i*.416,2.64,1.557+j*.382],[.137,.042,.137],stone,22,BRONZE)
    return m
if __name__=='__main__':
    import sys
    for key in sys.argv[1:] or ROOMS:setup(key).save(key)
