"""Line, pigment and glass. No photographs, fonts or traced outlines."""
from math import sin,cos,pi
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import map_coordinates
from materials import pack,ROOT
rng=np.random.default_rng(5285)
R=rng.uniform
ink='#57352b'
red='#a04227'
rust='#bc613a'
moss='#515e3e'
blue='#425960'
gold='#d6a058'
ivory='#ebd3ac'
skin='#bd7950'

def line(points,color=ink,w=9):
    d.line(points,color,width=w,joint='curve')
def oval(x,y,a,b,c,edge=ink,w=6):
    d.ellipse((x-a,y-b,x+a,y+b),c,edge,w)
def shape(points,c,edge=ink,w=6):
    d.polygon(points,c,edge,w)
def sprig(x,y,s,n=9):
    for j in range(n):
        t=j*32
        line([(x+s*t*.24,y-t),(x+s*(t+32)*.24,y-t-32)],ink,6)
        for i in (-1,1):
            a=x+s*t*.24
            shape([(a,y-t),(a+i*51,y-t-38),(a+i*34,y-t-8)],moss,None)
    oval(x+s*n*7.7,y-32*n,11,18,rust)
def lamb(x,y,s,t=1):
    def p(a,b):return (x+a*s*t,y+b*t)
    for u in (-92,-64,74,89):
        line([p(u,14),p(u,62),p(u+14,113)],ink,int(t*19))
        line([p(u,14),p(u,62),p(u+11,99)],gold,int(t*9))
    oval(x,y,118*t,56*t,ivory)
    for k in range(14):
        a=R(-85,86)
        b=R(-33,33)
        line([p(a,b),p(a+11,b+7),p(a+18,b)],'#b28e6d',4)
    shape([p(79,0),p(92,-85),p(131,-67),p(107,8)],gold)
    oval(*p(119,-61),32*t,28*t,ivory)
    line([p(120,-76),p(105,-115),p(82,-87)],ink,10)
    shape([p(121,-84),p(155,-72),p(165,-32),p(147,-37),p(124,-54)],ivory)
    oval(*p(140,-67),5*t,6*t,ink)
    line([p(-112,-21),p(-130,15),p(-124,31)],ink,12)
def face(x,y,k):
    oval(x,y-12*k,54*k,59*k,ink)
    oval(x+6*k,y+9*k,41*k,51*k,skin)
    for a in np.linspace(pi,2*pi,9):
        oval(x+43*k*cos(a),y-24*k+33*k*sin(a),14*k,13*k,ink)
    for i in (-1,1):
        oval(x+(11+15*i)*k,y+5*k,9*k,4*k,ivory,None)
        oval(x+(13+15*i)*k,y+5*k,4*k,5*k,ink,None)
        line([(x+(5+i*11)*k,y-4*k),(x+(6+i*25)*k,y-7*k)],ink,4)
    line([(x+10*k,y+4*k),(x+17*k,y+23*k),(x+8*k,y+23*k)],ink,4)
    line([(x+4*k,y+37*k),(x+23*k,y+36*k)],red,4)
def pastor():
    for i in (-1,1):
        sprig(507+i*267,688,i,11)
        lamb(510+i*260,730,-i,.92)
        a=510+i*56
        line([(a,605),(a+i*18,734),(a+i*8,875),(a+i*69,875)],ink,48)
        line([(a,605),(a+i*18,734),(a+i*8,863)],skin,33)
        for j in range(4):
            line([(a+i*12-21,839-j*21),(a+i*12+22,846-j*21)],ink,6)
    lamb(505,210,-1,1.14)
    shape([(401,326),(478,295),(545,296),(622,338),(556,443),(612,644),(399,647),(445,448)],ivory)
    for a in range(-2,3):
        line([(508+a*31,332),(508+a*18,456),(508+a*39,623)],gold,8)
    line([(418,626),(490,637),(596,628)],red,14)
    line([(441,438),(575,448)],ink,19)
    line([(409,332),(509,405),(562,310)],moss,27)
    for i in (-1,1):
        a=510+112*i
        for c,w in [(ink,52),(skin,40)]:
            line([(a,338),(a+30*i,429),(a-24*i,306)],c,w)
        oval(a-23*i,307,18,23,skin)
    face(511,271,1)
    line([(150,900),(370,882),(747,899),(857,883)],moss,14)
def waves(y):
    for j in range(4):
        for x in range(94,900,112):
            a=y+j*33
            line([(x,a),(x+57,a-19),(x+110,a)],blue if j%2 else moss,11)
def sea():
    waves(761)
    shape([(111,690),(175,549),(186,346),(121,283),(255,321),(280,420),(257,579),(326,499),(415,510),(507,569),(521,441),(482,340),(616,405),(695,521),(775,497),(895,564),(720,605),(876,658),(715,684),(628,657),(563,741),(418,744),(287,676),(180,707)],blue,ink,11)
    line([(138,664),(207,540),(213,359),(246,443),(230,611),(349,568),(475,652),(605,652),(658,594)],gold,13)
    for i in range(7):
        d.arc((304+i*31,588,401+i*31,723),50,165,ivory,8)
    oval(697,548,32,30,ivory)
    oval(705,547,12,16,ink)
    for a in range(4):
        line([(785+a*22,566),(798+a*22,586)],ivory,6)
    line([(714,604),(866,627)],red,14)
    # Castaway, clothed in a short tunic, reaching towards the shore.
    for c,w in [(ink,38),(skin,28)]:
        line([(766,598),(811,519),(790,418),(804,321),(878,235)],c,w)
        line([(857,624),(864,521),(810,426),(734,370),(717,294)],c,w)
    shape([(759,381),(822,382),(882,507),(782,519)],rust)
    face(794,340,.72)
    shape([(321,294),(650,280),(596,357),(406,357)],red)
    line([(487,301),(487,109)],ink,12)
    shape([(504,130),(615,248),(503,242)],ivory)
def panel(name):
    global d
    im=Image.new('RGB',(1024,1024),'#ddc49e')
    d=ImageDraw.Draw(im)
    for b,c,w in [(18,red,29),(62,moss,6),(82,rust,10)]:
        d.rectangle((b,b,1023-b,1023-b),outline=c,width=w)
    if name=='Pastor':pastor()
    if name=='Sea':sea()
    if name=='Anchor':
        oval(514,221,86,83,None,blue,34)
        line([(510,302),(510,765)],blue,41)
        line([(299,390),(716,390)],blue,34)
        d.arc((221,255,802,788),15,165,blue,39)
        for i in (-1,1):
            a=512+i*266
            shape([(a-57,596),(a,482),(a+55,594)],blue,None)
            sprig(496+i*271,390,i,5)
        waves(802)
    if name=='Fish':
        shape([(123,517),(230,414),(410,352),(590,390),(776,482),(905,363),(878,524),(909,670),(749,573),(601,651),(428,682),(240,626)],moss)
        line([(146,534),(253,587),(499,649),(755,544)],gold,20)
        oval(262,483,43,42,ivory)
        oval(249,482,19,20,ink)
        d.arc((199,369,395,664),276,435,ivory,11)
        for j in range(5):
            for i in range(5-abs(2-j)):
                a=385+i*59
                d.arc((a,420+j*39,a+64,455+j*39),-74,78,ivory,6)
        waves(755)
        for i in (-1,1):sprig(509+235*i,313,i,5)
    y,x=np.indices((1024,1024),dtype='f')
    def field(n):return map_coordinates(rng.normal(size=(n,n)),[y*n/1024,x*n/1024],mode='reflect')
    a,b,c,g=field(9),field(39),field(198),field(512)
    raw=np.asarray(im)[np.clip(y+1.5*b+.86*g+3*a,0,1023).astype(int),np.clip(x+2*c+2*b+.6*g,0,1023).astype(int)].astype(float)
    noise=rng.normal(size=x.shape)
    chip=np.clip((a*.68+b*.63+.42*c+.32*g+noise*.17-1.45)*4,0,1)
    crack=np.exp(-90*abs(.63*a+.5*b+.13*c+.045*g+.022*noise))*np.clip(1-a,0,1)
    fade=np.clip(.12-.08*a+.09*c+.65*chip,.04,.92)[...,None]
    color=raw*(1-fade)+fade*[184,141,97]
    pack(name,color,1.7*b+.8*c+.32*g+.18*noise-1.5*chip-2*crack,(8*a+6*b+7*c+6*g+10*noise-58*crack)[...,None])


def mosaic():
    global d
    n=2048
    im=Image.new('RGB',(n,n),'#254d64')
    d=ImageDraw.Draw(im)
    au='#fac257'
    teal='#357f78'
    ruby='#9c392a'
    for j in (42,156,520,612,1378,1470,1862,1986):
        line([(0,j),(n,j)],au,23)
        line([(0,j+28),(n,j+28)],teal,12)
    for j in (98,564,1424,1934):
        for x in range(0,n,42):
            oval(x,j,8,16,ivory,None)
    for i in range(-9,10):
        for y in [337,1670]:
            x=1024+i*107
            if i==0 and y==337:
                oval(x,y,103,176,ruby,au,9)
                oval(x,y,85,153,teal,ivory,6)
                for s in (-1,1):
                    shape([(x-13,y),(x-23,y+s*127),(x+23,y+s*127),(x+13,y)],au,None)
                    shape([(x,y-22),(x+s*67,y-39),(x+s*67,y+39),(x,y+22)],au,None)
                oval(x,y,14,25,ruby,ivory,4)
                continue
            if y==337 and abs(i)==1:continue
            oval(x,y,54,122,None,au,10)
            for j in range(6):
                t=j*pi/3
                oval(x+25*cos(t),y+51*sin(t),12,26,teal if i%2 else ruby,ivory,4)
            oval(x,y,12,22,gold,None)
    letters={
        'F':[[(0,1),(0,0),(1,0)],[(0,.48),(.8,.48)]],
        'I':[[(.5,1),(.5,0)],[(.12,1),(.88,1)],[(.12,0),(.88,0)]],
        'A':[[(0,1),(.5,0),(1,1)],[(.22,.61),(.78,.61)]],
        'T':[[(0,0),(1,0)],[(.5,0),(.5,1)]],
        'L':[[(0,0),(0,1),(1,1)]],
        'V':[[(0,0),(.5,1),(1,0)]],
        'X':[[(0,0),(1,1)],[(1,0),(0,1)]]}
    for a,c in zip([459,610,758,930,1193,1352,1520],'FIATLVX'):
        for w,k in [(38,'#9e5a28'),(30,au),(11,ivory)]:
            for path in letters[c]:
                line([(a+113*x,803+y*394) for x,y in path],k,w)
    for i in (-1,1):
        for j in range(5):
            x=1024+i*(667+77*j)
            shape([(x,1002),(x-39,877),(x,752),(x+39,877)],au,None)
            shape([(x,1002),(x-39,1127),(x,1252),(x+39,1127)],teal,None)
    # Tiny glass cubes follow a wavy grid. Longitudinal density matches the curved wall.
    y,x=np.indices((n,n),dtype='f')
    u=x/5.2+np.sin(.024*y+.04*x)*.1+np.sin(.036*y)*.17
    v=y/11.84+np.sin(.043*x+.01*y)*.18
    ii=np.int32(np.round(u))
    jj=np.int32(np.round(v))
    rim=np.maximum(abs(u-ii),abs(v-jj))
    q=R(-1,1,(180,400))[jj,ii]
    t=np.clip((rim-.39+.021*q)*8,0,1)
    c=np.asarray(im)[np.clip(np.int32(jj*11.84),0,n-1),np.clip(np.int32(ii*5.2),0,n-1)]
    pack('Mosaic',c*(1+q*.156-t*.49)[...,None],.51*q-1.46*t,R(-6,6,x.shape)[...,None])

def stars():
    global d
    im=Image.new('RGB',(512,512),'#29465d')
    d=ImageDraw.Draw(im)
    for y in range(32,512,64):
        for x in range(16+32*((y//64)%2),512,64):
            a=R(6,14)
            for t in range(4):
                line([(x+a*cos(t*pi/4),y+a*sin(t*pi/4)),(x-a*cos(t*pi/4),y-a*sin(t*pi/4))],ivory,3)
    pack('Stars',np.asarray(im),R(-.25,.25,(512,512)),R(-12,12,(512,512,1)))
if __name__=='__main__':
    (ROOT/'maps').mkdir(exist_ok=True)
    for name in ('Pastor','Sea','Anchor','Fish'):panel(name)
    mosaic()
    stars()
