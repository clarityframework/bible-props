"""Verify the four sample exports from README in a fresh Blender process."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root/'src'))
from views import VIEWS,HIDE,HOURS
if not bpy.app.background or bpy.data.filepath or '--factory-startup' not in sys.argv:
    raise RuntimeError('Run in a new background process with --factory-startup')
for shot,count in [('court_night',20),('stone_grey',19),('stone_0630',1),('section_0800',1)]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(root/'out'/(shot+'.glb')))
    scene=bpy.context.scene
    lights=[o for o in scene.objects if o.type=='LIGHT']
    assert len(lights)==count,(shot,len(lights))
    c=[o for o in scene.objects if o.type=='CAMERA']
    assert len(c)==1
    view,hour=shot.split('_')
    p,target,lens=VIEWS[view]
    assert (c[0].location-Vector(p)).length<.001
    assert ((c[0].matrix_world.to_quaternion()@Vector([0,0,-1]))-(Vector(target)-Vector(p)).normalized()).length<.0001
    if hour!='grey':
        sun=next(o for o in lights if o.data.type=='SUN')
        assert ((sun.matrix_world.to_quaternion()@Vector([0,0,1]))-Vector(HOURS[hour][0])).length<.0001
    assert all((o not in scene.objects)==(view=='section') for o in HIDE)
    coals=scene.objects['Coals'].data
    assert ('Ember' in coals.materials)==(hour=='night')
    print('verified',shot,len(lights),'lights',len(scene.objects),'objects')
