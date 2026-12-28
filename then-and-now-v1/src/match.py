"""One scene graph, one camera, two endpoints and a continuous change."""
from places import *
import ctypes as ct
from PIL import Image
from time import perf_counter
from functools import lru_cache

@lru_cache(1)
def engine():
 lib=ct.CDLL(str(ROOT/'src/light.so'))
 ptr=ct.c_void_p
 lib.setup.argtypes=[ct.c_int,ptr]*2
 lib.setup.restype=None
 lib.picture.argtypes=[ct.c_int]*4+[ptr]*2
 lib.picture.restype=None
 lib.visible.argtypes=[ptr,ptr,ct.c_float]
 lib.visible.restype=ct.c_int
 return lib
def smooth(x):
 x=np.clip(x,0,1)
 return x*x*(3-2*x)
def light(i,t):
 # A single continuous arc with no reversal.
 return unit(spin(-.126*t)@V(views[i][4]))
def camera(i,t,proof=False):
 eye,aim,lens,_,_=views[i]
 f=unit(V(aim)-eye);r=unit(np.cross(f,Z));u=np.cross(r,f)
 v=np.float32([*eye,*f,*r,*u,*light(i,t),lens/36,t,[.00084,.0017,.00091,.00153,.00019,.00081,.00056][i],0,0])
 v.view('i')[-2:]=[i,int(proof)]
 return v
def projection(i,p,w=1920):
 cam=camera(i,0)
 rel=V(p)-cam[:3];v=rel@cam[3:12].reshape(3,3).T
 return [w*.5,w*9/32]+V([w,-w])*cam[15]*v[...,1:]/v[...,:1]
class Match:
 def __init__(self,i):
  self.i=i; self.items=list(assemble(i))
  self.mode=np.int32([v[3] for v in self.items])
  self.base=np.float32([v[6] for v in self.items])
  self.pivot=np.float32([v[7] for v in self.items])
  self.random=np.float32([v[8] for v in self.items])
  self.p0=np.vstack([v[0] for v in self.items])
  self.top=np.float32([v[0][:,2].max() for v in self.items])
  self.vpart=np.repeat(np.arange(len(self.items),dtype='i'),[len(v[0]) for v in self.items])
  self.fpart=np.repeat(np.arange(len(self.items),dtype='i'),[len(v[1]) for v in self.items])
  self.tri=np.empty((len(self.fpart),8),'f')
  off=0;it=0
  for v,f,c,a,known,mat,base,centre,q,tag in self.items:
   k=self.tri[it:it+len(f)]
   k.view('i')[:,:3]=f+off;k[:,3:6]=c;k.view('i')[:,6:]=mat,known
   it+=len(f);off+=len(v)
 def pose(self,t):
  assert 0<=t<=1
  q=self.random;centre=self.pivot
  a=self.mode
  off=np.zeros_like(centre);theta=np.zeros(len(a),'f');scale=np.ones(len(a),'f')
  live=np.ones(len(a),bool)
  # Blocks progressively turn and drop. Cover and modern construction follow.
  mask=a==DROP
  start=.062+.042*q+.035*(1+np.sin(centre[:,0]*.36))+.032*np.clip(1-centre[:,2]/14,0,1)
  v=np.clip((t-start)/(.206+.055*q),0,1)
  height=np.maximum(.88,self.top+.76)
  theta[mask]=((q-.51)*1.15*v**1.54)[mask]
  off[mask,0]=((q-.5)*np.minimum(height,6.)*.43*v**1.72)[mask]
  off[mask,1]=(-.083*np.minimum(height,11.)*v**1.81)[mask]
  off[mask,2]=(-height*v**2)[mask]
  if self.i==0:
   # The colonnade is behind the retaining wall. Dismantle in bays
   # without protruding through the front ashlar courses.
   high=mask & (centre[:,2]>16)
   x=centre[:,0]
   v[high]=np.clip((t-.055-.13*np.clip((x[high]+19.)/48.,0.,1.))/.243,0.,1.)
   theta[high]=((q-.5)*.26*v*v)[high]
   off[high,0]=(.241*v**2)[high]
   off[high,1]=(2.54*v**1.75)[high]
   off[high,2]=(-11.03*v*v)[high]
  if self.i==5:
   u=.5+.5*np.clip(centre[:,0]/53,-1.,1.)
   v=np.clip((t-.056-u*.174-.011*q)/.202,0.,1.)
   theta[mask]=((q-.5)*.061*v**2)[mask]
   off[mask,0]=((q-.5)*.091*v*v)[mask]
   off[mask,1]=(.35*v*v)[mask]
   off[mask,2]=(-height*v*v)[mask]
  live[mask]=v[mask]<1.
  mask=a==CHIPS
  # Loose stones detach from a low sill; they settle under gravity with one short rebound.
  v=np.clip((t-.225-.076*q)/.126,0,1)
  visible=smooth(v/.26)
  off[mask,2]=((1.-v*v)*(.62+1.45*q)+.078*smooth((t-.351-.076*q)/.014)*(1-smooth((t-.365-.076*q)/.023)))[mask]
  off[mask,0]=((1-v)*(.68-q))[mask]
  theta[mask]=((q-.5)*3*(1-v))[mask]
  scale[mask]=visible[mask]
  live[mask]=v[mask]>0.
  for mode,v in [(RETIRE,1-smooth((t-.152)/.289)),(SILT,smooth((t-.44)/.245)),(BUILD,smooth((t-.566)/.271)),(GROW,smooth((t-.72-.119*q)/.127)),(LATER,smooth((t-.687)/.264))]:
   mask=a==mode
   if np.ndim(v):scale[mask]=v[mask]
   else:scale[mask]=v
   live[mask]=scale[mask]>.0001
  p=self.p0.copy()
  if t!=0 and t!=1:
   idx=self.vpart
   c=centre[idx]
   co=np.cos(theta)[idx];si=np.sin(theta)[idx]
   d=p-c
   p[:,0]=d[:,0]*co+d[:,2]*si+c[:,0]
   p[:,2]=d[:,2]*co-d[:,0]*si+c[:,2]
   floor=self.base.copy()
   for mode in [BUILD,RETIRE,LATER,SILT]:floor[a==mode]=0
   p[:,2]=floor[idx]+(p[:,2]-floor[idx])*scale[idx]
   p+=off[idx]
   if self.i==5:
    # Uneven infill advances in bands across the oval without a full-frame material swap.
    shift=(a[idx]==SILT)
    x=p[:,0];y=p[:,1]
    p[shift,2]-=((1-smooth((t-.44)/.246))*(.83+(.57*x+.39*y)/121))[shift]
   fixed=(a[idx]==KEEP)
   p[fixed]=self.p0[fixed]
  return p,live
 def set(self,t):
  p,live=self.pose(t);f=np.ascontiguousarray(self.tri[live[self.fpart]])
  engine().setup(len(p),p.ctypes.data,len(f),f.ctypes.data)
  self.keep=(p,f)
 def render(self,t,w=640,samples=2,ao=2,proof=False):
  self.set(t)
  cam=camera(self.i,t,proof)
  h=w*9//16
  result=np.empty((h,w,4),'f')
  engine().picture(w,h,samples,ao,cam.ctypes.data,result.ctypes.data)
  return Image.fromarray((result[:,:,:3]*255+.5).astype('u1'))
if __name__=='__main__':
 import sys
 path=ROOT/sys.argv[1];path.mkdir(exist_ok=True,parents=True)
 w,s,ao=map(int,sys.argv[2:5])
 for i in (int(n)-1 for n in sys.argv[5]):
  b=perf_counter();pair=Match(i)
  for t in [0,1]:
   image=pair.render(t,w,s,ao)
   image.save(path/f'{i+1}{t}.jpg',quality=94,subsampling=0)
  print(names[i],round(perf_counter()-b,2),flush=True)

