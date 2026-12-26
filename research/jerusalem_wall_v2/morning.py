"""Third whole view, outside Jerusalem c. AD 30. Run with the README's bpy venv:
venv/bin/python research/jerusalem_wall_v2/morning.py
"""
import argparse
from pathlib import Path
import time
import bpy
from studio import morning, render, groups, light, close_wall
from masonry import wall_faces, gate
from passage import lane, leaf
from approach import road, grasses, foliage
from scale_figure import stand


def build():
    start = time.monotonic()
    morning()
    for part in (wall_faces, gate, lane, road, grasses, foliage, stand):
        part()
        print(part.__name__,round(time.monotonic()-start,1),'s',flush=True)
    leaf(1,68)
    leaf(-1,56)
    bpy.context.view_layer.update()
    for name,col in groups.items():
        print(name, sum(len(ob.data.vertices) for ob in col.objects if ob.type=='MESH'),
              'vertices',flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--views',nargs='+',choices=('morning','noon','evening','close'),
                        default=['morning','noon','evening','close'])
    views = parser.parse_args().views
    build()
    camera = bpy.context.scene.camera
    place = camera.location.copy()
    angle = camera.rotation_euler.copy()
    for view in views:
        camera.location = place
        camera.rotation_euler = angle
        light('morning' if view=='close' else view)
        if view == 'close':
            close_wall()
        render(Path(__file__).with_name(f'03-{view}.png'))
