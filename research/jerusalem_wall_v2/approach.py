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
    # Compacted wheel tracks waver in the dust, with fainter parallel older tracks.
    distance = np.abs(axis+.027*b+.014*c)
    rut = np.exp(-((distance-.79)/.145)**2)
    rut += .42*np.exp(-((np.abs(axis-.32+.039*b)-.72)/.085)**2)
    shoulder = smooth((distance-1.47+.22*b+.14*c)/1.76)
    foot = v-REACH*smooth((np.abs(u)-SHOULDER+.16)/.32)
    bank = smooth((np.abs(u)-1.9)/1.09)*np.exp(-np.maximum(0,foot-.12)/.784)
    bed = .046+.015*b+.009*c+.005*g+.003*dust-.034*rut
    bed += shoulder*(.053+.039*b+.019*c+.009*g+.006*dust)
    bed += bank*(.28+.061*b+.036*c)
    bed *= 1.-smooth((v-10.)/4.)
    track = bed
    sandstone = paint('Terra rossa and lime dust',kind='dust')
    # Small-scale shifts in sand and silt across the road.
    loam = field(rng,u,v,.092,.341)
    iron = smooth(.32+.31*b+.16*c+.15*loam)
    val = 1+.12*b+.086*c+.093*g+.095*dust+.092*loam-.14*rut-.20*shoulder
    color = np.stack((.421*val,.299*val*(1-.19*iron),.187*val*(1-.35*iron),
                      np.clip(.89-.11*rut-.03*dust,.69,.98)),-1)
    surface('Dirt road',SOIL,np.stack((u,v,bed),-1),sandstone,color,flip=True)
    gravel()


def floor(x,y):
    r,h = track.shape
    coords = np.stack(((np.asarray(y)-BACK)*(r-1)/(LENGTH-BACK),
                       (np.asarray(x)+EXTENT)*(h-1)/(2*EXTENT)))
    return map_coordinates(track,coords.reshape(2,-1),order=1,mode='nearest')


def gravel():
    # Batch thousands of individually broken stones, partially embedded.
    n = 23000
    x = random(-11,11,n)
    y = random(.04,10.5,n)
    dist = np.abs(x+.18*y-.6*np.sin(.51*y))
    edge = smooth((dist-1.39)/1.85)
    base = np.exp(-np.abs(y-(np.abs(x)>SHOULDER)*REACH)/1.37)
    size = (.005+.038*rng.random(n)**3)*(1+.85*edge)
    size += (rng.random(n)**16)*edge*(.08+.37*base)
    keep = rng.random(n)<(.18+.44*edge+.54*base)
    keep &= (y>.57)|(dist>2.16)
    x,y,size = x[keep],y[keep],size[keep]
    z = floor(x,y)
    n = len(x)
    theta = np.linspace(0,2*pi,7,endpoint=False)[None,None,:]+random(0,pi,(n,1,1))
    theta = theta+random(-.21,.21,(n,3,7))
    r = size[:,None,None]*np.array([.96,1.,.56])[None,:,None]*random(.61,1.24,(n,3,7))
    yaw = random(0,pi,(n,1,1))
    px = r*np.cos(theta)
    py = r*np.sin(theta)*random(.44,1.,(n,1,1))
    h = (np.array([-.53,.22,.76])[None,:,None]+random(-.22,.22,(n,3,7)))
    xyz = np.stack((x[:,None,None]+px*np.cos(yaw)-py*np.sin(yaw),
                    y[:,None,None]+px*np.sin(yaw)+py*np.cos(yaw),
                    z[:,None,None]+h*size[:,None,None]*random(.39,1.06,(n,1,1))),-1)
    faces = []
    for i in range(7):
        j = (i+1)%7
        for k in [0,7]:
            faces.extend([(k+i,k+j,k+j+7),(k+i,k+j+7,k+i+7)])
        if i not in (0,6):
            faces.append((14,i+14,j+14))
    tris = np.array(faces)[None,:,:]+np.arange(n)[:,None,None]*21
    tan = np.stack((random(.76,1.05,n),random(.57,.81,n),random(.39,.62,n)),-1)
    tone = tan*random(.21,.68,(n,1))
    rgba = np.repeat(np.column_stack((tone,np.full(n,.85))),21,axis=0)
    make_mesh('Roadstone',SOIL,xyz,tris.reshape(-1,3),paint('Gravel',kind='rock'),rgba,True)


def grasses():
    # Fine bowed blades and seed heads grouped in tussocks.
    blades = [Batch() for _ in range(4)]
    spikes = Batch()
    for _ in range(470):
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
    leaves = [Batch() for _ in range(5)]
    branches = Batch()
    def spray(pt, length, width, sign):
        a = random(0,2*pi)
        f = Vector((cos(a),sin(a),random(-.57,1.14))).normalized()
        w = Vector((-sin(a),cos(a),random(-.95,.95))).normalized()*width
        mid = pt+length*f*.48
        tip = pt+length*f+Vector((0,0,-length*.18))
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
                    spray(pt,random(.046,.124),random(.022,.048),int(rng.integers(4)))
    for xyz in [(3.66,.003,2.35,.57),(-4.41,.017,6.08,.34),(-6.96,1.2,1.73,.78),
                (-6.34,1.23,1.73,.39),(6.92,1.21,5.11,.55),(1.94,.018,6.81,.26),
                (-2.88,.004,.66,.29),(5.69,1.25,.52,.52),(-4.1,.023,.66,.18)]:
        caper(*xyz)
    for x,y in [(5.12,2.),(-5.63,2.21),(-3.62,.71),(4.87,.97),(-6.3,3.8),(6.04,1.77)]:
        caper(x,y,floor(x,y)[0]+.061,random(.46,.76))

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
