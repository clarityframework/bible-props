"""Build one analytic landscape and its placement file."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from surface import *
from render import Renderer
import glb
import argparse

def build(name,km=6,season='spring',hour=17,seed=4):
    w=World(name,km,season,hour,seed)
    build_ground(w)
    ground(w)
    finish(w)
    w.spots=locations(w)
    return w

def export(w,path):
    path=Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    glb.write(w,path)
    side={'type':w.name,'km':w.km,'season':w.season,'hour':w.hour,'seed':w.seed,
       'axis':'X east, Y north, Z up','unit':'m','to_glTF':'x,z,-y',
       'standing_disk':{'center':w.stage.tolist(),'radius':2.0},
       'eye':w.eye.tolist(),'target':w.focus.tolist(),
       'water_plane':0. if w.region.water else None,
       'well':w.well.tolist(),'houses':w.homes[:,:3].round(5).tolist(),
       'route':w.road.round(5).tolist(),'drainage':w.drain,'planting':w.spots}
    path.with_suffix('.json').write_text(json.dumps(side,allow_nan=False,separators=(',',':'))+'\n')

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--type',choices=list(PLACES),required=True)
    a.add_argument('--km',type=float,default=6.)
    a.add_argument('--season',choices=SEASONS,default='spring')
    a.add_argument('--hour',type=float,default=17.)
    a.add_argument('--seed',type=int,default=4)
    a.add_argument('--preview',action='store_true')
    a.add_argument('output',type=Path)
    opt=a.parse_args()
    if opt.output.suffix.lower()!='.glb':a.error('expected .glb')
    if not 3<=opt.km<=12 or not 6<=opt.hour<=18 or opt.seed<0:
        a.error('km 3..12, daylight hour 6..18, non-negative seed')
    w=build(opt.type,opt.km,opt.season,opt.hour,opt.seed)
    export(w,opt.output)
    if opt.preview:
        Renderer(w).frame(1600,900,4).save(opt.output.with_suffix('.jpg'),quality=94)
    print(opt.output, 'bytes',opt.output.stat().st_size,'standing point',w.stage)
if __name__=='__main__':main()
