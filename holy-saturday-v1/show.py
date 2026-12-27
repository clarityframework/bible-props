"""Field of view is horizontal on a 36 mm gate."""
from places import *
from view import pack,draw
from pathlib import Path
import argparse
def isolated():
    s=Place("plinth",16)
    s.B([0,0,-.071],1.46,1.46,.142,"basalt",.008)
    light(s,V([0,0,0]),-.11)
    return s

SET='shops-evening shops-blue stall-blue meal-start meal-late latch-start lamp-late single-late garden-day garden-blue stamp-start mix-start mix-late mortar-start garden-start ridge-morning ridge-day ridge-evening ridge-blue'.split()
VIEWS={
 'single':('isolated',[-.068,-.252,.124],[.014,0,.029],37,.001),
 'shops':('lane',LANE+[-.19,-9.67,.571],LANE+[-.14,4.,1.831],67,.005),
 'stall':('lane',LANE+[-.37,-5.48,1.061],LANE+[1.81,-.978,1.083],84,.004),
 'ridge':('hill',[612,-497,131],[-66,-72,35],51,.000227),
 'meal':('room',[-1.724,-2.071,1.279],[.023,-.271,.602],88,.001),
 'latch':('room',[.58,-.136,1.216],[.008,2.3,1.097],53,.001),
 'lamp':('room',[-.842,-1.174,.532],[-.693,-.979,.461],43,.001),
 'mix':('herbs_board',[.63,-1.35,1.621],[-.054,.089,.922],61,.001),
 'mortar':('herbs_board',[-.589,-.649,1.306],[-.114,.017,.936],68,.001),
 'garden':('tomb',[4.81,-2.965,1.373],[.576,.633,.875],57,.001),
 'stamp':('tomb',[.71,-.148,.707],[.31,.024,.634],43,.001),
}
def render(folder,keys,w,aa):
    folder.mkdir(exist_ok=True,parents=True)
    cache={}
    for arg in keys:
        label,hour=arg.split('-')
        key,eye,look,fov,density=VIEWS[label]
        if key not in cache:
            s=globals()[key]()
            cache[key]=(s,pack(s))
        s,geo=cache[key]
        count=None
        if key=='lane' and hour=='evening':
            # Halfway through closing, while most of the lamps are still dark.
            s=lane()
            for part in s.parts:
                if part.node in ('Shutter-2-EN','Shutter-1-WS','Shutter-3-WN'):
                    origin=s.pivots[part.node]
                    R=rz(.894 if part.node.endswith('WN') else -.93)
                    part.p[:]=(part.p-origin)@R.T+origin
                    part.n[:]=part.n@R.T
            geo=pack(s)
            count=5
        image,seconds=draw(geo,(V(eye),V(look),fov,density),hour,w,aa,5 if aa>1 else 2,s.lights,count)
        path=folder/(arg+'.jpg')
        for q in range(96,76,-2):
            image.save(path,quality=q,subsampling=0)
            if path.stat().st_size<1000000:break
        assert path.stat().st_size<1000000
        print(arg,round(seconds,2),flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('keys',nargs='*')
    parser.add_argument('--width',type=int,default=1920)
    parser.add_argument('--aa',type=int,default=2)
    parser.add_argument('--folder',type=Path,default=Path('stills'))
    a=parser.parse_args()
    render(a.folder,a.keys or SET,a.width,a.aa)
