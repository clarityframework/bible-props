"""Make an optional packed Blender scene with the nine named cameras for each room."""
from pathlib import Path
import argparse
import bpy
import render


def prepare_cameras(room):
    if room=='cell':
        views=render.CELL
        order=list(views)
    else:
        from hall_light import VIEWS as views
        order=['entry','dome','circle','imperial']+list(views)[4:]
    rig=render.group('Camera and light')
    cameras=render.group('Cameras')
    base=render.scene
    first=base.camera
    rig.objects.unlink(first)
    for idx,name in enumerate(order,1):
        obj=first if idx==1 else first.copy()
        if idx>1:obj.data=first.data.copy()
        obj.name=obj.data.name=f'{idx:02}  {name}'
        obj.data.display_size=.11
        cameras.objects.link(obj)
        base.camera=obj
        render.pose(views[name])
    base.camera=first
    for obj in base.objects:obj.select_set(False)
    bpy.context.view_layer.objects.active=first
    first.select_set(True)
    rig.name='Light'
    return rig


def save(room,output):
    render.prepare(room)
    render.configure(1920,4,1)
    rig=prepare_cameras(room)
    base=render.scene
    base.render.fps=24
    base.render.filepath='//frames/'
    if room=='cell':
        # Keep the room, movable props and all cameras linked across the three scenes.
        for i,key in [(2,'noon'),(3,'moon')]:
            render.hour(key)
            other=base.copy()
            other.use_fake_user=True
            other.name=f'{i:02}  {key}'
            other.world=base.world.copy()
            other.world.name=key
            for group in list(other.collection.children):
                other.collection.children.unlink(group)
            for group in base.collection.children:
                if group!=rig:other.collection.children.link(group)
            local=bpy.data.collections.new('Light  '+key)
            other.collection.children.link(local)
            for source in rig.objects:
                obj=source.copy()
                obj.data=source.data.copy()
                obj.name=source.name+'  '+key
                local.objects.link(obj)
        preset='morning'
    else:preset='white'
    render.hour(preset)
    base.name='01  '+preset
    base.world.name=preset
    rig.name='Light  '+preset
    # No timeline markers or automatic cuts. The user controls the animation.
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type!='VIEW_3D':continue
            space=area.spaces.active
            space.region_3d.view_perspective='CAMERA'
            space.overlay.show_overlays=False
            space.shading.color_type='TEXTURE'
            space.clip_start=.008
    for scene in bpy.data.scenes:
        assert len([o for o in scene.objects if o.type=='CAMERA'])==9
        assert sum(o.type=='LIGHT' for o in scene.objects)==len(rig.objects)
        assert set(o for o in scene.objects if o.type=='MESH')==set(o for o in base.objects if o.type=='MESH')
        print(scene.name,scene.view_settings.exposure,scene.camera.name,flush=True)
    bpy.ops.file.pack_all()
    output.parent.mkdir(exist_ok=True,parents=True)
    assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(output.resolve()),compress=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('room',choices=['cell','hall'])
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    save(args.room,args.output)
