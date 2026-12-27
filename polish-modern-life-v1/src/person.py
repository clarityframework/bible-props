"""A clothed adult in local +Y. Anatomical landmarks travel with the surface."""
from kit import *

X,Y,Z=np.eye(3)
D=(-1,1)
JOINT={}
MOVING={}
STYLE={
 'ward':('885940','3d424a','332824'),
 'tea':('405562','464044','2f2621'),
 'wake':('202128','212125','664939'),
 'rail':('89644d','423e3a','251c17'),
 'chapel':('485c49','88755c','c1bfb2'),
 'sedan':('344156','343036','29221e')}
def dye(value):
 return (np.frombuffer(bytes.fromhex(value),'u1')/255)**1.83
skin=V([.631,.347,.226])
def oval(n,mat,p,r,c,k=16,m=0):
 a,b=np.meshgrid(np.linspace(0,2*pi,k+1),np.linspace(-1.57073,1.57073,k//2+1))
 q=np.stack([np.cos(a)*np.cos(b),np.sin(a)*np.cos(b),np.sin(b)],2)
 add(n,mat,q*r,grid(*a.shape),np.stack([a*.087,b*.127],2),c,unit(q/r).reshape(-1,3),m,p)
def span(n,mat,p,q,r,t,c,tex=0):
 p,q=V(p),V(q);L=np.linalg.norm(q-p)
 a,z=np.meshgrid(np.linspace(0,2*pi,25),np.linspace(0,1,23))
 size=(r+(t-r)*z)*(1+.091*np.sin(z*pi))
 size+=tex*(.0043*np.sin(17*z+2*np.sin(4*a)+a)+.0035*np.sin(23*z+3*a)+.0021*np.cos(11*a+z*3))
 x=np.stack([size*np.cos(a),size*np.sin(a),L*z],2)
 add(n,mat,x,grid(*a.shape),np.stack([a*r,z*L],2),c,rot=frame(q-p),pos=p)
def face(origin,mat,k,r,shade):
 brown=V([.123,.055,.029]); hair=shade
 def point(u,v,w):return origin+mat@V([u,v,w])
 # Curved jaw, cheek, brow and cranium sections.
 rows=V([[-.118,.025,.036,.049],[-.109,.051,.055,.039],[-.086,.069,.079,.021],[-.061,.078,.09,.009],[-.032,.087,.098,.001],[-.004,.089,.101,-.004],[.017,.09,.103,-.003],[.052,.09,.1,-.005],[.077,.083,.089,-.012],[.099,.065,.071,-.018],[.12,.033,.038,-.017],[.125,.0006,.001,-.01]])
 z,w,d,y=rows.T
 a=np.linspace(0,pi*2,49)
 xx=w[:,None]*np.cos(a)
 yy=y[:,None]+d[:,None]*np.sin(a)
 zz=np.broadcast_to(z[:,None],xx.shape)
 h=np.stack((xx,yy,zz),2)
 add('Head','Face',h,grid(*xx.shape),h[:,:,:2],skin,rot=mat,pos=origin)
 for s in D:
  oval('Head','Face',point(s*.087,-.012,-.032),[.016,.023,.034],skin*.89,14,mat)
  oval('Head','Face',point(s*.1,-.007,-.033),[.004,.012,.02],skin*.56,12,mat)
  brow=[];lid=[]
  for t in np.linspace(0,1,8):
   j=.014+.041*t
   v=.097-.202*j-.009*t*t
   brow.append(point(s*j,v+.002,.004+.005*sin(t*pi)))
   lid.append(point(s*j,v,-.012-.004*sin(t*pi)))
  tube('Head','Face',brow,.0037,hair,7)
  tube('Head','Face',lid,.00191,brown,6)
  if k=='chapel':
   ring('Head','Steel',point(s*.036,.094,-.015),.03,brass,.0018,mat@axis(pi/2))
   tube('Head','Steel',[point(s*.065,.092,-.013),point(s*.095,.028,-.005),point(s*.094,-.02,.004)],.0022,ink,6)
 oval('Head','Face',point(0,.103,-.025),[.013,.017,.029],skin*.974,12,mat@axis(.39))
 oval('Head','Face',point(0,.111,-.042),[.018,.013,.01],skin,14,mat)
 tube('Head','Face',[point(-.024,.095,-.066),point(0,.101,-.064),point(.024,.095,-.066)],.0028,brown,6)
 def hood(a,v):
  phi=(-.22+.89*np.sin(a))*(1-v)+v*1.568
  return np.stack([.098*np.cos(a)*np.cos(phi),.115*np.sin(a)*np.cos(phi)-.012,.139*np.sin(phi)],-1)
 a,b=np.meshgrid(np.linspace(0,2*pi,69),np.linspace(0,1,19))
 h=hood(a,b);add('Head','Knit',h,grid(*a.shape),np.stack([.097*a,.15*b],2),hair,rot=mat,pos=origin)
 if k=='rail':
  oval('Head','Knit',point(-.018,-.122,.011),[.082,.079,.085],hair,24,mat)
  ring('Head','Knit',point(-.017,-.128,.012),.079,umber,.005,mat@axis(pi/2))
 if r:
  for j in range(123):
   aa=j*2.398
   v=np.linspace(-.046,.949,15)
   line=hood(aa+.518*v,v)
   line*=1.018+.018*sin(8*aa)
   tube('Head','Knit',origin+line@mat.T,.0014+.00063*sin(7*aa),hair*(1+.387*cos(aa*13)),5)
def palm(side,n,p,direction,up,roundno):
 f=unit(direction);t=unit(np.cross(f,up));u=np.cross(t,f)
 m=V([t,f,u]).T
 oval('Hand surface','Hand',p+f*.045,[.044,.058,.019],skin,20,m)
 JOINT[n+'Hand']=p
 for j,(tag,span_) in enumerate(zip(('Index','Middle','Ring','Pinky'),(.074,.082,.075,.058))):
  k=(j-1.5)*.0192*(-side)
  v=p+f*(.084-.003*abs(j-1.5))+k*t
  radius=.0095-.00059*max(0,j-1)
  for i,(l,a) in enumerate(zip((.442,.327,.231),(.059,.315,.579))):
   JOINT[n+tag+str(i+1)]=v
   w=v+span_*l*unit(f*cos(a)-u*sin(a)+k*t*2.92)
   pole('Hand surface','Hand',v,w,radius,skin,12,radius*.963)
   oval('Hand surface','Hand',w,[radius]*3,skin,12)
   if i==2 and roundno:
    oval('Hand surface','Hand',w-.005*f+.008*u,[radius*.649,.007,.0017],skin*[1.1,1.11,1.25],10,m@axis(-.4))
   v=w;radius*=.932
  JOINT[n+tag+'4']=v
 a=p+.033*f+side*.026*t
 b=a+.037*f+side*.028*t-u*.008
 c=b+.031*f-side*.001*t-u*.016
 for j,(l,h) in enumerate([(a,b),(b,c)]):
  pole('Hand surface','Hand',l,h,.016-j*.004,skin,12,.013-j*.003)
  oval('Hand surface','Hand',h,[.013-j*.002]*3,skin,14)

def actor(k,location,angle,level):
 coat,denim,hair=map(dye,STYLE[k])
 joint=JOINT;joint.clear();MOVING.clear()
 root=V(location);car=k=='sedan';clean=k=='chapel';seated=k not in ('wake','chapel')
 z=.596 if car else .548 if seated else .958
 floor=.2445 if car else 0
 pitch={'ward':.287,'tea':.11,'wake':-.015,'rail':.049,'chapel':.265,'sedan':.097}[k]
 shift=.438 if not car else .37
 H=.402 if car else .465
 n=V([0.,0.,z])
 joint['Hips']=n
 shoulder=n+V([0,pitch*H,H])
 with at(root,angle):
  for side in D:
   label='Left' if side==1 else 'Right'
   # Looking towards +Y, anatomical left is -X.
   label='Right' if side==1 else 'Left'
   hip=n+side*.091*X
   knee=V([side*(.103 if car else .127),shift if seated else .045,.558 if car else .532 if seated else .503])
   ankle=V([side*(.109 if car else .141),(.486 if car else .47) if seated else -.009+side*.04,floor+.093])
   joint[label+'Thigh']=hip;joint[label+'Knee']=knee;joint[label+'Foot']=ankle;joint[label+'Toe']=ankle+.155*Y-.061*Z
   span('Trousers','Coat',hip,knee,.09,.073,denim,level>.5)
   oval('Trousers','Coat',knee,[.074,.075,.078],denim,21)
   span('Trousers','Coat',knee,ankle,.073,.059,denim,level>0)
   shoe=ankle+.054*Y-.047*Z
   oval('Shoes','Ink',shoe,[.064,.148,.046],V(ink)*.64,24)
   oval('Shoes','Ink',shoe-.028*Z,[.066,.149,.018],V(ink)*.39,24)
   oval('Shoes','Ink',ankle-.009*Z,[.061,.072,.065],V(ink)*.7,16)
  oval('Trousers','Coat',n,[.191,.141,.101 if not car else .091],denim,26)
  # Shaped knit jacket with shoulder cap and asymmetric bunching at the waist.
  a,v=np.meshgrid(np.linspace(0,2*pi,69),np.linspace(0,1,46))
  w=np.interp(v,[0,.13,.43,.68,.859,.938,1],[.184,.199,.179,.205,.224,.189,.073])
  d=np.interp(v,[0,.166,.633,.86,1],[.115,.144,.154,.139,.074])
  cr=.0049*np.cos(11*a+v*2.4)+.0057*np.sin(21*v+1.7*np.sin(a*4.))
  if level>=1:
   cr+=.013*np.sin(44*v+4*np.cos(3*a))*(1-v)**2+.0055*np.sin(9*a-7*v)
  w+=cr;d+=cr
  rise=v*(H+.097)-.065
  p=np.stack([w*np.cos(a),d*np.sin(a)+pitch*rise,z+rise],2)
  add('Jacket coat','Knit',p,grid(*a.shape),np.stack([a*.165,v*.529],2),coat)
  for line in (p[:,17],p[-2],p[2]):
   tube('Jacket coat','Coat',line,.0041,coat*.484,7)
  collar=shoulder+.036*Z
  span('Neck','Face',shoulder-.019*Z,collar+[0,.041,.098],.061,.06,skin)
  tilt={'ward':-.731,'rail':-.023,'chapel':-.488,'sedan':-.617,'tea':-.327,'wake':-.163}[k]
  glance={'ward':.238,'rail':1.073,'chapel':.165,'sedan':-.168}.get(k,0)
  head=collar+V([0,.093 if k in ('ward','chapel','sedan') else .036,.103 if k in ('ward','sedan') else .143])
  face(head,spin(glance)@axis(tilt)@roll(.124 if k=='ward' else .022),k,level,hair)
  if k=='rail':
   oval('Scarf','Knit',collar,[.175,.171,.087],wine,26)
   for i in range(4):
    line=V([[.16*cos(a),.153*sin(a),.014*i+.014*sin(2*a)] for a in np.linspace(0,2*pi,52)])
    tube('Scarf','Knit',collar+line,.021,V(wine)*(.69+.1*i),11)
  for s in D:
   label='Right' if s==1 else 'Left'
   b=shoulder+V([s*.187,0,-.047])
   e=V([s*.228,.089,z+.121]);w=V([s*.122,.321,z+.151])
   if k=='sedan':
    e=V([s*.184,.065,.739]);w=V([s*.045,.296,.924])
   if k=='tea':
    e=V([s*.213,.097,.792]);w=V([s*.176,.351,.808])
   if k=='rail':
    e=V([s*.221,.058,.705]);w=V([s*.124,.298,.651])
   if k=='ward':
    e=V([s*.236,.14,.719]);w=V([s*.122,.361,.684])
   if k=='wake':
    e=V([s*.209,.031,1.108]);w=V([s*.206,.101,.837])
   if clean:
    e=V([s*.235,.206,1.096]);w=V([s*.174,.408,.996])
   joint[label+'UpperArm']=b;joint[label+'Elbow']=e
   oval('Sleeve','Knit',b,[.08,.084,.081],coat,20)
   span('Sleeve','Knit',b,e,.079,.064,coat,level>0)
   oval('Sleeve','Knit',e,[.065]*3,coat,18)
   f=unit(w-e)
   span('Sleeve','Knit',e,w-.021*f,.064,.044,coat,level>0)
   span('Sleeve','Knit',w-.044*f,w-.005*f,.049,.04,coat*.766)
   span('Hand surface','Hand',w-.03*f,w+.031*f,.028,.029,skin)
   u=X*s if k in ('wake','sedan') else Z
   aim=V([-.193*s,.242,1]) if car else f
   if clean:aim=unit(f+.221*Z)
   if k=='wake':aim=unit(f+.149*Y)
   palm(s,label,w,aim,u,level)
  if k=='ward':
   t,a=np.meshgrid(np.linspace(-1,1,55),np.linspace(-.04,1,48))
   over=np.clip((a-.529)*2.124,0,1)
   fy=np.minimum(a,.53)+.042*over+.011*np.sin(11*t+.31*a)
   fz=.649-.481*over-.047*t**6-.013*np.exp(-14*t*t)+.011*np.cos(13*t+5*a)
   if level:fz+=.006*np.sin(22*t+3*a)+.004*np.cos(31*a+t*4)
   q=np.stack([t*(.241+.033*a),fy,fz],2)
   fabric("Blanket",q,"Cotton",V([.371,.55,.557]),1,.004,([-2,-3,-7],ivory))
 for key,val in joint.items():joint[key]=spin(angle)@V(val)+root
 return joint.copy()
