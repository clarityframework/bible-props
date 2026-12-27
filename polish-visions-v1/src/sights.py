from terrain import *
from observer import witness
BRASS=V([.968,.562,.184])
COLD=V([.062,.117,.206])
FLOW=18
def post(s, n, x, y, z, h, r, c):
    s.profile(
        n,
        [x, y, z],
        [
            (1.368 * r, 0),
            (1.374 * r, 0.076 * h),
            (1.036 * r, 0.083 * h),
            (r, 0.136 * h),
            (0.821 * r, 0.789 * h),
            (0.951 * r, 0.823 * h),
            (1.437 * r, 0.964 * h),
            (1.436 * r, h),
        ],
        c,
        FLAT,
        24,
        0.039,
    )
    for a in [0.086, 0.154, 0.778, 0.834, 0.948]:
        s.band(
            n,
            [x, y, z],
            r * (1.055 if a < 0.78 else 1.336),
            a * h,
            0.019 * h,
            BRASS,
            GOLD,
            24,
        )

def tongue(s, rng, name, pos, h, width, drift, fire=FLOW):
    a, t = np.meshgrid(lin(0, 2 * pi, 7), lin(0, 1, 10))
    phase = rng.uniform(0, 2 * pi)
    t2 = t * t
    w = (0.847 + 0.36 * sin(2 * a + 0.8 * t + phase)) * (
        0.49 + 0.94 * sin(pi * t) ** 0.7
    ) * (1 - t) ** 0.814 + 0.018
    x = width * (
        w * cos(a) + t * 0.619 * sin(9.21 * t + phase) + t2 * 0.879 * cos(phase)
    )
    y = width * (0.765 * w * sin(a) + 0.51 * sin(7.311 * t + phase) * t) - drift * (
        t**1.273
    )
    z = t * h
    # Height in the red channel, fuel value in the second. Both remain
    # meaningful warm colours in a standard viewer with no custom shader.
    v = 0.042 + rng.uniform(0, 0.162)
    color = xyz(1 - 0.684 * t, 0.035 + v * (1 - t), 0.004 + (1 - t) * 0.012)
    s.grid(name, fire, xyz(x, y, z) + pos, a, t, color)

def hoop(s,key,p,u,v,r,width,c=gold,k=GOLD,n=72):
 w=np.cross(u,v)
 a,b=np.meshgrid(lin(0,2*pi,n),lin(0,2*pi,10))
 q=p+(r+width*cos(b))[...,None]*(cos(a)[...,None]*u+sin(a)[...,None]*v)+width*sin(b)[...,None]*w
 s.grid(key,k,q,a,b,c)

def doors(s,l):
 count=17
 for j in range(count):
  h=(j+1)*.156
  p=V([0,-7.071+j*.555,h*.5-.022])
  w=9.663-j*.122
  s.brick("Flight",p,[w,.567,h+.044],stone*(.392+.077*(j%4)),CUT)
  if l>1:
   s.brick("Nosing",p+[0,-.277,h*.5-.011],[w+.023,.052,.061],BRASS*.422,BRONZE)
   for side in (-1,1):
    s.brick("Curb",p+[side*(w/2-.247),0,h*.5+.074],[.427,.549,.206],marble*.752,CUT)
 s.brick("Footing",[0,-10,-.407],[12.444,5.461,.814],stone*.372,CUT)
 s.brick("Sill",[0,3.12,1.25],[9.211,2.133,2.812],marble*.526,CUT)
 for sign in (-1,1):
  post(s,"Jamb",sign*3.073,2.669,2.622,5.211,.393,COLD)
  n="Door west" if sign<0 else "Door east"
  s.at(n,[sign*2.61,2.59,2.659],-.943*sign)
  s.brick(n,[-sign*1.3001,0,2.474],[2.601,.166,4.964],cedar*.573,WOOD)
  for i in range(7):
   s.brick(n,[-sign*(.189+i*.369),-.088,2.472],[.362,.03,4.934],cedar*(.59+.135*(i%3)),WOOD)
  for i in range(3):
   x=-sign*1.304;z=.837+1.637*i
   s.brick(n,[x,-.134,z],[2.361,.081,1.445],BRASS,GOLD)
   s.brick(n,[x,-.181,z],[2.203,.091,1.317],COLD*.447,FLAT)
   hoop(s,n,[x,-.23,z],X,Z,.492,.031)
   if l>1:
    for t in lin(0,pi*2,16)[:-1]:
     u=X*cos(t)+Z*sin(t)
     s.bar(n,V([x,-.246,z]),V([x,-.246,z])+u*.458,.025,gold,GOLD,6,.004)
  for u in [.088,2.527]:
   for z in lin(.139,4.783,18):
    s.ball(n,[-sign*u,-.111,z],[.051,.047,.042],gold,8,GOLD)
  if l>1:
   for i in range(4):
    p=[sign*2.82,2.44,3.012+i*1.278]
    s.brick("Hinges",p,[.784,.427,.132],gold*.673,BRONZE)
  if l>2:
   for j in range(4):
    y=-7.071+(1+4*j)*.555
    x=sign*(4.58-j*.207)
    z=.156*(2+4*j)
    post(s,"Pillar",x,y,z-.051,.673,.118,stone)
    s.ball("Lamp bowl",[x,y,z+.659],[.174,.174,.078],BRASS,15,GOLD)
    tongue(s,s.r,"Wick",[x,y,z+.681],.347,.068,.091,6)
 s.arch("Crown arch",[0,2.651,7.722],X,2.768,.618,.88,stone,FLAT,31)
 if l>=2:
  for i in range(53):
   t=pi*(.5+i)/53;u=X*cos(t)+Z*sin(t)
   s.ball("Pierced rim",V([0,2.203,7.722])+3.083*u,[.071,.039,.079],gold,10,GOLD)

def wheels(s,l):
 s.brick("Smouldering earth",[0,17,-.4],[94,80,.8],V([.128,.084,.057]),DARK)
 for i in range(16*l):
  y=s.r.uniform(1,19)
  x=s.r.uniform(-10,11)
  d=s.r.uniform(.16,1.492)
  rock(s,[x,y,-.016],[d,d*.511,d*.436],hue=V([.118,.053,.027]),n=2)
 for j,(x,y,r,ang) in enumerate([(.817,.751,1.78,.34),(-3.662,5.488,1.74,-.193),(4.983,6.076,1.84,-.47),(-.47,10.893,1.898,.63)]):
  p=V([x,y,r+.105]);u=X*cos(ang)+Y*sin(ang);v=np.cross(Z,u)
  hoop(s,"Bronze rim",p,u,Z,r,.143,BRASS,BRONZE)
  hoop(s,"Inner rim",p,v,Z,r*.967,.144,V([.131,.386,.37]),BRONZE)
  for sign in [-1,1]:
   for d in [-1,1]:
    hoop(s,"Fillet",p+v*.113*sign,u,Z,r+d*.093,.027,gold,GOLD)
    hoop(s,"Inner fillet",p+u*.111*sign,v,Z,r*.967+d*.094,.027,gold,GOLD)
  for axis,out in [(u,-v),(v,-u)]:
   for a in lin(0,pi*2,28 if j==0 else 21)[:-1]:
    d=cos(a)*axis+sin(a)*Z
    w=np.cross(d,out)
    r1=r if np.array_equal(axis,u) else r*.967
    center=p+r1*d+out*.132
    s.ball("Eyes",center,[.094,.078,.094],marble,14,22)
    s.ball("Iris",center+out*.058,[.06,.057,.06],COLD,12,23)
    s.ball("Pupil",center+out*.085,[.037]*3,void,10,24)
    if l>1:
     for sign in [-1,1]:
      for t in [-1,1]:
       s.bar("Lid",center+.08*sign*d+out*.031,center+t*w*.162-out*.013,.018,BRASS,BRONZE,7,.014)
     s.ball("Glint",center+out*.108+Z*.023,[.014]*3,marble,8,14)
   if l>1:
    hoop(s,"Fire trace",p,axis,Z,r1-.128,.014,BRASS,18)
  count=8+l*5
  for i in range(count):
   o=p+u*s.r.uniform(-.993,1.096)-Y*s.r.uniform(-.84,.447)
   o[2]=-.196
   tongue(s,s.r,"Near flame" if j==0 else "Outer fire",o,s.r.uniform(.591,1.66),s.r.uniform(.098,.21),.182)
 if l>2:
  for i in range(66):
   o=[s.r.uniform(-2.99,3.883),s.r.uniform(2.1,7.3),-.053]
   tongue(s,s.r,"Fire bed",o,s.r.uniform(.53,2.13),s.r.uniform(.041,.311),.341)

def glass(s,l):
 shelf(s,l,"glass")
 for i in range(8):
  width=11.4-i*.64
  q=V([0,5.041+i*.062,.031+i*.262])
  s.brick("Stair",q,[width,6.012-i*.322,.273],COLD*(.68+.31*(i%2)),CUT)
  s.brick("Gold edges",q-Y*(6.012-i*.322)*.5+.079*Z,[width+.022,.076,.042],BRASS,GOLD)
 s.brick("Seat",[0,5.14,2.636],[4.261,2.79,1.41],COLD*.58,LEDGE)
 s.brick("Cushion",[0,5,3.363],[4.027,2.676,.234],[.266,.041,.033],CLOTH)
 s.brick("Dorsal",[0,6.11,4.588],[4.415,.495,5.161],COLD*.769,LEDGE)
 for sign in [-1,1]:
  x=2.197*sign
  s.brick("Armrest",[x,5.017,3.412],[.432,2.871,2.846],gold*.57,GOLD)
  post(s,"Back pillar",x,6.128,1.978,5.381,.316,BRASS)
  post(s,"Uprights",x,3.637,1.956,3.18,.274,marble)
  s.ball("Finial",[x,3.637,5.218],[.206]*3,BRASS,20,GOLD)
  if l>1:
   for t in lin(0,2*pi,14)[:-1]:
    s.bar("Feathering",[x,3.387,4.108],[x+.217*cos(t),3.412,4.108+.332*sin(t)],.014,BRASS,GOLD)
 s.arch("Back arch",[0,6.14,7.031],X,1.963,.503,.511,BRASS,GOLD,27)
 for i in range(7):
  x=(i-3)*1.595;y=.453+.069*x*x
  h=1.314+.139*(i%2)
  post(s,"Lamps",x,y,-.139,h,.083,BRASS)
  s.ball("Bowl",[x,y,h-.104],[.228,.228,.12],BRASS,16,GOLD)
  tongue(s,s.r,"Light",[x,y,h-.079],.62,.087,.13,6)
 if l>1:
  for i,c in enumerate(([.164,.618,.363],[.236,.783,.612],[.268,.748,.379])):
   hoop(s,"Emerald arch",[0,7.96,4.85],X,Z,4.912+i*.121,.07,V(c),21,147)

def city(s,l):
 shelf(s,l,"city")
 crags(s,True)
 # Remote, luminous, square enclosure. Twelve courses and three openings on each side.
 base=41.74
 s.brick("Column of light",[0,404,11.802],[187,179,60.812],[1,.67,.185],20)
 for i in range(12):
  w=195.71+2*i
  color=V([.717,.431,.154])*(.413+.556*(i%3)/2)
  s.brick("Foundation",[0,404,base+i*1.562],[w,w,1.685],color,8 if i%3 else 21)
 for j in range(4):
  a=j*pi*.5;u=cos(a)*X+sin(a)*Y;out=np.cross(u,Z)
  p=V([0,404,base+17.95])+out*106.417
  for i in [-1,0,1]:
   q=p+u*i*71
   for sign in [-1,1]:
    s.brick("Pearl wall",q+u*sign*21.094+Z*9.77,[28.778,4.106,19.679],V([.677,.463,.263]),GOLD,a)
    x0=q+u*sign*10.101
    s.brick("Turret",x0+Z*12,[6.381,7.366,24.117],SALT,BRONZE,a)
    s.brick("Turret crown",x0+Z*24.21,[7.266,8.016,1.683],BRASS,14,a)
   s.arch("Portal",q+Z*10.82,u,6.671,1.999,4.996,gold,14,13)
   s.brick("Gateway",q+Z*6-out*1.11,[13.96,1.276,12.343],marble,14,a)
  if l>1:
   for i in range(-23,24):
    if abs(i)%16 in (0,1,15):continue
    s.brick("Crenellation",p+u*i*4.435+Z*(20+.04*sin(i*4.2)),[2.12,4.331,2.168],BRASS,8,a)
 for i in range(200*l):
  x,y=s.r.uniform(-101,101,2)
  h=s.r.uniform(10,34)+max(0,86-np.hypot(x,y)*.912)*s.r.uniform(.27,1.12)
  w,d=s.r.uniform(3.583,11.081,2);z=base+17.38+s.r.uniform(-.324,.217)
  s.brick("Dwellings",[x,y+404,z+h*.5],[w,d,h+.014],gold*s.r.uniform(.41,.795),8 if i%3 else 12)
  if i%3:
   s.brick("Cornice",[x,y+404,z+h+.226],[w+.627,d+.663,1.365],marble,14)
  if l>1 and i%2:
   for u in [-1,0,1]:
    s.brick("Windows",[x+u*w*.274,y+404-d*.5,z+h-2.014],[w*.112,.422,1.86],gold,14)
BUILD=dict(doors=doors,deep=ocean,wheels=wheels,glass=glass,valley=bones,city=city)
def build(k,l):
 s=Model(852+KEYS.index(k))
 witness(s,k,l)
 BUILD[k](s,l)
 s.save(k)
