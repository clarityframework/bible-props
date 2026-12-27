"""Render the measured before / after views from the GLB readers."""
from view import *
import view
import argparse
# asset, eye (m), target, horizontal degrees, light, frame (-1 for design
# coordinates), ocean, deploy boarding ramp.
SHOTS={
'1a':('trader',[6,-15,3.6],[0,-1.7,1.6],61,1,15,1,0),
'1b':('grain',[-2,-26.8,6.1],[-.9,-4.3,2.1],63,1,25,1,0),
'2':('box',[104,-124,20],[9,0,3.9],52,1,19,1,1),
'3a':('box',[22.8,-1.27,-3.27],[53,-1.43,-3.53],82,1,-1,0,0),
'3b':('box',[-23.4,1.2,1.23],[-53,1.32,1.09],81,1,-1,0,0),
'3c':('box',[38,-1.25,5.73],[59,-1.15,5.49],84,1,-1,0,0),
'4a':('quay',[5,-29,8],[0,6.1,4.6],74,1,-1,1,0),
'4b':('quay',[-5.14,1.62,3.009],[-2.4,4.31,2.36],74,1,-1,0,0),
'5':('grain',[-9.1,-2.92,4.4],[-7.43,-.4,1.82],66,1,-1,0,0),
'6':('box',[4.32,-15.06,3.22],[1.69,-11.03,2.92],58,1,-1,0,0),
'7':('grain',[47,-50.3,8],[0,0,11.43],54,2,63,1,0),
'8':('box',[1,-155,17],[0,0,3.96],54,1,2,1,1),
'9':('box',[105,-5.12,8],[45,0,3.78],47,1,0,1,0),
'10':('box',[-153,-206,21],[-6,0,4],41,1,16,1,1),
'11':('grain',[6.912,2.809,3.44],[-5,.7,2.75],79,1,-1,1,0),
'12':('trader',[3.5712,0,2.42],[-5,.3,1.45],81,1,-1,1,0),
'13':('quay',[3.33,2.94,3.009],[1.36,7.1,3.145],79,1,-1,0,0),
'14':('box',[31.7,-33.4,7.75],[18.53,-11.08,3.46],51,1,0,1,1)}
def mounts(old):
    view.reader.cache_clear()
    view.ROOT=ROOT/'work'/'reference' if old else ROOT
def assemble(label,old=False):
    key,eye,target,fov,mode,frame,sea,ramp=SHOTS[label]
    mounts(old)
    lib.start();bank.clear()
    load(key,max(0,frame),mode,landing=ramp and not old,rest=frame<0)
    if sea:lib.ocean_grid(mode,16 if key=='quay' else FLEET[key].length,max(0,frame)/24.,168)
    lib.commit()
    return eye,target,fov,mode,frame
def image(label,old=False,w=1920,aa=3):
    eye,target,fov,mode,frame=assemble(label,old)
    ambient=L[mode][2]
    if label.startswith("3"):
        L[mode][2]=[.924,.728,.505]
    try:return Image.fromarray(paint(eye,target,fov,mode,max(0,frame),w,aa,6 if aa>1 else 2))
    finally:L[mode][2]=ambient
def outputs(labels,folder,w,aa):
    folder.mkdir(exist_ok=True,parents=True)
    for name in labels:
        choices=[True,False] if int(name.rstrip('abc'))<=6 else [False]
        for old in choices:
            im=image(name,old,w,aa)
            path=folder/(name+('-a' if old else '-b')+'.jpg')
            for q in (94,92,90,88,84,81):
                im.save(path,quality=q,subsampling=0)
                if path.stat().st_size<1000000:break
            if path.stat().st_size>=1000000:raise ValueError('image size')
            print(path.name,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('labels',nargs='*')
    p.add_argument('--folder',default='work/stills',type=Path)
    p.add_argument('--width',type=int,default=1920)
    p.add_argument('--aa',type=int,default=3)
    a=p.parse_args()
    outputs(a.labels or SHOTS,a.folder,a.width,a.aa)

def silhouettes(folder=ROOT/'work'/'stills'):
    mounts(False)
    folder.mkdir(parents=True,exist_ok=True)
    for label,key in zip('ABC',('grain','box','trader')):
        scene(key,1,42)
        eye,target,fov=camera(key,False)
        eye,target,fov=angle_view(key,-52,target[2],np.linalg.norm(eye-target),46,6)
        im=Image.fromarray(paint(eye,target,fov,1,42,1920,3,6))
        im.save(folder/(label+'.jpg'),subsampling=0,quality=92)
