"""Render the exact portable model in Cycles. Pose in metres, lens in mm."""
from pathlib import Path
import argparse,time,sys,os
from math import pi
import bpy
from mathutils import Vector
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'src'))
from studio import morning, scene, atmosphere, network, group
SUN={'morning':((-.53,1,.50),6.20,(1,.71,.437),(.47,.59,.78),.009,1.45),
     'noon':((-.065,1,1.14),7.42,(1,.943,.816),(.64,.78,1),.009,1.08),
     'moon':((-.36,1,.735),.66,(.39,.615,1),(.033,.058,.11),.012,3.86)}
CELL={'shoulder':((.20,-.43,1.43),(-.20,1.02,1.028),27),
      'side':((1.61,.16,1.16),(-.29,.82,.842),30),
      'page':((.11,.408,1.245),(-.060,.775,.79),34),
      'door':((.55,-2.28,1.61),(-.115,.756,.972),20.4),
      'grain':((.326,.50,1.045),(.125,.766,.766),56),
      'folio':((-.21,.637,1.07),(-.17,.822,.796),77),
      'lamp':((-.494,.704,.940),(-.529,1.004,.775),65),
      'sill':((.781,.622,1.55),(.586,1.528,1.54),47),
      'wood':((-.522,-.26,1.47),(-1.59,.32,1.139),42)}
def area(name,p,target,w,h,power,col):
    light=bpy.data.lights.new(name,'AREA')
    light.shape='RECTANGLE'
    light.size=w;light.size_y=h
    lamp=bpy.data.objects.new(name,light)
    group('Camera and light').objects.link(lamp)
    lamp.location=p
    lamp.rotation_euler=(Vector(target)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    light.energy=power;light.color=col
    return lamp
def prepare(room):
    morning()
    g=ROOT/room/(room.title()+'.glb')
    assert 'FINISHED' in bpy.ops.import_scene.gltf(filepath=str(g))
    scene.camera.data.clip_start=.008
    scene.camera.data.clip_end=160
    # Backing beyond the entry blocks light from the open corridor.
    if room=='cell':
        bpy.ops.mesh.primitive_cube_add(location=(.4,-2.61,1))
        bpy.context.object.scale=(3,.075,2.1)
        area('Reveal',(-.377,1.528,1.505),(-.377,.09,1.12),.866,1.035,4,(.67,.82,1))
        area('Plaster return',(.62,-1.61,1.88),(0,1.5,.72),2.7,1.8,1,(1,.93,.81))
        area('Floor return',(.189,-.23,.075),(.189,-.23,2.3),2.84,2.42,3,(1,.78,.6))
    else:
        from hall_light import install
        install()
def hour(key):
    if key=='white':
        from hall_light import illuminate
        illuminate()
        return
    v,energy,rgb,sky,angle,ev=SUN[key]
    sun=bpy.data.objects['Sun']
    sun.rotation_euler=Vector(v).to_track_quat('Z','Y').to_euler()
    sun.data.energy=energy;sun.data.color=rgb;sun.data.angle=angle
    atmosphere['sky'].inputs[1].default_value=(*sky,1.)
    atmosphere['sky'].inputs[2].default_value=(*(x*.68 for x in sky),1.)
    atmosphere['haze'].inputs[1].default_value=(*(x*3.95 for x in sky),1.)
    atmosphere['haze'].inputs[2].default_value=(*sky,1.)
    atmosphere['clouds'].inputs[2].default_value=(*(x*3.48 for x in sky),1.)
    a=bpy.data.objects['Reveal'].data
    a.energy={'morning':5.2,'noon':6.7,'moon':.36}[key]
    a.color=sky if key!='moon' else rgb
    b=bpy.data.objects['Floor return'].data
    b.energy={'morning':5.7,'noon':5.11,'moon':.45}[key]
    b.color=(1,.768,.554) if key!='moon' else (.42,.633,1.)
    wall=bpy.data.objects['Plaster return'].data
    wall.color=(.38,.61,1) if key=='moon' else (1,.887,.761)
    wall.energy={'morning':4.4,'noon':5.2,'moon':.39}[key]
    scene.view_settings.exposure=ev

def configure(width,samples,bounces):
    r,c=scene.render,scene.cycles
    r.engine='CYCLES'
    r.use_persistent_data=True
    r.threads_mode,r.threads='FIXED',4
    c.device='CPU';c.samples=samples
    c.seed=30
    c.use_adaptive_sampling=samples>8
    c.adaptive_min_samples=5;c.adaptive_threshold=.041
    c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE'
    c.max_bounces=bounces;c.diffuse_bounces=bounces;c.glossy_bounces=1
    c.sample_clamp_indirect=1.5
    r.resolution_x,r.resolution_y,r.resolution_percentage=width,round(width*9/16),100
    r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB'
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    r.use_stamp=False
def pose(view):
    eye,aim,lens=view
    cam=scene.camera
    cam.location=eye
    cam.rotation_euler=(Vector(aim)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens
    bpy.context.view_layer.update()
def shot(filename):
    t=time.perf_counter()
    scene.render.filepath=str(filename.resolve())
    bpy.ops.render.render(write_still=True)
    print('Measured',filename.name,round(time.perf_counter()-t,2),flush=True)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('room',choices=['cell','hall'])
    parser.add_argument('--width',type=int,default=1920)
    parser.add_argument('--samples',type=int,default=4)
    parser.add_argument('--bounces',type=int,default=1)
    parser.add_argument('--out',type=Path,default=ROOT/'output')
    parser.add_argument('--save',type=Path,help='Write an editable .blend with the first requested view set up and exit')
    parser.add_argument('--shots',nargs='+')
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    prepare(args.room)
    configure(args.width,args.samples,args.bounces)
    if args.room=='cell':views=CELL;keys=SUN
    else:
        from hall_light import VIEWS
        views=VIEWS;keys=['white']
    jobs=args.shots or [v+'_'+light for light in keys for v in list(views)[:4]]+[v+'_'+next(iter(keys)) for v in list(views)[4:]]
    for job in jobs:
        v,light=job.split('_')
        hour(light)
        pose(views[v])
        if args.save:
            bpy.ops.file.pack_all()
            bpy.ops.wm.save_as_mainfile(filepath=str(args.save.resolve()),compress=True)
            break
        shot(args.out/(job+'.png'))
