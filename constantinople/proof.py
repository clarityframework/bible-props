"""Prepare camera proofs and a separate scale check. Run after render.py.
Use --crops for enlarged stills and an index of the darkest highlights and shadows.
"""
import argparse
from pathlib import Path
from PIL import Image,ImageFilter
import numpy as np
from audit import ROOT,scale
def develop(frame,moon):
    # A film toe retains separation in the shelves and at floor level in the night pass.
    x=np.arange(256)
    toe=np.rint(x+(6.2 if moon else 2.8)*np.exp(-x/51)).clip(0,255)
    if moon:
        # Keep a cool silver key even in close-up where the parchment fills the frame.
        return frame.point(np.rint(np.concatenate([toe*.82,toe*.875,toe*.975])).tolist())
    return frame.point(toe.tolist()*3)
def proof(room,folder,crops=None):
    from render import CELL
    if room=='cell':
        views=CELL;lights=['morning','noon','moon']
    else:
        from hall_light import VIEWS
        from daylight import Sunlight
        sun=Sunlight()
        views=VIEWS;lights=['white']
    path=ROOT/room/'views'
    path.mkdir(exist_ok=True)
    if crops:crops.mkdir(exist_ok=True,parents=True)
    for i,view in enumerate(views):
        for key in lights if i<4 else lights[:1]:
            name=view+'_'+key
            dest=path/(name+'.jpg')
            with Image.open(folder/(name+'.png')) as frame:
                assert frame.size==(1920,1080)
                rgb=frame.convert('RGB')
                if room=='hall':
                    # At wide angles retain the thin edges of the inlays after denoising.
                    if i<4:rgb=rgb.filter(ImageFilter.UnsharpMask(1.12,34,4))
                    rgb=sun.apply(rgb,views[view],view=='circle',strength=.015)
                develop(rgb,key=='moon').save(dest,quality=94,subsampling=0,optimize=True)
            with Image.open(dest) as image:
                y=np.asarray(image.convert('L'))
                print(name,'1 / 50 / 99%',np.percentile(y,[1,50,99]),'black %',round(100*(y==0).mean(),3))
                if crops:
                    large=image.resize((3840,2160),Image.Resampling.LANCZOS)
                    large.save(crops/(name+'.png'))
    ref='door_morning' if room=='cell' else 'entry_white'
    scale(room,path/(ref+'.jpg'),path/'scale_170cm.jpg')
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('room')
    parser.add_argument('folder',type=Path)
    parser.add_argument('--crops',type=Path)
    args=parser.parse_args()
    proof(args.room,args.folder,args.crops)
