from forms import *
from domus import foliage

def cavern():
    # Bent rock strata from the lip into a small cell, with a rough terminal wall.
    ang=np.linspace(-pi,pi,101)
    s,c=np.sin(ang),np.cos(ang)
    t=ang
    crag=.067*np.cos(5*t)+.044*np.sin(8*t)+.029*np.sin(13*t)
    lip=1.22*s*(1+crag)
    top=1.063+1.351*c*(1+crag)
    def rough(p,k):
        q=R(-k,k,p.shape)
        q[:,-1]=q[:,0]
        return p+q
    def shell(p):
        z=p[:,:,2]
        m=.847+.11*np.sin(14*z+.51*p[:,:,0])+.06*np.sin(z*4.18)
        hsv=V([.946,.837,.684])*m[:,:,None]
        add('Cave','Lime',p,grid(*z.shape),
            np.stack(((p[:,:,0]+p[:,:,1]*.84),z),2),hsv.reshape(-1,3))
    wall=[]
    for k in np.linspace(0,1,42):
        width=1+.41*np.sin(pi*k)
        vertex=np.stack((lip*width+.413*k,4.51+5.33*k+.128*np.sin(3*t+5*k),top*(1+.172*np.sin(3*k))),1)
        wall.append(vertex)
    for k in np.linspace(.93,.009,12):
        wall.append(np.stack((lip*k+.413,9.84+.128*k*np.sin(3*t+5)+.62*(1-k*k),1.153+(top*1.024-1.153)*k),1))
    wall=np.array(wall)
    rim=wall[0].copy()
    raw=wall.copy()
    wall=rough(wall,.039)
    wall[-12:]=raw[-12:]+(wall[-12:]-raw[-12:])*np.linspace(1,.004,12)[:,None,None]
    wall[0]=rim
    shell(wall)
    slab('Back',4.41,10.777,0,3.281,.33,3.037,'Tuff')
    face=[]
    for k in np.linspace(0,1,44):
        x=(1-k)*lip+k*12.3*s
        y=4.51+.128*np.sin(3*t)*(1-k)+1.56*k-.47*np.sin(14*k)+.331*k*np.cos(12*t)
        z=(1-k)*top+k*(.97+6.528*c)
        face.append(np.stack((x,y,z),1))
    p=rough(np.array(face),.082)
    p[0]=np.stack((lip,4.51+.128*np.sin(3*t),top),1)
    shell(p)
    for i in range(81):
        a=R(.08,.92)
        j=rng.integers(0,100)
        x,y,z=p[round(a*43),j]
        if z<.2 or (abs(x)<1.41 and z<2.8):continue
        q=spin(R(-.17,.17))@frame([R(-.23,.23),.097,1])
        r=R(.27,.748)
        lathe('Ledges','Lime',(x,y,z),[(.05,-.6*r),(.61*r,-.5*r),(.95*r,-.28*r),
            (1.04*r,.09*r),(.88*r,.27*r),(.53*r,.54*r),(.015,.6*r)],(.958,.781,.621),
            10,q,.24,stretch=(R(1.3,1.8),.79))
    # Translate the connected cave to the right of the hut.
    for piece in parts['Cave']['Lime']+parts['Ledges']['Lime']:
        piece[0][:,0]+=4.
    for s in [-1,1]:
        for x,y in [(s*13,18),(s*22,21),(s*31,5),(s*47,25),(s*37,-16),(s*13,-36),(s*42,-38),(s*29,39),(s*7,36)]:
            h=R(4.78,11.25)
            for j in range(6):
                a=R(-3.5,3.5)
                for i in range(4):
                    z=i*h*.209
                    w=R(4,7)*(1-.14*i)
                    block('DesertRidge','Lime',(x+2*a,y+j*.74,z),(w*1.52,w,h*.431),(.937,.757,.593),spin(R(-.35,.35))@frame([R(-.124,.124),.082,1]),.435,.98,2)
    for s in (-1,1):
        for k in range(48):
            w=R(.16,.61)
            x,y=4+s*R(1.45,10),R(2.45,6.5)
            block('Debris','Lime',(x,y,.08),(1.24*w,.847*w,w),(.932,.851,.689),R(0,6),w*.23,.963,1)

def mat(x,y,z):
    slab('Mat',x,y,z,1.061,1.986,.039,'Wool',(.561,.429,.286))
    for j in range(41):
        pole('Rushes','Reed',(x-.51+j*.0255,y-.985,z+.044),(x-.51+j*.0255,y+.985,z+.044),.012,R(.594,.962),6)
    for i in [-1,1]:
        for j in range(5):
            y0=y+i*(.81+.032*j)
            pole('Binding','Reed',(x-.533,y0,z+.054),(x+.53,y0,z+.054),.013,.26 if j%2 else .97,6)
    for i in range(3):
        slab('Coverlet',x+.008*i,y+.544,z+.066+.056*i,.961,.477,.062,'Wool',(.347,.204,.161),R(-.04,.04),.022)
def basket(x,y,z):
    for i in range(12):
        r=.174+i*.006
        ring=[[x+cos(t)*(r+.007*cos(t*18+i*pi)),y+sin(t)*(r+.007*cos(t*18+i*pi)),z+.013+i*.021] for t in np.linspace(0,2*pi,120)]
        tube('Basket','Reed',ring,.012,R(.73,.99))
    for j in range(36):
        m=spin(j*pi/18)
        pole('Ribs','Reed',m@[.174,0,0]+[x,y,z],m@[.242,0,.248]+[x,y,z],.009,.803,6)

def make():
    terrain(0,0,-.01,131,131,(.986,.923,.741))
    cavern()
    slab('Floor',-3.361,-1,-.117,4.833,5.348,.119,'Road',.812)
    section('Mud',-5.743,-.984,-3.523,2.929,[(-3.904,-2.823,0,2.092)],d=.397,col=(.714,.56,.388))
    section('Mud',-5.72,-.984,1.506,2.92,mat='Brick',col=(.914,.811,.676))
    for s in (-1,1):
        section('Mud',-3.511,1.632,-3.36+s*2.304,3.027,[(-2.058,-1.102,1.205,2.271)] if s==1 else [],True,.399,col=(.732,.564,.417))
        wall('Foot',-3.738,1.691,-3.364+s*2.477,0,.61,.293,True,.262)
        wall('Foot',-5.79 if s<0 else -2.82,-3.918 if s<0 else -.942,-3.68,0,.559,.287,False,.238)
        slab('Frame',-3.36+s*.629,-3.721,0,.177,.159,2.199,'Timber',.563)
    slab('Frame',-3.36,-3.711,2.086,1.672,.251,.166,'Timber',.408)
    planks('Door',-4.043,-2.799,0,.982,2.065,pi/2,.613)
    for j in range(9):
        x=-5.534+.542*j
        pole('Joists','Timber',(x,-3.994,2.758),(x,1.92,2.72),.102,.56,10)
    for j in range(83):
        y=-3.83+.067*j
        pole('Reeds','Reed',(-6.059+R(-.08,.08),y,2.871),(-.653+R(-.08,.08),y,2.867),.039,R(.59,.96),6)
    slab('Roof',-3.36,-1.102,2.91,5.013,5.519,.22,'Mortar',(.962,.793,.579))
    mat(-4.741,-.385,0)
    mat(4.985,8.031,0)
    table('LowTable',-2.316,-.106,0,1.16,.519,.532)
    scroll('Roll',-2.234,-.077,.538,.229)
    urn('Pitcher',(-2.042,.806,0),.64)
    urn('Pitcher',(-1.789,-2.469,0),.566)
    urn('Pitcher',(3.548,8.478,0),.454)
    oil('TableLamp',-2.709,-.067,.534,.741,.674)
    basket(-2.527,-2.36,0)
    basket(4.162,9.209,0)
    slab('Shelf',3.366,7.106,-.046,.631,.846,.501,'Lime')
    oil('CaveLamp',3.534,6.938,.461,.368,.983)
    for j in range(43):
        x,y=R(-10,10),R(-7,4)
        if -6.26<x<-.45 and -5<y<2:continue
        if abs(x+3.36)<.51 or abs(x-4)<.51:continue
        foliage(x,y,-.037,R(.16,.52),9)
    return [[[-3.354,-7,0],[-3.354,.53,0]],[[4,2,0],[4,8.55,0]]]
