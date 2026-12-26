"""Common scene tools for the Jerusalem study. Linear reflectances, metres, Z up."""
from math import sin, cos, pi
import bpy
import numpy as np
from mathutils import Vector
from scipy.ndimage import map_coordinates

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1
groups = {}
materials = {}
grids = {}


def group(name):
    if name not in groups:
        groups[name] = bpy.data.collections.new(name)
        scene.collection.children.link(groups[name])
    return groups[name]


def smooth(x):
    a = np.clip(x, 0., 1.)
    return a*a*(3-2*a)


def field(rng, u, v, size, sy=None):
    """Independent, non-tiling bands of noise, in physical units."""
    x = (u-u.min())/size + 2
    y = (v-v.min())/(size if sy is None else sy) + 2
    arr = rng.standard_normal((int(y.max())+4, int(x.max())+4), dtype=np.float32)
    return map_coordinates(arr, [y, x], order=3) * 1.12


def make_mesh(name, group_name, points, faces, material, colors=None, shade=False):
    me = bpy.data.meshes.new(name)
    if isinstance(points, np.ndarray) and isinstance(faces, np.ndarray):
        points = np.ascontiguousarray(points.reshape(-1, 3), np.float32)
        faces = np.ascontiguousarray(faces, np.int32)
        me.vertices.add(len(points))
        me.vertices.foreach_set("co", points.ravel())
        me.loops.add(faces.size)
        me.loops.foreach_set("vertex_index", faces.ravel())
        me.polygons.add(len(faces))
        me.polygons.foreach_set("loop_start", np.arange(len(faces), dtype='i')*faces.shape[1])
        me.update(calc_edges=True)
    else:
        me.from_pydata(points, [], faces)
    me.materials.append(material)
    if shade:
        me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    if colors is not None:
        attr = me.color_attributes.new(name="Mineral", type="FLOAT_COLOR", domain="POINT")
        attr.data.foreach_set("color", np.ascontiguousarray(colors, np.float32).ravel())
    ob = bpy.data.objects.new(name, me)
    group(group_name).objects.link(ob)
    return ob


def surface(name, group_name, xyz, material, color, mask=None, flip=False):
    """A single connected quad surface. Optional cutout for the gate."""
    rows, cols = xyz.shape[:2]
    i = np.arange(rows*cols, dtype='i').reshape(rows, cols)[:-1, :-1]
    if mask is not None:
        i = i[mask[:-1,:-1] & mask[1:,:-1] & mask[1:,1:] & mask[:-1,1:]]
    quads = np.stack((i, i+cols, i+cols+1, i+1), -1).reshape(-1,4)
    if flip:
        quads = quads[:,::-1]
    ob = make_mesh(name, group_name, xyz, quads, material, color, True)
    grids[ob.name] = (rows,cols,flip,mask)
    return ob


def solid(name, col, vertices, faces, mat, bevel=0.):
    ob = make_mesh(name, col, vertices, faces, mat)
    if bevel:
        b = ob.modifiers.new('Worn arrises','BEVEL')
        b.segments = 3
        b.width = bevel
        b.harden_normals = True
        ob.modifiers.new('Planes', 'WEIGHTED_NORMAL')
    return ob


def box(name, col, centre, size, mat, bevel=0., yaw=0.):
    x,y,z = np.multiply(size,.5)
    verts = [(i*x,j*y,k*z) for k in (-1,1) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    faces = [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    ob = solid(name,col,verts,faces,mat,bevel)
    ob.location = centre
    ob.rotation_euler.z = yaw
    return ob


class Batch:
    """Build small details in bulk, including curved branches and turned hardware."""
    def __init__(self):
        self.v, self.f = [], []

    def rings(self, rings, cap=True):
        n = len(rings[0])
        base = len(self.v)
        for k, row in enumerate(rings):
            self.v.extend(row)
            if k:
                h = base+(k-1)*n
                self.f.extend((h+i,h+(i+1)%n,h+(i+1)%n+n,h+i+n) for i in range(n))
        if cap:
            self.f.extend((tuple(range(base+n-1,base-1,-1)),tuple(range(len(self.v)-n,len(self.v)))))

    def rod(self, a, b, r, r2=None, n=9):
        a,b = Vector(a),Vector(b)
        w = (b-a).normalized()
        u = w.orthogonal().normalized()
        v = w.cross(u)
        section = [u*cos(i*2*pi/n)+v*sin(i*2*pi/n) for i in range(n)]
        self.rings([[tuple(a+p*r) for p in section],
                    [tuple(b+p*(r if r2 is None else r2)) for p in section]])

    def finish(self, name, col, mat, shade=True):
        if self.f:
            return make_mesh(name,col,self.v,self.f,mat,shade=shade)


def network(tree):
    def node(kind, **options):
        n = tree.nodes.new("ShaderNode"+kind)
        for key,value in options.items():
            setattr(n,key,value)
        return n

    def plug(value, sock):
        if isinstance(value, bpy.types.NodeSocket):
            tree.links.new(value,sock)
        else:
            sock.default_value = value

    def noise(vector, scale, detail, rough=.6, distortion=.0):
        t = node("TexNoise")
        for key,value in (("Vector",vector),("Scale",scale),("Detail",detail),
                          ("Roughness",rough),("Distortion",distortion)):
            plug(value,t.inputs[key])
        return t.outputs['Fac']

    def mix(a, b, amount, mode='MIX'):
        n = node("MixRGB",blend_type=mode)
        for i,value in enumerate((amount,a,b)):
            plug(value,n.inputs[i])
        return n.outputs[0]

    def calc(op,a,b):
        n = node("Math",operation=op)
        plug(a,n.inputs[0])
        plug(b,n.inputs[1])
        return n.outputs[0]
    return node,plug,noise,mix,calc


def paint(name, base=None, kind="plain", rough=.8, metallic=0.):
    """All pigment is intrinsic. Small-scale surface normals are evaluated by Cycles."""
    if name in materials:
        return materials[name]
    mat = bpy.data.materials.new(name)
    materials[name] = mat
    mat['surface'] = kind
    mat['pigment'] = list(base) if base is not None else [1.,1.,1.]
    mat['finish'] = [rough,metallic]
    tree = mat.node_tree
    node, plug, noise, mix, calc = network(tree)
    shader = tree.nodes.get('Principled BSDF')
    inputs = shader.inputs
    inputs['Metallic'].default_value = metallic
    if base is None:
        pigment = node('VertexColor',layer_name='Mineral')
        color = pigment.outputs['Color']
        rough = pigment.outputs['Alpha']
    else:
        color = (*base,1)
    vec = node("TexCoord").outputs['Object']
    if kind in ('ashlar','rock','dust','metal','wood','plaster','cedar','iron'):
        if kind in ('wood','cedar'):
            mapping = node('VectorMath',operation='MULTIPLY')
            plug(vec,mapping.inputs[0])
            mapping.inputs[1].default_value = (23,19,1.4)
            vec = mapping.outputs[0]
            scale = 1.35
        else:
            scale = 6 if kind != 'dust' else 13
        wash = noise(vec,scale,5,.64,.25)
        tooth = noise(vec,9*scale,3,.67,.12)
        pits = noise(vec,29*scale,2,.62)
        broad = calc('SUBTRACT',wash,.5)
        factor = calc("ADD",.5,calc('MULTIPLY',broad,3.3))
        pale,deep = (1.32,1.28,1.22,1), (.64,.59,.54,1)
        if kind in ('wood','cedar'):
            pale,deep = (1.72,1.63,1.52,1),(.28,.23,.18,1)
        color = mix(color,mix(deep,pale,factor),1.,'MULTIPLY')
        if kind == 'cedar':
            # Soil on the lower boards, silvered fibres higher up. Use world
            # height so differently oriented joinery weathers consistently.
            xyz = node('SeparateXYZ')
            pos = node('NewGeometry').outputs['Position']
            plug(pos,xyz.inputs[0])
            earth = calc('ADD',calc('MULTIPLY',noise(pos,3.9,4),.71),.56)
            mud = calc('MULTIPLY',calc('SUBTRACT',earth,xyz.outputs['Z']),1.63)
            color = mix(color,(.103,.062,.032,1),mud)
            weather = calc('MULTIPLY',calc('SUBTRACT',wash,.44),2.8)
            color = mix(color,(.265,.235,.196,1),weather)
        if kind == 'iron':
            rust = calc('MULTIPLY',calc('SUBTRACT',wash,.56),6.4)
            color = mix(color,(.146,.053,.017,1),rust)
            plug(calc('SUBTRACT',.69,calc('MINIMUM',.57,calc('MAXIMUM',0.,rust))),inputs['Metallic'])
        cavities = calc("MAXIMUM",0.,calc('SUBTRACT',.405,tooth))
        freckle = calc('ADD',calc('MULTIPLY',tooth,1.35),.34)
        color = mix(color,freckle,1.,'MULTIPLY')
        h = calc('ADD',calc('MULTIPLY',pits,.42),tooth)
        h = calc('SUBTRACT',h,calc('MULTIPLY',cavities,4.))
        h = calc('ADD',h,calc('MULTIPLY',wash,2.1))
        bump = node("Bump")
        plug(h,bump.inputs['Height'])
        if kind == 'ashlar':
            plug(calc('MULTIPLY',calc('SUBTRACT',rough,.395),1.71),bump.inputs['Strength'])
        else:
            bump.inputs['Strength'].default_value = .74
        bump.inputs['Distance'].default_value = dict(ashlar=.0075,rock=.008,dust=.0055,metal=.0025,
                                                     wood=.003,cedar=.004,iron=.002,plaster=.004)[kind]
        plug(bump.outputs[0],inputs['Normal'])
    plug(color,inputs['Base Color'])
    plug(rough,inputs['Roughness'])
    return mat


atmosphere = {}


def morning():
    world = bpy.data.worlds.new('Pale morning')
    scene.world = world
    tree = world.node_tree
    node, plug, noise, mix, calc = network(tree)
    # Light from the vault of sky and a separate directional sun.
    direction = node('TexCoord').outputs['Generated']
    xyz = node('SeparateXYZ')
    plug(direction,xyz.inputs[0])
    z = xyz.outputs[2]
    sky = mix((.46,.54,.67,1),(.20,.32,.57,1),z)
    gradient = calc('MULTIPLY',z,1.52)
    horizon = mix((2.9,2.45,1.87,1),(.30,.68,1.28,1),gradient)
    atmosphere['sky'],atmosphere['haze'] = sky.node,horizon.node
    wind = node('VectorMath',operation='MULTIPLY')
    plug(direction,wind.inputs[0])
    wind.inputs[1].default_value = (2,3,11)
    mist = noise(wind.outputs[0],2.3,7,.56,.23)
    cloud = calc("MULTIPLY",calc("SUBTRACT",mist,.49),3.35)
    horizon = mix(horizon,(2.65,2.32,2.01,1),cloud)
    atmosphere['clouds'] = horizon.node
    bg = tree.nodes.get('Background')
    plug(mix(sky,horizon,node('LightPath').outputs['Is Camera Ray']),bg.inputs[0])
    sun = bpy.data.lights.new("Raking sun","SUN")
    sun.energy, sun.angle, sun.color = 7.25, .012, (1.,.746,.505)
    lamp = bpy.data.objects.new("Sun",sun)
    group('Camera and light').objects.link(lamp)
    lamp.rotation_euler = Vector((.84,.37,.395)).to_track_quat('Z','Y').to_euler()

    lens = bpy.data.cameras.new('Outside at eye level')
    camera = bpy.data.objects.new('Approach',lens)
    group('Camera and light').objects.link(camera)
    scene.camera = camera
    lens.lens = 27
    camera.location = (-3.45,14.65,1.7)
    a,b = .162,.19
    camera.rotation_euler = Vector((sin(a)*cos(b),-cos(a)*cos(b),sin(b))).to_track_quat('-Z','Y').to_euler()


def light(hour):
    """Select a time of day without moving the set or camera."""
    direction, energy, colour, fill, sky, clouds = {
        'morning': ((.84,.37,.395),7.25,(1.,.746,.505),(.46,.54,.67),(.30,.68,1.28,1),(2.65,2.32,2.01,1)),
        'noon': ((.265,.416,.87),8.55,(1.,.957,.879),(.57,.70,.92),(.147,.458,1.04,1),
                 (2.88,2.89,3.07,1)),
        'evening': ((-.927,.316,.185),5.52,(1.,.503,.212),(.31,.367,.57),
                    (.37,.348,.63,1),(1.88,.91,.45,1))
    }[hour]
    sun = bpy.data.objects['Sun']
    sun.rotation_euler = Vector(direction).to_track_quat('Z','Y').to_euler()
    sun.data.color,sun.data.energy = colour,energy
    sun.data.angle = .018 if hour=='evening' else (.012 if hour=='morning' else .0095)
    atmosphere['sky'].inputs[1].default_value = (*fill,1)
    atmosphere['sky'].inputs[2].default_value = ((.20,.32,.57,1) if hour=='morning' else tuple(x*.64 for x in fill)+(1,))
    atmosphere['haze'].inputs[2].default_value = sky
    atmosphere['clouds'].inputs[2].default_value = clouds
    atmosphere['haze'].inputs[1].default_value = (2.9,2.45,1.87,1)
    if hour=='evening':
        atmosphere['haze'].inputs[1].default_value = (2.59,1.15,.47,1)


def close_wall():
    """Keep the eye 1.7 m up, 3 m in front of the nearest right-hand ashlar."""
    camera = scene.camera
    wall = (groups['Wall'].objects.get('Flanking wall') if 'Wall' in groups
            else bpy.data.objects['Wall'])
    vertices = np.empty(3*len(wall.data.vertices),dtype='f')
    wall.data.vertices.foreach_get('co',vertices)
    xyz = vertices.reshape(-1,3).astype(float)
    x,z = -6.19,1.7
    r2 = (xyz[:,0]-x)**2+(xyz[:,2]-z)**2
    near = r2 < 9.
    y = np.max(xyz[near,1]+np.sqrt(9.-r2[near]))
    camera.location = (x,y,z)
    camera.rotation_euler = Vector((.344,-1.,-.048)).to_track_quat('-Z','Y').to_euler()
    distance = np.sqrt(np.min(r2+(xyz[:,1]-y)**2))
    print('Nearest right wall vertex',distance,'m. Camera',tuple(camera.location))
    assert abs(distance-3.) < .0001


def render(path, width=1280, samples=40):
    r, c = scene.render, scene.cycles
    r.engine = 'CYCLES'
    r.use_persistent_data = True
    c.device = 'CPU'
    r.threads_mode, r.threads = 'FIXED',4
    c.samples = samples
    c.use_adaptive_sampling = True
    c.adaptive_min_samples, c.adaptive_threshold = 10,.027
    c.use_denoising = True
    c.denoiser = 'OPENIMAGEDENOISE'
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces = 5,3,2
    c.sample_clamp_indirect = 3
    c.seed = 30
    r.resolution_x,r.resolution_y,r.resolution_percentage = width,round(width*11/16),100
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode = 'RGB'
    r.use_stamp = False
    for prop in dir(r):
        if prop.startswith('use_stamp_'):
            setattr(r,prop,False)
    r.filepath = str(path.resolve())
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.view_settings.exposure = .04
    bpy.ops.render.render(write_still=True)
