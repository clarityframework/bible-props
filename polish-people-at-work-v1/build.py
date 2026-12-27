"""Render the assembled GLB in fixed views with local CPU lighting."""
from layout import *
from view import lib,ptr,bank,load
from math import atan,degrees
from time import perf_counter
from PIL import Image
import csv,argparse,sys

def enter(key,j=0):
    f=json.loads((ROOT/(key+".json")).read_text())
    settings=f['light']
    lib.start()
    bank.clear()
    load(key,pose=breeze(j),flicker=pulse(j))
    lib.gallery(1)
    lib.commit()
    lamps=np.array(settings['lamps'],'f')
    lib.lamps(len(lamps),ptr(lamps))
    return f

def render(key,config,w=1280,aa=2,quality=12,j=0):
    info=config['camera']
    k=SHOTS[key][3]
    c=np.array([*info['eye'],*info['look'],degrees(2*atan(18/info['lens']))],'f')
    h=w*9//16
    lib.prepare(w,h,quality,aa,int(k==3),ptr(c))
    f=config['light']
    sun=np.array(f['solar'])
    if key=='knead':sun*=1+.039*breeze(j)
    data=np.array([*f['sun'],*sun,*f['ambient'],*f['zenith'],*f['horizon'],f['exposure'],f['haze'],k,(0 if key=="stitch" else .214*pulse(j)),11,.017],"f")
    out=np.empty((h,w,3),'B')
    lib.render(ptr(data),2 if aa<=1 else 4,ptr(out))
    return out

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument('task',choices=['draft','draw','film'])
    ap.add_argument('scenes',nargs='*')
    ap.add_argument('--pass-number',type=int,default=3)
    args=ap.parse_args()
    out=ROOT/'work'/('draft' if args.task=='draft' else 'pass'+str(args.pass_number))
    out.mkdir(exist_ok=True,parents=True)
    rows=[]
    for key in args.scenes or KEYS:
        assert key in KEYS
        if args.task=="film":
            assert key!="stitch" and len(args.scenes)==1
            for j in range(120):
                spec=enter(key,j)
                sys.stdout.buffer.write(render(key,spec,640,1,5,j).tobytes())
            continue
        t=perf_counter()
        setup=enter(key)
        t1=perf_counter()
        result=render(key,setup,*((640,1,4) if args.task=="draft" else (1280,3,14)))
        t2=perf_counter()
        Image.fromarray(result).save(out/(key+".jpg"),quality=95,subsampling=0)
        rows.append([key,sum(len(a) for a in bank if a.ndim==2 and a.shape[1]==3),round(t1-t,4),round(t2-t1,4)])
        print(rows[-1],flush=True)
        assert t1-t<60
    if args.task=='draw' and not args.scenes:
        with (out/'timings.csv').open('w') as f:
            w=csv.writer(f,lineterminator="\n")
            w.writerow('view triangles setup_s render_s'.split())
            w.writerows(rows)
