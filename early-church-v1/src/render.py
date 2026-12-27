"""CPU preview from the portable mesh with local oil lights."""
import time
import ctypes as ct
import argparse
import json
import numpy as np
from PIL import Image
from pathlib import Path
from mesh import ROOT, V, unit
from views import SHOTS, HOURS
from readback import decode

def ptr(a):
    return ct.c_void_p(a.ctypes.data)

class Stage:
    def __init__(self,loc,solo=False):
        lights=json.loads((ROOT/"models"/(loc+".json")).read_text())["lamps"]
        if solo:lights=[lights[-1]]
        self.lib=ct.CDLL(str(ROOT/'src/light.so'))
        self.nodes,self.mats,self.textures=decode(ROOT/"models"/(loc+".glb"))
        self.lib.reset()
        for a in self.textures:
            self.lib.texture(len(a),ptr(a))
        self.materials=np.array(list(self.mats.values()),dtype='i,i,i,f,f')
        self.lights=np.float32([[*l['xyz'],l['power']] for l in lights])
        v,f=[],[]
        offset=0
        for part,m in self.nodes.items():
            for mat,(verts,faces) in m.items():
                if solo and mat=="WickLight":
                    mask=abs(verts[faces[:,0],1]-lights[0]["xyz"][1])<.15
                    faces=faces[mask]
                v.append(verts)
                f.append(np.c_[faces+offset,np.full(len(faces),list(self.mats).index(mat),'i')])
                offset+=len(verts)
        self.v,self.f=np.ascontiguousarray(np.vstack(v),'f'),np.ascontiguousarray(np.vstack(f),'i')
        self.lib.setup(len(self.v),ptr(self.v),len(self.f),ptr(self.f),ptr(self.materials),len(self.lights),ptr(self.lights))

    def render(self,job,width,samples,ao):
        place,eye,target,lens,hour=SHOTS[job]
        d=unit(V(target)-eye)
        right=unit(np.cross(d,[0,0,1]))
        up=np.cross(right,d)
        l=HOURS[hour]
        params=np.float32(np.concatenate([eye,d*(lens/36),right,up,*l[:4],l[4:]]))
        pixels=np.empty((round(width*9/16),width,3),'f')
        self.lib.render(width,len(pixels),ptr(params),samples,ao,ptr(pixels))
        assert np.isfinite(pixels).all()
        return grade(pixels)

def grade(rgb):
    # Film-like shoulder, preserving texture in firelit stone.
    x=np.maximum(rgb,0)
    c=x*(2.51*x+.036)/(x*(2.43*x+.59)+.14)
    c=np.where(c<.0031308,c*12.92,1.055*c**(1/2.4)-.055)
    return Image.fromarray(np.uint8(np.clip(c*255+.5,0,255)))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--width',type=int,default=1600)
    parser.add_argument('--samples',type=int,default=4)
    parser.add_argument('--ao',type=int,default=6)
    parser.add_argument('--out',type=Path,default=ROOT/'out')
    parser.add_argument('jobs',nargs='*')
    a=parser.parse_args()
    a.out.mkdir(parents=True,exist_ok=True)
    stage=None
    last=None
    for job in a.jobs or SHOTS:
        loc=SHOTS[job][0]
        if last!=(loc,job=='l1'):
            stage=Stage(loc,job=='l1')
            last=(loc,job=='l1')
        t=time.perf_counter()
        im=stage.render(job,a.width,a.samples,a.ao)
        im.save(a.out/(job+'.jpg'),quality=89 if loc not in ('Civic','Cell') else 93,subsampling=0)
        y=np.asarray(im.convert('L'))
        print(job,round(time.perf_counter()-t,2),'s p10/50/90',np.percentile(y,[10,50,90]),'under16',round(np.mean(y<16),4),flush=True)
