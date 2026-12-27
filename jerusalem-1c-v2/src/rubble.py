"""Bonded rubble panels. A worn plaster edge reveals individual hand stones."""

from forms import *


def panel(s,number,n):
    rng=np.random.default_rng(7100+number)
    label="Rubble%02d-%d"%(number,n)
    # Panel X is across the wall, Y points inside, local Z up.
    rows=14
    stones=[]
    for j in range(rows):
        x=lin(0,1,n)
        x[1:-1]+=rng.uniform(-.008,.008,n-1)+.011*(-1)**j
        for l,r in zip(x,x[1:]):
            y=(j+.5)/rows
            a=(l+r)/2
            # Patches of ochre mud have a different size on each wall.
            t=(.35*sin(7*a+number*.93)+.26*sin(13*y-6*a)+.34*cos(number*2.21+7*y)+.18*rng.normal())
            if t>(.41 if number%4 else -.06) and j>=2:
                continue
            stones.append((a,y,r-l-.0036,1/rows-.00256))
    x,y,w,h=V(stones).T
    m=len(x)
    offset=V([[-1,-1],[1,-1],[1,1],[-1,1]])[None,:,:]
    half=np.stack((w,h),axis=-1)[:,None,:]*.5
    raw=offset*half+rng.uniform(-.00126,.00126,(m,4,2))
    lip=raw*rng.uniform(.694,.91,(m,4,2))
    uv=(V([x,y]).T[:,None,:]+np.concatenate([raw,lip],axis=1))
    depth=np.concatenate([np.full((m,4),.0085),-rng.uniform(.014,.032,(m,1))-rng.uniform(-.007,.007,(m,4))],axis=1)
    p=xyz(uv[:,:,0],depth,uv[:,:,1])
    normal=unit(xyz(np.concatenate([raw[:,:,0]*14,lip[:,:,0]*3.03],axis=1),-np.ones_like(depth),np.concatenate([raw[:,:,1]*25,lip[:,:,1]*4.4],axis=1)))
    c=(V([.947,.932,.898])*rng.uniform(.664,1.137,(m,1,1))*np.r_[np.full(4,.723),np.ones(4)][None,:,None])
    c=c*rng.uniform(.935,1.05,(m,8,1))
    index=[[4,5,6],[4,6,7]]
    for i in range(4):
        k=(i+1)%4
        index.extend([[i,k,k+4],[i,k+4,i+4]])
    f=(np.arange(m)[:,None,None]*8+V(index)[None,:,:]).reshape(-1,3)
    s.add(label,CUT,(np.concatenate([p,normal,uv*1.169,c],axis=2).reshape(-1,11),f))


def wall(s,start,dx,w,h):
    n=round(w/3.62)
    for i in range(n):
        nstone=int(np.clip(round(w/n/.36),6,12))
        tag=(s.section*7+s.section//9)%12
        # Match reference stone pitch by adjusting the number of columns
        # in panels for shorter attic walls.
        if not hasattr(s,'stone_names'):
            s.stone_names=set()
        key=(tag,nstone)
        if key not in s.stone_names:
            panel(s,tag,nstone)
            s.stone_names.add(key)
        label="Rubble%02d-%d"%key
        s.at(label,start+dx*i*w/n,atan2(dx[1],dx[0]),[w/n,1,h])
        s.section+=1


def dwelling(s,label,p,w,d,h,shade,stair):
    x,y,z=p
    clay=V([.443,.327,.204])*(.74+.17*shade+.071*sin(x+y))
    # Side door leaves meet the slope. A narrow plinth is bonded beneath
    # the courses. Behind the stones the continuous core is earthen plaster.
    foot=0.035 if label=='Attic' else .489
    s.brick(label,[x,y,z+h/2-1.25],[w,d,h+2.5],clay)
    for a,b in [(X,w),(Y,d),(-X,w),(-Y,d)]:
        along=np.cross(Z,a)
        start=V([x,y,z-foot])-a*b/2-along*(w if a[1] else d)/2
        wall(s,start,a,b,h+foot)
    s.brick("Roof joists",[x,y,z+h+.049],[w+.16,d+.227,.162],cedar*.78,WOOD)
    s.brick("Earthen cap",[x,y,z+h+.163],[w+.201,d+.281,.20],V([.666,.534,.377])*(.87+.105*shade))
    for sign in [-1,1]:
        t=d-1.93 if stair and sign>0 else d
        s.brick("Roof curb",[x+sign*(w-.20)*.5,y-(d-t)/2,z+h+.436],[.207,t,.422],clay*1.149)
        s.brick("Roof curb",[x,y+sign*(d-.196)*.5,z+h+.45],[w-.431,.199,.392],clay*1.281)
        for j in (-1,1):
            yy=y+j*d*.317
            s.brick("Lane opening",[x+sign*(w*.5+.035),yy,z+h-.948],[.066,.466,.589],void)
            s.brick("Lane cill",[x+sign*(w*.5+.051),yy,z+h-1.273],[.203,.638,.103],stone,LEDGE)
            for dy in (-1,0,1):
                s.brick("Lattice",[x+sign*(w*.5+.071),yy+dy*.124,z+h-.948],[.043,.026,.613],cedar*.66,WOOD)
    end=y-d/2
    door=min(w*.241,1.34)
    s.portal("Timber gate",x,end-.066,z,door,min(2.07,h*.681),-1)
    for sign in (-1,1):
        shift=max(door/2+.94,w*.321)
        if shift+.38>w/2:continue
        s.brick("Vent",[x+sign*shift,end-.035,z+h-.797],[.528,.089,.643],void)
        s.brick("Cill",[x+sign*shift,end-.056,z+h-1.168],[.672,.221,.113],stone,LEDGE)
    for i in range(round(w/.761)):
        s.bar("Beam ends",[x-w*.439+i*w*.878/(round(w/.761)-1),end+.141,z+h-.012],
              [x-w*.439+i*w*.878/(round(w/.761)-1),end-.311,z+h-.012],.066,cedar*.811,WOOD)
