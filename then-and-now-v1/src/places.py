"""Seven matched views. Local metres, +Z up. All edges are generated here."""
from garden import *
names=['south','olive','shore','pool','rome','lyon','ephesus']
ja=['神殿の丘の南の段','ゲッセマネの園','ガリラヤ湖の北岸','シロアムの池','ローマの円形競技場','リヨンの三ガリア円形劇場','エフェソの大劇場']
# Eye, look, horizontal 36 mm lens equivalent, standing position, sun vector
views=[
 ([-13,-17.6,6.6],[1.,14.5,11.51],23.2,[.1,-2,8],[-.87,-.57,.63]),
 ([-4.1,-9.5,2.03],[.94,4.,2.54],38,[.36,-3.7,24],[.89,-.52,.51]),
 ([11.,-10.5,3.57],[-3.8,6.9,.86],35,[1.24,-4.82,14],[.75,-.6,.52]),
 ([-22,-7.1,4.3],[-1.,3.7,1.46],38,[-36.79,-1.5,45],[-.94,-.44,.83]),
 ([78,-198,8.9],[8.,-21,23],29,[0,-104,15],[-.78,-.61,.65]),
 ([-27.4,-33.1,13.8],[2,16,5.02],32,[-3,-17,0],[-.94,-.42,1.23]),
 ([-62,6.,29],[6,20,12.6],27,[-.4,4,0],[.86,-.38,.63])]
def arch(x,y,z,r,thick,depth,c,act,known=False,n=14,mat=STONE,spandrel=False):
 # Semicircular voussoirs. Local X is the span, Y points through the opening.
 for j in range(n):
  a=(j+.009)*pi/n;b=(j+.991)*pi/n
  def edge(t,u):
   return [u*cos(t),u*sin(t)]
  v=V([edge(a,r),edge(b,r),edge(b,r+thick),edge(a,r+thick)])
  def pack(v,k):
   w=V([[x+u,y+d,z+h] for d in [-depth/2,depth/2] for u,h in v])
   put(w,cube,k,act,known,mat)
  pack(v,tinted(c,.124))
  if spandrel:
   t=r+thick+.062
   pack([v[3],v[2],[v[2,0],t],[v[3,0],t]],tinted(c,.1))
def dome(x,y,z,r,h,c,act,mat=METAL):
 n=26;a=circle(n); t=np.linspace(0,1.54,9)
 p=np.vstack([np.c_[x+a[:,0]*r*cos(b),y+a[:,1]*r*cos(b),np.full(n,z+h*sin(b))] for b in t])
 put(p,rings(n,len(t)),c,act,False,mat,z)
def column(x,y,z,h,r=.31,c=beige,act=KEEP,known=False,mat=MARBLE):
 box([x,y,z+.18*r],[2.8*r,2.8*r,.36*r],c,act,known,mat)
 for hh,t in ((.41,1.22),(.68,1.08)):
  rod([x,y,z+hh*r],[x,y,z+(hh+.25)*r],r*t,c,act,known,mat,n=14)
 rod([x,y,z+.28*r],[x,y,z+h-r*.7],r,tinted(c,.1),act,known,mat,top=.81*r,n=14)
 rod([x,y,z+h-r*.94],[x,y,z+h-.27*r],r*.88,c,act,known,mat,top=r*1.34,n=13)
 box([x,y,z+h-r*.135],[2.95*r,2.95*r,.27*r],c,act,known,mat)
def town(x0,x1,y,z,n,act=BUILD,floors=3,c=beige):
 w=(x1-x0)/n
 for i in range(n):
  x=x0+w*(i+.5);v=y+R(-2,2);h=max(1,floors+int(R(-1.95,1.95)))*3.1
  box([x,v,z+h/2-1],[w-.1,6.,h+2],tinted(c,.25),act,False,PLASTER,base=z-2)
  box([x,v,z+h],[w+.16,6.23,.28],pick(['ad7254','a65935','d7b38c']),act,False,BRICK,base=z-2)
  for j in range(round(h/3.1)):
   for q in np.arange(x-.5*w+1.,x+.5*w-.31,2.35):
    box([q,v-3.046,z+j*3.1+1.65],[1.03,.11,1.62],pick(['494441','615b56','3b4549']),act,False,PLASTER,base=z-2)
def south():
 box([0,4,-1.1],[120,68,2.17],'a98053',mat=EARTH)
 paving(-22,22,-12,0,0,'c8ae91',1.43,1.13)
 y=0
 for j in range(30):
  d=.395 if j%2==0 else .875;z=.201*(j+1)
  x=-17.6
  while x<17.56:
   a=min(R(.95,2.32),17.6-x)
   if 17.6-x-a<.53:a=17.6-x
   edge=abs(x+(.5*a))>12.5 or x>8.7
   lost=edge and R()<.61
   slab([x+.5*a,y+d*.5,z-.11],[a-.009,d-.002,.22],tinted('d4ba9a',.21),DROP if lost else KEEP,not lost,worn=.009,bevel=.041,tag='Steps')
   x+=a
  box([0,y+.5*d,(z-.22)*.5-.04],[35.1,d,z-.22+.065 if z>.22 else .043],'ac8968',KEEP,False,EARTH)
  for s in (-1,1):
   x=s*R(10.1,16.7)
   spoil(x-.7,x+.7,y+.1,y+d-.07,z-.18,5,.25)
   herbs(x-1,x+1,y+.032,y+d-.045,z-.035,4,.38)
  if j in [3,8,9,13,17,22,27,28]:herbs(-11.5,9,y+d-.07,y+d-.01,z,8,.16)
  y+=d
 box([0,21.2,3.007],[96,4.4,6.03],limestone,known=True)
 paving(-25,25,y,22.1,6.03,'e1c4a1',1.8,.89,known=True)
 # Principal openings. Lower returns align between periods.
 xs=[-5.6,0,5.6];w=4.03
 for a,b in [(-39,-7.615),(-3.585,-2.015),(2.015,3.585),(7.615,39)]:
  wall(a,b,22.58,6.03,4.31,2.18,'c6a581',KEEP,True,w=2.35,course=.87,boss=True)
  wall(a,b,22.58,10.34,3.16,2.17,'ceae87',KEEP,False,w=1.87)
 for x in xs:
  box([x,25,9.2],[8.58,.48,8.87],'35261d',KEEP,False,WOOD)
  box([x,25,12.007],[4.03,6.9,3.003],'b79270',DROP)
  slab([x,22,10.66],[4.68,1.46,.76],beige,DROP)
  wall(x-w*.5,x+w*.5,22.59,6.03,7.47,1.86,'b79c79',BUILD,True,w=.94,course=.48)
  arch(x,21.32,10.27,w*.49,.59,.61,'e3c69b',BUILD,True,17)
  for s in (-1,1):
   slab([x+s*2.13,21.35,10.20],[.82,.61,.25],'ddbc96',BUILD,True)
 wall(-39,39,22.63,13.5,3.99,2.38,'d0b48e',KEEP,False,w=2.5,course=.77)
 wall(-39,39,22.60,17.49,2.97,2.34,'d6bc96',BUILD,False,w=1.08,course=.51)
 for x in range(-36,38,2):box([x,21.95,20.89],[1.38,1.,.87],tinted(beige),BUILD)
 for x in np.arange(-33,34,3.36):
  column(x,22.55,17.49,7.45,.54,beige,DROP)
  box([x,22.55,25.35],[3.348,2.1,.89],'bc926e',DROP)
  box([x,22.55,25.98],[3.35,2.4,.44],beige,DROP)
 box([-24,29,21.63],[23,14,3.9],limestone,BUILD,False,PLASTER)
 dome(-21,30,23.56,6.9,5.79,'5a6660',BUILD)
 wall(17.55,45.,19.47,0.,6.02,1.15,"b99975",KEEP,w=2.31,boss=True)
 wall(-45.,-17.55,19.47,0.,6.02,1.15,"b99975",KEEP,w=2.31,boss=True)
 for x in [-16.,16.]:
  earth(x-3.,x+3.,.01,18.4,lambda u,v:.316*v+np.cos(u*1.823)*.173+.061,"a38b6c",SILT,-.3)
 for s in (-1,1):
  for r in range(4):
   x=s*R(18.2,21.5);y=R(4.,17.)
   tree(x,y,0,R(5,9),LATER,1 if r%2 else 0)
  spoil(s*15.5-2,s*15.5+2,0,.76,0,25,.45)
  for j in range(16):
   x=s*11.8;y=.12+1.27*j;z=min(6.03,.201*(2*j+1))
   rod([x,y,z-.081],[x,y,z+.86],.032,iron,BUILD,mat=METAL)
   if j<15:
    for top in [.41,.86]:rod([x,y,z+top],[x,y+1.27,min(z+.402,6.03)+top],.028,iron,BUILD,mat=METAL)
 herbs(-18,18,-.54,-.05,0,70,.17)
def olive():
 box([0,3,-.45],[55,55,.90],'ad8159',mat=EARTH)
 # Large outcrop is a registration feature, not an identification of any particular boulder.
 for x,y,r in [(-3,-1.35,1.1),(-2.52,-.41,.75),(2.3,5,.66),(5.1,-1.2,.69)]:
  rock([x,y,r*.18],[1.12*r,.89*r,.55*r],tinted('b19c83'),tag='Outcrop')
 for j,(x,y) in enumerate([(-3.8,.4),(3.7,1.4),(-7.2,4.5),(-2.7,6.5),(2.9,7.4),(7.3,7.7),(-5.9,10.5),(5.4,10.8)]):
  tree(x+R(-1.1,1.1),y+R(-1.,1.),0,R(3.27,5.4),RETIRE,3,1)
  tree(x,y,0,R(4.1,5.9),LATER,3,1)
 for j in range(18):tree(R(-18,18),R(13,19),0,R(5.21,10),KEEP,pick([0,0,1]))
 wall(-22,22,12.8,0,1.16,.81,'9d8261',DROP,w=.92,course=.33)
 wall(-22,22,12.91,0,2.81,.97,'c4a582',BUILD,False,w=1.29,course=.48)
 spoil(-10,10,11.5,13.1,0,86,.42)
 for s in [-1,1]:
  x=s*1.07
  paving(x-.15,x+.15,-11,12,.135,'bfa689',.3,1.,BUILD)
  fence([x,-10],[x,12],.13,.674,spacing=1.42,c='434438',thick=.017,poles=3)
  a,b=sorted([x*1.21,x*8.9])
  earth(a,b,-10,11.71,lambda x,y:.118+.032*np.sin(x+y),'89603d',SILT,-.04)
  herbs(a,b,-6,12,.123,283,.29)
  herbs(a,b,-7,12,0,113,.48,RETIRE)
  for j in range(54):
   p=V([R(a,b),R(-5,9),.132])
   clump(p,[.21,.18,.21],'546c27',GROW,.11,8)
   for k in range(3):
    rock(p+[R(-.11,.11),R(-.12,.12),.163],[.049,.046,.07],pick(['c94138','efe7bd','c77277']),GROW,mat=LEAF,n=4,base=.116)
 paving(-.92,.92,-12,12,.045,'e5d2b2',.89,.68,BUILD)
 for j in range(8):
  x=-15+4.65*j
  box([x,21,4.21],[4.63,7,8.43],tinted(beige),BUILD)
  box([x,17.4,5.23],[2.45,.24,4.21],'494644',BUILD)
  arch(x,17.09,6.11,1.16,.37,.42,'e4cfad',BUILD)
  dome(x,20.41,8.42,2.30,1.18,'737469',BUILD)

def shore():
 # Beach rises gently inland; the village sits above a low basalt landing.
 earth(-63,63,-3.51,23,lambda x,y:-.066*(y+3)+.127*np.sin(.56*x+.14*y)-np.maximum(0,-y-2)*.267,'bfa579',n=149,m=92,rough=.027)
 box([0,-14,-.48],[126,24.59,.96],'b79971',mat=EARTH)
 box([0,5191,-.721],[56000,10388,.11],'3d818e',known=True,mat=LAKE)
 for x,y,r in [(-.42,5.41,.88),(.79,5.89,.61),(3.6,4.6,.45),(4.35,4.1,.36),(9.43,6.33,1.14),(-7.6,6.8,.78)]:
  rock([x,y,-.52],[1.3*r,.89*r,.74*r],tinted('514943'),KEEP,tag='Basalt')
 def beach(x,y):return -.066*(y+3)+.127*sin(.56*x+.14*y)
 spoil(-22,16,-2.7,10,beach,610,.184,KEEP,'695745')
 for i in range(19):
  x=R(-18,16);y=R(4,8)
  if x<1. or x>7.5:grass(x,y,beach(x,y),.49,.92,GROW,96,'94904d')
 low='675749'
 for j in range(12):
  for k in range(3):
   lost=j>=6 or k==0 and j in (0,3,4)
   slab([-6.2+1.01*k,1.+j,-.54],[1.,.999,1.424],tinted(low,.45),DROP if lost else KEEP,bevel=.11,worn=.03)
 spoil(-7.45,-3.7,6.28,14,beach,122,.45,CHIPS,low)
 earth(-8,-3,-1.9,6.5,lambda x,y:beach_n(x,y)+.16,'b39063',SILT,-1)
 # Curved plank-built hull, stowed oars; shortened range near the bow.
 n=26;xs=np.linspace(-1.,1.,n)
 for s in (-1,1):
  for j in range(6):
   p=[]
   for k in (j,j+.94):
    for x in xs:
     p.append([-1.95+1.27*s*(.19+.81*sqrt(k/6))*(1-.935*x*x),10.82+x*3.94,-.81+.149*k+.394*x**4])
   put(p,grid(2,n),tinted('905333'),RETIRE,False,WOOD,-1.71)
  rod([-1.95+s*.13,6.9,-.77],[-1.95+s*.112,6.79,.67],.068,'67412e',RETIRE,mat=WOOD,base=-1.71)
 for k in [-2.,-.1,1.98]:
  box([-1.95,10.82+k,.019],[2.41*(1-.935*(k/3.94)**2),.394,.077],'ae7845',RETIRE,False,WOOD,base=-1.71)
 rod([-2.14,8.2,.13],[-1.38,12.78,.18],.05,'684a32',RETIRE,mat=WOOD,base=-1.71)
 # Timber inspection landing and a promenade crossing the former compound.
 for y in range(1,19,3):
  for x in [-6.4,-4.]:rod([x,y,-2.],[x,y,1.53],.077,'6a5644',BUILD,base=-2.)
 for j in range(55):
  box([-5.2,.308*j,.656],[2.67,.301,.164],tinted('a18061'),BUILD,False,WOOD,base=-2.)
 for x in [-6.4,-4.]:fence([x,.02],[x,16.7],.73,1.03,spacing=2.3,base=-2.)
 fence([-6.39,16.7],[-4.,16.7],.73,1.03,base=-2.)
 for j in range(5):box([-5.2,-2.05+.433*j,.073*(j+1)],[2.74,.432,.146*(j+1)],'ac977d',BUILD)
 for x in [-15.1,-11.9,-9.1]:
  wall(x-1.65,x+1.53,-1.4,-.29,3.75,4.,low,DROP,w=.74,course=.39)
  box([x,-1.4,3.64],[3.37,4.22,.44],dust,DROP)
  box([x,.62,1.],[1.09,.07,1.95],'352c27',DROP,mat=WOOD)
 for x,y,h in [(-9.9,-3,7.2),(-12.87,-3.2,8.6),(12.6,-1,6.3)]:
  tree(x,y,-.17,h,LATER,2)
 tree(-11.2,-1.93,0,5.5,RETIRE,2)
 for x in [-14.,11.5]:
  herbs(x-1.5,x+1.6,-2.8,2.,beach,52,.77)
  spoil(x-1.2,x+1.6,-2.8,-.3,beach,30,.65,CHIPS,'585045')
 paving(-19,19,-6.85,-3.61,.063,'c2afa0',.81,.6,BUILD)
 fence([-19,-3.25],[-7,-3.25],0,1.03)
 fence([5,-3.25],[18,-3.25],0,1.03)
def beach_n(x,y):return -.066*(y+3)+.127*np.sin(.56*x+.14*y)
def pool():
 # A 69 m flight. Two broad intermediate landings after groups of five treads.
 d=0.
 for j in range(15):
  w=1.84 if j in [4,9] else .51
  z=.208*(j+1)
  box([0,d+w*.5,z/2-.15],[69,w+.002,z+.058],'977a61',KEEP,False,EARTH)
  x=-34.5
  while x<34.47:
   u=min(34.5-x,R(.77,2.46))
   if 34.5-x-u<.52:u=34.5-x
   lost=(x<-13 or x>9) and R()<.42
   slab([x+u*.5,d+w*.5,z-.117],[u-.009,w-.004,.234],tinted('d3b892',.24),DROP if lost else KEEP,not lost,bevel=.033,worn=.01,tag='Pool_edge')
   x+=u
  if j%2:herbs(-13,7,d+w-.1,d+w,z,8,.16)
  d+=w
 box([0,21.5,1.54],[80,22.43,3.08],rough)
 # A small independent inspection slab at datum on the upper walkway is placed outside the flight.
 paving(-35,35,d,17,3.12,'d7c5a4',1.31,1.36,known=True)
 box([0,-26,-.57],[69,52.,1.09],'b19776',mat=EARTH)
 box([0,-23,.451],[68.99,54.,.118],'3d8179',RETIRE,False,LAKE,base=-.74)
 for x in np.arange(-33,34,3.36):
  column(x,14.58,3.12,4.44,.38,beige,DROP)
  box([x,14.58,7.84],[3.359,1.32,.56],'d3af84',DROP)
  box([x,16.68,8.25],[3.359,6.74,.31],'ab6846',DROP,False,BRICK)
 wall(-38,38,22.7,3.08,3.45,1.1,'bf9c76',DROP,w=1.57)
 for i in range(13):
  x=R(-35.,35.)
  tree(x,R(17.,20.5),3.08,R(4.11,8.6),RETIRE,2 if i%3 else 1)
 def bank(x,y):
  return .19+.094*np.sin(1.8*x+.4*y)+np.maximum(0,-y-2.5)*.16+np.clip((x-4+y*.36)*.56,0,5.15)
 earth(-36,36,-31,12,bank,'987552',SILT,-1.3,n=122,m=77,rough=.088)
 spoil(-32,24,-3.,.8,bank,238,.33,SILT)
 spoil(-26,3,-2.3,.21,0.,78,.41,CHIPS)
 spoil(3.,13.5,-2.7,10.5,bank,211,.51,SILT)
 herbs(1.,14.,-1.,10.3,bank,191,.531)
 herbs(-30.,13.,-4.1,.17,bank,135,.32)
 wall(-35,6,13.55,3.07,2.86,1.11,'a89481',BUILD,w=.86,course=.39)
 fence([-28,12.89],[9.,12.89],3.12,1.21,poles=6)
 fence([-3,11.3],[11,11.3],3.12,.96)
 for i in range(9):
  x=-28+6.48*i
  tree(x,16.31,3.12,R(5,9.1),LATER,0,1)
  spoil(x,x+3,12.11,13.24,3.12,16,.29)
 for x in [10.75,16.19,17.4]:
  tree(x,6.6,bank(x,6.6)-.17,6.5,LATER,0,1)
 town(-44,49,32.,4.5,12,BUILD)
 town(-60,68,48.,9.4,13,BUILD)
 earth(-65,65,22,70,lambda x,y:3.02+(y-22)*.241+np.sin(.14*x),'89734d',KEEP)
 # Conjectural far return and surrounding slope.
 for side in (-1,1):
  x=24.19
  for step in range(15):
   w=1.84 if step in [4,9] else .51
   h=(step+1)*.208
   for u in range(20):
    slab([side*(x+w*.5),-1.04-u*2.08,h-.131],[w-.002,2.074,.262],tinted(limestone,.18),DROP)
   box([side*(x+w*.5),-20.8,h*.5-.14],[w,41.6,h-.014],rough,DROP)
   x+=w
 for x in [39.,42.,43.,55.,57.]:tree(x,7.1,0,9.,KEEP,1)
 for x in [38.,42.,51.]:tree(x,-4.,-.18,7.8,KEEP,2)
 wall(34.4,69.5,1.14,-.42,5.,2.71,"c4a78a",DROP,w=2.59)
 earth(34,172,-95,128,lambda x,y:(x-34)*.243+np.sin(.06*y)*1.77,"8c7b44",KEEP,n=56,m=89,rough=.34,mat=EARTH)
 town(31,106,22,1.8,13,BUILD,3)
 # Datum for standing at the dry corner, to the side of the pool.
 box([-36.,-2,-.361],[2.98,6.,.722],'bda386',known=False,tag='Survey')

def bay(a,b,t,u):return V([a*sin(t),-b*cos(t),0.]),V([a*sin(u),-b*cos(u),0.])
def strip(a,b,t,u,depth,z,h,c,act=KEEP,known=False,mat=STONE,tag=''):
 p,q=bay(a,b,t,u)
 s,r=bay(a+depth,b+depth,t,u)
 v=V([p,q,r,s])+Z*z
 put(np.vstack([v,v+Z*h]),cube,c,act,known,mat,tag=tag)
def bend(start,theta,centre):
 for i in range(start,len(data)):
  p,f,c,act,known,m,base,v,q,tag=data[i]
  a=spin(theta).T
  data[i]=(np.float32(p@a+centre),f,c,act,known,m,base,v@a+centre,q,tag)
def rome():
 # Exterior. The change in radius, not scale, exposes the inner walls at the breach.
 box([0,0,-.53],[480,480,1.014],'b5a185',mat=EARTH)
 box([0,-101,-.19],[78,27,.38],'b39877',mat=EARTH)
 for ring,(a,b,count) in enumerate([(94.5,78.,80),(87.2,70.7,80),(79.3,62.8,80)]):
  for j in range(count):
   t=j*2*pi/count;u=(j+1)*2*pi/count
   p,q=bay(a,b,t,u)
   w=np.linalg.norm(q-p);v=(p+q)*.5
   yaw=atan2((q-p)[1],(q-p)[0]);k=len(data)
   tone=['dac19f','aa7758','99725e'][ring]
   # The standing wall wraps around the north, ending just before this viewpoint.
   lost=not (6<=j<=49)
   for tier in range(3 if ring<2 else 2):
    floor=tier*11.45
    act=(DROP if (ring==0 and lost) or (ring==1 and lost and tier==2 and (j<6 or j>55)) else KEEP)
    if ring==2:
     box([0,1.,floor+5.7],[w+0.16,2.,11.46],tinted(tone,.22),act,False,BRICK)
     continue
    r=w*(.322 if ring==0 else .293);z=floor+6.63
    mat=STONE if ring==0 else BRICK
    for s in (-1,1):
     x=s*(w*.25+r*.5)
     box([x,1.96,floor+3.315],[w*.5-r+.031,3.92,6.63],tinted(tone,.12),act,True,mat)
    arch(0,1.91,z,r,.57,3.8,tone,act,True,8,mat,True)
    top=z+r+.631
    for s in (-1,1):
     dx=w*.5-r-.57
     box([s*(w-dx)*.5,1.91,(top+z)*.5],[dx+.044,3.81,top-z],tinted(tone),act,True,mat)
    box([0,1.76,(top+floor+11.45)*.5],[w+.04,3.54,floor+11.45-top],tinted(tone),act,True,mat)
    box([0,2.38,floor+11.21],[w+.21,6.11,.48],tinted('d7bf9b' if not ring else 'ac856e'),act,True,mat)
    if not ring:
     # Half-columns and three distinct horizontal cornices.
     x=-w*.5
     rod([x,0.,floor+.43],[x,0.,floor+9.48],.66,tinted('decaab'),act,True,MARBLE,.55,n=10)
     for zz,rad,hh in [(.41,1.63,.82),(9.4,1.62,.59),(9.82,1.86,.26)]:
      box([x,-.06,floor+zz],[rad,rad,.0+hh],beige,act,True)
     box([0,-.28,floor+10.12],[w+.04,.62,.21],'bea07f',act,True)
    else:
     box([-.49*w,1.11,floor+4.92],[1.05,3.13,9.87],tinted(tone),act,True,BRICK)
   if not ring:
    act=DROP if lost else KEEP
    for s in [-1,1]:
     box([s*(w+2.1)*.25,1.2,41.16],[(w-2.1)*.5+.036,2.44,13.63],tinted('ceb089'),act,True)
    for z,h in [(35.85,3.),(44.25,7.49)]:
     box([0,1.18,z],[2.13,2.45,h],tinted('d7bd9a'),act,True)
    if j%2:box([0,1.,38.91],[2.17,2.38,3.42],tinted('d4b38f'),act,True)
    box([-w*.5,-.18,40.79],[1.19,.67,12.88],beige,act,True)
    for z in (45.92,47.51):box([0,-.43,z],[w+.15,1.09,.56],beige,act,True)
    for x in (-.31*w,0,.31*w):box([x,-.47,44.31],[.66,1.37,.59],limestone,act,True)
    if j%3==0:rod([-.32*w,-.52,44.52],[-.32*w,-.52,52],.124,'896543',RETIRE)
    if j==5 or j==50:
     side=1 if j==5 else -1
     for ix in range(8):
      h=46.-4.17*ix
      box([side*w*(.48-ix*.125),1.43,h*.5],[w*.144,5.32,h],tinted('ac7653'),BUILD,True,BRICK)
   bend(k,yaw,v)
 for j in range(80):
  t=j*pi/40;u=t+pi/40
  strip(94.65,78.15,t,u,10,0.,.39,tinted('d4c4ad'),KEEP,True)
  strip(105,88.5,t,u,16,-.28,.32,tinted('69645d'),BUILD,False,EARTH)
  strip(105,88.5,t,u,13,-.28,.30,tinted(dust),RETIRE,False,EARTH)
  if j<6 or j>50:
   p,q=bay(101.3,84.8,t,u)
   fence(p[:2],q[:2],.39,1.56,poles=6)
   p,q=bay(93.,76.5,t,u)
   for k in range(4):
    v=p+(q-p)*R()
    spoil(v[0]-.9,v[0]+.9,v[1]-1,v[1]+1,0,3,.93)
   grass(p[0],p[1],.05,1.52,1.04,GROW,59)
   strip(90.,73.5,t,u,4.41,-.42,.73,'9f8060',SILT)
 for x,y in [(-62,-111),(-70,-108),(-118,-45),(111,-38),(119,-9),(118,-27),(97,-59),(76,-93)]:
  tree(x,y,-.08,R(13.,20.),LATER,0,1)
 town(-132,133,116.,0.,16,BUILD,5)
def lyon():
 box([0,0,-.624],[175,164,1.25],'b09368',mat=EARTH)
 # Long axis north-south. The modern park retains the northern end.
 n=76
 for j in range(n):
  t=2*pi*j/n;u=2*pi*(j+1)/n
  a=21.;b=33.8
  p,q=bay(a,b,t,u);v=(p+q)*.5
  north=v[1]>-1 and not (v[0]>3 and v[1]<9)
  gate=j in [0,75,37,38,18,19,56,57]
  if not gate:
   for step in range(4):
    act=KEEP if north and (step<2 or R()<.66) else DROP
    strip(a,b,t,u,.92,.504*step,.499,tinted('9c806a',.18),act,True,BRICK,'Curve')
   strip(a-.09,b-.09,t,u,1.1,2.016,.24,beige,DROP)
  count=round(R(2,8)) if north else 0
  for r in range(28):
   depth=.914*r+1.34+(1.7 if r>=13 else 0)
   z=r*.466+1.88
   keep=r<count and not gate
   if gate and r<5:continue
   if j%6==1 and r<25:
    for k in range(2):
     strip(a+depth+.457*k,b+depth+.457*k,t,u,.456,z+k*.233-.29,.55,tinted('bea686'),KEEP if keep else DROP,keep)
   else:
    strip(a+depth,b+depth,t+.00027,u-.00027,.911,z-.56,.993,tinted('a09483' if keep else 'c4af97',.223),KEEP if keep else DROP,keep,STONE,'Bench')
   if r==13:strip(a+depth-1.7,b+depth-1.7,t,u,1.701,z-.55,.56,'d3b396',DROP)
  if north:
   q0,q1=bay(27.,39.8,t,u);x,y=(q0+q1)[:2]/2
   spoil(x-1.35,x+1.35,y-1.1,y+1.1,3.01,5,.57,SILT,'8d7e68')
   if not gate:
    strip(22,34.8,t,u,8.5,-.32,3.38,tinted('908050'),SILT,False,EARTH)
    grass(x,y,3.06,1.26,.73,count=96)
  strip(50.,62.8,t,u,2.51,-.11,15.78,tinted('ac8066',.27),DROP,False,BRICK)
  strip(49.,61.8,t,u,3.78,15.56,1.17,tinted('cbac8b'),DROP)
  if j%2==0:column(v[0]*2.4,v[1]*1.876,15.57,4.,.39,beige,DROP)
  strip(49.6,62.4,t,u,2.62,19.57,.72,tinted(beige),DROP)
 # Flat infield below raked, turf-covered banks.
 def bank(x,y):return np.clip((np.hypot(x*.98,y*.78)-23)*.54-.31,-.28,11.52)*np.clip((y+16)/18.,0,1)
 earth(-95,95,-19,87,bank,'777b39',SILT,-1.,n=131,m=65,mat=GRASS)
 ellipse=np.vstack([np.c_[circle(n)*[20.95,33.78],np.full(n,.012)],[0,0,.012]])
 put(ellipse,[[i,(i+1)%n,n] for i in range(n)],'b59463',KEEP,True,EARTH)
 ellipse=ellipse.copy();ellipse[:,-1]=.032
 put(ellipse,[[i,(i+1)%n,n] for i in range(n)],'929040',SILT,False,GRASS,base=-.1)
 for x in [-1,1]:
  for r in range(13):
   box([x*(3.12+r*.097),39+r*.931,1.92],[1.24,.91,4.51],tinted('796856'),KEEP,False,BRICK)
 arch(0,37.5,2.07,2.54,.83,4.,'877668',KEEP,True,16,BRICK)
 for i in range(5):
  for j in range(7):
   slab([5+i*2.47,-18+j*2.8,.318],[1.6,.89,.72],tinted('958a83',.25),BUILD,bevel=.116,worn=.035)
 fence([2.8,-22.2],[2.8,1.73],.03,.82,thick=.021)
 fence([2.8,1.73],[18.,1.73],.03,.82,thick=.021)
 rod([0,0,0],[0,0,3.83],.142,'66452e',BUILD,True)
 for i in range(22):
  x=R(-41,40);y=R(41,56)
  tree(x,y,bank(x,y)-.16,R(7.,13.4),LATER,1 if i%5==0 else 0)
 wall(-60,60,57.,10.1,2.4,1.6,'a38873',BUILD,w=4.)
 for i in range(33):tree(R(-62,63),R(67.4,80.2),11.42,R(6.,10.),KEEP,0)
 town(-95,92,67.,11.7,17,BUILD,5)
 town(55,119,31.,10.31,9,BUILD,4)
 for _ in range(22):
  x=R(30,58);y=R(2,38);tree(x,y,bank(x,y)-.12,R(5,12),LATER,0)
 spoil(-9,14,17,22,.035,27,.41,CHIPS,"887452")
 box([11,65,31.9],[4.7,4.7,14.],'ddd2b9',BUILD)
 rod([11,65,38],[11,65,49],3.,'536361',BUILD,False,METAL,.11,n=8)
 herbs(-16.,16.,-8.,10.,.031,161,.16)

def ephesus():
 # Audience looks west. Three blocks of 22, divided by two cross-aisles.
 box([0,-3,-.82],[187.,175.,1.61],'9b835d',mat=EARTH)
 box([0,3.8,-.395],[28.,22.,.79],'bea789',known=True)
 n=66
 for j in range(n):
  t=.5*pi+pi*j/n;u=t+pi/n
  r1=14.2
  strip(r1,r1,t,u,1.44,-.16,1.66,tinted('c7b292'),KEEP,True)
  for row in range(66):
   r=r1+1.44+row*.812+(row//22)*2.08
   z=1.46+row*.418
   destroyed=(row>39 and R()<(row-37)*.009) or (j<3 or j>62) and R()<.26
   a=DROP if destroyed else KEEP
   k=tinted(pick(['bdb2a1','d3cabc','d3c5ad','cfc4b3']),.262)
   if row in (22,44):
    strip(r-2.08,r-2.08,t,u,2.08,z-.44,.46,tinted('c0a886'),KEEP,True)
   if j%6==0 or j==65:
    for f in [0,1]:strip(r+.406*f,r+.406*f,t,u,.403,z+.209*f-.29,.44,k,a,True)
   else:
    strip(r,r,t+.0001,u-.0001,.809,z-.59,.99,k,a,True,MARBLE,'Seating')
   if destroyed:
    strip(r,r,t,u,.812,z-1.08,1.05,tinted('a68f6e'),SILT,False,EARTH)
    if R()<.55:
     x,y,_=bay(r+.25,r+.25,t+.018,u)[0]
     grass(x,y,z-.017,.68,.48)
  strip(73.3,73.3,t,u,2.91,-.09,29.43,tinted('a89372'),KEEP,False,EARTH)
  strip(72.7,72.7,t,u,2.71,29.,1.18,tinted('cab99e'),DROP)
  strip(71.9,71.9,t,u,4.4,34.17,.85,tinted('dccbad'),DROP)
  if j%2==0:
   p,_=bay(72.88,72.88,t,u)
   column(*p[:2],29.,5.26,.46,beige,DROP)
  if j%3==1:
   p,_=bay(75.25,75.25,t,u)
   tree(*p[:2],29.1,R(4.05,9.),LATER)
 for s in (-1,1):
  for k in range(8):
   x=s*(17.+k*4.24)
   box([x,-.83,3.5],[4.21,3.61,7.1],tinted(rough),KEEP,False,BRICK)
   box([x,-.82,7.45],[4.35,3.75,.86],beige,DROP)
   if k==2:arch(x,-2.68,2.,1.64,.48,.58,limestone,KEEP)
 # Stage and five portals, front columns in pairs.
 box([0,-8.5,.72],[53,9.,1.45],rough,KEEP,True)
 paving(-26.5,26.5,-13.,-4.,1.46,'cebfa1',2.17,1.54,known=True)
 for j in range(-5,6):
  x=j*4.8
  if j%2==0 and abs(j)<5:
   width=3.72 if j==0 else 2.37
   for s in (-1,1):
    box([x+s*(4.8+width)/4,-15.15,3.72],[(4.82-width)/2,4.27,4.56],tinted(limestone),KEEP,False)
   box([x,-15.14,6.46],[4.77,4.23,.96],tinted(beige),DROP)
   box([x,-17.,3.72],[width,.1,4.57],'594230',DROP,False,WOOD)
  else:
   wall(x-2.4,x+2.4,-15.18,1.45,5.47,4.27,'c7aa8a',KEEP if abs(j)<4 else DROP,False,course=1.24)
  for tier in range(3):
   h=1.46+6*tier
   if tier:
    box([x,-15.1,h+2.63],[4.81,4.21,6.58],tinted('c6916b'),DROP,False,PLASTER)
    box([x,-12.96,h+2.52],[2.16,.08,3.46],'73351d',DROP,False,PLASTER)
   for s in (-1,1):
    column(x+s*1.69,-11.42,h,5.32,.373,beige,DROP)
   box([x,-11.9,h+5.66],[4.79,3.66,.68],tinted(beige),DROP)
 for x in np.arange(-23.1,24.,4.9):
  column(x,-10.27,1.47,R(1.79,5.29),.395,'b49879',BUILD)
 spoil(-25,25,-10.3,-6.,1.47,144,.681,CHIPS)
 spoil(-14,14,-4.,-2.38,0,68,.32,CHIPS)
 fence([-26,-4.03],[26,-4.03],1.47,1.03,spacing=2.6,thick=.04)
 herbs(-22,22,-9.8,-6.,1.47,52,.35)
 earth(-166,166,-98,184,lambda x,y:np.minimum(46+np.sin(.026*x+.03*y)*9.,np.maximum(-2,(np.hypot(x,y)-73)*.9+21.))*np.clip((y+36)/61,0,1),'776f3a',KEEP,n=182,m=127,rough=.101,mat=GRASS)
 for x in np.arange(34,108,4.7):
  y=R(-24,-15);tree(x,y,-.031,R(4.7,11.),LATER,1 if R()<.55 else 0)
 wall(22,79,-28,-.12,4.,1.5,"b49678",DROP,w=2.3)
 for j in range(17):column(24+3.4*j,-28.,3.85,5.4,.46,beige,DROP)
 box([51,-28.,9.55],[59,1.8,.66],limestone,DROP)

def assemble(i):
 reset(i)
 [south,olive,shore,pool,rome,lyon,ephesus][i]()
 country(i)
 return data

