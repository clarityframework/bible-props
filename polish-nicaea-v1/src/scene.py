"""All nodes come from delivered triangles except one small skiff."""
from base import *
from lightdata import L
keys=['aula','scribe','shore']
names=['長椅子で聴く人々','灯火と二人の読み手','出航を待つ湖岸']
cameras=[([4.92,9.272,1.711],[2.452,13.281,1.017],68),([1.952,-1.554,2.39],[-.121,.105,1.071],57),([-9.896,-1.52,1.954],[-13.86,-.22,.816],67)]
def model(id):
 with np.load(ROOT/'sources/figures'/(id+'.npz'),allow_pickle=False) as a:return {k:a[k] for k in a.files}
def rx(a):return Rotation.from_rotvec(a*X).as_matrix().T
def pose(p,a=0,scale=1):return (V(p),a,np.broadcast_to(scale,(3,)))
def rotation(M):return Rotation.from_matrix(M.T).as_quat().tolist()
def coord(M):return gl(M)[[0,2,1]]*V([1,1,-1])[:,None]
class Room:
 def __init__(s,key,r):
  s.key=key;s.i=keys.index(key);s.r=r
  s.eye,s.look,s.fov=map(np.asarray,cameras[s.i])
  s.lens=18/np.tan(np.radians(s.fov/2))
  s.seats=[];s.stands=[];s.models=[];s.joints=[];s.pivots={};s.parts=[]
  s.hour=[0,3,0][s.i]
  s.lamps=V(json.loads((ROOT/'sources/lamp'/(key+'.json')).read_text()),'f').reshape(-1,3)
  s.plumes=V(json.loads((ROOT/'sources/lamp'/(key+'-haze.json')).read_text()),'f').reshape(-1,3)
  with np.load(ROOT/'sources'/(key+'.npz'),allow_pickle=False) as src:
   s.tex={k[4:]:src[k].tobytes() for k in src if k.startswith('tex_')}
   for j,(name,m,poses) in enumerate(json.loads(str(src['inventory']))):
    if r>=2 and key=='scribe' and name=='Dittography':continue
    s.add(name,m,src['v'+str(j)],src['f'+str(j)],[pose(*q) for q in poses])
  if r>=2:
   for n,m,v,f,poses,b,new in s.parts:
    if key=='scribe':
     if n=='Clean copy':v[:,0]-=.256
     if n=='Archives':
      v[:,8:11]*=(.68+.22*cos(12*v[:,0]+6*v[:,2]))[:,None]
     if n in ('Pen','Nib'):v[:,0]+=.274
     if n=='Oil lamp':
      v[:,8:11]*=V([.79,.716,.524])
    if key=='shore' and n in ('Roll 0','Roll 1'):
     poses[0][0][:2]+=[-.266,-.041]
  [s.council,s.pair,s.depart][s.i]()
 def add(s,name,m,v,f,poses,bone=None,new=False):
  assert len(f)>0
  s.parts.append((name,m,v,f,poses,bone,new))
 def council(s):
  data=model('audience')['xyz'];seats=[model(f'seat{i}') for i in range(4)]
  for i in range(16):
   row,j=((i//4,9) if i<12 else (0,8));x=2.38+1.168*row;y=(j-4.5)*3.02+(i%4-1.5)*.68
   s.seats.append([x,y,.44,180])
   kind=[1,3,0,2,3,1,2,0,0,2,1,3,0,1,3,2][i]
   sample=seats[kind];v=data[18+i*5,i]
   turn=np.arctan2(v[3,0]-v[2,0],v[2,1]-v[3,1])
   twist=np.clip(np.degrees(turn)*.59,-14,14)
   extent=(.946 if kind==2 else .985)-.02*sin(i*2.39)
   height=.955+.058*(.5+.5*sin(i*3.735))
   s.models.append(dict(id=i,source='seat'+str(kind),audience_row=i,frame=18+i*5,turn_deg=twist))
   for n in [k[:-2] for k in sample if k.endswith('_p')]:
    p=sample[n+'_p'].astype(float);f=sample[n+'_f'];c=sample[n+'_c']*(.86+.23*sin(9*i+1))
    if n=='mantle':c=c*V([.89+.28*cos(i*2.179),1.31+.27*sin(i*1.863),1.56+.43*cos(i*2)])
    if s.r>=2:
     if n=='robe':
      c=c*V([(1.16,1.3,1.66),(.369,.348,.382),(.884,.662,.576),(.588,.746,.98),(.701,.54,.31),(1.29,1.47,1.97),(.354,.202,.142)])[(5*i+i//3)%7]
     if n=='mantle':
      c=c*V([(.69,.9,1.1),(.265,1.1,2.71),(.751,.71,.74),(.68,1.82,2.81),(1.38,3.62,5.28)])[(i*3+i//4)%5]
     if n.startswith('hair'):
      c=np.minimum(.726,c*(1.04+.61*sin(i*5.328))+V([.26,.235,.186])*(max(0,sin(i*9.87))**3))
     # Shift around the lumbar region without moving the seat or feet.
     u=np.maximum(0,p[:,2]-.735)
     p[:,1]+=u*(.101*cos(4.32*i)-.06)
     p[:,0]+=u*.068*sin(1.6*i)
    p[:,0]*=extent
    p[:,2]+=(height-1)*np.maximum(p[:,2]-.45,0)
    # Transfer the measured upper body turn gradually above the waist.
    phi=np.deg2rad(twist)*np.clip((p[:,2]-.66)/.57,0,1)
    if s.r>=2:
     phi+=np.deg2rad(-7+11*sin(i*1.32))*np.clip((p[:,2]-1.094)/.193,0,1)
    p[:,:2]=np.c_[p[:,0]*cos(phi)-(p[:,1]+.124)*sin(phi),p[:,0]*sin(phi)+(p[:,1]+.124)*cos(phi)-.124]
    m={'body':'plaster','robe':'linen','mantle':'linen','hair':'pigment','hair2':'pigment'}[n]
    s.add(n+'_'+str(i),m,makeverts(p,f,c),f,[pose([x,y,.002],-90)])
 def figure(s,j,base,angle,bend):
  a=model('speech'+str(j));origin=V(base);M=yaw(angle);k='speaker'+str(j)
  s.models.append(dict(source=k,index=j,frame=72,tilt_rad=bend))
  s.stands.append([*origin[:2],90+angle])
  def tr(p):
   q=p.copy()
   amt=np.clip((p[...,2]-.893)/.49,0,1)*bend
   q[...,1]=p[...,1]*cos(amt)+(p[...,2]-.893)*sin(amt)
   q[...,2]=.893-p[...,1]*sin(amt)+(p[...,2]-.893)*cos(amt)
   return q@M+origin
  pivot=tr(a['tracking'][72,1])
  if s.i==1:s.pivots[k]=(pivot,a['bow'][:121],angle,j)
  for g in [m[:-2] for m in a if m.endswith('_p')]:
   f=a[g+'_f'];c=a[g+'_c'];local=a[g+'_p'].astype(float)
   if g=='robe16':
    hem=(local[:,2]<.62)&(np.linalg.norm(local[:,:2],axis=1)>.169)
    local[hem,:2]*=(1-.186*np.clip((.61-local[hem,2])/.415,0,1))[:,None]
   if s.r>=2 and g=='robe16':
    c=c*V([1.19,1.33,1.24] if j==0 else [.42,.59,.888])
   p=tr(local)
   m='linen' if 'robe' in g else ('plaster' if 'body' in g else 'pigment')
   b=k if g.startswith('look_') and s.i==1 else None
   s.add(g+'_'+str(j),m,makeverts(p,f,c),f,[pose([0,0,0])],b)
  for n,p in zip(a['id'],tr(a['tracking'][72])):
   if n=='pelvis':s.joints.append(('hips_'+str(j),p));continue
   if n[-1] not in 'LR':continue
   part=n[:-1]
   label={'hip':'leg','knee':'knee','ankle':'foot','sole':'toe','elbow':'elbow','wrist':'hand','shoulder':'upperarm'}.get(part)
   if part[-1].isdigit() and part[:-1] in ('index','middle','ring','little'):label=part[:-1].replace('little','pinky')+'_'+str(int(part[-1])+1)
   if label:s.joints.append((str(j)+'_'+('left_' if n[-1]=='L' else 'right_')+label,p))
 def pair(s):
  s.figure(0,[-.553,-.343,0],-42,.187) if s.r==1 else s.figure(0,[-.536,-.328,0],-48,.305)
  s.figure(1,[.609,-.316,0],49,.268) if s.r==1 else s.figure(1,[.535,-.558,0],27,.313)
 def depart(s):
  s.figure(0,[-13.66,.796,-.008],67,.044)
  s.skiff()
 def skiff(s):
  # Closed plank sections along the gunwale from the near taper, across the keel and back.
  section=V([[-.701,.56],[-.634,.28],[-.324,.013],[0,0],[.324,.013],[.634,.28],[.701,.56],[.635,.56],[.564,.315],[.293,.081],[0,.073],[-.293,.081],[-.564,.315],[-.635,.56]])
  n=len(section);p=[];f=[]
  for j,y in enumerate(np.linspace(-2.35,2.35,33)):
   x,z=section.T;d=y/2.35
   p.extend(np.c_[x*(1-.921*d**2),np.full(n,y),z+.24*d**4])
   if j>0:
    for i in range(n):
     a=j*n+i;b=j*n+(i+1)%n;f.extend([[a,b,a-n],[b,b-n,a-n]])
  for i in [0,32*n]:
   for a,b,c in [(0,1,13),(13,1,12),(1,2,12),(12,2,11),(2,3,11),(11,3,10),(3,4,10),(10,4,9),(4,5,9),(9,5,8),(5,6,8),(8,6,7)]:f.append([i+a,i+b,i+c][::1 if i==0 else -1])
  p=V(p);f=V(f,'i');c=np.broadcast_to(rgb('81502e'),p.shape).copy()
  c[(np.arange(len(p))%n==0)|(np.arange(len(p))%n==6)]=rgb('bc884f')
  if s.r>=2:
   c[:]=rgb('62361f')
   c[np.arange(len(p))%n==0]=rgb('c58f4a')
   c[np.arange(len(p))%n==6]=rgb('c58f4a')
   c[np.arange(len(p))%n==10]=rgb('362b22')
   c*= (.94+.05*cos(p[:,1:2]*4))
   for j in [-1.37,-.405,.56,1.45]:
    # Each thwart rests inside the curved strakes just below the rim.
    z=.427+.24*(j/2.35)**4
    s0=len(p)
    r=V([[a*(.619*(1-.921*(y/2.35)**2)),y,z+dz] for dz in [0,.044] for y in [j-.099,j+.099] for a in [-1,1]])
    faces=V([[0,2,3],[0,3,1],[4,5,7],[4,7,6],[0,1,5],[0,5,4],[2,6,7],[2,7,3],[0,4,6],[0,6,2],[1,3,7],[1,7,5]],'i')
    p=np.vstack([p,r]);f=np.vstack([f,faces+s0]);c=np.vstack([c,np.tile(rgb('a47444'),(8,1))])
  s.add('Skiff','cedar',makeverts(p,f,c),f,[pose([-18.211,-1.26,-.835],-11)],new=True)
 def move(s,b,t):
  p,track,a,j=s.pivots[b]
  v=(track[int(round(t*24))]-track[0]);m=yaw(a)
  return p,m.T@rx(-float(v[3])*.804)@yaw(-np.degrees(v[1])*.803)@m
 def light(s,t):
  d,w,a,zen,hz,e,h=L[s.hour]
  if s.i==0:
   d=[1.,-.27+.041*t,.449+.007*t];a=[.423,.539,.765]
  if s.i==1:
   a=[.142,.195,.357];e=.617
   hz=[.026,.051,.134];w=[.079,.119,.219]
  if s.i==2:
   a=[.46,.558,.669];w=[2.42,1.564,.796];hz=[1.14,.85,.677]
  if s.i==2:d=[-.927,.789,.314]
  if s.r>=2:
   if s.i==0:
    d=[1.,-.248+.017*t,.514+.0027*t];w=[3.218,1.742,.778];a=[.53,.631,.805]
   if s.i==1:
    a=[.194,.29,.543];e=.674;hz=[.019,.026,.079]
   if s.i==2:
    a=[.416,.526,.659];w=[2.69,1.698,.862];hz=[1.239,.835,.544]
  return [unit(V(d)),w,a,zen,hz,e,h]
 def world(s,t):
  for n,m,v,f,poses,b,new in s.parts:
   chunks=[]
   for p,angle,d in poses:
    R=yaw(angle);q=v.copy()
    q[:,:3]=(v[:,:3]*d)@R+p
    q[:,3:6]=unit(v[:,3:6]/d)@R
    q[:,11:14]=v[:,11:14]@R
    if b:
     o,U=s.move(b,t);q[:,:3]=(q[:,:3]-o)@U+o;q[:,3:6]=q[:,3:6]@U
    chunks.append(q)
   yield n,m,np.vstack(chunks),(f[None,:,:]+np.arange(len(chunks))[:,None,None]*len(v)).reshape(-1,3).astype('i')
def rgb(c):return (V(list(bytes.fromhex(c)))/255)**2.2
