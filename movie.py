"""One static scene. Save camera-space triangles and three Cycles radiance samples
for the 96-frame visibility pass in src/dolly.cpp. No lighting goes into the GLB.
Uses views/morning.png as the first sample. The eye travels 1.5 m horizontally
from (-3.45,14.65,1.7) towards (0,0,1.7), with the original lens and tilt.

Linux reproduction from the delivery root (one fresh scratch directory):
    python movie.py work
    g++ -std=c++17 -O3 -ffp-contract=off -fopenmp src/dolly.cpp -o work/dolly
    OMP_NUM_THREADS=3 work/dolly work
    cat work/0[0-9][0-9].rgb > work/move.rgb
    ffmpeg -f rawvideo -pixel_format rgb24 -video_size 1280x880 -framerate 24 -i work/move.rgb -an -vf 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p' -c:v libx264 -preset slow -crf 13 -colorspace bt709 -color_trc bt709 -color_primaries bt709 -movflags +faststart -map_metadata -1 work/approach.mp4
    ffmpeg -i work/approach.mp4 -pix_fmt rgb24 -f rawvideo work/decoded.rgb
    python audit.py work

The depth pass uses the detailed meshes at each of the 96 positions. Static
lighting at visible points is interpolated from three Cycles renders with
visibility tests. This avoids independent path-tracing noise across frames.
Small specular changes and surfaces hidden from all samples are approximate.
The video is silent. The scratch frames and depth buffers need about 2 GB.
"""
import argparse
from pathlib import Path
import struct
import numpy as np
import bpy
from PIL import Image
import render

def capture(path):
    scene = render.scene
    graph = bpy.context.evaluated_depsgraph_get()
    camera = scene.camera
    view = camera.matrix_world.inverted()
    shift = np.asarray(view.to_3x3() @ render.TRAVEL)*[1,1,-1]
    with path.open('wb') as out:
        out.write(struct.pack('<4f',*shift,1280*camera.data.lens/camera.data.sensor_width))
        for obj in scene.objects:
            if obj.type!='MESH':
                continue
            mesh = obj.evaluated_get(graph).data
            matrix = np.asarray(view @ obj.matrix_world,'f')
            p = np.empty(3*len(mesh.vertices),'f')
            mesh.vertices.foreach_get('co',p)
            xyz = p.reshape(-1,3)@matrix[:3,:3].T+matrix[:3,3]
            xyz[:,2]*=-1
            tri = np.empty(len(mesh.loop_triangles)*3,'i')
            mesh.loop_triangles.foreach_get('vertices',tri)
            faces = tri.reshape(-1,3)
            # Any discarded ground faces are behind the camera's near field and
            # well below the lower crop throughout this particular move.
            faces = faces[(xyz[faces,2]>2.).all(axis=1)]
            if len(faces):
                out.write(struct.pack('<2I',len(xyz),len(faces)))
                out.write(xyz.astype('<f4').tobytes())
                out.write(faces.astype('<u4').tobytes())
    print('Camera motion in right/up/forward coordinates:',shift,flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('work',type=Path)
    args=parser.parse_args()
    args.work.mkdir(exist_ok=True,parents=True)
    render.build()
    capture(args.work/'geometry.bin')
    for name,t in (('morning',0.),('mid',.5),('end',1.)):
        if not t:
            path = render.ROOT/'views'/'morning.png'
        else:
            path = args.work/(name+'.png')
            render.scene.camera.location = render.START+render.TRAVEL*t
            bpy.context.view_layer.update()
            render.render(path)
        with Image.open(path) as image:
            assert image.size==(1280,880)
            (args.work/(name+'.rgb')).write_bytes(image.convert('RGB').tobytes())
