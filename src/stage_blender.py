"""Background-only importer and light rig for Blender 4.3+. Run with --factory-startup."""
import json
import sys
from pathlib import Path
from math import log2

import bpy
from mathutils import Vector

root=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root/'src'))
from views import HOURS,VIEWS,HIDE

args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
shot=args[0] if args else 'court_night'
view,hour=shot.split('_')
if view not in VIEWS or hour not in HOURS:
    raise ValueError('Choose a camera and hour from views.py')
if not bpy.app.background or bpy.data.filepath or '--factory-startup' not in sys.argv:
    raise RuntimeError('Run in a new background process with --factory-startup')
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
bpy.ops.import_scene.gltf(filepath=str(root/'House.glb'),merge_vertices=False)
meshes=[o for o in scene.objects if o.type=='MESH']
assert {'Coals','Cut_Roof','Cut_Facade','Cut_Gate','Court','UpperFloor'} <= set(o.name for o in meshes)
assert len([o for o in meshes if o.name.startswith('Seat_')])==36
print('GLB mesh objects',len(meshes),'triangles',sum(len(o.data.polygons) for o in meshes))
if view=='section':
    for name in HIDE:
        o=bpy.data.objects[name]
        o.hide_render=o.hide_viewport=True
if hour!='night':
    # Convert glowing lumps to porous ash without changing neighboring carbon.
    for slot in bpy.data.objects['Coals'].material_slots:
        if slot.material.name=='Ember':
            slot.material=bpy.data.materials['Ash']
if hour in ('0630','0800'):
    import bmesh
    for o in meshes:
        ids={j for j,m in enumerate(o.data.materials) if m.name=='WickLight'}
        if ids:
            bm=bmesh.new()
            bm.from_mesh(o.data)
            bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index in ids],context='FACES')
            bm.to_mesh(o.data)
            bm.free()

def place(name,data,p):
    ob=bpy.data.objects.new(name,data)
    scene.collection.objects.link(ob)
    ob.location=p
    return ob

def light(name,kind,p,color,intensity):
    factor=max(color)
    source=bpy.data.lights.new(name,kind)
    source.color=tuple(x/factor for x in color)
    source.energy=intensity*factor
    return place(name,source,p)

direction,key,fill,sky,oil,heat,glow,exposure=HOURS[hour]
world=bpy.data.worlds.new('Sky')
world.use_nodes=True
scene.world=world
bg=world.node_tree.nodes.get('Background')
bg.inputs['Color'].default_value=(*fill,1)
bg.inputs['Strength'].default_value=.78
if max(key)>0:
    sun=light('Directional','SUN',(0,0,10),key,3.14159)
    sun.rotation_euler=Vector(direction).to_track_quat('Z','Y').to_euler()
    sun.data.angle=.009
if oil>0:
    for item in json.loads((root/'lamps.json').read_text()):
        ob=light(item['part']+'_Point','POINT',item['xyz'],(1,.41,.117),oil*item['power']*34)
        ob.data.shadow_soft_size=.025
if heat>0:
    for i in (-.151,.151):
        for j in (-.12,.12):
            ob=light('LowHeat','POINT',(-.93+i,-.46+j,.251),(1,.216,.049),heat*8.55)
            ob.data.shadow_soft_size=.11
for k,(p,target,lens) in VIEWS.items():
    data=bpy.data.cameras.new(k)
    data.lens=lens
    data.sensor_width=36
    data.sensor_fit='HORIZONTAL'
    data.clip_start=.015
    ob=place('View_'+k,data,p)
    ob.rotation_euler=(Vector(target)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    if k==view:
        scene.camera=ob
scene.render.engine='CYCLES'
scene.cycles.samples=64
scene.cycles.use_denoising=False
scene.render.resolution_x=1920
scene.render.resolution_y=1080
scene.render.resolution_percentage=100
scene.view_settings.exposure=log2(exposure)
out=root/'out'
out.mkdir(exist_ok=True)
scene.render.filepath='//'+shot+'.png'
bpy.ops.wm.save_as_mainfile(filepath=str(out/(shot+'.blend')),compress=True)
