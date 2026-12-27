"""A fully clothed witness, +Y forward. Landmarks are emitted in the same frame."""
from forms import *
from layout import *
SKIN=V([.415,.214,.122])
INK=V([.048,.024,.016])
def witness(s,k,level):
 p,deg=desc(k)['person']
 coat=V([[.304,.056,.018],[.33,.112,.052],[.295,.18,.127],[.242,.034,.019],[.298,.074,.031],[.238,.028,.007]][KEYS.index(k)])
 cloth=V([.536,.431,.262])
 J={}
 def fabric(name,rows,shade,thick=1):
  z,w,d,b=V(rows).T
  a,h=np.meshgrid(lin(0,2*pi,54),z)
  phase=s.r.uniform(-1.65,1.65)
  g=.014*np.cos(10*a+phase+1.16*h)+.007*np.cos(14*a+2*phase-1.47*h)
  g*=thick*(.66+.54*(1-h/1.64))
  if level>1:
   g+=.008*np.cos(5*a+11*h)*np.exp(-32*(h-.877)**2)
   h=h+.018*np.sin(4*a+phase)*np.exp(-11*(h-z[0])**2)
  if level>=3:
   g+=.005*np.sin(21*a+phase+.38*np.sin(12*h+3*a))
   g+=.024*np.cos(4*a+6*h)*np.maximum(.899-h,0)
  xyz1=xyz((w[:,None]+g)*cos(a),(d[:,None]+g)*sin(a)+b[:,None],h)
  color=shade*(.962+g[...,None]*4)
  if level>1:color[1]*=.67;color[-3]*=.713
  s.grid(name,CLOTH,xyz1,a,h,color)
 fabric("Long coat",[[.066,.214,.196,0],[.081,.214,.19,0],[.099,.217,.194,0],[.182,.216,.19,0],[.375,.198,.169,0],[.515,.184,.15,0],[.714,.185,.135,0],[.865,.173,.13,0],[.934,.16,.121,0],[.99,.173,.122,.008],[1.12,.182,.145,.009],[1.319,.196,.146,.021],[1.387,.175,.121,.022],[1.427,.065,.082,.025]],cloth)
 fabric("Mantle cloak",[[.387,.219,.213,-.033],[.409,.219,.212,-.033],[.434,.217,.206,-.033],[.599,.199,.186,-.025],[.831,.199,.174,-.017],[1.037,.194,.159,-.005],[1.192,.211,.175,.002],[1.294,.257,.175,.006],[1.342,.248,.161,.009],[1.385,.206,.141,.012],[1.441,.116,.109,.02],[1.46,.079,.069,.021]],coat)
 J["Hips"]=V([0.,0,.927])
 s.bar("Neck",[0,.022,1.358],[0,.043,1.532],.068,SKIN)
 s.ball("Head",[0,.045,1.559],[.093,.113,.124],SKIN,22)
 s.ball("Head",[0,.142,1.555],[.024,.034,.032],SKIN,12)
 s.ball("Head hair",[0,.016,1.594],[.106,.122,.106],INK,20)
 if level>=2:
  for i in range(18):
   u=i*.35
   s.ball("Head hair",[.076*cos(u),.008+.089*sin(u),1.555+.025*sin(u)],[.031,.032,.053],INK*s.r.uniform(.69,1.45),9)
  s.ball("Scarf",[0,.007,1.418],[.165,.129,.06],coat*.731,21,CLOTH)
 for d,side in [(-1,"Left"),(1,"Right")]:
  for n,a in (("Thigh",[.088,0,.927]),("Knee",[.09,d*.039,.513]),("Foot",[.097,d*.054,.089]),("Toe",[.097,.174+d*.054,.031])):
   J[side+n]=V(a)*[d,1,1]
  s.ball("Sandals",[d*.097,.052+d*.054,.038],[.061,.142,.038],INK,20)
  s.bar("Ankle skin",[d*.096,d*.054,.042],[d*.096,d*.046,.197],.049,SKIN)
  shoulder=V([d*.179,0,1.324]);e=V([d*.225,-.018,.989]);w=V([d*.226,.054,.79])
  J[side+"UpperArm"],J[side+"Elbow"],J[side+"Hand"]=shoulder,e,w
  s.ball("Sleeve",shoulder,[.072,.083,.07],coat,14,CLOTH)
  s.bar("Sleeve",shoulder,e,.09,coat,CLOTH,14,.064)
  s.ball("Sleeve",e,[.068,.062,.067],coat,14,CLOTH)
  s.bar("Sleeve",e,w,.064,coat*.757,CLOTH,14,.043)
  u=unit(w-e)
  s.ball("Hand",w+u*.035,[.023,.042,.06],SKIN,16)
  for j,tag in enumerate(("Index","Middle","Ring","Pinky")):
   pt=w+u*.077+(j-1.5)*Y*.016
   for f in range(4):
    J[side+tag+str(f+1)]=pt
    if f==3:break
    end=pt+(.025-.003*f)*unit(u-d*X*(.119+f*.134))
    s.bar("Hand",pt,end,.008,SKIN,FLAT,8)
    pt=end
  s.ball("Hand",w+[d*.009,.051,-.041],[.014,.018,.036],SKIN,10)
 a=np.radians(deg)
 for n in dict.fromkeys(name for name,_ in s.parts):s.at(n,p,a)
 s.joints={name:v@yaw(a)+p for name,v in J.items()}
