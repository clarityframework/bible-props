"""Downhill catchment, grading and slope-aware routing on a variable-density surface."""
from landforms import *
from scipy.ndimage import distance_transform_edt,map_coordinates
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
from scipy.interpolate import RegularGridInterpolator

def ticks(bands):
    return np.concatenate([np.linspace(p,q,n,endpoint=False) for (p,_),(q,n) in zip(bands,bands[1:])]+[V([bands[-1][0]])])
def grid(world):
    k=world.unit
    dx=ticks([(0,0),(11,58),(60,64),(263,62),(991,79),(3000,104)])
    dy=ticks([(-180,0),(-13,11),(15,133),(71,61),(261,62),(986,73),(3000,79),(5820,54)])
    return np.r_[-dx[:0:-1],dx]*k,dy*k
def drainage(w):
    # Steepest descent on 8 neighbours. Closed depressions keep their own catchment.
    n=601
    x,y=np.meshgrid(np.arange(n)*10.-3000,np.arange(n)*10.-180)
    a=w.h(x*w.unit,y*w.unit,False)/w.unit
    mask=np.pad(a,1,constant_values=np.inf)
    slope=np.zeros_like(a)
    index=np.arange(a.size).reshape(a.shape)
    dest=index.copy()
    for dr,dc in [(1,1),(-1,-1),(1,-1),(-1,1),(0,1),(1,0),(-1,0),(0,-1)]:
        drop=(a-mask[1+dr:n+1+dr,1+dc:n+1+dc])/np.hypot(dr,dc)
        down=drop>slope
        dest[down]=index[down]+dr*n+dc
        slope[down]=drop[down]
    src=index[dest!=index]
    tgt=dest[dest!=index]
    assert (a.ravel()[tgt]<a.ravel()[src]).all()
    inflow=np.bincount(tgt,minlength=a.size)
    flow=np.ones(a.size)
    queue=np.flatnonzero(inflow==0)
    dest=dest.ravel()
    while len(queue):
        next_=dest[queue]
        next_=next_[next_!=queue]
        active=queue[dest[queue]!=queue]
        np.add.at(flow,next_,flow[active])
        np.add.at(inflow,next_,-1)
        queue=np.unique(next_[inflow[next_]==0])
    outlets=dest==index.ravel()
    assert flow[outlets].sum()==a.size
    flow=flow.reshape(a.shape)
    w.drain=dict(cells=int(a.size),links=int(len(src)),sinks=int(outlets.sum()),
                 largest_basin_km2=round(float(flow.max()*(10*w.unit)**2*1e-6),5),
                 min_drop_m=float((a.ravel()[src]-a.ravel()[tgt]).min()*w.unit))
    return clip(np.log(flow)/7.8)*ramp(.1,2.2,slope+.18)

def interp(w):
    return RegularGridInterpolator((w.yy,w.xx),w.z,bounds_error=False,fill_value=None)
def sample(w,x,y):
    return w.sampler((y,x))

def road(w):
    # A grade penalty measured along each edge favours contour roads.
    unit=w.unit
    step=2.5*unit
    gx=np.arange(-156,157)*step
    gy=np.arange(-5,279)*step
    x,y=np.meshgrid(gx,gy)
    z=sample(w,x,y)
    wet=z<.55 if w.region.water else np.zeros_like(z,dtype=bool)
    p=np.hypot(x-w.stage[0],y-w.stage[1])<4.96
    blocked=wet|p
    idx=np.arange(z.size).reshape(z.shape)
    links=[]
    for dx,dy in [(1,0),(0,1),(1,1),(1,-1),(2,1),(2,-1),(1,2),(1,-2)]:
        a=idx[max(0,-dy):len(gy)-max(dy,0),:-dx]
        b=a+dy*len(gx)+dx
        valid=~(blocked.ravel()[a]|blocked.ravel()[b])
        a=a[valid]
        b=b[valid]
        length=step*np.hypot(dx,dy)
        incline=abs(z.ravel()[b]-z.ravel()[a])/length
        cost=length*(1+58*incline**2+594*np.maximum(incline-.17,0)**3)
        links.append((a,b,cost))
    rows,cols,cost=[np.concatenate(s) for s in zip(*links)]
    graph=csr_matrix((cost,(rows,cols)),shape=(z.size,z.size))
    start=idx[0,np.argmin(abs(gx-1.15))]
    travel,parent=dijkstra(graph,indices=start,directed=False,return_predecessors=True)
    near_water=distance_transform_edt(~wet)*step if wet.any() else np.full_like(z,1.)
    grade=np.hypot(*np.gradient(z,step))
    gy_goal={'sinai':176,'alps':247,'samaria':197,'carmel':188,'judean_desert':249,
             'dead_sea':229,'galilee':336,'asia_minor':173}.get(w.name,281)
    score=(abs(near_water-31)*1.73+grade*568+abs(y-gy_goal*unit)+.226*abs(x)
           +np.log1p(travel.reshape(z.shape))*26
           +.61*np.maximum(abs(z-z.ravel()[start])-.155*np.hypot(x,y),0)**1.58)
    score[(y<min(93,gy_goal*.47)*unit)|blocked|(z<1.2 if w.region.water else False)]=np.inf
    endpoint=score.argmin()
    if not np.isfinite(score.ravel()[endpoint]):
        score=np.where((y>23*unit)&~blocked,travel.reshape(z.shape),np.inf)
        endpoint=score.argmin()
    if not np.isfinite(score.ravel()[endpoint]):
        raise ValueError('no connected dry approach for these parameters')
    nodes=[endpoint]
    while nodes[-1]!=start:nodes.append(parent[nodes[-1]])
    nodes=nodes[::-1]
    pts=np.stack([x.ravel()[nodes],y.ravel()[nodes]],1)
    # Corner cutting confined to the route corridor.
    for j in range(3):
        a,b=pts[:-1],pts[1:]
        pts=np.r_[pts[:1],np.stack([.75*a+.25*b,.25*a+.75*b],1).reshape(-1,2),pts[-1:]]
    dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
    chain=np.linspace(0,dist[-1],int(dist[-1]/.22)+1)
    rx,ry=[np.interp(chain,dist,q) for q in pts.T]
    centers=np.c_[rx,ry]
    tree=cKDTree(centers)
    pos=np.c_[w.x.ravel(),w.y.ravel()]
    delta,ref=tree.query(pos,distance_upper_bound=50*max(unit,1))
    ref=np.minimum(len(rx)-1,ref)
    left=np.c_[-np.gradient(ry),np.gradient(rx)]
    left/=np.maximum(.00001,np.linalg.norm(left,axis=1,keepdims=True))
    side=np.sign(((pos-centers[ref])*left[ref]).sum(1))
    lateral=(np.minimum(7.,delta)*np.where(side==0,1,side)).reshape(w.z.shape)
    radius=abs(lateral)
    mz=sample(w,rx,ry)
    # Limit the grade in both directions from a set of designed road levels.
    width=np.hypot(np.gradient(w.xx)[None,:],np.gradient(w.yy)[:,None])
    cut=np.maximum(1.6,1.28*width)
    blend=1-ramp(cut,cut+np.maximum(width*2,1.91),delta.reshape(w.z.shape))
    use=blend.ravel()>0
    ref_distance=chain[ref[use]]
    at=chain[::9]
    levels=mz[::9]
    rate=.178
    target=ref_distance[:,None]
    # The result is Lipschitz along the alignment. The extra shoulder covers
    # coarse triangles either side of the road instead of cutting a narrow slot.
    design=np.empty(len(target))
    for j in range(0,len(target),512):
        e=rate*np.abs(target[j:j+512]-at)
        design[j:j+512]=.5*((levels+e).min(axis=1)+(levels-e).max(axis=1))
    bed=w.z.copy()
    bed.ravel()[use]=design-.008*np.minimum(radius.ravel()[use],1.55)**2
    initial=w.z.copy()
    w.z=mix(w.z,bed,blend)
    rut=np.exp(-((radius-.721)/.157)**2)*clip(1.-width/3.5)
    w.z-=.041*rut
    # Limit crossfall along the grid edges crossing the centre line.
    corridor=(blend>.98)
    edges=[]
    idx=np.arange(w.z.size).reshape(w.z.shape)
    for axis,spans in [(0,w.yy),(1,w.xx)]:
        p0=idx[:,:-1] if axis else idx[:-1]
        p1=idx[:,1:] if axis else idx[1:]
        both=corridor.ravel()[p0]&corridor.ravel()[p1]
        widths=np.broadcast_to(np.diff(spans)[None,:] if axis else np.diff(spans)[:,None],both.shape)
        edges.append((p0[both],p1[both],widths[both]*.153))
    # Multi-source shortest paths give upper and lower Lipschitz envelopes.
    # The zero node is the source. Cost of entering the road is a signed height.
    heights=w.z.ravel()
    track=np.flatnonzero(corridor)
    local=np.zeros_like(heights,dtype=int)
    local[track]=np.arange(1,len(track)+1)
    a,b,limit=[np.concatenate(v) for v in zip(*edges)]
    upper=[]
    for sign in (1,-1):
        hd=sign*heights[track]
        baseline=hd.min()-1
        graph=csr_matrix((np.r_[limit,limit,hd-baseline],
               (np.r_[local[a],local[b],np.zeros(len(track),int)],
                np.r_[local[b],local[a],local[track]])),shape=(len(track)+1,)*2)
        upper.append(dijkstra(graph,indices=0,directed=True)[1:]+baseline)
    heights[track]=(upper[0]-upper[1])*.5
    w.z=heights.reshape(w.z.shape)
    w.sampler=interp(w)
    # Extend the final grade sideways. Otherwise the envelope has a vertical seam
    # where it meets the unregraded bank on a steep descent.
    axis_height=sample(w,rx,ry)
    shift=np.clip(mz[0]-axis_height[0],-.55,3.86)
    heights[track]+=shift
    axis_height=sample(w,rx,ry)
    shoulder=~corridor & np.isfinite(delta.reshape(w.z.shape))
    gap=np.maximum(0,delta.reshape(w.z.shape)-cut)[shoulder]
    centerline=axis_height[ref.reshape(w.z.shape)[shoulder]]
    original=initial[shoulder]
    difference=original-centerline
    falloff=.167*gap+.091
    transition=ramp(0,10+2*np.abs(difference),gap)
    w.z[shoulder]=mix(centerline+np.clip(difference,-falloff,falloff),original,transition)
    # A cluster of benches for houses and a small well by the road.
    r2=np.hypot(w.x-rx[-1],w.y-ry[-1])
    flat=axis_height[-1]+.052*(w.x-rx[-1])-.043*(w.y-ry[-1])
    pad=(1-ramp(17,41,r2))*ramp(0,4.1,np.maximum(0,delta.reshape(w.z.shape)-cut))
    if w.region.water:pad*=ramp(-.4,2.1,initial)
    w.z=mix(w.z,flat,pad)

    w.sampler=interp(w)
    w.road=np.c_[rx,ry,sample(w,rx,ry)]
    w.side=left
    w.chain=chain
    w.village=centers[-1]
    w.lateral=lateral
    w.pathshade=(1-ramp(1.214,1.944,radius))*(.887+.081*w.n(w.x,w.y,1.03,21))
    w.rut=rut
    w.wetdist=near_water.ravel()[endpoint] if wet.any() else None
def build_ground(w):
    w.xx,w.yy=grid(w)
    x,y=np.meshgrid(w.xx,w.yy)
    w.x,w.y=x,y
    w.z=w.h(x,y)
    k=w.unit
    region=w.region
    d=drainage(w)
    w.wash=map_coordinates(d,[(y/k+180)/10,(x/k+3000)/10],order=1,mode='nearest')
    w.z-=w.wash**1.21*region.relief*k
    # Continuous foreground shoulder and a level, dry performance area.
    front=(abs(x)<33*k)&(y>16*k)&(y<90*k)
    height=max(np.percentile(w.z[front],84)+6*k,3.81)
    raw=w.z
    if w.region.water:
        raw=np.maximum(raw,4.7*k-ramp(14,96,np.hypot(x,y)/k)*18*k)
    ref=height-.083*y+.014*x+.267*w.n(x,y,7.9,3)+.132*w.n(x,y,2.21,4)+.028*w.n(x,y,.67,16)
    radius=np.hypot(x,.87*y)
    w.z=mix(ref,raw,ramp(16*k,161*k,radius+.12*radius*w.n(x,y,68,27)))
    w.sampler=interp(w)
    w.stage=V([-4.8,6.51,float(sample(w,-4.8,6.51))])
    road(w)
    w.stage[2]=sample(w,*w.stage[:2])
    if w.stage[2]<.43 and w.region.water:w.stage[2]=1.36
    r=np.hypot(x-w.stage[0],y-w.stage[1])
    w.z=mix(w.stage[2],w.z,ramp(2.46,4.38,r))
    w.sampler=interp(w)
    # Centre the shot over the first bend.
    w.eye=V([-.69,0.,float(sample(w,-.69,0))+region.height])
    # Chosen survey views. The relative height stays over the local terrain.
    cx,cy,height,az,pitch={
        'judean_desert':(11,83,18,.35,-.187),
        'dead_sea':(-203,166,13.4,-.238,-.199),
        'jericho':(-19,62,12.,-.31,-.167),
        'galilee':(-144,131,27,-.132,-.187),
        'carmel':(8,28,17,-.43,-.172),
        'jordan':(152,62,38,-.29,-.236),
        'samaria':(-15,94,22,-.14,-.205),
        'sinai':(-17,22,4.,-.227,.348),
        'nile':(-12,22,14.,.046,-.128),
        'babylon':(-3,0,5.7,-.188,-.117),
        'asia_minor':(-13,48,5,-.163,-.2),
        'rome':(28,75,4.3,.284,-.124),
        'alps':(5,8,7.7,-.141,.211),
        'north_germany':(2,13,3.31,.124,-.1)
    }[w.name]
    cx*=k
    cy*=k
    w.eye=V([cx,cy,max(0.,float(sample(w,cx,cy)))+height])
    w.focus=w.eye+V([az,1,pitch])*140
    w.road[:,2]=sample(w,w.road[:,0],w.road[:,1])
    gy,gx=np.gradient(w.z,w.yy,w.xx)
    w.grade=np.hypot(gx,gy)
    w.normal=np.stack([-gx,-gy,np.ones_like(gx)],2)
    w.normal/=np.linalg.norm(w.normal,axis=2,keepdims=True)
