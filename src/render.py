"""Ray-trace the four exported files with one shared lighting rig."""
import time
import ctypes as ct
import argparse
import numpy as np
from PIL import Image
from pathlib import Path
from mesh import ROOT,unit,V,spin,HINGE,parts,lathe,collect,tangents,rng
from views import VIEWS,HOURS,SHOTS
from readback import decode

def ptr(a):
    return ct.c_void_p(a.ctypes.data)

def reference():
    # Height reference built solely for the scale views.
    parts.clear()
    rng.bit_generator.state=np.random.default_rng(118).bit_generator.state
    dark=(.222,.296,.333)
    p=[(.149,0),(.153,.113),(.12,.371),(.168,.711),(.168,.912),(.147,1.036),
       (.201,1.296),(.218,1.358),(.148,1.412),(.062,1.45),(.057,1.477),
       (.095,1.528),(.099,1.601),(.082,1.653),(.034,1.697),(.001,1.7)]
    lathe('Measure','Cotton',(0,0,0),p,dark,36,stretch=(1,.79))
    for s in [-1,1]:
        lathe('Measure','Cotton',(s*.216,0,.759),[(.012,0),(.051,.035),(.058,.314),(.071,.559),(.014,.604)],dark,18)
    p,n,uv,rgb,f=collect(parts['Measure']['Cotton'])
    return np.float32(np.c_[p,n,tangents(p,n,uv,f),uv,rgb]),np.int32(f)

class Stage:
    def __init__(self):
        self.lib=ct.CDLL(str(ROOT/'src/light.so'))
        self.nodes,self.mats,self.textures=decode()
        self.lib.reset_textures()
        for a in self.textures:
            self.lib.texture(len(a),ptr(a))
        self.materials=np.array(list(self.mats.values()),dtype='i,i,i,f,f')
        self.mode=None

    def load(self,view):
        mode=view if view.endswith('scale') or view=='door' else 'normal'
        if mode==self.mode:
            return
        self.mode=mode
        all_nodes=dict(self.nodes)
        if view.endswith('scale'):
            p,idx=reference()
            p[:,:3]+={'bedscale':(-1.675,.601,0),'doorscale':(.041,-2.183,.022),
                       'sinkscale':(3.602,1.264,0)}[view]
            all_nodes['Measure']={'Cotton':(p,idx)}
        v,f=[],[]
        offset=nt=0
        for part in sorted(all_nodes,key=lambda k:k=='Canopy'):
            if part=='Canopy':
                end=nt
                vertex=offset
            for mat,(verts,faces) in all_nodes[part].items():
                if part=='EntryDoor' and mode=='door':
                    verts=verts.copy()
                    m=spin(np.radians(86))
                    verts[:,:3]=(verts[:,:3]-HINGE)@m.T+HINGE
                    verts[:,3:6]=verts[:,3:6]@m.T
                    verts[:,6:9]=verts[:,6:9]@m.T
                v.append(verts)
                f.append(np.c_[faces+offset,np.full(len(faces),list(self.mats).index(mat),'i')])
                offset+=len(verts)
                nt+=len(faces)
        self.v,self.f=np.ascontiguousarray(np.vstack(v),'f'),np.ascontiguousarray(np.vstack(f),'i')
        self.lib.setup(len(self.v),ptr(self.v),len(self.f),ptr(self.f),ptr(self.materials),end,vertex)

    def render(self,job,width=1920,samples=5,ao=8,bake=False):
        view,hour=job.split('_')
        self.load(view)
        eye,target,lens=VIEWS[view]
        d=unit(V(target)-eye)
        right=unit(np.cross(d,[0,0,1]))
        up=np.cross(right,d)
        params=np.float32(np.concatenate([eye,d*(lens/36),right,up]))
        pixels=np.empty((round(width*9/16),width,3),'f')
        self.lib.render(width,len(pixels),ptr(params),samples,ao,ptr(pixels),HOURS.index(hour),int(bake))
        assert np.isfinite(pixels).all()
        self.pixels=pixels
        return grade(pixels)

def grade(rgb):
    x=np.maximum(rgb,0)
    c=x*(2.51*x+.036)/(x*(2.43*x+.59)+.14)
    c=np.where(c<.0031308,c*12.92,1.055*c**(1/2.4)-.055)
    return Image.fromarray(np.uint8(np.clip(c*255+.5,0,255)))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--width',type=int,default=1920)
    parser.add_argument('--samples',type=int,default=5)
    parser.add_argument('--ao',type=int,default=8)
    parser.add_argument('--out',type=Path,default=ROOT/'out')
    parser.add_argument('jobs',nargs='*')
    a=parser.parse_args()
    a.out.mkdir(exist_ok=True,parents=True)
    stage=Stage()
    for job in a.jobs or SHOTS:
        t=time.perf_counter()
        im=stage.render(job,a.width,a.samples,a.ao)
        im.save(a.out/(job+'.jpg'),quality=94,subsampling=0)
        print(job,round(time.perf_counter()-t,3),flush=True)
