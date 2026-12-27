"""Shared mesh surfaces, linear vertex colours, field parcels and planting coordinates."""
from basin import *
from scipy.spatial import ConvexHull
import json
from pathlib import Path

def lin(rgb):
    return (np.clip(V(rgb)/255.,0.,1.)**2.2).astype('f')
def indices(h,w):
    p=np.arange((h-1)*w).reshape(-1,w)[:,:-1].ravel()
    return np.stack([p,p+1,p+w+1,p,p+w+1,p+w],1).reshape(-1,3).astype('i')
def part(w,name,pts,norm,srgb,f,tag):
    p=V(pts).reshape(-1,3)
    n=V(norm).reshape(-1,3)
    c=np.broadcast_to(lin(srgb).reshape(-1,3),p.shape)
    w.parts.append((name,np.float32(np.c_[p,n,c,np.full(len(p),tag)]),np.int32(f)))
def ground(w):
    w.parts=[]
    w.road[:,2]=mesh_z(w,w.road[:,0],w.road[:,1])
    r=w.region
    k=w.unit
    x,y,z=w.x/k,w.y/k,w.z/k
    n=w.n
    a=n(x,y,117,19)
    b=n(x,y,31,29)
    c=n(x,y,6.84,39)
    detail=n(x,y,1.61,45)
    u=x+.274*y
    v=y-.274*x
    if w.name=='samaria':
        i=np.floor(z/5.26+.5)
        j=np.floor((x+.67*y)/98)
    else:
        stretch=1.7 if w.name in ('nile','babylon') else 1
        if w.name not in ('babylon','nile'):
            u+=18*a
            v+=9*a+4*b
        dx=(57 if w.name=='jericho' else 106)
        dy=(41 if w.name=='babylon' else 69)*stretch
        i,j=np.floor(u/dx),np.floor(v/dy)
    plot=(np.sin(13.472*i+38.61*j+w.seed*27.62)*13277.14)%1
    near=np.clip((128-y)/122,0,1)
    slope=w.grade
    cliff=ramp(.268,1.14,slope)
    pasture=r.meadow
    soils=V(r.soil)
    stone=V(r.rock)
    meadow=V(pasture)*{'spring':V([.931,1,.946]),'summer':V([1.36,1.04,.951]),
                        'autumn':V([1.27,.92,.84]),'winter':V([.891,.86,1.07])}[w.season]
    grain={'spring':(172,166,71),'summer':(222,181,86),'autumn':(191,142,72),'winter':(136,126,78)}[w.season]
    moisture=r.rain*(.779+.191*a+.108*b+.065*c+.071*detail)+.188*w.wash
    if w.name in ('jordan','jericho','nile','babylon'):
        moisture=moisture*(1-ramp(33,113,z)*.984)+.739*(1-ramp(3,15,z))
    if w.name=='jordan':
        moisture=.843*(1-ramp(3,12,z))+.093*a+.086*b
    if w.name=='alps':moisture*=1-ramp(289,697,z)
    if w.name=='carmel':moisture+=.15
    if w.name=='samaria':moisture+=.32
    if w.name in ('sinai','dead_sea','judean_desert'):moisture*=.091
    w.cover=clip(moisture)*(1-ramp(.31,.84,slope))
    col=color(soils,meadow,ramp(.091,.651,w.cover))
    wheat=(plot>1-r.grain*.678)&(w.cover>.186)&(slope<.35)
    if w.name=='samaria':
        wheat=(plot>.453)&(slope<.381)
    w.crop=wheat
    col=mix(col,color(grain,soils,clip((plot-.68)*1.71)),(.838*wheat*ramp(23,68,y))[:,:,None])
    if r.grain>.16:
        col*= (1-.216*ramp(.947,1.,plot)+.076*(plot-.5))[:,:,None]
    if w.name=='north_germany':
        col=mix(col,V([127,82,91]),(ramp(.49,1.53,a+.42*b)*.626)[:,:,None])
    band=z*.779+.013*x-.039*y+.717*a
    wall=color(stone*.798,stone*1.117,.5+.5*np.sin(band))
    wall*= (1+.046*np.sin(2.73*band)+.059*np.sin(.41*band))[:,:,None]
    if w.name=='samaria':
        wall=mix(wall,V([141,122,94]),.338)
    col=mix(col,wall,cliff[:,:,None])
    if w.name=='alps':
        snowlevel={'spring':810,'summer':1190,'autumn':1030,'winter':292}[w.season]
        snow=ramp(snowlevel-168,snowlevel+124,z-143*clip(slope)+113*b+49*c)
        col=mix(col,V([236,243,246]),snow[:,:,None])
    if w.name=='dead_sea':
        salt=ramp(14.61,1.721,z+.404*c)*(.871+.073*np.cos(3.86*z))
        col=mix(col,V([248,241,224]),salt[:,:,None])
    if w.region.water:
        wet=ramp(2.316,.051,z)
        col*= (1-(.066 if w.name=='dead_sea' else .289)*wet)[:,:,None]
    if w.name=='judean_desert':
        col=mix(col,V([219,187,131]),ramp(31,11,z)[:,:,None])
    if w.name=='sinai':
        col*= (1+.191*a+.137*b)[:,:,None]
    col*=np.clip(.989+.071*a+.079*b+.071*c+.068*detail-.15*w.wash+.054*near,.476,1.211)[:,:,None]
    dirt=V([193,153,105]) if r.rain<.75 else V([158,124,83])
    col=mix(col,dirt,w.pathshade[:,:,None])
    col*=(1-.317*w.rut+.049*n(x,y,.46,7))[:,:,None]
    p=np.stack([w.x,w.y,w.z],2)
    part(w,'Land',p,w.normal,col,indices(*z.shape),0)
    w.surface=col
    if r.water:
        x,y=np.meshgrid(np.linspace(-3000*k,3000*k,99),np.linspace(-180*k,5820*k,105))
        h=sample(w,x,y)
        water=color(V(r.water)*1.29,V(r.water)*.653,ramp(-.06,-28,h))
        water*= (1+.054*n(x,y,93,4))[:,:,None]
        if w.name in ('carmel','asia_minor','dead_sea','galilee'):
            x[:,0]=-21600*k
            x[:,-1]=21600*k
            y[-1]=22600*k
        p=np.stack([x,y,np.zeros_like(x)],2)
        part(w,'Water',p,np.broadcast_to([0,0,1.],p.shape),water,indices(*h.shape),1)
def locations(w):
    # Planting coordinates only. Keep the road, stage, roofs and water clear.
    rng=np.random.default_rng(w.seed+321)
    out={}
    r=w.region
    for name,n,limit in [('trees',2862,1091),('grass',7909,259),('wheat',3621,519)]:
        count=int(n*1.8)
        angle=rng.uniform(0,2*np.pi,count)
        radius=limit*w.unit*rng.random(count)**1.74
        x=radius*np.cos(angle)
        y=radius*np.sin(angle)
        c=(y>-96)&(np.hypot(x-w.stage[0],y-w.stage[1])>3.03)&(np.hypot(x-w.village[0],y-w.village[1])>38)
        x,y=x[c],y[c]
        def read(field):
            return RegularGridInterpolator((w.yy,w.xx),field)((y,x))
        h=mesh_z(w,x,y)
        crop=read(w.crop.astype(float))>.5
        viable=(abs(read(w.lateral))>(3.48 if name=='trees' else 1.963)) & (read(w.grade)<.53)
        if r.water:viable&=h>.259
        if name=='wheat':viable&=crop
        else:viable&=(~crop)&(read(w.cover)>rng.random(len(x)))
        out[name]=np.c_[x[viable],y[viable],h[viable]][:n].round(4).tolist()
    return out

def mesh_z(w,x,y):
    # Same lower-left / upper-right split as indices(). No bilinear hovering.
    c=np.clip(np.searchsorted(w.xx,x)-1,0,len(w.xx)-2)
    r=np.clip(np.searchsorted(w.yy,y)-1,0,len(w.yy)-2)
    a=(x-w.xx[c])/(w.xx[c+1]-w.xx[c])
    b=(y-w.yy[r])/(w.yy[r+1]-w.yy[r])
    return ((1-np.maximum(a,b))*w.z[r,c]+np.minimum(a,b)*w.z[r+1,c+1]+
            np.maximum(0,a-b)*w.z[r,c+1]+np.maximum(0,b-a)*w.z[r+1,c])
def normals(p):
    a=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    return a/np.maximum(.0000001,np.linalg.norm(a,axis=1,keepdims=True))

def stones(w):
    rng=w.rng
    align=w.focus[:2]-w.eye[:2]
    align/=np.linalg.norm(align)
    right=V([align[1],-align[0]])
    blocks=any(k==w.name for k in ['judean_desert','sinai','dead_sea','alps','asia_minor','samaria'])
    sets=[]
    for i,(count,close,far) in enumerate([(915,2,21),(805,4,116),(187,34,309)]):
        sy=rng.uniform(close,far,count)
        ex=rng.uniform(-.91,.91,count)*sy
        p=w.eye[:2]+sy[:,None]*align+ex[:,None]*right
        if i==0:p[:463]=p[:463]-w.eye[:2]+[0,0]
        if i==1:
            centers=p[rng.integers(0,len(p),18)]
            p=centers[rng.integers(0,len(centers),len(p))]+rng.normal(0,4.45,p.shape)
        x,y=p.T
        h=mesh_z(w,x,y)
        rad=np.exp(rng.uniform(-3.43,-1.21,count))*(1,3.14,12)[i]*(1 if blocks else .412)
        if i==2:rad*=1.271 if blocks else .258
        if w.name=='sinai':rad*=1.519
        keep=(np.hypot(x-w.stage[0],y-w.stage[1])>rad+2.67)
        keep&=(np.hypot(x-w.village[0],y-w.village[1])>31)
        if w.region.water:keep&=h>.014
        keep&=RegularGridInterpolator((w.yy,w.xx),w.grade)((y,x))<.864
        keep&=abs(RegularGridInterpolator((w.yy,w.xx),w.lateral)((y,x)))>1.214+rad
        sets.append(np.c_[x[keep],y[keep],h[keep],rad[keep]])
    a=np.vstack(sets)
    # Each rock has a flat bed, tilted strata and a broken cap.
    angle=rng.uniform(0,np.pi*2,(len(a),1))
    t=angle+np.linspace(0,2*np.pi,6)[None,:]
    s=rng.uniform(.716,1.21,t.shape)
    x=s*np.cos(t)
    y=s*np.sin(t)*rng.uniform(.566,1.061,(len(a),1))
    base=np.stack([x,y,-.641*np.ones_like(x)],2)
    top=np.stack([x*rng.uniform(.376,.956,x.shape)+.086,y*rng.uniform(.446,1.004,y.shape),
         rng.uniform(.17,.713,(len(a),1))+.066*x-.027*y+rng.uniform(-.063,.063,y.shape)],2)
    cap=top.mean(axis=1)
    cap[:,2]+=.122
    p=np.concatenate([base,top,cap[:,None,:]],1)
    p=a[:,None,:3]+p*a[:,None,3:]
    p[:,:6,2]=np.minimum(p[:,:6,2],mesh_z(w,p[:,:6,0],p[:,:6,1])-.013)
    f=[]
    for j in range(5):
        k=j+1
        f.extend([[j,k,k+6],[j,k+6,j+6],[j+6,k+6,12]])
    triangles=p[:,f].reshape(-1,3,3)
    normal=normals(triangles)
    c=V(w.region.rock)*rng.uniform(.558,1.12,(len(a),1,1))*rng.uniform(.917,1.059,(len(a),len(f),1))
    part(w,'LooseStone',triangles,np.repeat(normal,3,axis=0),np.repeat(c.reshape(-1,3),3,axis=0),
         np.arange(len(triangles)*3).reshape(-1,3),2)
    w.pebbles=len(a)
def tread(w):
    # Worn heel and wider toe impressions, each at its own triangulated height.
    p,f,c=[],[],[]
    step=.672
    for i,s in enumerate(np.arange(0,min(61,w.chain[-1]-2),step)):
        k=np.searchsorted(w.chain,s)
        center=w.road[k,:2]+w.side[k]*(.12*(-1)**i+.194*sin(s*.269))
        for radius,start,shade in [(.047,-.072,.799),(.079,.046,.743)]:
            t=np.linspace(0,2*np.pi,13)
            side=w.side[k]
            forward=V([side[1],-side[0]])
            forward+=side*(-1)**i*.096
            xy=center+forward*start
            ring=xy+np.outer((.035 if start<0 else .044)*np.cos(t),side)+np.outer(radius*sin(t),forward)
            if np.linalg.norm(xy-w.stage[:2])<2.68:continue
            loc=np.vstack([xy,ring])
            h=mesh_z(w,*loc.T)
            pos=np.c_[loc,h+.008]
            k0=len(p)
            p.extend(pos)
            base=V([193,153,105]) if w.region.rain<.75 else V([158,124,83])
            c.extend(base*shade*np.r_[.733,1.079+.073*sin(t)][:,None])
            for j in range(1,len(ring)):
                f.append([k0,k0+j+1,k0+j])
    pts=V(p)
    part(w,'Footprints',pts,np.tile([0,0,1],(len(p),1)),c,f,3)

def village(w):
    rng=w.rng
    shapes=[]
    rgb=[]
    def block(x,y,bottom,top,sx,sy,col):
        a=V([[-1,-1],[1,-1],[1,1],[-1,1]])*V([sx,sy])*.5+[x,y]
        p=np.r_[np.c_[a,np.full(4,bottom)],np.c_[a,np.full(4,top)]]
        for j in range(4):
            k=(j+1)%4
            shapes.extend([p[[j,k,k+4]],p[[j,k+4,j+4]]])
            rgb.extend([col,col])
        shapes.extend([p[[4,5,6]],p[[4,6,7]]])
        rgb.extend([col,col])
    homes=[]
    cx,cy=w.village
    def slope(xs,ys):
        return RegularGridInterpolator((w.yy,w.xx),w.grade)((ys,xs))
    rx,ry=w.road[:,:2].T
    roadtree=cKDTree(w.road[:,:2])
    xs,ys=np.meshgrid(cx+np.arange(-28,29,8),cy+np.arange(-24,25,9))
    xs,ys=xs.flatten(),ys.flatten()
    dist,ref=roadtree.query(np.c_[xs,ys])
    h=mesh_z(w,xs,ys)
    ok=(dist>6.35)&(dist<34)&(slope(xs,ys)<.51)
    if w.region.water:ok&=h>.911
    for i in rng.permutation(np.flatnonzero(ok))[:(7 if w.name in ('sinai','judean_desert') else 19)]:
        x,y,z=xs[i],ys[i],h[i]
        sx,sy=rng.uniform(4.2,7.2),rng.uniform(4.4,7.4)
        roof=z+rng.uniform(3.16,5.1)
        col=V([202,174,138])*rng.uniform(.846,1.123)
        floor=mesh_z(w,x+V([-1,1,1,-1])*sx*.5,y+V([-1,-1,1,1])*sy*.5)
        if w.region.water and floor.min()<.05:continue
        block(x,y,floor.min()-.34,roof,sx,sy,col)
        block(x,y-sy*.5,z-.226,z+1.991,1.014,.124,col*.186)
        block(x+sx*.291,y-sy*.5,z+1.539,z+2.31,.576,.126,col*.29)
        if w.name in ('rome','alps','north_germany','asia_minor'):
            ridge=V([[x,y-sy*.59,roof+1.78],[x,y+sy*.59,roof+1.78]])
            for side in (-1,1):
                q=V([[x+sx*.57*side,y-sy*.59,roof],[x+sx*.57*side,y+sy*.59,roof]])
                shapes.extend([V([q[0],q[1],ridge[1]]),V([ridge[0],q[0],ridge[1]])])
                rgb.extend([V([143,67,38]) if w.name!='alps' else V([82,68,53])]*2)
        elif rng.random()<.65:
            block(x-.541,y+.31,roof-.1,roof+1.9,sx*.561,sy*.743,col*.974)
        else:
            for sign in (-1,1):
                block(x,y+sign*(sy*.5-.11),roof-.041,roof+.484,sx,.217,col*.89)
        homes.append([x,y,z,dist[i]])
    # A lined well at the arrival point provides fresh water at inland and salt sites.
    x,y=w.village
    z=float(mesh_z(w,x,y))
    for k in range(12):
        a=2*np.pi*k/12
        block(x+1.08*cos(a),y+1.08*sin(a),z-.652,z+.781,.531,.522,V([145,121,98]))
    w.well=V([x,y,z])
    w.homes=V(homes).reshape(-1,4)
    p=V(shapes)
    part(w,'Hamlet',p,np.repeat(normals(p),3,axis=0),np.repeat(V(rgb),3,axis=0),np.arange(len(p)*3).reshape(-1,3),4)
def finish(w):
    fissures(w)
    stones(w)
    tread(w)
    village(w)

def fissures(w):
    from scipy.spatial import Voronoi
    # Broken edges of drying silt cells. Width increases on arid sites.
    pts=w.rng.uniform([-5,2],[7,21],(1954,2))
    diagram=Voronoi(pts)
    raw=V([v for v in diagram.ridge_vertices if len(v)==2 and min(v)>=0])
    seg=diagram.vertices[raw]
    center=seg.mean(1)
    x,y=center.T
    delta=seg[:,1]-seg[:,0]
    length=np.linalg.norm(delta,axis=1)
    keep=(length<.439)&(length>.034)&(y>3)&(y<19)&(np.hypot(x-w.stage[0],y-w.stage[1])>2.8)
    keep&=(w.n(x,y,1.763,17)>.193+w.region.rain*.884)
    keep&=(mesh_z(w,x,y)>.35) if w.region.water else True
    if not keep.any():return
    seg=seg[keep]
    vec=delta[keep]
    unit=vec/length[keep,None]
    normal=np.stack([-unit[:,1],unit[:,0]],1)
    mid=seg.mean(axis=1)+normal*w.rng.uniform(-.016,.016,(len(seg),1))
    dx=normal*w.rng.uniform(.0019,.0056,(len(seg),1))
    q=np.stack([seg[:,0],mid-dx,mid+dx,seg[:,1]],1).reshape(-1,2)
    z=mesh_z(w,q[:,0],q[:,1])+.0029
    f=(np.arange(len(seg))[:,None]*4+V([0,1,2,2,1,3])).reshape(-1,3)
    part(w,'Clods',np.c_[q,z],np.tile([0,0,1.],(len(q),1)),V(w.region.soil)*.434,f,3)
