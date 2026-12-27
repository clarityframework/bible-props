"""Underside of a height field and additional instances of the supplied lamps."""
from form import *

def foundation(v,f,key):
    n=round(len(v)**.5)
    # Crop the original grid on its own cell boundaries.
    pad={"cross":86,"white":85,"oasis":64}[key]
    keep=np.arange(len(v)).reshape(n,n)[pad:-pad,pad:-pad].ravel()
    remap=np.full(len(v),-1)
    remap[keep]=np.arange(len(keep))
    v=v[keep]
    f=remap[f]
    f=f[(f>=0).all(1)]
    n=round(len(v)**.5)
    assert n*n==len(v)
    grid=np.arange(len(v)).reshape(n,n)
    edge=np.r_[grid[0,:-1],grid[:-1,-1],grid[-1,:0:-1],grid[:0:-1,0]]
    a=edge
    b=np.roll(a,-1)
    low=v[a].copy()
    low[:,2]=v[:,2].min()-2
    low[:,3:6]=[0,0,-1]
    low[:,6:8]=low[:,:2]*.03
    e=len(v)+np.arange(len(edge))
    h=np.roll(e,-1)
    center=low[:1].copy()
    center[:,:2]=0
    center[:,6:8]=0
    t=np.vstack([np.stack(z,1)for z in [(a,e,b),(b,e,h),(h,e,np.full_like(e,len(v)+len(e)))]])
    return np.vstack([v,low,center]),np.vstack([f,t]).astype('i')

def lanterns(v,f,rows,key):
    origin=V([-2.52,-7.339584,0])
    local=v[:,:3]-origin
    mask=np.linalg.norm(local[:,:2],axis=1)<.313
    keep,idx=np.unique(f[mask[f].all(1)],return_inverse=True)
    assert len(keep)>0,key
    return merge([(v,f)]+[(np.column_stack([local[keep]+p,v[keep,3:]]),idx.reshape(-1,3)) for p in rows])
