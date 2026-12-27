from forms import *
from layout import *
SALT=V([.79,.62,.37])
def ramp(a,b,x):
 v=np.clip((x-a)/(b-a),0,1);return v*v*(3-2*v)
def bed(s,name,x,y,z,base,colour,k=SOIL):
 # Closed ground with a common perimeter for the bed, sides and lid.
 p=xyz(x,y,z)
 s.grid(name,k,p,x,y,colour)
 b=p.copy();b[:,:,2]=base
 s.grid(name,k,b[::-1],x[::-1],y[::-1],dark)
 for edge in (p[0],p[-1,::-1],p[::-1,0],p[:,-1]):
  q=edge.copy();q[:,2]=base
  strip=np.stack([edge,q],0)
  s.grid(name,k,strip,strip[:,:,0],strip[:,:,2],dark)
def rock(s,p,d,k=LEDGE,hue=V([.237,.152,.086]),name="Outcrop",n=3):
 s.solid(name,k,p,d,s.r.uniform(-.46,.46),hue*s.r.uniform(.71,1.12),.39,.098,n)
def shelf(s,level,k):
 a=dict(deep=(-2.061,-5.258,1.552),glass=(-4.318,-10.031,0),city=(1.901,-3.026,0))[k]
 x,y,h=a
 w,d=(4.53,4.526) if k=='deep' else (4.1,4.719) if k=='glass' else (13.741,7.32)
 t=h+3.5 if k=='deep' else h+1.3 if k=='glass' else 18.677
 m,n=np.meshgrid(lin(-1,1,53),lin(-1,1,41))
 rim=ramp(.56,1,np.maximum(abs(m),abs(n)))
 rough=(.04*s.r.normal(0,1,m.shape)+.094*sin(m*17)*cos(n*12))
 top=h+rim*(rough-.11)
 X0=m*w/2+x;Y0=n*d/2+y
 bed(s,"Promontory",X0,Y0,top,h-t,V([.157,.119,.091])*(1+rough[:,:,None]*1.762),LEDGE)
 for i in range(16*level):
  b=s.r.uniform(0,2*pi)
  u,v=cos(b),sin(b)
  scale=1/max(abs(u),abs(v))
  e=s.r.uniform(.351,1.357)
  rock(s,[x+.5*w*u*scale,y+.5*d*v*scale,h-.464*e-.19],[.914*e,1.23*e,e],hue=dark*.94,n=3)
 if k=='glass':
  s.brick("Sea of glass",[0,17,-.607],[193.1,159.52,1.044],[.044,.174,.178],15)
def swell(x,y):
 r=np.random.default_rng(5466)
 v=.313*sin(.401*y+.092*x+1.22)+.233*sin(.842*y-.376*x)
 # Deep water spectrum, fixed sampling instant.
 for i in range(19):
  wave=18.9*.817**i*r.uniform(.91,1.127)
  k=2*pi/wave;d=r.uniform(-2.36,-.782)
  w=np.sqrt(9.81*k+.000072*k**3)
  v+=.126*r.uniform(.66,1.14)*np.cos(k*(cos(d)*x+sin(d)*y)+r.random()*2*pi-w*1.68)/k
 return v+np.maximum(v,0)**2*.36
def ocean(s,l):
 shelf(s,l,"deep")
 u=lin(-1,1,341);v=lin(0,1,294)
 x,y=np.meshgrid(26*u+43*u**5, -12+32*v+96*v**5)
 a=swell(x,y)
 if l>1:
  radius=np.hypot((x-2.)*.921,y-15.3)
  a+=.973*np.sin(1.85*radius)*np.exp(-.032*(radius-4.8)**2)
 bed(s,"Billows",x,y,a,-3.332,xyz(.047+.042*a,.138+.044*a,.153+.046*a),17)
 # A dark, never fully readable mass rising from spray. No identifying head or face.
 t,w=np.meshgrid(lin(0,2*pi,76),lin(0,1,66))
 h=8.19 if l==1 else 6.511
 z=-1.676+h*w
 diameter=((1.02-w)**.433)*(1.+.146*np.sin(w*11+1.2*np.sin(t*3))+.051*np.sin(7*t+23*w))
 diameter*=1+.104*sin(13*t+2.9*w)+.037*sin(24*t-24*w)
 p=xyz(.961+4.607*diameter*np.cos(t)+1.472*np.sin(4*w),15.15+3.51*diameter*np.sin(t),z)
 s.grid("Shape",DARK,p,t,w,[.018,.028,.036])
 for i in range(16):
  q=V([s.r.uniform(-.34,2.0),15.6,s.r.uniform(.136,1.432)])
  b=s.r.uniform(.941,2.2)
  q+=V([s.r.uniform(-2.6,3.15),s.r.uniform(-1,2),.92])
  Scene.ball(s,'Rising mass',DARK,q,[b,.86*b,b*1.179],[.019,.038,.051],n=20)
 if l>1:
  for sign in [-1,1]:
   for i in range(24):
    xx=sign*s.r.uniform(6.618,27.183)
    hh=s.r.uniform(.7,6.833)
    rock(s,[xx,36+abs(xx)*.46,hh*.37-1.42],[6,6,hh+4],hue=dark)
def crags(s,city=False):
 # The meandering centre and quadratic relief are adapted to a short valley.
 x,y=np.meshgrid(lin(-1,1,171),lin(0,1,167))
 if city:
  x=438*x;y=y*269-14
  z=-8.6+11*(.31*np.sin(x*.062+y*.065)+.34*cos(x*.102-y*.016))**2
 else:
  x=x*(26+109*y**2);y=y*(33+124*y**2)-10;z=0.
 a=x-1.91*np.sin(y*.178)-5.3*np.sin(y*.046)
 m=abs(a)
 ridge=abs(.49*sin(.106*x+.044*y)+.283*cos(.256*x-.19*y)+.133*sin(.436*x+.284*y))
 hills=(137 if city else 34)*(.43+.46*ridge+.091*sin(.21*y))**2
 z+=(hills*ramp(31 if city else 4.8,140 if city else 17,m+1.4*ridge)*ramp(-9,56 if city else 3,y))
 if not city:
  z+=((.31*ridge+.179*sin(x*1.32+y*.35)+.041*sin(2.7*x+2.43*y))*ramp(9,23,y))+.07*s.r.normal(0,1,x.shape)*ramp(7,16,y)
  z+=ramp(47,133,y)*9
 if not city:
  z*=np.maximum(ramp(11.1,14.72,y),ramp(4.91,7.84,abs(x)))
 else:
  z=np.maximum(-11,z*.43+1.91*sin(.051*x+1.784))
  z-=.18*x*ramp(-235,-97,x)*ramp(4,-49,x)*ramp(-9,21,y)
 bed(s,"Valley bed",x,y,z,-18 if city else -2.332,(V([.231,.138,.109]) if city else V([.464,.269,.127]))*(.968+.22*ridge[:,:,None]),SOIL)
def bones(s,l):
 crags(s)
 rng=s.r
 white=V([.811,.717,.526])
 for j in range(89*l):
  x=rng.uniform(-1,1);y=rng.uniform(-5.1,10.6)
  if -.6<y+2.05<.6 and (abs(x*5+1.82)<.67 or abs(x*5+2.86)<.67):continue
  h=rng.uniform(.071,.382) if abs(x)<.75 else rng.uniform(.46,1.277)
  rock(s,[x*5,y,-.094*h],[h*.886,h*.574,h*.581],hue=SALT*.53,n=3)
 def femur(o,d,r,c):
  a=o+d*r*.448;b=o-d*r*.448
  s.bar('Long bones',a,b,.022*r,c,CLAY,10,.026*r)
  for v in (-1,1):
   f=o+d*(.411*r*v)
   for j in [-1,1]:
    p=f+.023*j*r*np.cross(d,Z)
    s.ball("Condyle",p,[.049*r,.035*r,.034*r],c*.926,9,CLAY)
 for j in range(53+l*46):
  a=rng.uniform(-pi,pi)
  if j<6:x,y=[(.802,-4.411),(-.54,-3.386),(.735,-2.74),(-1.31,-3.1),(.396,-4.133),(-.434,-4.612)][j]
  else:
   y=rng.uniform(-3.61,9.73);x=rng.uniform(-4.62,4.637)
   if -2.753<y<-1.42 and -3.43<x<-1.181:continue
  r=rng.uniform(.351,.568)
  d=V([cos(a),sin(a),.012])
  femur(V([x,y,.023*r]),d,r,white*rng.uniform(.761,1.027))
 for j in range(13+6*l):
  x,y=rng.uniform(-3.9,4),rng.uniform(.33,9.5)
  if j<4:x,y=[(.42,-3.556),(-.92,-2.841),(1.72,-1.031),(.79,.014)][j]
  p=V([x,y,rng.uniform(.044,.076)])
  a=1.11 if j==0 else rng.uniform(-2.213,2.486);u=V([cos(a),sin(a),0]);fw=np.cross(u,Z)
  m=yaw(a)
  ivory=white*rng.uniform(.721,.968)
  def ellipse(n,pos,r,col):
   Scene.ball(s,n,CLAY,pos,r,col,m,n=16)
  ellipse("Cranium",p,[.088,.118,.093],ivory)
  ellipse("Temporal",p-.029*Z,[.095,.087,.072],ivory*.858)
  ellipse("Maxilla",p+fw*.077-.044*Z,[.06,.077,.041],ivory*.836)
  if l>1 or j<8:
   for sign in [-1,1]:
    ellipse("Cheek",p+fw*.091+u*.062*sign-Z*.023,[.026,.046,.022],ivory*.751)
    ellipse("Orbit",p+fw*.104+u*.041*sign,[.029,.016,.026],void*.71)
    ellipse("Brow ridge",p+fw*.094+u*.04*sign+.026*Z,[.034,.013,.011],ivory*.827)
    for i in range(4):
     ellipse("Incisor",p+fw*(.149-.0023*i*i)+u*(.006+.011*i)*sign-.064*Z,[.0054,.009,.014],ivory*.92)
   ellipse("Nasal",p+fw*.143-.032*Z,[.012,.012,.018],void*.771)
  if j<3 or l>=3:
   p0=V([x,y,0])-fw*.52
   for n in range(8):
    ang,t=np.meshgrid(lin(0,2*pi,7),lin(-1.745,1.756,17))
    r=.076+.037*sin(n*.414)+rng.uniform(-.006,.01)
    line=p0-n*.024*fw+(r+.006*cos(ang))[...,None]*(np.sin(t)[...,None]*u+np.cos(t)[...,None]*Z)+.009*sin(ang)[...,None]*fw
    s.grid("Ribs",CLAY,line,ang,t,white)
 for j in range(84):
  y=rng.uniform(2,49);x=(1 if j%2 else -1)*rng.uniform(7,15)+1.91*sin(y*.178)+5.3*sin(y*.046)
  h=rng.uniform(1.494,7.201)
  rock(s,[x,y,h*.328],[4.9,6.377,h],hue=V([.403,.201,.094]))
