"""Stage original inputs offline. Run inside the garment source tree for joints."""
from pathlib import Path
from shutil import copyfile
import argparse
import numpy as np

def motion(folder,model,height):
    import actors
    from seventh.players import actor,pose,FRAMES
    actors.GNM_DIR=model
    w=actor('monk',height)
    pts=np.stack([pose(w,'stand',i).p*w.scale for i in range(FRAMES)])
    stem='monk-stand-'+str(height)+('-lowered' if height==185 else '')
    surface=np.concatenate([w.a['parts'][k].reshape(-1,3) for k in ('skin','eye')])
    assert not np.intersect1d(surface,w.a['parts']['tongue']).size
    np.savez_compressed(folder/(stem+'-joints.npz'),names=w.a['manifest']['jointNames'],points=pts,tri=surface)

def collect(data,base,rocks,desert,crowd):
    dest=Path(__file__).resolve().parent/'work'
    src=dest/'sources'
    src.mkdir(exist_ok=True,parents=True)
    tex=dest/'textures'
    tex.mkdir(exist_ok=True)
    for k in ['cross','oasis','white']:
        for name,ext in [('models','.glb'),('lamps','.json')]:
            copyfile(base/name/(k+ext),src/(k+ext))
    for f in (base/'textures').glob('*.jpg'):
        copyfile(f,tex/f.name)
    for f in [rocks/'assets'/'basalt'/'hand.glb',desert/'examples'/'sinai.glb',crowd/'points'/'stand30.npz']:
        copyfile(f,src/f.name)
    for stem in ['monk-stand-168','monk-stand-185-lowered']:
        for tail in ['.npz','-joints.npz','-body.npz']:
            copyfile(data/(stem+tail),src/(stem+tail))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    sub=parser.add_subparsers(dest='task',required=True)
    poses=sub.add_parser('joints')
    poses.add_argument('data',type=Path)
    poses.add_argument('model',type=Path)
    gather=sub.add_parser('collect')
    for arg in ('data','base','rocks','desert','crowd'):
        gather.add_argument(arg,type=Path)
    a=parser.parse_args()
    if a.task=='joints':
        for height in (168,185):motion(a.data,a.model,height)
    else:collect(a.data,a.base,a.rocks,a.desert,a.crowd)
