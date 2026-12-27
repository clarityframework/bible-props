"""Chamber, furniture and the inner hanging. Dimensions in metres."""
from forms import *

LAMP=V([-61.,-2.69,11.0])
def lamps(s):
    o=np.zeros(3);N='Seven lights'
    def cast(p,rim,n=24):s.profile(N,p,rim,gold,GOLD,n)
    cast(o,[(.014,-.001),(.538,-.001),(.541,.104),(.452,.111),(.451,.22),(.35,.239),(.351,.29),(.108,.312)],8)
    cast(o,[(.126,.29),(.126,.344),(.183,.376),(.118,.421),(.05,.454),(.048,2.162)])
    for i in (1,2,3):
        z0=1.73-.26*i
        for side in [-1,1]:
            a=np.linspace(0,pi/2,14)
            p=o+xyz(.301*i*side*sin(a),0,z0+(2.098-z0)*(1-cos(a)))
            for l,r in zip(p,p[1:]):
                u=unit(r-l)
                s.bar(N,l-u*.006,r+u*.006,.0351,gold,GOLD,11)
            for j in [5,9]:s.ball(N,p[j],[.051,.06,.064],gold,n=11,k=GOLD)
        cast(o+z0*Z,[(.045,-.117),(.091,-.065),(.092,-.02),(.077,.054),(.046,.086)])
    for i in range(-3,4):
        p=o+i*.301*X+2.077*Z
        cast(p,[(.037,-.018),(.068,.013),(.041,.053),(.083,.082),(.041,.136),(.091,.164),(.121,.205),(.118,.25),(.085,.251),(.061,.175)])
        s.ball(N,p+Z*.23,[.096,.084,.024],cedar,n=16)
        s.bar('Lights',p+Z*.217,p+Z*.291,.009,void,WOOD)
        z,t=np.meshgrid(lin(0.,1.,10),lin(0.,2*pi,16),indexing='ij')
        radius=.026*(.013+sin(pi*z)**.67)*(.92+.39*cos(pi*z))
        s.grid('Lights',WICK,p+xyz(radius*cos(t)+.033*z**3,radius*sin(t),.266+.139*z),t,z,gold)

    s.at(N,LAMP,pi/2)
    s.at('Lights',LAMP,pi/2)

def table(s):
    p=V([-61.,2.7,11])
    for x in (-.429,.429):
        for y in (-.19,.19):
            o=p+x*X+y*Y
            s.profile('Legs',o,[(.042,0),(.053,.053),(.031,.091),(.041,.17),(.027,.213),(.029,.51),(.045,.57),(.041,.654),(.056,.72)],gold,GOLD)
    for z,w,h,t in [(.698,1.03,.53,.115),(.74,1.071,.58,.047),(.785,1.,.51,.051),(.832,1.076,.59,.061)]:
        s.brick('Table',p+Z*z,[w,h,t],gold,GOLD)
    for x in (-1,1):
        for i in range(6):
            o=p+X*(x*.235)+Z*(.897+.085*i)
            s.ball('Bread',o,[.222,.193,.049],ochre*s.r.uniform(.81,1.11),n=14,k=CLAY)
            for y in (-1,1):s.bar('Racks',o+V([-.193,y*.213,-.039]),o+V([.193,y*.213,-.039]),.011,gold,GOLD)
        s.profile('Cup',p+X*(x*.235)+Z*1.364,[(.066,0),(.049,.041),(.077,.096),(.08,.126),(.072,.126),(.03,.064)],gold,GOLD)

def incense(s):
    p=V([-65.,0,11])
    for z,w,d,c in [(.047,.658,.094,gold),(.154,.592,.127,gold*.69),(.569,.51,.721,gold),(.919,.604,.12,gold*.823),(.983,.653,.051,gold)]:
        s.brick('Incense altar',p+Z*z,[w,w,d],c,GOLD)
    for i in [-1,1]:
        for j in [-1,1]:
            o=p+V([i*.268,j*.268,.991])
            s.profile('Incense horns',o,[(.067,0),(.039,.091),(.022,.127),(.003,.132)],gold,GOLD)
    s.profile('Brazier',p+Z,[ (.112,.003),(.159,.063),(.187,.132),(.174,.136),(.126,.067)],gold*.51,BRONZE)
    for i in range(27):
        a=i*2.399;d=.137*np.sqrt(i/27.)
        s.ball('Resin',p+V([d*cos(a),d*sin(a),1.172-d*.53]),[.034,.034,.029],dark*s.r.uniform(.091,.83),n=7)

def chamber(s):
    s.pave([-68.41,0,11.],31,10.16,edge=1.164)
    s.brick('Western wall',[-83.63,0,21],[.6,10.88,20],dark*.34,CUT)
    s.brick('Ceiling',[-68.5,0,31.29],[31,10.26,.563],cedar,WOOD)
    for side in [-1,1]:
        s.brick('Walls',[-68.49,5.23*side,21],[31.,.44,20.16],stone,CUT)
        s.brick('Jamb',[-52.711,3.767*side,20.96],[.6,2.53,20],stone,CUT)
        s.brick('Jamb',[-53.04,2.62*side,16.],[.313,.396,10],gold,GOLD)
        for z in (11.257,13.62,19.496,26.11,30.61):
            s.brick('Frieze',[-63,4.857*side,z],[19.83,.361,.448],gold*.64,BRONZE)
            s.brick('Frieze',[-63,4.761*side,z+.176],[19.862,.296,.073],gold,GOLD)
        for i in range(10):
            x=-54-i*2
            for j in range(6):
                z=12.67+j*3.256
                s.brick('Panels',[x,4.981*side,z],[1.956,.124,3.206],gold*s.r.uniform(.33,.706),BRONZE)
                for delta in (-.829,.829):s.brick('Panel trim',[x+delta,4.877*side,z],[.072,.102,3.18],gold,GOLD)
                for delta in (-1.392,1.392):s.brick('Panel trim',[x,4.878*side,z+delta],[1.72,.111,.086],gold,GOLD)
                s.brick('Panels',[x,4.868*side,z],[.761,.143,.761],cedar*.629,WOOD,
                    axes=V([X+Z, Y*np.sqrt(2), -X+Z])/np.sqrt(2))
                s.ball('Studs',[x,4.788*side,z],[.122,.076,.122],gold,n=9,k=GOLD)
        for i in range(5):
            s.brick('Rear panels',[-74.56-1.94*i,4.982*side,20.99],[1.937,.134,19.997],dark*.207,WOOD)
    s.brick('East wall',[-52.71,0,26.1],[.6,5.12,10.22],stone,CUT)
    for x in np.arange(-53.6,-82,-1.53):
        s.brick('Rafters',[x,0,30.827],[.433,10.04,.428],cedar,WOOD)
        s.brick('Coffering',[x,0,30.612],[.48,10.04,.073],gold,GOLD)
    for i in range(26):
        y=(i-12.5)*.381
        s.bar('Rings',[-73.,y,31],[-73.,y,30.72],.039,gold,GOLD,12)
    s.bar('Suspension' ,[-73.,-5.,30.856],[-73.,5.,30.856],.081,gold,GOLD,18)

# Two webs share a serrated seam. The front travels down before the fabric relaxes.
DIV=20
SPAN_Y=5.
DROP=19.89
U,H=np.meshgrid(lin(0,1,69),lin(0,1,181))
def amount(t,h):
    q=np.clip((t-.057-h*.696)/.177,0,1)
    return q*q*(3-2*q)
def web(t,side):
    u=U;h=H
    a=amount(t,h);z=30.961-DROP*h
    elapsed=np.maximum(0,t-.057-h*.696)
    flutter=a*np.exp(-elapsed*3.3)*sin(26*elapsed+side*.51)
    slit=(.066*sin(3.83*z)+.033*sin(13.71*z)+.031*cos(21.25*z))
    edge=slit+side*(a*(1.328+1.184*h+.346*sin(h*2.4))+.249*flutter)
    y=edge*(1-u)+side*u*SPAN_Y
    theta=2*pi*(5.14*u+.039*sin(.841*z+.13*u)+.009*sin(2.68*z))+side*.48*sin(4*u)
    move=a*(1-u)**2
    x=-73+.154*(1+.54*h)*sin(theta+1.34)+.039*sin(2*theta+1.8)+.044*sin(.67*z)*cos(4*u)
    x+=move*(.106*side+.192*sin(z*.92+t*8.41+side))+.501*flutter*(1-u)
    z=z+.061*sin(theta)*h**15+.154*move*h+.042*flutter
    return xyz(x,y,z)

def weave():
    d=SPAN_Y*U;b=DROP*H
    edge=np.minimum.reduce([SPAN_Y-d,b,DROP-b])
    cobalt=V([.039,.081,.384]);mulberry=V([.255,.028,.171]);scarlet=V([.551,.033,.016]);cream=V([.925,.652,.357])
    petal=np.abs(sin(3.11*d)*sin(2.39*b))**5
    c=mulberry+np.clip(.44+.25*sin(2.28*d)+.31*cos(2.41*b),0,1)[...,None]*(cobalt-mulberry)
    c+=petal[...,None]*V([.28,.061,.02])
    c[edge<.956]=cobalt*.76
    c[(edge<.69)&(edge>.239)]=scarlet
    c[((edge<.25)&(edge>.146)) | ((edge<.951)&(edge>.825))]=cream
    c[(edge<.689)&(edge>.254)&(sin(8.73*(d+b))*sin(8.73*(d-b))>.3)]=cream
    c[abs(d-.374)<.057]=scarlet*.781
    return c

@lru_cache(None)
def threads(side):
    r=np.random.default_rng(700+side)
    n=470
    return (r.integers(0,len(H),n),r.uniform(.066,.534,n),r.uniform(.023,.25,n),r.uniform(.004,.016,n),
            r.uniform(0,2*pi,n),r.choice([[.47,.069,.037],[.848,.469,.276],[.173,.082,.288]],size=n,axis=0))
def shred(t,side,p):
    rows,w,d,rad,phase,c=threads(side)
    base=p[rows,0];z=H[rows,0]
    a=amount(t,z)
    # At rest the threads sit in the fold. As it separates they extend and sag.
    r=lin(0,1,5)[None,:]
    a=a[:,None];th=phase[:,None]
    wiggle=sin(4*r+th+t*9.5)
    tip=base[:,None,:]+xyz(-.024+r*a*(.118*wiggle+.079*cos(th)), -side*r*w[:,None]*(a-.021),
        -r**1.81*d[:,None]*a+.036*r*wiggle*a-.023*r)
    vdir=xyz(.061*cos(th),np.full_like(th,.061),np.ones_like(th))
    offset=(1-r*.856)[...,None]*rad[:,None,None]*vdir
    pts=np.stack([tip+offset,tip-offset],axis=2)
    n=np.broadcast_to([1.,0.,0.],pts.shape)
    c=np.broadcast_to(c[:,None,None,:],pts.shape)
    uv=np.broadcast_to(np.stack(np.meshgrid([0.,.023],lin(0,1,5)),axis=-1),pts.shape[:-1]+(2,))
    vs=np.concatenate([pts,n,uv,c],axis=-1)
    fs=faces(6,2)+np.arange(len(rows))[:,None,None]*12
    return vs.reshape(-1,11).astype('f'),fs.reshape(-1,3)
def fabric(t,side):
    p=web(t,side)
    cut=np.stack([p[:,0],p[:,0]-.078*X],axis=1)
    uv=xyz(SPAN_Y*U,DROP*H,0)[:,:,:2]/SPAN[FLAX]
    v,f=surface(p,uv,weave())
    rim=surface(cut,uv[:,:2],V([.431,.079,.061]))
    return merge([(v,f),rim,shred(t,side,p)])
def inner():
    s=Model(138)
    chamber(s);lamps(s);table(s);incense(s)
    for side in [-1,1]:
        label='Veil_'+('south' if side==-1 else 'north')
        s.add(label,FLAX,fabric(0,side))
        s.targets[label,FLAX]=[fabric(t,side)[0] for t in lin(0,1,DIV)[1:]]
    return s
if __name__=='__main__':inner().save('sanctuary')
