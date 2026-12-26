"""Herodian limestone. Nominal dimensions follow orders/02_town_wall_and_gate.md
(Josephus via the Jerusalem row, and the herod margin). All other sizes, wear,
bond, arch and proportions are ours. This is film scenery, not a survey.
"""
from math import pi
import numpy as np
from studio import field, smooth, surface, box, paint

CUBIT = .45
THICK = 10*CUBIT
HEIGHT = 20*CUBIT
RADIUS = 2.1
SPRING = 3.56
ARCH = .73
SHOULDER = 4.88
REACH = 1.22
WALL = 'Wall'
FRAME = 'Stone gate'
rng = np.random.default_rng(30203)
random = rng.uniform


def grid(a,b,c,d,step):
    u,v = np.meshgrid(np.linspace(a,b,round((b-a)/step)+1,dtype='f'),
                      np.linspace(c,d,round((d-c)/step)+1,dtype='f'))
    for axis in (u,v):
        axis[1:-1,1:-1] += random(-.16*step,.16*step,axis[1:-1,1:-1].shape)
    return u,v


def bond(a,b,previous,scale):
    """Choose staggered perpend positions, leaving long headers among the short ones."""
    seams = [a]
    while b-seams[-1] > 3.35*scale:
        choices = random(.95,min(3.75,(b-seams[-1])/scale-.86),64)*scale + seams[-1]
        if len(previous):
            dist = np.abs(choices[:,None]-previous).min(axis=1)
            choices = choices[dist > .32] if dist.max() > .32 else choices[[dist.argmax()]]
        seams.append(choices[0])
    return np.array([*seams,b],dtype='f')


def courses(u,v,levels,ends=None,scale=1.):
    """One continuous surface. The joint valleys share vertices with both beds."""
    shape = u.shape
    sections = []
    last = np.empty(0)
    for i in range(len(levels)-1):
        line = bond(u.min(),u.max(),last,scale) if ends is None else np.asarray(ends[i],'f')
        sections.append(line)
        last = line[1:-1]
    # Bow the bed joints by millimetres. Perpend joints have their own wander.
    av = v + .005*field(rng,u,v,.72,.49) + .0025*field(rng,u,v,.092,.17)
    au = u + .006*field(rng,u,v,.48,.54) + .002*field(rng,u,v,.08,.088)
    row = np.searchsorted(levels[1:-1],av)
    index = np.zeros(shape,'i')
    du = np.zeros(shape,'f')
    shift = 0
    for i,line in enumerate(sections):
        k = row==i
        x = au[k]
        col = np.searchsorted(line[1:-1],x)
        index[k] = shift+col
        du[k] = np.minimum(x-line[col],line[col+1]-x)
        shift += len(line)-1
    dv = np.minimum(av-levels[row],levels[row+1]-av)
    return du,dv,index,shift


def scars(u,v,rate):
    """Local delamination, occasional hairline fractures and small broken corners."""
    wear = np.zeros_like(u)
    area = np.ptp(u)*np.ptp(v)
    for _ in range(int(area*rate)):
        x,y = random(u.min(),u.max()),random(v.min(),v.max())
        size = random(.038,.26)
        tilt = random(-1.4,1.4)
        i,j = np.searchsorted(u[0],[x-size*1.35,x+size*1.35])
        k,l = np.searchsorted(v[:,0],[y-size*1.35,y+size*1.35])
        a,b = u[k:l,i:j]-x,v[k:l,i:j]-y
        s,c = np.sin(tilt),np.cos(tilt)
        p,q = (a*c+b*s)/size,(a*s-b*c)/size
        if random()<.26:
            # A narrow branching line across the bedding.
            crooked = np.interp(p,np.linspace(-1,1,12),rng.normal(0,.08,12))
            cut = np.maximum(0,1-np.abs(q-crooked)*size/.012)*(1-smooth(np.abs(p)))
            wear[k:l,i:j] += random(.006,.021)*cut
        else:
            ratio = random(.17,.71)
            d = np.sqrt(p*p+(q/ratio)**2)+.1*np.sin(9*p+3*q)+.12*np.sin(13*q-4*p)
            wear[k:l,i:j] += random(.004,.032)*smooth((1-d)/random(.18,.94))
    return wear


def carve(u,v,levels,ends=None,scale=1.,style='wall'):
    # Distances are evaluated before displaced relief. No shading is stored.
    du,dv,idx,count = courses(u,v,np.asarray(levels,'f'),ends,scale)
    def per(lo,hi):
        return random(lo,hi,count).astype('f')[idx]
    dist = np.minimum(du,dv)
    broad = field(rng,u,v,.46,.30)
    layer = field(rng,u,v,.27,.062)
    chips = field(rng,u,v,.071,.051)
    grain = field(rng,u,v,.026,.019)
    grit = field(rng,u,v,.011,.012)
    old = smooth(.53+.29*broad+.20*chips+.18*layer+per(-.28,.26))
    # Eight to ten centimetre drafted borders, partly lost on exposed stones.
    margin = per(.08,.10)
    if style == 'vault':
        margin *= .62
    inner = dist-margin-(.007+.020*old)*chips-.009*grain
    boss = smooth(.46+inner/(.033+.124*old))
    slope = per(-.009,.014)+.005*broad
    depth = per(.016,.061) if style == 'wall' else per(.009,.037)
    relief = slope+boss*(depth*(1-.48*old)+.010*broad+.005*layer)
    # Under-cut only a few mm at the dry seam. Larger losses are local to chips.
    rim = np.maximum(0,dist+.003*grain+.0025*grit)
    fracture = smooth((chips+.48*grain+.38*layer-.37)*.83)
    edge = (1-smooth(rim/(.014+.062*fracture+.021*old)))
    relief -= edge*(.009+.023*fracture+.008*old)
    relief -= .012*(1-smooth(np.maximum(dist,0)/.008))
    relief += (.0016+.0023*boss+.003*old)*(chips+.66*grain+.38*grit)
    relief -= np.maximum(0,grain+.73*grit+chips*.28-1.74)**1.32*.008
    relief -= scars(u,v,2.7 if style == 'wall' else 1.5)
    # Partially intact chisel furrows, with direction changing from block to block.
    marks = np.sin(262*(u+.42*v+v*per(-.48,.48))+.42*grain)
    relief += marks*.0016*(1-boss)*(1-old)
    if style == 'arch':
        relief += (idx == count//2)*.043
    if style == 'vault':
        relief *= .48
    # A few distinct limestone beds and patchy ferric staining. Roughness in alpha.
    tone = per(.78,1.16)
    iron = per(-.08,.1)+.039*layer+.036*chips
    fossil = field(rng,u,v,.136,.122)
    scale_colour = tone*(1+.076*fossil+.045*grain+.056*broad+.046*layer+.034*grit)
    patina = smooth(.58*broad+.37*fossil+.27*chips-.26)
    scale_colour *= (1-.24*patina)
    if style == 'wall':
        wash = field(rng,u,v,.085,.57)
        soil = smooth((.94-v+.12*chips+.16*broad)/1.02)
        scale_colour *= 1-.35*soil
        iron += .14*soil
        scale_colour *= 1-.10*smooth(.55*wash+.31*fossil+.31*broad-.26)
    color = np.stack((.54*scale_colour*(1+.33*iron),.433*scale_colour*(1-.46*iron),
                      .313*scale_colour*(1-1.52*iron),per(.65,.92)),axis=-1)
    return relief,color


def stone():
    return paint("Meleke",kind="rock")


def trim(i):
    tone = [.86,1.,.92,.81,1.09][i%5]
    return paint('Hewn limestone '+str(i%5),(.49*tone,.391*tone,.284*tone),'rock')


def wall_faces():
    # Front and projecting returns. A single unwrapped mesh turns each outside corner.
    h = HEIGHT-.48
    beds = [-.37,.66,1.6,2.35,3.46,4.24,5.09,6.08,6.81,7.64,8.25,h]
    u,v = grid(-SHOULDER-.18,SHOULDER+.18,beds[0],beds[-1],.008)
    d,color = carve(u,v,beds)
    keep = u*u+np.maximum(v-SPRING,0)**2 > (RADIUS+ARCH-.18)**2
    surface('Bonded curtain',WALL,np.stack((u,d-v*.009,v),-1),stone(),color,keep)
    for side in (-1,1):
        beds = [-.45,.52,1.73,2.56,3.31,4.32,5.11,5.98,6.95,7.59,8.18,8.72,HEIGHT]
        u,v = grid(-.27,9,beds[0],beds[-1],.0085)
        d,color = carve(u,v,beds,scale=1.16)
        # Round the corner continuously over the same dressed stone.
        t = smooth((u-REACH+.085)/.17)
        x = SHOULDER+np.maximum(0,u-REACH)-d*(1-t)
        y = np.minimum(u,REACH)+d*t-v*.009
        surface('Flanking wall',WALL,np.stack((side*x,y,v),-1),stone(),color,flip=side<0)
        box('Flank mass',WALL,(side*(SHOULDER+3.85),REACH-THICK/2-.19,HEIGHT/2-.19),
            (7.36,THICK,HEIGHT+.36),trim(2),.035)
    for side in (-1,1):
        box('Pier mass',WALL,(side*3.91,-THICK/2-.2,4.05),(2.62,THICK,8.9),trim(2),.02)
    box('Above tunnel',WALL,(0,-THICK/2-.2,7.4),(5.35,THICK,2.2),trim(1),.017)
    parapet(-SHOULDER,SHOULDER,0,h,6)
    for side in (-1,1):
        parapet(*sorted([side*SHOULDER,side*12.45]),REACH,HEIGHT,5)


def parapet(start,end,y,z,n):
    # Moulded coping, with irregular three-dimensional crowns.
    width = (end-start)/n
    for i in range(n):
        x = start+width*(i+.5)
        box('Drip course',WALL,(x,y-.41,z-.165),(width-.003,1.05,.26),trim(i),.025)
        box('Coping',WALL,(x,y-.41,z-.012),(width-.004,1.18,.133),trim(i+2),.019)
        w = width*random(.62,.76)
        high = .9+random(-.045,.025)
        # Each merlon has a milled face, two actual courses, solid sides and a cap.
        u,v = grid(-w/2,w/2,.02,high-.045,.012)
        d,color = carve(u,v,[.02,.46,high-.045],style='trim')
        surface('Parapet blocks',WALL,np.stack((x+u,y-.076+d,z+v),-1),stone(),color)
        box('Parapet return',WALL,(x,y-.55,z+high*.5),(w,.995,high-.04),trim(i+3),.036)
        box('Parapet cap',WALL,(x,y-.55,z+high),(w+.073,1.095,.144),trim(i+1),.025,random(-.012,.012))


def gate():
    # Semicircular head with 17 tapered voussoirs. The vault turns into the jambs.
    r = RADIUS
    mid = r+ARCH/2
    u,v = grid(0,pi*mid,0,ARCH,.005)
    cuts = [np.linspace(0,pi*mid,18)]
    d,color = carve(u,v,[0,ARCH],cuts,style='arch')
    theta = u/mid
    x,z = (r+v)*np.cos(theta),SPRING+(r+v)*np.sin(theta)
    face = .176+d+.034*smooth((.07-v)/.028)
    surface('Arch ring',FRAME,np.stack((x,face,z),-1),stone(),color,flip=True)
    # Join the front to the inside and outside curved reveals.
    for border in (0,-1):
        xx,yy,zz = x[border],face[border],z[border]
        coords = np.stack((xx,yy,zz),-1)
        rear = coords.copy()
        rear[:,1] = -.27
        c = np.stack((color[border],color[border]))
        surface('Arch edge',FRAME,np.stack((coords,rear)),stone(),c,flip=border!=0)
    depths = [-THICK-.28,-3.82,-2.89,-1.78,-.88,-.19,.13]
    u,v = grid(0,pi*r,depths[0],depths[-1],.017)
    d,color = carve(u,v,depths,[np.linspace(0,pi*r,18)]*(len(depths)-1),style='vault')
    surface('Barrel vault',FRAME,np.stack(((r-d)*np.cos(u/r),v,SPRING+(r-d)*np.sin(u/r)),-1),
            stone(),color,flip=True)
    for side in (-1,1):
        beds = [-.28,.52,1.27,1.94,2.74,3.32]
        u,v = grid(0,ARCH,-.28,3.32,.0055)
        d,color = carve(u,v,beds,style='trim')
        face = .16+d+.027*smooth((.065-u)/.033)
        xyz = np.stack((side*(r+u),face,v),-1)
        surface('Gate pier',FRAME,xyz,stone(),color,flip=side<0)
        for j in (0,-1):
            edge = xyz[:,j]
            back = edge.copy()
            back[:,1] = -.35
            surface('Pier return',FRAME,np.stack((edge,back),1),stone(),
                    np.stack((color[:,j],color[:,j]),1),flip=(j==0)==(side<0))
        for z,h,w,f in ((3.343,.09,.825,.22),(3.464,.17,.97,.30),(3.555,.075,.999,.315)):
            box('Impost',FRAME,(side*mid,f-.49,z),(w,.98,h),trim(1),.016)
        u,v = grid(-THICK-.28,.13,-.28,SPRING,.012)
        d,color = carve(u,v,beds[:-1]+[SPRING],scale=.68,style='vault')
        surface('Passage',FRAME,np.stack((side*(r-d),u,v),-1),stone(),color,flip=side<0)
        # Deep rectangular cheeks house the gate behind the carved front.
        box('Passage mass',FRAME,(side*(r+.4),-2.4,1.6),(.72,4.77,3.91),trim(3),.014)
        box('Spring line',FRAME,(side*(r+.19),-2.38,3.445),(.56,4.73,.22),trim(0),.026)
    # A second ring at the inner mouth. Its extrusion closes the back of the arch.
    a = np.linspace(0,pi,81)
    p = np.stack((r*np.cos(a),np.full_like(a,-THICK-.26),SPRING+r*np.sin(a)),-1)
    q = p.copy()
    q[:,2] = 6.44
    surface('Inner arch wall',FRAME,np.stack((p,q)),trim(0),None)
