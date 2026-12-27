from kit import *
from person import actor,X,Y,Z,D,oval
from care import make_recovery,fluorescent
from sanctuary import pew,cross
from rain import make_sedan
from kitchen import kitchen

LAYOUT={
 'ward':([1.88,-.32,0],90,[.644,-2.242,1.246],[1.217,.16,.924],31,'night'),
 'tea':([3.08,-1.941,0],0,[3.427,-2.392,1.39],[3.05,-1.276,.816],39,'day'),
 'wake':([2.488,2.714,0],-1,[-2.63,-3.621,1.232],[0,1.811,1.162],26,'dusk'),
 'rail':([-.737,.143,0],0,[.551,-1.548,1.381],[-.958,.236,1.358],31,'day'),
 'chapel':([.201,.497,0],68,[-2.501,-2.13,1.244],[.21,1.67,1.28],30,'dusk'),
 'sedan':([-.383,.001,0],0,[-1.08,2.432,1.397],[-.315,.18,1.011],54,'night')}
def ward(l):
 make_recovery()
 for g in lights:g[3]*=.164
 light((1.919,.952,1.457),.225,warm,.372,.196)

def bible(x,y,z,l):
 with at([x,y,z],.079):
  box('Binding',(0,0,.005),(.384,.254,.009),blueblack,'Canvas',.003)
  box('Spine',(0,0,.019),(.038,.243,.024),blueblack,'Canvas',.006)
  for d in D:
   box('Leaves',(d*.098,0,.0215),(.168,.244,.026),MILK,'Cotton',.005)
   u,v=np.meshgrid(np.linspace(0,1,41),np.linspace(-.5,.5,41))
   def arch(u):return .035+.0087*np.sin(pi*u)+.004*np.sin(pi*2*u)
   p=np.stack([d*(.003+u*.181),.246*v,arch(u)+v*.0008],2)
   fabric('Reading',p,'Cotton',MILK)
   for j in range(27):
    for i in range(2):
     a=.095+.433*i
     t=np.linspace(a,a+R(.274,.364),9)
     coords=np.stack([d*(.003+t*.181),np.full_like(t,.074-.0064*j),arch(t)+.00052],1)
     tube('Columns','Ink',coords,.000646,V(ink)*1.16,4)
   if d<0:
    for w,h in [(.002,.021),(.014,.002)]:
     box('Page cross',[-.092,.096+(0 if h>.01 else .004),.0448],[w,h,.0012],wine,'Ink',.00017)
  box('Ribbon',[.001,-.058,.037],[.006,.172,.0014],wine,'Knit',.0004)

MILK=V([1,.972,.887])
def tea(l):
 rooms()
 for key in list(parts):
  if not key.startswith(('Kitchen','FrostWindow','EastPartition')):del parts[key]
 kitchen()
 desk((3.086,-1.263,.759),1.53,.862)
 seat((3.08,-1.941),pi,mark=False)
 bible(3.086,-1.289,.759,l)
 mug((3.377,-1.263,.759),.427,teal)
 light((3.65,-.641,2.324),1.067,warm,.24,.228)
 light((4.25,.082,1.519),1.472,cool,.61,.148)
 stands.extend([[2.01,-1.074,0],[3.007,-.351,180]])
def wake(l):
 shell(7.32,8.82,3.16,tone=(.712,.681,.604),tile=False)
 for y in (-2.146,-1.247,-.348,.551,1.45):
  for d in D:
   for i in range(4):
    seat((d*(.828+i*.617),y),pi,w=.493,tint=V([.267,.172,.136]),mark=i==1)
 for d in D:
  for y in (-1.57,1.732):dome([d*1.704,y,3.141],1.783,warm,.432)
 desk((0,3.519,.801),2.236,.58)
 blooms((.537,3.48,.801),1.34,'Lilies')
 for i in range(2):
  box("Picture",[.089+.014*i,3.479-.038*i,1.036],[.322-i*.047,.044,.471-.059*i],umber if not i else ivory,'Oak',.009,axis(-.117))
 stands.extend([[0,0,180],[-1.163,2.673,90]])

def rail(l):
 # A saloon car. Closed sliding doors, longitudinal rails and transverse seats.
 gbox('Floor',[0,0,-.061],[2.974,10,.122],grey,'Enamel')
 gbox('Headlining',[0,0,2.43],[2.97,10,.16],MILK,'White')
 gbox('End',[0,4.926,1.19],[2.97,.154,2.38],lightblue,'White')
 for d in D:
  x=1.462*d
  for z,h in [(.412,.826),(2.109,.563)]:gbox('Side panel',[x,0,z],[.11,10,h],ivory,'White')
  for j in range(-2,3):
   y=j*1.911
   gbox('Window post',[x,y-1,1.34],[.128,.244,1.152],ivory,'Enamel')
   gbox('Window reveal',[x,y,1.317],[.097,1.823,1.163],ink,'Ink')
   gbox('Window',[x-d*.064,y,1.303],[.05,1.619,.972],lightblue,'Pane')
   for e in D:
    gbox('Frame',[x-d*.09,y+e*.806,1.308],[.051,.047,1.001],iron,'Steel')
  pole('Grip rail','Steel',[d*.362,-4.982,2.167],[d*.362,4.92,2.167],.021,iron,16)
  for i in range(-8,9):
   y=i*.559
   pole('Grips','Ink',[d*.362,y,2.17],[d*.362,y,2.017],.014,umber,9)
   ring('Grips','Enamel',[d*.362,y,1.951],.071,MILK,.013,axis(pi/2))
  for j in range(-2,3):
   gbox('Display strip',[d*.859,j*1.958,2.33],[.185,1.696,.042],ivory,'Lamp')
  for y in [-2.712,-1.733,.143,1.123,2.105,3.171]:
   x=d*.737
   gbox('Plinth',[x,y,.197],[.499,.401,.412],ink,'Steel')
   box('Upholstery',[x,y,.401],[.541,.487,.103],blue,'Canvas',.033)
   box('Upholstery',[x,y-.251,.781],[.545,.115,.782],blue,'Knit',.048,axis(.058))
   box('Linen',[x,y-.275,1.078],[.471,.136,.208],MILK,'Cotton',.032)
 for j in range(-2,3):light([-1.292,j*1.93,1.476],1.013,[1,.839,.632],.89,.102)
 stands.extend([[0.,1.,0],[0.,-2.,0]])
 seats.extend([[.737,1.123,.452,180],[-.737,2.105,.452,180]])

def chapel(l):
 shell(7.62,11.2,4.21,tone=(.943,.837,.674),tile=False)
 for d in D:
  for y in [-3.883,-2.752,-1.621,-.49,1.663,2.794]:
   pew(1.898*d,y,2.321,True)
  for y in [-3.241,-.062,3.198]:dome((d*1.868,y,4.217),1.842,warm,.811)
  for i in range(7 if d==1 else 0):
   y=-4.713+i*1.572
   gbox('Truss',[0,y,4.029],[7.53,.118,.208],.477,'Oak')
 cross((0,5.361,2.607),2.015,.512)
 desk((0,4.391,.892),1.892,.706)
 blooms([.64,4.38,.892],1.013)
 desk((-.828,.496,.814),1.204,.873)
 for i in range(3):book([-.351,.572,.814+i*.038],i*.045,'Hymn book',wine)
 stands.extend([[.141,-1.773,180],[-.037,2.706,90]])
def sedan(l):
 make_sedan()
 seats.clear()
 for p in lights[-3:]:p[3]*=.45
 light((-.884,.308,1.351),.817,[.579,.779,1.],.318,.021)

BUILD=dict(ward=ward,tea=tea,wake=wake,rail=rail,chapel=chapel,sedan=sedan)
