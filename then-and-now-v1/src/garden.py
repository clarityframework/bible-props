"""Plant profiles, earth banks and distant relief. No imported assets."""
from stone import *
# Rounded relief above or below a local horizon, inferred from the
# 20-degree bearings tabulated in 資料.md. Middle spacing is finer near the eye.
profile=[
 (345,[34,16,16,14,9,-1,-37,-27,-25]),
 (345,[82,71,45,25,-6,-27,1,21,23]),
 (14750,[376,390,484,578,325,-8,-15,295,289]),
 (345,[63,97,93,79,70,58,51,10,48]),
 (345,[4,8,14,17,26,29,23,22,12]),
 (345,[17,45,58,52,55,46,36,22,3]),
 (345,[1,23,56,72,79,93,107,50,9])]
def country(i):
 d,z=profile[i]
 a=np.linspace(-pi,pi,691)
 for layer in (1,0):
  r=d*(1+.31*layer)
  h=np.interp(a*180/pi,np.arange(-80,81,20),z)+r*(.023*layer+.009*np.sin(a*16.2+2*layer)+.0044*np.sin(a*62)+R(-.003,.003,len(a)))
  if i==2:h=np.maximum(h,r*.004)
  p=[]
  for q in (0,.25,.58,.85,1.):
   t=(.57+q*.43)*r
   p.extend(np.c_[t*np.sin(a),t*np.cos(a),h*q**.7-(1-q)*r*.181])
  put(p,grid(5,len(a)),['7f8362','888b77'][layer],KEEP,False,HILL,tag='Ridge')
def earth(x0,x1,y0,y1,fn,c=dust,act=KEEP,base=None,n=34,m=24,rough=.023,mat=EARTH):
 xx,yy=np.meshgrid(np.linspace(x0,x1,n),np.linspace(y0,y1,m))
 h=fn(xx,yy)+R(-rough,rough,xx.shape)
 put(np.c_[xx.ravel(),yy.ravel(),h.ravel()],grid(m,n),c,act,False,mat,base)
def grass(x,y,z,r=.4,h=.25,act=GROW,count=45,c=None):
 # Narrow blades taper to a bent point and intersect an individual tuft centre.
 a=R(0,2*pi,count)
 q=r*np.sqrt(R(0,1,count));t=R(.22,1.26,count)*h
 root=np.c_[x+np.cos(a)*q,y+np.sin(a)*q,np.full(count,z-h*.15)]
 w=np.c_[np.sin(a),-np.cos(a),np.zeros(count)]*t[:,None]*.059
 top=root+np.c_[.63*np.cos(a)+.25,.63*np.sin(a),np.ones(count)]*t[:,None]
 v=np.stack([root-w,root+w,top],1).reshape(-1,3)
 put(v,np.arange(count*3).reshape(-1,3),c or pick(['717630','b7a443','7c8837','8d912d','718137']),act,False,GRASS,z,tag='Clumps')
def herbs(x0,x1,y0,y1,z,n=64,h=.24,act=GROW):
 for _ in range(n):
  x=R(x0,x1);y=R(y0,y1)
  grass(x,y,z(x,y) if callable(z) else z,R(.08,.34),R(.5,1.3)*h,act,int(R(17,36)))
def clump(at,r,col,act,z,n=28):
 # Closed leafy masses and tilted blades breaking the perimeter.
 rock(at,V(r)*.49,tinted(col,.13)*.79,act,False,LEAF,8,z)
 if not n:return
 n=411 if n>=90 else (156 if n>15 else n*2)
 a=R(0,pi*2,n);b=R(-.87,.94,n);d=np.sqrt(1-b*b)
 off=np.c_[d*np.cos(a),d*np.sin(a),b]
 base=at+off*V(r)*R(.51,1.08,(n,1))
 tip=base+(off+[.2,0,.12])*V(r)*R(.073,.292,(n,1))
 w=R(-.048,.048,(n,3))*r if n>120 else R(-.064,.064,(n,3))*r
 put(np.stack([base-w,base+w,tip],1).reshape(-1,3),np.arange(n*3).reshape(-1,3),tinted(col,.26),act,False,LEAF,z)
def tree(x,y,z,h,act=LATER,shape=0,detail=0):
 a=V([x,y,z])
 def limb(p,q,r,s):
  rod(p,q,r,'544334',act,False,BARK,top=s,n=7,base=z)
 if shape==1:
  limb(a,a+Z*h*.82,.027*h,.01*h)
  for j in range(6):
   q=.098*h*(1-.11*j)
   clump(a+Z*h*(.205+.136*j),[q,q,h*.155],pick(['454f27','3b4c29','333c24']),act,z,18)
  return
 if shape==2:
  limb(a,a+Z*h*.85,h*.041,h*.029)
  for i in range(16):
   u=i*2.4; b=V([cos(u),sin(u),0]);l=np.cross(Z,b)
   n=11;t=np.linspace(0,1,n)[:,None]
   v=a+Z*h*.81+h*t*(.37*b+Z*(.47+R(-.13,.08)-.54*t))
   w=.047*h*(np.sin(pi*t)*.88+.045)*l
   put(np.stack([v-w,v+w],1).reshape(-1,3),grid(n,2),tinted('748433',.36),act,False,LEAF,z)
  return
 olive=shape==3
 col=['747c4d','858957','596235','99a572'] if olive else ['485e29','536530','69712b','637e35']
 f=V([x+.042*h,y,z+h*.37]);l=.107 if olive else .054
 limb(a,f,l*h,l*.7*h)
 if olive:
  for k in range(9):
   b=V([cos(k*.698),sin(k*.698),0])
   root=a+.092*h*b
   mid=a+h*(.145*Z+R(.057,.10)*b)
   limb(root,mid,h*.045,h*.04)
   limb(mid,f+.06*h*b,h*.04,h*.026)
   limb(a+h*R(.174,.295)*b,mid,h*.015,h*.031)
 n=7 if detail else 5
 for i in range(n):
  u=2*pi*i/n+R(-.34,.34);b=V([cos(u),sin(u),0])
  joint=f+h*(b*R(.096,.208)+Z*R(.016,.25))
  limb(f,joint,.039*h,.022*h)
  for j in range(3 if detail else 1):
   end=joint+h*(b*R(.016,.19)+Z*R(.049,.25)+np.cross(Z,b)*R(-.16,.16))
   limb(joint,end,h*.021,h*.008)
   for k in range(2 if detail else 1):
    r=R(.082,.143) if detail else .199
    v=end+h*R(-.042,.042,3)
    clump(v,V([r,r,r*.95])*h,pick(col),act,z,98 if detail else 27)
def spoil(x0,x1,y0,y1,z,n=48,s=.42,act=CHIPS,c=rough):
 for j in range(n):
  x=R(x0,x1);y=R(y0,y1)
  a=R(.18,1.26)*s
  zz=z(x,y) if callable(z) else z
  if j%4:
   rock([x,y,zz+a*.14],[a,a*.7,a*.47],tinted(c,.35),act,n=5,base=zz)
  else:slab([x,y,zz+a*.12],[2*a,1.2*a,.97*a],tinted(c,.28),act,yaw=R(0,pi),bevel=.16*a,worn=.043*a,base=zz)

