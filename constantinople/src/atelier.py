"""Metres, Z up. Reuse delivery-wall's linear relief, tangent residuals and GLB writer."""
from pathlib import Path
from collections import defaultdict
import sys, time
from math import cos,sin,pi,sqrt
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent))
from export import Asset, as_gltf, unit, pixels, residual, grid_uv, cuts, grid_normals
from studio import smooth
from scipy.ndimage import map_coordinates, gaussian_filter
from PIL import Image

rng=np.random.default_rng(680)
rand=rng.uniform
F=np.float32
def vec(x):return np.asarray(x,'f')
def tint(h):
    return vec([int(h[i:i+2],16) for i in (0,2,4)])/255
def linear(c):
    t=np.clip(c,0,1)
    return np.where(t<=.04045,t/12.92,((t+.055)/1.055)**2.4)
def basis(a):
    return vec([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]])
def field(shape,dy,dx=None,wrap=False):
    """Cubic, physically scaled noise bands. Periodic only for stock materials."""
    h,w=shape
    ny,nx=max(2,round(h/dy)),max(2,round(w/(dx or dy)))
    if min(dy,dx or dy)<=1 and (dx or dy)==dy:return rng.standard_normal(shape,dtype=F)
    a=rng.standard_normal((ny,nx),dtype=F)
    y,x=np.mgrid[0:h,0:w].astype('f')
    return map_coordinates(a,[y*(ny/h),x*(nx/w)],order=3,
                mode='grid-wrap' if wrap else 'reflect')*1.15

def packed(color,h,scale=1.):
    v,u=np.gradient(h)
    n=unit(np.stack((-u*scale,-v*scale,np.ones_like(u)),2))
    return linear(color),n

def stock(model):
    s=(960,1536)
    def noise(d,x=None):return field(s,d,x,True)
    y,x=np.indices(s,dtype='f')
    warp=.32*noise(80,210)+.6*noise(128,360)+.10*noise(18,65)
    for cx,cy in [(300,560),(1200,270),(1380,815),(582,352)]:
        r=np.hypot((x-cx)/110,(y-cy)/51)
        warp+=np.exp(-r*r)*(y-cy)*.19
    iy=y+warp*8
    def wood(a,b):
        return map_coordinates(noise(a,b),[iy,x],mode='grid-wrap',order=1)
    streak=wood(2,67)*.32+wood(1,18)*.29+wood(9,247)*.43+wood(36,380)*.42
    growth=np.sin(iy*pi/9.6+.8*noise(60,162))
    grain=noise(1)
    openpores=smooth(-(wood(1.5,17)+.38*grain+streak*.49)-1.05)
    r=streak+.26*growth-.83*openpores+.22*grain
    model.map('Timber',.62,packed(tint('af7c4e')+r[...,None]*[.116,.106,.086],
              r*.48+grain*.083+.27*openpores))
    s=(768,768)
    def texture(name,col,rough,metal,a,b):
        dust=noise(1)
        n=.55*noise(70)+.46*noise(18)+.37*noise(4)+.38*dust
        pits=smooth(n+.52*dust-1.15)
        model.map(name,rough,packed(tint(col)+(n-pits)[...,None]*a,
                (n*.4+dust*.3-pits)*b),metal)
    texture('Limestone','d1bea3',.84,0,.072,.62)
    texture('Red_clay','c37a51',.69,0,.042,.26)
    texture('Leather','9b5940',.57,0,.054,.38)
    texture('Bronze','ba8d54',.4,.72,.077,.32)
    texture('Iron','61554a',.58,.52,.058,.44)
    texture('Fibre','ddad66',.65,0,.041,.18)
    model.map('Charcoal',.78)
    model.map('Ink',.21)
    model.map('Leaf',.59)

class Workshop:
    def __init__(self,room):
        self.start=time.perf_counter()
        self.room=room
        folder=ROOT/room/'maps'
        folder.mkdir(parents=True,exist_ok=True)
        self.asset=Asset(folder)
        self.asset.doc['asset']['generator']='Constantinople / workshop 680'
        self.geo=defaultdict(lambda:defaultdict(list))
        self.part='Wall'
        self.pose()
        stock(self)
    def map(self,name,rough,textures=None,metal=0.):
        self.asset.material(name,rough,metal,textures)
    def pose(self,at=(0,0,0),angle=0):
        self.R=basis(angle)
        self.P=vec(at)
    def add(self,mat,p,f,n=None,uv=None,c=1.):
        p=vec(p).reshape(-1,3)
        pos=as_gltf(p@self.R.T+self.P)
        attr={'POSITION':pos}
        if n is not None:attr['NORMAL']=as_gltf(unit(vec(n).reshape(-1,3))@self.R.T)
        if uv is not None:attr['TEXCOORD_0']=vec(uv).reshape(-1,2)
        if isinstance(c,str):c=linear(tint(c))
        col=np.ones((len(p),4),'f')
        col[:,:3]*=vec(c).reshape(-1,3) if np.size(c)>1 else c
        attr['COLOR_0']=pixels(col)
        idx=self.asset.mats[mat]
        if 'normalTexture' in self.asset.doc['materials'][idx]:assert uv is not None,mat
        self.geo[self.part][idx,tuple(attr)].append((attr,np.asarray(f).reshape(-1,3)))
    def finish(self):
        a=self.asset
        for part,materials in self.geo.items():
            parts=[]
            for (mat,keys),batch in materials.items():
                data={k:np.concatenate([attr[k] for attr,_ in batch]) for k in keys}
                offsets=np.cumsum([0]+[len(attr['POSITION']) for attr,_ in batch])
                faces=np.concatenate([f+offset for (_,f),offset in zip(batch,offsets)])
                if 'normalTexture' in a.doc['materials'][mat]:
                    data['TANGENT']=tangents(data,faces)
                else:
                    data.pop('TEXCOORD_0',None)
                parts.extend(a.primitive(data,faces,mat))
            a.append(part,None,parts)
            print(part,round(len(a.data)/1e6,2),flush=True)
        path=ROOT/self.room/(self.room.title()+'.glb')
        a.write(path)
        print('Build',time.perf_counter()-self.start,flush=True)
        assert path.stat().st_size<60_000_000
    def relief(self,mat,p,color,rough=.87,step=8,opening=None):
        """Sample one continuous displaced sheet, preserving the steep rim of losses in normals."""
        h,w=p.shape[:2]
        rows,cols=cuts(h,step),cuts(w,step)
        mask=None
        if opening:
            l,r,b,t=opening
            rows=np.unique(np.r_[rows,b,t])
            cols=np.unique(np.r_[cols,l,r])
            mask=~((cols[:-1]>=l)[None,:]&(cols[:-1]<r)[None,:]&
                   (rows[:-1]>=b)[:,None]&(rows[:-1]<t)[:,None])
        ij=np.ix_(rows,cols)
        coarse=p[ij]
        norm=grid_normals(coarse,True)
        high=residual(p,coarse,norm,rows,cols,True)
        self.map(mat,rough,(linear(color),high))
        self.add(mat,coarse,faces(coarse,mask),norm,grid_uv(h,w)[ij])
    def box(self,pos,d,mat='Timber',c=.77,bevel=.005,a=0.,span=None):
        """Six tangent patches share rolled corners. UV axis follows the long grain."""
        R=basis(a) if np.isscalar(a) else a
        d=vec(d)*.5
        b=min(bevel,min(d)*.92)
        inside=d-b
        major=np.argmax(d)
        origin=rand(.08,.92,2)
        extent=span or (1.68 if mat=='Timber' else 1.37)
        pp=[];nn=[];ff=[];uv=[]
        for k in range(3):
            i,j=(k+1)%3,(k+2)%3
            for sign in [-1,1]:
                def steps(i):
                    return [-d[i],-inside[i],inside[i],d[i]] if b else [-d[i],d[i]]
                u,v=np.meshgrid(steps(i),steps(j))
                p=np.empty(u.shape+(3,),'f')
                p[:,:,i],p[:,:,j],p[:,:,k]=u,v,sign*d[k]
                q=np.clip(p,-inside,inside)
                n=unit(p-q)
                if b:p=q+n*b
                else:n[:,:,k]=sign
                along=u if major!=j else v
                across=v if major!=j else u
                uv.append(np.stack((along/extent,across/(extent*.64)),-1)+origin+.137*k+.19*sign)
                idx=faces(p)
                ff.append((idx if sign>0 else idx[:,::-1])+len(pp)*u.size)
                pp.append(p);nn.append(n)
        self.add(mat,vec(pp)@R.T+vec(pos),np.concatenate(ff),vec(nn)@R.T,uv,c)
    def skin(self,mat,p,uv,c=1.,flip=False,n=None):
        f=faces(p)
        if n is None:n=grid_normals(p,True)
        self.add(mat,p,f[:,::-1] if flip else f,-n if flip else n,uv,c)
    def turn(self,pos,profile,mat='Timber',c=1.,count=32,squash=(1,1),distort=0.,R=None,span=.52):
        """Profile (radius, height), bottom to top, including returns inside the lip."""
        t=np.linspace(0,2*pi,count+1,dtype='f')[None,:]
        r,z=vec(profile).T[:,:,None]
        r=np.maximum(r,1.e-6)
        rr=r*(1+distort*(np.sin(5*t+11*z)+.5*np.sin(7*t+25*z)+.32*np.sin(19*t-z*7)))
        p=np.stack((rr*np.cos(t)*squash[0],rr*np.sin(t)*squash[1],z+0*t),2)
        n=grid_normals(p,True)
        n[:,0]=n[:,-1]=unit(n[:,0]+n[:,-1])
        uv=np.stack((z+0*t, t/(2*pi)*r.max()*6+0*z),2)/span+rand(0,1,2)
        if R is not None:p,n=p@R.T,n@R.T
        self.skin(mat,p+vec(pos),uv,c,n=n)
    def rod(self,A,B,r,mat='Timber',c=.8,end=None,count=10):
        a,b=vec(A),vec(B)
        axis=b-a
        R=frame(axis)
        self.turn(a,[(r,0),(r if end is None else end,np.linalg.norm(axis))],mat,c,count,R=R)
    def tube(self,line,r,mat,c,count=9):
        line=vec(line)
        axes=unit(np.gradient(line,axis=0))
        u=frame(axes[0])[:,0]
        circle=np.linspace(0,2*pi,count+1)
        ns=[]
        for axis in axes:
            v=unit(np.cross(axis,u))
            u=np.cross(v,axis)
            ns.append(u*np.cos(circle[:,None])+v*np.sin(circle[:,None]))
        n=vec(ns)
        p=line[:,None]+n*vec(r).reshape(-1,1,1)
        uv=np.stack(np.meshgrid(circle*.07,np.linspace(0,1,len(line))),2)
        self.skin(mat,p,uv,c,n=n)

def frame(axis):
    w=unit(axis)
    u=unit(np.cross(w,[1,0,0] if abs(w[0])<.7 else [0,1,0]))
    return vec([u,np.cross(w,u),w]).T
def faces(p,mask=None):
    h,w=p.shape[:2]
    i=np.arange(h*w,dtype='i').reshape(h,w)[:-1,:-1]
    if mask is not None:i=i[mask]
    return np.stack([i,i+1,i+w+1,i,i+w+1,i+w],-1).reshape(-1,3)

def tangents(data,idx):
    """UV Jacobian per triangle, area weighted, orthogonalized against the smooth normal."""
    p=data['POSITION'];n=data['NORMAL'];uv=data['TEXCOORD_0']
    a,b,c=idx.T
    e,f=p[b]-p[a],p[c]-p[a]
    u,v=uv[b]-uv[a],uv[c]-uv[a]
    det=u[:,0]*v[:,1]-u[:,1]*v[:,0]
    weight=np.sign(det)[:,None]
    def gather(q):
        t=np.zeros_like(p)
        for j in [a,b,c]:np.add.at(t,j,q)
        return t
    x=gather((e*v[:,1:2]-f*u[:,1:2])*weight)
    y=gather((f*u[:,0:1]-e*v[:,0:1])*weight)
    x-=n*(x*n).sum(-1,keepdims=True)
    bad=np.linalg.norm(x,axis=1)<1e-10
    x[bad]=np.cross(n[bad],np.eye(3)[np.argmin(abs(n[bad]),axis=1)])
    t=unit(x)
    t=unit(t-(t*n).sum(-1,keepdims=True)*n)
    sign=np.where((np.cross(n,t)*y).sum(-1)<0,-1.,1.)
    return np.column_stack((t,sign)).astype('f')
