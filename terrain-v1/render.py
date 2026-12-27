import time,ctypes as ct
from pathlib import Path
from PIL import Image
import numpy as np
from surface import *
def pointer(v):
    return ct.c_void_p(v.ctypes.data)
def unit(v):
    return v/np.linalg.norm(v)
def sun(hour):
    q=(hour-6)/12*np.pi
    z=max(.061,np.sin(q)*.911)
    low=clip(1-z*1.69)
    d=unit(V([np.cos(q),-.504+np.cos(q)*.114,z]))
    key=mix(V([1.48,1.313,1.164]),V([2.012,1.17,.533]),low)
    return d,key,low
class Renderer:
    def __init__(self,w):
        self.world=w
        self.lib=ct.CDLL(str(Path(__file__).with_name('light.so')))
        vertices,faces=zip(*[p[1:] for p in w.parts])
        self.v=np.vstack(vertices)
        self.f=np.vstack([f+np.int32(k) for f,k in zip(faces,np.cumsum([0]+[len(v) for v in vertices]))])
        assert self.v.flags.c_contiguous and self.v.dtype==np.float32 and self.f.dtype==np.int32
        self.lib.load(pointer(self.v),len(self.v),pointer(self.f),len(self.f))
    def frame(self,width=1280,height=720,spp=3,hour=None,offset=0,level=1):
        w=self.world
        r=w.region
        eye=w.eye+V([offset,0.,0.])
        front=unit(w.focus-w.eye)
        right=unit(np.cross(front,[0,0,1]))
        up=np.cross(right,front)
        d,key,low=sun(w.hour if hour is None else hour)
        cam=np.float32(np.r_[eye,front,right,up,d,key,1.466,r.haze,r.clouds,r.rain,low,w.phase%89,w.km])
        rgb=np.empty((height,width,3),np.uint8)
        self.lib.render(pointer(cam),width,height,spp,level,pointer(rgb))
        return Image.fromarray(rgb)
if __name__=='__main__':
    import sys
    for name in (sys.argv[1:] or PLACES):
        start=time.perf_counter()
        w=World(name)
        build_ground(w)
        ground(w)
        scene=Renderer(w)
        mark=time.perf_counter()
        frame=scene.frame(800,450,2)
        print(name,round(mark-start,2),round(time.perf_counter()-mark,2),flush=True)
        frame.save('out/'+name+'.jpg',quality=94)
