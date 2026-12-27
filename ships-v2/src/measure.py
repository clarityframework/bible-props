"""Queries in metres in the design pose, on the actual triangles of each GLB."""
from plates import mounts
from view import bank,lib,reader,load,send,ptr,ROOT,V,np,unit,defaultdict
from functools import lru_cache

def meshdata(key,old=False):
    mounts(old)
    d,r,_=reader(key)
    for m in d['meshes']:
        pr=m['primitives'][0]
        k=d['materials'][pr['material']]['name']
        p=r(pr['attributes']['POSITION'])[:,[0,2,1]]*V([1,-1,1])
        yield m['name'],k,p,r(pr['indices']).reshape(-1,3)

def ray(o,d):
    o,d=np.broadcast_arrays(o,d)
    o=np.ascontiguousarray(o,'f');d=np.ascontiguousarray(unit(d),'f')
    out=np.empty(len(o),'f')
    lib.probe(len(o),ptr(o),ptr(d),ptr(out))
    return out

def mount(key):
    mounts(False)
    lib.start();bank.clear();load(key,rest=True);lib.commit()

def shell(key,old=False):
    lib.start();bank.clear()
    for name,k,p,f in meshdata(key,old):
        if name=='lining':send(1,np.pad(p,((0,0),(0,12))),f)
        if name=='frames':frame=p
    lib.commit()
    d=np.zeros_like(frame)
    d[:,1]=-np.sign(frame[:,1])
    a=frame.copy();a[:,1]=-12*d[:,1]
    gaps=12-ray(a,d)-abs(frame[:,1])
    return len(frame),sum(gaps<0),min(gaps)*1000

if __name__=='__main__':
    for key in ('grain','trader'):
        print(key,shell(key,True),shell(key))

def overlap(names):
    # Quads are axis aligned in the tested wall groups.
    result=defaultdict(int)
    minimum=np.inf
    for axis in range(3):
        pairs=[]
        for name,xyz in names.items():
            # Each plank has a separate set of four vertices per face.
            for face in xyz.reshape(-1,4,3):
                if np.ptp(face[:,axis])>1.e-5:continue
                group=np.delete(face,axis,axis=1)
                pairs.append((face[0,axis],name,group.min(0),group.max(0)))
        pairs.sort(key=lambda q:q[0])
        lo=V([p[2] for p in pairs]);hi=V([p[3] for p in pairs]);off=V([p[0] for p in pairs])
        for i,(z,k,a,b) in enumerate(pairs):
            end=off.searchsorted(z+.051,'right')
            ix=np.where((np.minimum(b,hi[i+1:end])-np.maximum(a,lo[i+1:end])>1.e-5).all(1))[0]+i+1
            if len(ix):
                minimum=min(minimum,off[ix[0]]-z)
                for t in ix[off[ix]-z<.001]:
                    result[axis,k,pairs[t][1]]+=1
    return result,minimum
