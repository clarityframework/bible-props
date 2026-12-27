"""Import the four modules and add editable lights, cameras and optional wind."""
import json
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector
import numpy as np

root=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root/'src'))
from views import VIEWS,HOURS

if not bpy.app.background or bpy.data.filepath or '--factory-startup' not in sys.argv:
    raise RuntimeError('Start Blender in a fresh background process with --factory-startup')
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['bed_night']
shot=args[0]
view,hour=shot.split('_')
assert view in VIEWS and hour in HOURS
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
for name in ['Bedroom','Hall','Kitchen','Outside']:
    bpy.ops.import_scene.gltf(filepath=str(root/(name+'.glb')),merge_vertices=False)
meshes=[o for o in scene.objects if o.type=='MESH']
print(len(meshes),'meshes',sum(len(o.data.polygons) for o in meshes),'triangles')
assert {p['part'] for p in json.loads((root/'places.json').read_text())}<=set(o.name for o in meshes)
door=scene.objects['EntryDoor']
assert (door.location-Vector((-.424,-2.606,.006))).length<1.e-5
if view=='door':
    door.rotation_mode='XYZ'
    door.rotation_euler.z=math.radians(86)
def add(name,data,p):
    ob=bpy.data.objects.new(name,data)
    scene.collection.objects.link(ob)
    ob.location=p
    return ob
def source(name,p,color,watts,size,target=None):
    data=bpy.data.lights.new(name,'AREA' if target else 'POINT')
    data.energy=watts
    data.color=color
    l=add(name,data,p)
    if target:
        data.shape='DISK'
        data.size=size
        l.rotation_euler=(Vector(target)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    else:
        data.shadow_soft_size=size
world=bpy.data.worlds.new('Surround')
world.use_nodes=True
scene.world=world
bg=world.node_tree.nodes.get('Background')
bg.inputs['Color'].default_value=(.72,.842,1,1)
bg.inputs['Strength'].default_value=[.102,.002,.765,.116][HOURS.index(hour)]
if hour=='night':
    source('Street',(-7.16,1.26,2.83),(.68,.836,1),412,.113,(-2.85,.476,.581))
elif hour=='0400':
    source('Bounce',(-1.682,1.352,.641),(.469,.741,1),.885,.057)
    source('Edge',(-1.922,1.42,.709),(.486,.751,1),.34,.15)
elif hour=='0510':
    source('Frost light',(3.089,2.25,1.723),(.745,.862,1),47,1.44,(3,.26,.85))
else:
    source('Overhead',(.12,-.826,2.341),(1,.706,.371),61,.137)
for name,strength in [('Pane',1.132 if hour=='0510' else .047),('Screen',4 if hour=='0400' else 0),
                      ('Lamp',3 if hour=='1830' else 0)]:
    mat=bpy.data.materials[name]
    principled=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    principled.inputs['Emission Color'].default_value=(*{'Pane':(.71,.86,1),'Screen':(.48,.73,1),'Lamp':(1,.72,.34)}[name],1)
    principled.inputs['Emission Strength'].default_value=strength
for key,(eye,target,lens) in VIEWS.items():
    cam=bpy.data.cameras.new(key)
    cam.sensor_fit='HORIZONTAL'
    cam.sensor_width=36
    cam.lens=lens
    cam.clip_start=.01
    c=add('Lens_'+key,cam,eye)
    c.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    if key==view:
        scene.camera=c
scene.render.engine='CYCLES'
scene.cycles.samples=64
scene.cycles.use_denoising=False
scene.render.resolution_percentage=100
scene.render.resolution_x=1920
scene.render.resolution_y=1080
scene.render.fps=24
scene.frame_start=1
scene.frame_end=96
if view=='sway':
    # Four spatial modes, periodic weights. Only the branch mesh moves.
    ob=scene.objects['Canopy']
    base=ob.shape_key_add(name='Rest')
    xyz=np.empty(len(base.data)*3,dtype=np.float32)
    base.data.foreach_get('co',xyz)
    p=xyz.reshape(-1,3)
    x,y,z=p.T
    h=np.maximum(.074,z-.24)
    for i in range(4):
        k=ob.shape_key_add(name='Sway'+str(i))
        shift=(.48*z+.51*y) if i<2 else (.8*y+.51*x)
        vec=[0,.043,.006] if i<2 else [.011,.006,.019]
        f=[np.cos,np.sin,np.cos,np.sin][i](shift)*h
        q=p+f[:,None]*vec
        k.data.foreach_set('co',np.float32(q).ravel())
        k.slider_min=-1
        for t in range(97):
            s=t*math.pi/48
            k.value=[math.sin(s),math.cos(s),math.cos(2*s),-math.sin(2*s)][i]
            k.keyframe_insert('value',frame=t+1)
    scene.frame_set(1)
out=root/'out'
out.mkdir(exist_ok=True)
scene.render.filepath='//'+shot
bpy.ops.wm.save_as_mainfile(filepath=str(out/(shot+'.blend')),compress=True)
