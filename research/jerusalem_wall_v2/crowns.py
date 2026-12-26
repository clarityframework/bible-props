"""Weather-exposed parapet and local repair. All dimensions ours, in metres."""
import numpy as np
from scipy.ndimage import map_coordinates
from studio import surface, paint, smooth

random = np.random.default_rng(543)
uniform = random.uniform


def block(name, centre, size, cap=False, ruin=False, tilt=0.):
    """Sample a chipped, rounded box on six patches with a common 3D wear field."""
    half = np.array(size)*.5
    step = .016 if not cap else .022
    axes = [np.linspace(-r,r,max(8,round(2*r/step))+1) for r in half]
    radius = min(.035,half.min()*.39)
    # Corners are knocked off by local oblique planes of different depths.
    cuts = []
    for _ in range(random.integers(3,8)):
        direction = random.choice([-1,1],3)*uniform(.53,1.3,3)
        direction /= np.linalg.norm(direction)
        cuts.append((direction,uniform(.045,.171)*(.53 if cap else 1.)))
    stock = random.choice([[.54,.453,.322],[.475,.429,.353],[.566,.498,.403]])
    stock *= uniform(.82,1.06)
    tables = [(spacing,random.standard_normal(np.ceil(np.array(size)/spacing).astype(int)+6))
              for spacing in (.155,.054,.021)]
    angle = uniform(-.035,.035)
    for axis in range(3):
        a,b = (axis+1)%3,(axis+2)%3
        u,v = np.meshgrid(axes[a],axes[b])
        for side in (-1,1):
            coords = [None]*3
            coords[a],coords[b] = u,v
            coords[axis] = np.full_like(u,side*half[axis])
            src = np.stack(coords,axis=-1)
            coarse,grain,grit = [map_coordinates(tab, np.moveaxis((src+half)/spacing+2,-1,0),
                                                 order=1) for spacing,tab in tables]
            core = np.clip(src,-half+radius,half-radius)
            normal = src-core
            normal /= np.linalg.norm(normal,axis=-1,keepdims=True)
            p = core+normal*radius
            for n,d in cuts:
                amount = np.maximum(0,(p*n).sum(-1)-half@np.abs(n)+d+.022*grain)
                p -= amount[...,None]*n
            edge = np.partition(half-np.abs(src),1,axis=-1)[...,1]
            boss = 0 if cap else .028*smooth((edge-.065+.014*grain)/.06)
            displacement = .011*coarse+.007*grain+.005*grit+boss
            p += normal*displacement[...,None]
            if ruin:
                t = src[...,0]/size[0]+.5
                broken = .085*np.sin(t*9)+.093*(t-.5)+.081*coarse+.049*grain+.023*grit
                p[...,2] += np.clip(broken,-.18,.22)*smooth((src[...,2]/half[2]+1)*.5)
            p[...,2] += p[...,0]*tilt
            p[...,1] += p[...,0]*angle
            tone = 1+.10*coarse+.088*grain+.044*grit
            rgba = np.dstack((stock*tone[...,None],np.full_like(tone,.82)))
            surface(name,'Wall',p+centre,paint('Drafted limestone',kind='ashlar'),
                    rgba,flip=side>0)


def crest(start,end,y,z,n):
    pitch = (end-start)/n
    for i in range(n):
        x = start+pitch*(i+.5)
        block('Drip course',(x,y-.41,z-.165),(pitch,1.05,.269),cap=True)
        block('Coping',(x,y-.41,z-.012),(pitch,1.18,.14),cap=True)
        w = pitch*uniform(.608,.79)
        h = uniform(.83,.996)
        low = uniform(.379,.503)
        base = z+.038
        mid = y-.55
        if n==6 and i==4:
            block('Broken merlon',(x,mid,base+.221),(w,1.03,.487),ruin=True)
            continue
        joint = uniform(-.033,.033)
        block('Lower merlon',(x,mid,base+low/2),(w,1.04,low+.018),tilt=joint)
        if end<0 and i==3:
            # Bond the replacement pieces on alternate sides of the old break.
            for row,edges in enumerate(([-.5,-.06,.5],[-.5,-.24,.19,.5])):
                height = (h-low)/2
                for l,r in zip(edges,edges[1:]):
                    block('Later repair',(x+.5*w*(l+r),mid+uniform(-.025,.025),
                          base+low+height*(row+.5)),(w*(r-l),1.011,height+.007))
            continue
        block('Upper merlon',(x,mid,base+(low+h)/2),(w*.983,1.035,h-low+.013),tilt=joint)
        block('Crown',(x,mid,base+h+.039),(w+.063,1.11,.128),cap=True,tilt=joint)
