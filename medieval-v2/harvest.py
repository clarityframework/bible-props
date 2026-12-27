"""Heaped fruit and kitchen crops. All surfaces generated at build time."""
from mason import V,X,Y,Z,np,pi,sin,cos,ry,rz,SURF

COLOURS={
    "pippin":"b6ac49","russet":"be803e","orchard":"909642","quince":"d7b751","butter":"ceb25e",
    "copper":"b77139","husk":"dca565","root":"ebe0bf","shoulder":"a76c80","wilt":"9d9845",
    "heart":"acb861","rib":"bbca86","cabbage":"618044","broad":"76934b","outer":"416747",
    "flax":"be9960","fava":"aea057","bean":"baa560","lavender":"7c69a2","lilac":"a283c6",
    "down":"93a481","glaucous":"58816a","tuft":"97a444","umbel":"bbba59","white":"c5cd94",
}
for m,c in COLOURS.items():SURF[m]=(c,.79,1.6)
MARKET=(("apple","pear","onion"),("turnip","cabbage","beans"),(),(),(),("cabbage","onion","apple"))
HERBS=("sage","lavender","fennel","leek")
def axis(a):
    return V([cos(a),sin(a),0])

def leaf(s,a,b,span,width,m,arch=.008):
    mid=.5*(a+b)+Z*arch
    ridge=mid+.27*width*Z
    s.add([a,mid-span*width,ridge,mid+span*width,b],[[0,1,2],[0,2,3],[1,4,2],[2,4,3]],m)

def drops(rng,n,radius):
    # Release one at a time. Estimate the support height on an irregular
    # ellipsoid packing. Prefer sites with a low landing over the rim.
    heap=[]
    for j in range(n):
        r=radius*rng.uniform(.86,1.06)
        proposals=rng.normal(0,.27 if j<n*.67 else .14,(40,2))
        proposals=proposals[(abs(proposals)<[.378-r,.337-r]).all(1)]
        if not len(proposals):continue
        z=np.full(len(proposals),r)
        if heap:
            q=V(heap)
            d2=np.sum((q[None,:,:2]-proposals[:,None])**2,axis=2)
            contact=(q[None,:,3]+r)**2-d2
            z=np.maximum(z,(np.where(contact>0,q[:,2]+np.sqrt(np.maximum(contact,0))*.954,0)).max(1))
        idx=np.argmin(z+.57*np.linalg.norm(proposals,axis=1)+rng.uniform(0,r*.54,len(z)))
        heap.append([*proposals[idx],z[idx],r])
    return heap

def cabbage(s,c,r,g):
    s.oval(c,[r*.926,r*.95,r*.931],"heart",n=13,b=8)
    phase=g.uniform(0,pi)
    for k in range(9):
        az=k*2.4+phase
        a,t=np.meshgrid(np.linspace(-1,1,8),np.linspace(0,1,7))
        u=az+a*(.19+.92*np.sin(2.51*t)**.61)
        arc=t*(2.63-.083*k+.24*np.cos(a*2))-.96
        rho=r*(.863+k*.034+.046*np.cos(a*10)*t+.032*np.sin(a*24)*t*t)
        p=np.stack([np.cos(u)*np.cos(arc)*rho,np.sin(u)*np.cos(arc)*rho,
                    np.sin(arc)*rho+.028*r*np.cos(a*17+az)*t],2)
        s.panel(c+p,["heart","rib","broad","broad","cabbage","broad","cabbage","outer","outer"][k])
        s.line(c+.5*(p[:5,3]+p[:5,4]),.0027,"rib",4)
def sacks(s,c,g):
    for sign in [-1,1]:
        p=c+[sign*.176,sign*.064,0]
        h=.268+sign*.047
        t=np.linspace(0,2*pi,24)
        profile=np.array([[0,.121],[.044,.165],[.161,.17],[h-.045,.142],[h,.149],[h+.009,.138],[h-.054,.135],[h-.012,.052],[h,0.]])
        z,r=profile.T
        r=r[:,None]*(1+.047*np.sin(t*5+.5*sign))
        q=np.stack([r*np.cos(t),r*np.sin(t),z[:,None]*(1+.057*np.cos(t*3))],2)
        s.panel(p+q,"flax",True)
        s.line(p+q[4],.01,"linen",7)
        for j in range(147):
            a=j*2.399
            v=.136*np.sqrt(j/147)
            f=p+v*axis(a)+Z*(h+.009-2.34*v*v+h*.041*cos(a*3))
            s.oval(f,[.014,.010,.009],"fava" if j%4 else "bean",rz(j*.89),6,4)

def produce(s,u,v,index,num):
    tag=MARKET[index][num]
    s.node=f"market.stall_{index}.{tag}"
    s.crops.append(tag)
    g=np.random.default_rng([s.seed,index,num,971])
    c=V([u,v,.768])
    start=s.rng.bit_generator.state
    if tag=="beans":
        sacks(s,c,g)
    else:
        n,r={"apple":(101,.047),"pear":(71,.053),"onion":(96,.044),"turnip":(48,.061),"cabbage":(8,.116)}[tag]
        for j,(x,y,z,r) in enumerate(drops(g,n,r)):
            p=c+[x,y,z]
            if tag=="cabbage":
                cabbage(s,p,r,g)
                continue
            a=g.uniform(-pi,pi)
            d=rz(a)@ry(g.uniform(-.96,.96))
            pol=d@Z
            if tag=="apple":
                profile=[(-.69,0),(-.85,.48),(-.61,.84),(.12,1),(.69,.85),(.89,.46),(.75,.21),(.61,0)]
                m=g.choice(["russet","pippin","pippin","orchard","quince"])
                stem=.61
                p[2]-=.006
            elif tag=="pear":
                profile=[(-.93,0),(-.87,.51),(-.59,.85),(-.14,.919),(.34,.728),(.95,.428),(1.29,.32),(1.361,0)]
                m=g.choice(["butter","pippin","orchard"])
                stem=1.293
            elif tag=="turnip":
                profile=[(-1.5,0),(-.897,.139),(-.467,.802),(.134,.985),(.492,.746),(.661,0)]
                m="root"
                stem=.51
                s.spin(p,pol,V([(.24,.921),(.422,.874),(.652,.56),(.68,0)])*r,"shoulder",11)
            else:
                profile=[(-.838,0),(-.771,.566),(-.318,.974),(.241,.946),(.614,.627),(.864,.305),(1.51,.101),(1.53,0)]
                m=g.choice(["husk","husk","copper","butter"])
                stem=1.41
            s.spin(p,pol,V(profile)*r,m,11)
            top=p+r*pol*stem
            tip=top+pol*r*g.uniform(.34,.59)
            s.rod(top-r*.179*pol,tip,.0039,"oak" if tag in ("apple","pear") else "wilt",5,.0024)
            if tag=="turnip" or tag!="onion" and g.random()<.41:
                for n in range(4 if tag=="turnip" else 1):
                    vec=axis(a+n*2.3)
                    leaf(s,top+.003*pol,tip+vec*r*g.uniform(.78,1.32),np.cross(Z,vec),.32*r,
                        "foliage" if n==0 else "green",.021)
    # Consume the old per-bin allocation. Neither stall positions nor other
    # trades depend on how many apples were put in the box.
    s.rng.bit_generator.state=start
    s.rng.random(158)
    s.piece(f"stall_{index}")

def kitchen(s,x,y,z,level):
    kind=HERBS[level%4]
    s.node='cloister.herbs.'+kind
    g=s.field
    p=V([x,y,z])
    theta=g.uniform(-pi,pi)
    h=g.uniform(.775,1.193)
    if kind=="sage":
        for j in range(4):
            v=axis(theta+j*2.34)
            t=p+(v*.104+Z*.223)*h
            s.rod(p,t,.004,'sage',4)
            for k in range(4):
                a=p+(t-p)*(.244+k*.241)
                for sign in [-1,1]:
                    n=axis(theta+j*2.34+k*1.36)*sign
                    leaf(s,a,a+(n*.078+Z*.048)*h,np.cross(Z,n),.031,'down' if k%2 else 'sage',.017)
    elif kind=="lavender":
        for j in range(7):
            v=axis(theta+j*2.4)
            t=p+(v*g.uniform(.029,.17)+Z*g.uniform(.289,.477))*h
            s.rod(p,t,.0039,"down",4)
            a=t-p
            for sign in (-1,1):
                leaf(s,p+a*.101,p+a*.499+v*.083*sign,np.cross(Z,v),.009,"glaucous")
            for n in range(4):
                s.oval(t-a*(.047*n),[.0118,.0112,.015],"lavender" if n else "lilac",n=5,b=3)
    elif kind=="leek":
        s.rod(p,p+Z*.179*h,.025,"white",8,.017)
        for j in range(8):
            v=axis(theta+.17*j+(j%2)*pi)
            t=np.linspace(0,1,7)[:,None]
            q=p+v*(.013*t+g.uniform(.064,.197)*t*t)+Z*(.093+.383*h*t-.178*(j%3)*t**3)
            w=np.cross(v,Z)*(.022-.016*t**7)
            s.panel(np.stack([q-w,q+v*.008,q+w],1),"glaucous" if j%3 else "sage")
    else:
        t=p+(Z*.655+axis(theta)*.084)*h
        s.rod(p,t,.008,"tuft",5,.0038)
        for j in range(7):
            v=axis(theta+j*2.4)
            n=np.cross(Z,v)
            o=p+(t-p)*(.191+j*.096)
            a=v*g.uniform(.093,.175)+Z*.149
            s.rod(o,o+a,.0031,"green",4)
            for k in range(4):
                q=o+a*(.103+.207*k)
                leaf(s,q,q+a*.344+n*.056*(-1)**k,v,.008,"tuft")
            end=t+v*.064+Z*g.uniform(.036,.054)
            s.rod(t,end,.0023,"tuft",3)
            s.oval(end,[.015,.015,.008],"umbel",n=5,b=3)
    s.piece('herbs')
