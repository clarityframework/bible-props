"""The earthen road and its margins. All placements and dimensions ours."""
from math import pi, sin, cos
import numpy as np
from scipy.ndimage import map_coordinates
from studio import surface, paint, field, smooth, Batch, make_mesh
from masonry import grid, SHOULDER, REACH

rng = np.random.default_rng(8092)
random = rng.uniform
SOIL = 'Ground'
PLANT = 'Wayside'
EXTENT, LENGTH, BACK = 12.,15.8,-1.
track = None


def road():
    global track
    u,v = grid(-EXTENT,EXTENT,BACK,LENGTH,.016)
    b = field(rng,u,v,.61,.83)
    c = field(rng,u,v,.18,.21)
    g = field(rng,u,v,.061,.05)
    dust = field(rng,u,v,.019)
    axis = u+.18*v-.6*np.sin(.51*v)
    # Keep the stone beds against the wall and the original vegetation stream.
    sediment = np.random.default_rng(4577)
    wash = field(sediment,u,v,.33,.44)
    crumb = field(sediment,u,v,.044,.062)
    bedrock = field(sediment,u,v,.84,1.32)
    centre = axis+.033*b+.016*c+.008*g
    distance = np.abs(centre)
    path = smooth((2.12-distance+.13*b+.08*c)/.9)
    foot = v-REACH*smooth((np.abs(u)-SHOULDER+.16)/.32)
    shoulder = smooth((distance-1.47+.22*b+.14*c)/1.76)
    bank = smooth((np.abs(u)-1.9)/1.09)*np.exp(-np.maximum(0,foot-.12)/.784)
    preserve = smooth((1.85-foot)/.84)*smooth((np.abs(u)-1.9)/.83)
    loose = .015*b+.009*c+.005*g+.003*dust
    original = .046+loose*(1-.64*path)+shoulder*(.053+.039*b+.019*c+.009*g+.006*dust)
    # Discontinuous tracks. The nominal cut varies from 20 to 38 mm, fading
    # into compacted dust where traffic crosses it and near the threshold.
    spacing = .77+.016*v+.022*np.sin(v*2.2)
    error = distance-spacing+.012*crumb+.008*dust
    spread = np.clip(.139+.019*wash+.014*c+.012*g,.089,.198)
    channel = np.exp(-np.abs(error/spread)**2.32)
    eroded = smooth(.8+.58*wash+.21*c+.094*g)*smooth((v-1.62)/1.73)
    break1 = smooth((np.abs(v-4.53+.24*centre+.07*g)-.11)/.39)
    break2 = smooth((np.abs(v-6.04-.47*centre+.05*c)-.16)/.52)
    rut = channel*eroded*break1*break2
    depth = .02+.018*smooth(.52+.3*b+.24*wash)
    apron = smooth((v-.6)/1.94)
    compact = 1-(1-path)*smooth(.63+.32*bedrock+.26*wash+.17*c)
    clods = smooth(.62*c+.47*g+.33*crumb-.61)
    bed = .049+(.45+.55*apron)*(.006*b+.0023*c+.0017*dust)
    bed += (1-compact)*(.024+.018*b+.011*c+.005*g+.005*crumb+.033*clods)
    bed += apron*(.004*wash-.006*np.exp(-(centre/.64)**2))
    bed -= rut*(depth-.002*crumb-.001*dust)
    bed = original*preserve+bed*(1-preserve)+bank*(.28+.061*b+.036*c)
    bed *= 1.-smooth((v-10.)/4.)
    track = bed
    sandstone = paint('Ochre and crushed limestone',kind='dust')
    loam = field(rng,u,v,.092,.341)
    ochre = smooth(.33+.24*b+.13*c+.13*loam+.16*bedrock)
    val = 1+(.078*b+.059*c+.063*g+.064*dust+.064*loam+.047*crumb)*(1-.31*compact)
    val *= 1-.052*rut-.098*shoulder+.039*path+.032*wash
    color = np.stack((.437*val,.369*val*(1-.091*ochre),.249*val*(1-.177*ochre),
                      np.clip(.91-.11*compact-.035*dust,.72,.97)),-1)
    surface('Dirt road',SOIL,np.stack((u,v,bed),-1),sandstone,color,flip=True)
    gravel()
    scatter(sediment)


def floor(x,y):
    r,h = track.shape
    coords = np.stack(((np.asarray(y)-BACK)*(r-1)/(LENGTH-BACK),
                       (np.asarray(x)+EXTENT)*(h-1)/(2*EXTENT)))
    return map_coordinates(track,coords.reshape(2,-1),order=1,mode='nearest')


def gravel():
    """Fresh angular fragments below the faces, sparse grit on the walked line."""
    for batch, sides in enumerate((4,5,6)):
        n = 7800
        x = random(-11,11,n)
        wall = np.where(np.abs(x)>SHOULDER,REACH,0.)
        y = wall+np.where(rng.random(n)<.54,random(.14,9.7,n),rng.exponential(.87,n)+.17)
        dist = np.abs(x+.18*y-.6*np.sin(.51*y))
        shoulder = smooth((dist-1.33)/1.76)
        foot = smooth((np.abs(x)-2.05)/.83)*np.exp(-(y-wall)/1.33)
        keep = rng.random(n)<(.041+.27*shoulder+.93*foot)
        keep &= (y>.6)|(np.abs(x)>2.18)
        x,y,foot,shoulder = [arr[keep] for arr in (x,y,foot,shoulder)]
        n = len(x)
        r = .006+(.011+.046*shoulder+.064*foot)*rng.random(n)**3
        r += .284*foot*rng.random(n)**14
        # Planar, tilted fracture facets with a narrower arris at the top.
        theta = np.linspace(0,2*pi,sides,endpoint=False)[None,:]+random(-.34,.34,(n,sides))
        radius = r[:,None]*random(.77,1.24,(n,sides))
        px = radius*np.cos(theta)
        py = radius*np.sin(theta)*random(.33,.91,(n,1))
        yaw = random(0,pi,(n,1))
        dx,dy = px*np.cos(yaw)-py*np.sin(yaw), px*np.sin(yaw)+py*np.cos(yaw)
        top = r[:,None]*random(.31,.96,(n,1))+dx*random(-.31,.31,(n,1))+dy*random(-.26,.26,(n,1))
        top = np.maximum(.13*r[:,None],top)
        bottom = -.62*r[:,None]*np.ones_like(top)
        z = floor(x,y)-r*.065
        p = []
        for scale,h in ((random(.74,1.1,(n,sides)),bottom),(1,.19*top),
                        (random(.49,.98,(n,sides)),top)):
            p.append(np.stack((x[:,None]+scale*dx,y[:,None]+scale*dy,z[:,None]+h),-1))
        faces = []
        for i in range(sides):
            j = (i+1)%sides
            for k in [0,sides]:
                faces.extend([(k+i,k+j,k+j+sides),(k+i,k+j+sides,k+i+sides)])
            if i not in (0,sides-1):
                faces.append((2*sides,i+2*sides,j+2*sides))
                faces.append((0,j,i))
        tris = np.array(faces)[None,:,:]+np.arange(n)[:,None,None]*3*sides
        palette = np.array([[.518,.418,.294],[.468,.424,.354],[.55,.481,.39]])
        tone = palette[rng.integers(3,size=n)]*random(.49,1.12,(n,1))
        rgba = np.repeat(np.column_stack((tone,np.full(n,.85))),3*sides,axis=0)
        make_mesh('Broken limestone '+str(batch),'Stones',np.stack(p,axis=1),tris.reshape(-1,3),
                  paint('Gravel',kind='rock'),rgba)


def scatter(sediment):
    # Angular fines within both tracks, mixed with gritty patches on the verges.
    pick = sediment.uniform
    n = 15500
    y = pick(1.24,10.9,n)
    is_track = sediment.random(n)<.4
    offset = np.where(is_track, .77+.016*y+.022*np.sin(y*2.2)+sediment.normal(0,.126,n),
                      pick(1.48,7.8,n))
    x = sediment.choice([-1,1],n)*offset-.18*y+.6*np.sin(.51*y)
    patch = np.sin(3*y+x*4)+np.cos(2*x-.7*y)+np.sin(x*13+y*8)
    keep = (pick(0,1,n)<.54+.21*patch)*((y>2.21)|(np.abs(x)<1.95))
    x,y,is_track = x[keep],y[keep],is_track[keep]
    n = len(x)
    r = .004+sediment.random(n)**3*np.where(is_track,.016,.041)
    z = floor(x,y)-r*.10
    angles = pick(0,6.28,(n,1))+np.arange(5)[None,:]*(2*pi/5)
    dx = r[:,None]*np.cos(angles)*pick(.57,1.12,(n,5))
    dy = r[:,None]*np.sin(angles)*pick(.51,1.06,(n,5))
    p = np.stack((x[:,None]+dx,y[:,None]+dy,z[:,None]+r[:,None]*pick(-.38,.46,(n,5))),-1)
    peaks = np.stack((x+.14*r,y-.19*r,z+r*pick(.48,1.03,n)),1)
    points = np.concatenate((p,peaks[:,None,:]),1)
    faces = np.array([(i,(i+1)%5,5) for i in range(5)]+[(0,2,1),(0,3,2),(0,4,3)])
    triangles = (faces[None,:,:]+6*np.arange(n)[:,None,None]).reshape(-1,3)
    pigment = np.array([.553,.464,.328])[None,:]*pick(.38,1.24,(n,1))
    rgba = np.repeat(np.column_stack((pigment,np.full(n,.85))),6,axis=0)
    make_mesh('Limestone grit','Stones',points,triangles,paint('Gravel',kind='rock'),rgba)


def grasses():
    # Fine bowed blades and seed heads grouped in tussocks.
    blades = [Batch() for _ in range(4)]
    spikes = Batch()
    for _ in range(235):
        x = random(2.78,10.35)*rng.choice([-1,1])
        y = (REACH if abs(x)>SHOULDER else .17)+min(7.,rng.exponential(1.29))
        if y>3 and abs(x)<3.58:
            continue
        h = random(.08,.36)
        z = floor(x,y)[0]-.036
        for j in range(rng.integers(16,48)):
            a = random(0,2*pi)
            dx,dy = cos(a),sin(a)
            w = random(.0025,.009)
            b = h*random(.28,1.24)
            reach = h*random(.13,.78)
            stem = blades[int(rng.integers(4))]
            start = len(stem.v)
            for k,t in enumerate((0.,.36,.69,1.)):
                f = reach*(.231+t**1.45)
                xx,yy = x+dx*f,y+dy*f
                zz = z+b*(1.13*t-.24*t*t)
                width = w*(1-.97*t**2)
                stem.v.extend([(xx-dy*width,yy+dx*width,zz),(xx+dy*width,yy-dx*width,zz)])
                if k:
                    i = start+2*k
                    stem.f.append((i-2,i-1,i+1,i))
        if h>.195:
            for _ in range(rng.integers(2,10)):
                tip = (x+random(-.11,.18),y+random(-.13,.13),z+h*random(.89,1.56))
                spikes.rod((x,y,z),tip,.0023,.0011,4)
                spikes.rod(tip,(tip[0]+.012,tip[1],tip[2]+.052),.005,.001,5)
    for i,c in enumerate([(.26,.177,.072),(.397,.282,.101),(.196,.175,.044),(.51,.366,.162)]):
        blades[i].finish('Straw',PLANT,paint('Dry grass '+str(i),c))
    spikes.finish('Wild barley',PLANT,paint('Husks',(.46,.269,.079)))


def foliage():
    from mathutils import Vector
    # Original foliage checkpoint. Changes to the road and grass must not
    # move the olive branches or the shadows they cast in the first view.
    checkpoint = rng.bit_generator.state
    checkpoint["state"]["state"] = 112730773498881105680346891434319897370
    checkpoint.update(has_uint32=0,uinteger=1619150722)
    rng.bit_generator.state = checkpoint
    thinning = np.random.default_rng(130)
    leaves = [Batch() for _ in range(5)]
    branches = Batch()
    # Keep the tree draws untouched. Only the trailing shrubs need close detail.
    shape = np.random.default_rng(7132)
    blades = [Batch() for _ in range(7)]
    petioles = Batch()

    def caper_blade(anchor,pt,f,length,width):
        # A stalk meets the midrib of a cupped, nearly round leaf. Vary its
        # outline, side-to-side curl, twist and tip length independently.
        length *= shape.uniform(.75,.95)
        width = min(width,length*.51)*shape.uniform(.83,1.12)
        up = Vector((0,0,1))
        across = up.cross(f).normalized()
        lift = f.cross(across).normalized()
        tilt = shape.uniform(-1.,1.)
        span = across*cos(tilt)+lift*sin(tilt)
        normal = f.cross(span)
        arch = shape.uniform(-.13,.18)
        curl = shape.uniform(.035,.28)
        tip = shape.uniform(-.37,.13)
        twist = shape.uniform(-.54,.54)
        skew = shape.uniform(-.24,.28)
        lower,upper = shape.uniform(.41,.86,2)
        wave = shape.uniform(0,pi)
        blade = blades[shape.integers(len(blades))]
        start = len(blade.v)
        petioles.rod(anchor,pt,.00134,.00089,5)
        previous = pt
        for i in range(10):
            t = .5*(1-cos(pi*i/9))
            radius = width*(.009+(2*t)**lower*(2-2*t)**upper)
            spine = pt+f*(length*t)+normal*(length*(arch*sin(pi*t)+tip*t**3))
            spine += span*(width*skew*sin(pi*t))
            if 0 < i < 7:
                petioles.rod(previous,spine,.00074-.000086*i,.00061-.00008*i,4)
            previous = spine
            for j,q in enumerate((-1.,-.55,-.09,0.,.09,.55,1.)):
                r = radius*q*(1.+.063*sin(15*t+wave+q)+skew*q*.43)
                bow = curl*abs(r)+twist*r*(t-.45)-.11*r*q*q*q
                vein = .00041*sin(pi*t) if j==3 else 0.
                blade.v.append(tuple(spine+span*r+normal*(bow+vein)))
                if i and j:
                    index = start+7*i+j
                    blade.f.append((index-8,index-1,index,index-7))

    def spray(pt, length, width, sign, anchor=None):
        a = random(0,2*pi)
        f = Vector((cos(a),sin(a),random(-.57,1.14))).normalized()
        w = Vector((-sin(a),cos(a),random(-.95,.95))).normalized()*width
        mid = pt+length*f*.48
        tip = pt+length*f+Vector((0,0,-length*.18))
        if anchor is not None:
            if thinning.random() >= .5:
                caper_blade(anchor,pt,f,length,width)
            return
        mesh = leaves[sign]
        i = len(mesh.v)
        mesh.v.extend(map(tuple,(pt,mid+w,tip,mid-w,mid+Vector((0,0,.36*width)))))
        mesh.f.extend([(i+j,i+(j+1)%4,i+4) for j in range(4)])

    def caper(x,y,z,size):
        origin = Vector((x,y,z))
        for _ in range(round(size*25)+4):
            angle = random(0,pi)
            length = random(.36,1.29)*size
            prev = origin
            slope = random(.06,1.16)
            for t in np.linspace(.12,1,9):
                p = Vector((x+length*t*cos(angle),y+length*t*sin(angle),
                            z+length*t*(slope-.99*t)))
                branches.rod(prev,p,.007*size+.002,n=4)
                prev = p
                for _ in range(4):
                    pt = p+Vector(random(-.053,.053,3))
                    spray(pt,random(.046,.124),random(.022,.048),int(rng.integers(4)),anchor=p)
    for xyz in [(3.66,.003,2.35,.57),(-4.41,.017,6.08,.34),(-6.96,1.2,1.73,.78),
                (-6.34,1.23,1.73,.39),(6.92,1.21,5.11,.55),(1.94,.018,6.81,.26),
                (-2.88,.004,.66,.29),(5.69,1.25,.52,.52),(-4.1,.023,.66,.18)]:
        caper(*xyz)
    for x,y in [(5.12,2.),(-5.63,2.21),(-3.62,.71),(4.87,.97),(-6.3,3.8),(6.04,1.77)]:
        caper(x,y,floor(x,y)[0]+.061,random(.46,.76))

    shades = [(.091,.128,.046),(.104,.148,.054),(.073,.103,.043),
              (.161,.179,.081),(.074,.107,.029),(.146,.167,.060),(.18,.166,.062)]
    for i,col in enumerate(shades):
        blades[i].finish('Caper leaves',PLANT,paint('Caper '+str(i),col,rough=.57))
    petioles.finish('Leaf stems',PLANT,paint('Petioles',(.15,.15,.046)))

    def olive(pt,axis,r,depth):
        p = pt+axis
        branches.rod(pt,p,r,r*.69,8)
        if depth:
            for _ in range(3):
                vec = Vector((random(-1,1),random(-1,1),random(-.61,1.)))
                vec = (vec.normalized()*.83+axis.normalized()*.54).normalized()
                olive(p,vec*axis.length*random(.61,.86),r*.62,depth-1)
        else:
            for _ in range(36):
                q = p+Vector(rng.normal(0,.126,3))
                spray(q,random(.074,.163),random(.014,.035),int(rng.integers(1,5)))
    for x,y,z in [(9.1,3.86,-.07),(.62,-11.63,1.19)]:
        origin = Vector((x,y,z))
        crown = origin+Vector((-.33,.06,1.31))
        branches.rod(origin,crown,.363,.238,11)
        for i in range(5):
            a = 1.26*i
            olive(crown,Vector((1.31*cos(a),1.31*sin(a),random(.79,1.44))),.15,4)
    branches.finish('Olive and caper branches',PLANT,paint('Bark',(.109,.068,.037),'wood'))
    for i,col in enumerate([(.089,.128,.027),(.133,.169,.049),(.059,.082,.021),
                            (.188,.213,.077),(.24,.257,.164)]):
        leaves[i].finish('Foliage',PLANT,paint('Olive '+str(i),col))
