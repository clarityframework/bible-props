"""Paired views using a single camera, group and time for each pair."""
from shoot import *
import argparse
BLIND='plain basin pews office supper octagon'.split()
CAMERA={
 'supper':([0,-6.16,2.37],[0,.64,1.597],78),
 'basin':([0,-6.14,2.127],[0,.71,1.767],74),
 'octagon':([0,-6.048,2.418],[0,.97,2.53],88),
 'office':([0,-6.215,2.481],[0,.54,2.571],88),
 'plain':([0,-6.348,2.333],[0,.626,2.124],85),
 'pews':([0,-6.487,2.378],[0,.71,2.456],90),
 'porch':([-.201,-5.387,2.411],[0,.82,2.052],72),
 'pulpit':([-.31,-6.618,3.16],[0,.42,2.096],71),
 'altar':([0,-6.416,2.548],[0,.37,1.782],82),
 'cloister':([-.38,-5.99,3.232],[0,.109,.604],66),
}
DETAILS={'relief':('porch',[-1.09,-2.4,4.103],[0,1.89,3.638],56),
    'light':('altar',[-.62,-3.452,2.288],[3.293,1.59,2.312],57),
    'grave':('cloister',[.643,-1.413,2.189],[0,0,.441],65)}

def picture(k,before,width,aa,empty=False,detail=None):
    view.active=None
    view.ROOT=ROOT/'work'/'reference' if before else ROOT
    view.setshot((k,))
    if empty:
        view.lib.start();view.bank.clear();view.labels.clear()
        view.load(k);view.lib.commit()
        lit=V(load(k)['lamps'],'f')
        view.lib.lamps(len(lit),view.ptr(lit))
    view.lib.gallery(int(k not in OUTDOOR))
    eye,at,fov=CAMERA.get(k,cameras(k)[0]) if not detail else DETAILS[detail][1:]
    if empty and not detail:eye,at,fov=[-.57,-6.07,1.748],[.39,.613,2.464],86
    mode=1 if empty else load(k)['mode']
    view.shots[k]=((k,),eye,at,fov,mode)
    arr=view.picture(k,w=width,aa=aa,ao=7 if aa>1 else 3)
    return Image.fromarray(arr)

def render(dest,keys,width,aa,only):
    dest.mkdir(exist_ok=True,parents=True)
    for k in keys or CATALOG:
        for before in ([False] if only else [True,False]):
            im=picture(k,before,width,aa)
            im.save(dest/(k+('-a' if before else '-b')+'.jpg'),quality=93,subsampling=0)
        if k in BLIND:
            im=picture(k,False,width,aa,True)
            im.save(dest/(chr(65+BLIND.index(k))+'.jpg'),quality=94,subsampling=0)
        for label,(name,*_) in DETAILS.items():
            if name==k:picture(k,False,width,aa,True,label).save(dest/(label+'.jpg'),quality=94,subsampling=0)
        print(k,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('keys',nargs='*')
    p.add_argument('--width',type=int,default=1440)
    p.add_argument('--aa',type=int,default=3)
    p.add_argument('--only',action='store_true')
    p.add_argument('--folder',type=Path,default=Path('work/stills'))
    args=p.parse_args()
    render(args.folder,args.keys,args.width,args.aa,args.only)
