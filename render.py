"""Generate stills from the full-resolution model, or use --glb Jerusalem.glb.
Metres, Z up, outside +Y. Camera and target are world coordinates. The sun
vector points towards the source. The fourth value is irradiance in W/m².

Examples:
  python render.py --output test --views morning --eye -3.45 14.65 1.7 --target -1 0 4.6 --lens 27 --sun .84 .37 .395 7.25 --rgb 1 .746 .505
  python render.py --output test --views evening --open 0.5 --width 640 --samples 8
  python render.py --output portable --glb Jerusalem.glb --views morning closed
All dimensions except those credited to the supplied order are our own.
"""
from pathlib import Path
import argparse
import sys
import time
from math import radians, sin, cos
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT/'src'))
from studio import morning, light, close_wall, render, scene, groups, group
from masonry import wall_faces, gate
from passage import lane, leaf
from approach import road, grasses, foliage

START = Vector((-3.45,14.65,1.7))
TRAVEL = Vector((3.45,-14.65,0)).normalized()*1.5
HINGES = {'Door_L':(1,68,'East door'), 'Door_R':(-1,56,'West door')}


def build(portable=None):
    morning()
    if portable is not None:
        result = bpy.ops.import_scene.gltf(filepath=str(portable.resolve()))
        if 'FINISHED' not in result:
            raise RuntimeError("Cannot load "+str(portable))
        for name in HINGES:
            bpy.data.objects[name].rotation_mode = 'XYZ'
        return
    wall_faces()
    gate()
    lane()
    road()
    grasses()
    foliage()
    for name,(side,angle,col) in HINGES.items():
        leaf(side,angle)
        pivot = bpy.data.objects.new(name,None)
        group(col).objects.link(pivot)
        pivot.location = (side*1.947,-.555,0.)
        pivot.rotation_euler.z = radians(angle*side)
        pivot.empty_display_size = .23
        bpy.context.view_layer.update()
        for ob in groups[col].objects:
            if ob != pivot:
                ob.parent = pivot
                ob.matrix_parent_inverse = pivot.matrix_world.inverted()
    bpy.context.view_layer.update()


def doors(fraction):
    for name,(side,angle,_) in HINGES.items():
        bpy.data.objects[name].rotation_euler.z = radians(angle*side*fraction)
    bpy.context.view_layer.update()


def configure(view,args):
    light(view if view in ('evening','noon') else 'morning')
    doors(args.open if args.open is not None else float(view!='closed'))
    camera = scene.camera
    t = {'end':1.,'mid':.5}.get(view,0.)
    camera.location = START+TRAVEL*t
    camera.rotation_euler = Vector((sin(.162)*cos(.19),-cos(.162)*cos(.19),sin(.19))).to_track_quat('-Z','Y').to_euler()
    if view=='close':
        close_wall()
    if args.eye:
        camera.location = args.eye
    if args.target:
        camera.rotation_euler = (Vector(args.target)-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.lens = args.lens
    sun = bpy.data.objects['Sun']
    if args.sun:
        sun.rotation_euler = Vector(args.sun[:3]).normalized().to_track_quat('Z','Y').to_euler()
        sun.data.energy = args.sun[3]
    if args.rgb:
        sun.data.color = args.rgb
    bpy.context.view_layer.update()


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--views',nargs='+',choices=('morning','evening','noon','closed','close','mid','end'),
                        default=['morning','evening','noon','close','closed'])
    parser.add_argument('--glb',type=Path,help='Render a standalone GLB instead of generating the dense source')
    parser.add_argument('--eye',type=float,nargs=3,metavar=('X','Y','Z'))
    parser.add_argument('--target',type=float,nargs=3,metavar=('X','Y','Z'))
    parser.add_argument('--lens',type=float,default=27.,help='Focal length in mm')
    parser.add_argument('--sun',type=float,nargs=4,metavar=('X','Y','Z','POWER'),help='Direction toward the sun and irradiance')
    parser.add_argument('--rgb',type=float,nargs=3,help='Linear sun colour')
    parser.add_argument('--open',type=float,help='0 = shut, 1 = original opening angles')
    parser.add_argument('--width',type=int,default=1280)
    parser.add_argument('--samples',type=int,default=40)
    parser.add_argument('--output',type=Path,default=ROOT/'views')
    argv = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
    args = parser.parse_args(argv)
    if args.open is not None and not 0<=args.open<=1:
        parser.error('--open must be in [0,1]')
    return args


if __name__ == '__main__':
    args = arguments()
    args.output.mkdir(exist_ok=True,parents=True)
    begin = time.perf_counter()
    build(args.glb)
    print('Build seconds',round(time.perf_counter()-begin,2),flush=True)
    for view in args.views:
        start = time.perf_counter()
        configure(view,args)
        filename = args.output/(view+'.png')
        print('Rendering',view,tuple(scene.camera.location),flush=True)
        render(filename,args.width,args.samples)
        print(view,'seconds',round(time.perf_counter()-start,2),flush=True)
