"""CPU preview from the portable mesh, with optional removable scale forms."""
import time
import ctypes as ct
import argparse
import json
import numpy as np
from PIL import Image
from pathlib import Path
from mesh import ROOT,unit,V,lathe,parts,collect,tangents,pole,rng
from views import VIEWS,HOURS,SHOTS,HIDE
from readback import decode

def models(view):
    parts.clear()
    rng.bit_generator.state=np.random.default_rng(9283).bit_generator.state
    if view=='coalyard':
        poses=[(-2.02,-1.695,.51),(-.379,-1.682,.49)]
    elif view=='scale':
        poses=[(3.40,3.775,3.06),(3.611,-1.128,.887),(1.764,-.375,0)]
    else:
        return {}
    for i,(x,y,z) in enumerate(poses):
        seated=view=='coalyard'
        base=0 if seated else z
        c=(.119,.091,.061) if i%2 else (.172,.179,.21)

        # Stand-ins for framing only. They are never written to House.glb.
        profile=[(.324,.008),(.298,.073),(.232,.227),(.205,.343),(.178,.423),(.189,.54)] if seated else [
            (.213,.081),(.238,.166),(.187,.553),(.169,.896),(.148,1.017),(.202,1.313),(.221,1.375)]
        h=.764 if seated else 1.42
        profile+=[(.196,h-.009),(.117,h+.039),(.068,h+.044),(.056,h+.05)]
        lathe('Proxy','Wool',(x,y,base),profile,c,56,rough=.033,flute=.053,stretch=(1,.791))
        for s in (-1,1):
            pole('Proxy','Wool',(x+s*.183,y,base+h-.052),(x+s*.223,y+.074,base+h-.464),.074,c,13,.047)
            if not seated:
                pole('Proxy','Timber',(x+s*.097,y,base),(x+s*.097,y,base+.16),.072,.19)
        lathe('Proxy','Wool',(x,y,base+h),[(.072,.015),(.079,.074),(.088,.116),(.097,.2),(.078,.244),(.037,.275),(.001,.28)],V(c)*.83,25,rough=.03,stretch=(1,1.13))
    out={}
    for name,items in parts['Proxy'].items():
        p,n,uv,col,f=collect(items)
        out[name]=(np.float32(np.c_[p,n,tangents(p,n,uv,f),uv,col]),np.int32(f))
    return out

def ptr(a):
    return ct.c_void_p(a.ctypes.data)

class Stage:
    def __init__(self):
        self.lib=ct.CDLL(str(ROOT/'src/light.so'))
        self.nodes,self.mats,self.textures=decode()
        for a in self.textures:
            self.lib.texture(len(a),ptr(a))
        self.materials=np.array(list(self.mats.values()),dtype='i,i,i,f,f')
        lights=json.loads((ROOT/'lamps.json').read_text())
        self.lights=np.float32([[*l['xyz'],l['power']] for l in lights]+[
            [-.93+x,-.46+y,.251,-.25] for x in [-.151,.151] for y in [-.12,.12]])
        self.mode=None

    def load(self,view,hour='night'):
        mode=view if view in ('section','scale','coalyard') else 'default'
        mode=(mode,hour=='night',hour in ('0630','0800'))
        if mode==self.mode:
            return
        self.mode=mode
        all_nodes={**self.nodes,'Proxy':models(view)}
        v,f=[],[]
        offset=0
        for part,m in all_nodes.items():
            if view=='section' and part in HIDE:
                continue
            for mat,(verts,faces) in m.items():
                if mat=='WickLight' and mode[2]:
                    continue
                if part=='Coals' and mat=='Ember' and not mode[1]:
                    mat='Ash'
                v.append(verts)
                f.append(np.c_[faces+offset,np.full(len(faces),list(self.mats).index(mat),'i')])
                offset+=len(verts)
        self.v,self.f=np.ascontiguousarray(np.vstack(v),'f'),np.ascontiguousarray(np.vstack(f),'i')
        self.lib.setup(len(self.v),ptr(self.v),len(self.f),ptr(self.f),ptr(self.materials),len(self.lights),ptr(self.lights))

    def render(self,job,width,samples,ao):
        view,hour=job.split('_')
        self.load(view,hour)
        eye,target,lens=VIEWS[view]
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
    parser.add_argument('--width',type=int,default=1920)
    parser.add_argument('--samples',type=int,default=6)
    parser.add_argument('--ao',type=int,default=10)
    parser.add_argument('--out',type=Path,default=ROOT/'out')
    parser.add_argument('jobs',nargs='*')
    a=parser.parse_args()
    a.out.mkdir(exist_ok=True,parents=True)
    stage=Stage()
    for job in a.jobs or SHOTS:
        t=time.perf_counter()
        im=stage.render(job,a.width,a.samples,a.ao)
        im.save(a.out/(job+'.jpg'),quality=95,subsampling=0)
        print(job,round(time.perf_counter()-t,3),flush=True)
