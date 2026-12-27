"""Layered refinements applied before export, no treatment of rendered images."""
from person import *
from scenes import LAYOUT,light,lights
def corridor():
 for side in D:
  x=1.462*side
  for i in range(-2,3):
   y=i*1.911
   with at((x,y,0)):
    for d in D:
     gbox('Window channel',[-.033*side,.836*d,1.324],[.054,.052,1.082],ink,'Ink')
     gbox('Window channel',[-.034*side,0,1.314+.482*d],[.054,1.661,.065],ink,'Ink')
    gbox('Clear window',[-.013*side,0,1.307],[.008,1.63,.916],lightblue,'Glass')
    gbox('Rest',[-.082*side,0,.805],[.113,1.75,.067],TUFA,'Steel')
  gbox('Trackside earth',[side*16,0,-.258],[27.,125,.38],olive,'Earth')
  for j in range(17):
   y=-24+j*3.32
   x0=side*(14.+.61*cos(j))
   h=R(2.2,7.6)
   gbox('Flats',[x0,y,h*.5],[4.9,3.31,h+.1],V(blue)*R(.44,1.19),'Wall')
   for u in range(int(h/1.96)):
    for v in D:
     gbox('Distant glazing',[x0-side*2.459,y+v*.745,1.05+1.91*u],[.055,.872,.874],grey if j%5 else honey,'Pane' if (j+u)%3 else 'Ink')
   pole('Mast','Steel',[side*5.177,y,-.112],[side*5.177,y,4.142],.048,iron)
  for h in [.461,.881,1.062,2.839,3.651]:
   pole("Cable","Steel",[side*5.177,-22,h],[side*5.177,26,h],.013 if h>2 else .04,ink,8)
  for d in D:
   pole('Stanchion','Steel',[side*.317,d*1.235,0],[side*.317,d*1.235,2.39],.022,iron,15)
def shade(k,key,fac):
 for arrays in parts.get(key,{}).values():
  for a in arrays:a[3].setflags(write=True);a[3][:]=np.array(a[3])*fac
TUFA=(.394,.376,.318)
def parts2(k,l,eye,look,lens):
 if l<2:return eye,look,lens
 if k=='rail':
  parts.pop('Window reveal');parts.pop('Window')
  corridor()
  for p in lights:p[3]*=1.343
  eye,look,lens=[.429,-1.238,1.496],[-1.004,.235,1.374],32
 if k=='ward':
  eye,look,lens=[.592,-1.629,1.186],[1.482,.037,.958],36
  for p in lights[:-1]:p[3]*=.484
  # A service light below the bed rail grazes the blanket.
  light((.691,.411,.971),.102,[.459,.748,1],.176,.116)
  for s in D:
   pole("Bed grab bar","Enamel",[s*.578,.047,.615],[s*.578,.047,.949],.027,cream,12)
   pole("Bed grab bar","Enamel",[s*.578,.047,.936],[s*.578,.638,.936],.029,cream,12)
   pole("Bed grab bar","Enamel",[s*.578,.631,.615],[s*.578,.631,.949],.027,cream,12)
 if k=='tea':
  eye,look,lens=[3.811,-2.156,1.384],[3.103,-1.241,.815],45
  ring('Tannin','Enamel',[3.377,-1.263,.084+.759],.0433,umber,.0012)
  ring('Drip','Enamel',[3.462,-1.421,.7598],.0439,V(umber)*1.55,.00084)
  tube('Spoon','Steel',[[3.409,-1.381,.767],[3.462,-1.191,.766]],.004,iron,10)
  oval('Spoon','Steel',[3.467,-1.166,.767],[.017,.034,.006],iron,21,spin(-.269))
 if k=='wake':
  eye,look,lens=[-2.84,-3.941,1.416],[.024,.864,1.181],29
  for i,p in enumerate(lights):p[3]*=.466 if i>4 else 1.422
  for j in range(4):
   for d in D:
    x=d*3.481;y=-3.2+j*2.067
    box('Framed light',[x,y,1.585],[.094,1.421,1.873],umber,'Pine',.013)
    box('Opal',[x-d*.06,y,1.578],[.067,1.298,1.741],MILK,'Pane',.011)
    for h in range(9):
     gbox('Blinds',[x-d*.094,y,.854+.181*h],[.061,1.312,.029],ivory,'White')
  ring('Wreath','Knit',[-.754,3.53,1.233],.321,forest,.044,axis(pi/2))
  for a in np.linspace(0,2*pi,45,endpoint=False):
   t=V([-.754+.312*cos(a),3.472,1.233+.313*sin(a)])
   for i in range(6):
    oval('Daisies','Cotton',t+V([cos(i*1.047),0,sin(i*1.047)])*.032,[.022,.026,.022],MILK*R(.641,.949),7)
   oval("Daisies","Cotton",t-Y*.018,[.022,.013,.022],honey,8)
  for d in D:pole("Easel","Oak",[-.754+d*.173,3.51,.81],[-.754+d*.148,3.51,1.014],.018,umber)
  for x in [1.121,1.306]:
   pole('Memorial','Cotton',[x,3.531,.799],[x,3.531,1.143],.042,cream)
   oval('Flame','Lamp',[x,3.531,1.159],[.008,.009,.022],honey)
   light((x,3.399,1.167),.031,warm,.069,.053)
 if k=='chapel':
  eye,look,lens=[-1.691,-1.941,1.293],[-.139,.785,1.151],35
  for h in (2.227,3.135):pole('Fastener','Steel',[0,5.351,h],[0,5.598,h],.018,iron)
  for x in (-2.04,2.04):
   gbox('Recess',[x,5.464,2.139],[1.224,.148,2.687],umber,'Oak')
   for i in range(3):
    for j in range(6):
     gbox('Glass panel',[x+(i-1)*.374,5.363,1.119+j*.417],[.354,.063,.401],[blue,honey,cream,teal,wine][(i+j*3)%5],'Pane')
   light((x,4.981,2.337),2.434,[1,.708,.518],.814,.165)
 if k=='sedan':
  eye,look,lens=[-.142,2.679,1.456],[-.318,.124,1.011],49
  for p in lights:
   if p[3]>40:p[3]*=.25
  lights[-1][3]=.284
  # A cooler, low light stays below the driver's eyes.
  light((-.281,.365,.913),.074,[.676,.856,1],.083,.064)
 return eye,look,lens
MILK=V([.95,.908,.842])
