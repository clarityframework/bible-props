"""Offline rebuild from the pinned source checkouts, retaining metric scale."""
import sys,json
from pathlib import Path
import numpy as np
from src.geometry import decode,write,spin,metric,unit
names=['sea','ascent','exile']
clothes=['linen','wool','caravan']
def sub(v,f,select):
 idx,ids=np.unique(f[select].ravel(),return_inverse=True)
 return v[idx],ids.reshape(-1,3)
def height(v,f,x,y):
 a=v[f,:3];u=a[:,1]-a[:,0];w=a[:,2]-a[:,0];d=[x,y]-a[:,0,:2]
 det=u[:,0]*w[:,1]-u[:,1]*w[:,0]
 with np.errstate(divide='ignore',invalid='ignore'):
  s=(d[:,0]*w[:,1]-d[:,1]*w[:,0])/det;t=(u[:,0]*d[:,1]-u[:,1]*d[:,0])/det
 ok=(s>=-1e-6)&(t>=-1e-6)&(s+t<=1.000001)
 return (a[ok,0,2]+s[ok]*u[ok,2]+t[ok]*w[ok,2]).max().item()

def rebuild(key,base):
 ix=names.index(key);garb=clothes[ix];objects=[];table=[]
 def path(branch,file):return base/branch/branch/file
 def put(name,mat,v,f,source,offset=(0,0,0),yaw=0,scale=1):
  if len(f)==0:return
  v=v.copy();v[:,:3]=v[:,:3]@spin(yaw)*scale+offset;v[:,3:6]=v[:,3:6]@spin(yaw)
  name+=f'.{len(objects):03d}'
  table.append(dict(name=name,source=source,origin_m=np.array(offset).tolist(),yaw_deg=yaw,scale=scale,
                    center_m=((v[:,:3].max(0)+v[:,:3].min(0))/2).tolist(),size_m=np.ptp(v[:,:3],axis=0).tolist(),triangles=len(f)))
  objects.append((name,mat,v,f))
 if key=='sea':
  quay=path('ships-v2','models/quay.glb')
  for n,m,v,f in decode(quay):
   if n not in ['quay','mooring-stones','round-turn','hawser','end-of-rope','amphorae','handles','sacks','pier','paving','bench']:continue
   put('wharf.'+n,m,v,f,quay.name)
  for n,m,v,f in decode(path('ships-v2','models/grain.glb'),2):
   if n=='laths': v[:,0]+=.004
   put('vessel.'+{'foot':'lower-rope','sole':'hold-floor','light':'aperture'}.get(n,n),m,v,f,'grain.glb day 2s',(9,-124,0),-26)
  v=np.zeros((4,9),'f');v[:,:3]=[[-750,-1600,0],[750,-1600,0],[750,1.54,0],[-750,1.54,0]]
  v[:,5]=1; v[:,6:]=[.018,.13,.16]
  put('water','waves',v,np.array([[0,1,2],[2,3,0]]),'water plane')
  pos=(-2.05,2.62,1.409);yaw=-32
  eye=[-1.05,10.5,2.68];look=[.08,2.3,2.61];lens=19.8;sun=[-.78,-.42,.39]
 else:
  land=['','samaria','judean_desert'][ix];terrain=path('terrain-v1','examples/'+land+'.glb')
  center=np.array(json.loads(terrain.with_suffix('.json').read_text())['standing_disk']['center'])
  for n,m,v,f in decode(terrain):
   if n=='Land':
    a=v[:,:3]-center; q=a[f].mean(1)
    visible=(q[:,1]>-25)&(abs(q[:,0])<np.maximum(30,2.1*q[:,1]+45))
    u,g=sub(v,f,visible);u[:,:3]-=center
    # Keep the original flat stand as an independent patch, isolating the surrounding slopes.
    mid=np.max(abs(q[:,:2]),axis=1)<1
    for title,sel in [('north',visible&(q[:,1]>=1)),('south',visible&(q[:,1]<=-1)),('west',visible&(abs(q[:,1])<1)&(q[:,0]<=-1)),('east',visible&(abs(q[:,1])<1)&(q[:,0]>=1)),('ground',mid)]:
     put(title,m,*sub(v,f,sel),terrain.name,-center)
   elif n in ['Clods','Footprints','Hamlet']:
    put(n if n!='Footprints' else 'impressions',m,v,f,terrain.name,-center)
  rock=['','basalt','chalk'][ix];_,mat,v,f=next(decode(path('mountains-rocks-v1','assets/'+rock+'/hand.glb')))
  for x,y,s,a in [(-1.45,-1.55,1.6,45),(-1.25,-1.48,.68,17),(1.55,-.88,1.1,6),(2.55,.13,1.4,111)]:
   h=height(u,g,x,y)
   put('talus',rock,v,f,rock+'/hand.glb',(x,y,h-.042*s),a,s)
  pos=(0,0,height(u,g,0,0));yaw=153 if ix==1 else 211
  eye=([2,-8.4,1.91] if ix==1 else [-4.1,-7.25,1.84]);look=([3.4,.5,.99] if ix==1 else [-3.3,.5,.79])
  lens=23.5 if ix==1 else 20.4;sun=([.83,.42,.36] if ix==1 else [-.8,.5,.22])
 for n,m,v,f in decode(path('robe-fit-medieval-ot-v2','models/'+garb+'.glb')):
  put('robe.'+n,'weave.'+m,v,f,garb+'.glb',pos,yaw)
 with np.load(base/(garb+'.npz')) as body:
  for k in body.files:
   if k.endswith('_f'):continue
   v=body[k];v[:,:3]=metric(v[:,:3]);v[:,3:6]=metric(v[:,3:6])
   put(k,'skin' if k not in ['Body.beard','Body.hair'] else 'hair',v,body[k+'_f'],'assemble.build '+garb,pos,yaw)
 with np.load(base/(garb+'-frame.npz')) as rig:
  landmarks={k:(metric(rig[k][None])[0]@spin(yaw)+pos).tolist()for k in rig.files}
 cam=dict(eye=eye,look=look,lens=lens,hour='day' if ix<2 else 'dusk')
 xyz=np.concatenate([v[:,:3]for n,m,v,f in objects]);size=np.ptp(xyz,axis=0)
 j=dict(scene=key,axis='Z up, positive angle about Z from X, metres. Transforms baked.',camera=cam,
        light=dict(sun=unit(np.array(sun)).tolist(),lamps=[]),size_m=size.tolist(),foot=pos,landmarks=landmarks,items=table)
 Path('placements/'+key+'.json').write_text(json.dumps(j,indent=2,ensure_ascii=False)+'\n')
 file=Path('models/'+key+'.glb');write(file,objects,landmarks,j['light']['sun'] if ix<2 else None)
 print(key,len(objects),sum(len(q[-1]) for q in objects),file.stat().st_size,flush=True)
 assert file.stat().st_size<=30000000
if __name__=='__main__':
 for key in (sys.argv[2:] or names):rebuild(key,Path(sys.argv[1]))
