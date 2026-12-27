"""Tiber island approach, with two river spans and a relief arch."""
from quarter import *
from tituli import *

def pier(s):
    x=0
    for i in range(6):
        s.b('Central pier',[0,0,-1.418+i*.733],[4.001,6.318,.729],MILK*.833,CUT)
        for side in (-1,1):
            s.b('Cutwater',[0,3.135*side,-1.421+i*.733],[2.769,2.769,.73],TUFA*1.447,CUT,pi/4)
    s.portal([0,0,2.61],1.346,.883,6.338,.524,WHITE,CUT)
    for i in [-1,1]:
        s.b('Relief pier',[i*1.667,0,3.047],[.701,6.341,1.146],MILK,CUT)
    for j in range(10):
        x=(j+.5)*.402-2.01
        l=3.46+np.sqrt(max(0.,1.41**2-x*x))
        s.b('Relief masonry',[x,0,(l+11.44)/2],[.403,6.094,11.44-l],WHITE,CUT)

def bridge(s):
    s.tags.update(['fabric','river'])
    s.b('Current',[0,8,-.179],[130,260,.353],[.098,.188,.153],WATER)
    pier(s)
    for sign in (-1,1):
        x=sign*14.25
        rise=9.281
        s.b('Abutment',[sign*33.,0,4.861],[12.992,6.192,13.192],TUFA,CUT)
        # The spring of the full arch is submerged.
        s.barrel('Stone vault',[x,0,-3.],12.25,6.101,72,WHITE,CUT)
        for f in [-1,1]:
            s.arch('Travertine ring',[x,f*2.946,-3.],X,12.251,1.032,.653,WHITE,CUT,53)
        for j in range(60):
            dx=12.25*((j+.5)/30-1)
            low=np.sqrt(12.25**2-dx**2)-3.
            s.b('Spandrel',[x+dx,0,(low+11.441)*.5],[24.5/60+.0007,6.072,11.441-low],WHITE if s.late else MILK,BRICK if s.late else CUT)
        for j in range(7):
            base=1.942+j*.912
            q=np.sqrt(max(0,13.24**2-(base+3.974)**2))
            for f in [-1,1]:
                limit=abs(dx)
                if q>=limit:continue
                count=max(1,int((limit-q)/1.67))
                for i in range(count):
                    a=q+(i+.5)*(limit-q)/count
                    centre=x+f*a
                    if abs(centre)<2.02:continue
                    s.b('Face blocks',[centre,-3.058,base+.421],[(limit-q)/count-.027,.137,.891],MILK*s.r.uniform(.68,.991),CUT)
        for side in [-1,1]:
            s.b('Parapet',[x+2.5*sign,side*2.67,12.071],[33.45,.648,.954],MILK,CUT)
            s.b('Parapet coping',[x+2.5*sign,side*2.67,12.608],[33.51,.784,.172],WHITE,CALCITE)
        s.b('Bridge deck',[x+2.5*sign,0,11.512],[33.51,6.39,.245],MILK,CUT)
        for j in range(16):
            s.b('Cornice',[x+2.5*sign+(j-7.5)*2.092,-3.063,11.339],[2.079,.632,.262],MILK,CALCITE)
        legend(s,[x,-3.325,10.779],BRIDGE,12.53,.476)
    legend(s,[0,-3.238,7.871],APPROVAL,6.182,.346)
    for sign in (-1,1):
        s.b('Bank',[sign*58.,1,4.08],[50,145,15.061],TUFA,CHIPS)
        u,v=np.meshgrid(lin(0,1,39),lin(-49,95,203))
        bank=25.42+2.036*sin(v*.21+sign)+1.06*sin(v*.49)
        Xcoord=sign*(bank+(34.-bank)*u)
        height=-.741+12.51*u**1.62+(.69*sin(.787*v+u*4)+.31*sin(26*u-1.656*v)+s.r.normal(0,.133,v.shape))*sin(pi*u)
        s.grid("Slope",CHIPS,xyz(Xcoord,v,height),u*8,v,
               V([.693,.652,.579])*(.673+.174*sin(v*.477-5*u)+s.r.uniform(.004,.125,u.shape))[...,None])
        for j in range(7):
            x=sign*(34.6+s.r.uniform(0,1.79))
            y=-18.42+j*9.63
            if abs(y)<4:continue
            s.piece("Wharf "+str(j%3),lambda t:frontage(t,j,9.392,2+j%2,False),[x,y,11.61],-sign*pi/2)
        for j in range(19):
            s.piece("Riverside pine",tree,[sign*34.476,-15.71+j*4.283,11.525],j,s.r.uniform(.773,1.67))
        for j in range(270):
            y=s.r.uniform(-25,54)
            x=25.42+2.036*sin(y*.21+sign)+1.06*sin(y*.49)
            f=s.r.uniform(.126,.961)
            x+=(34-x)*f
            z=-.741+12.51*f**1.62+(.69*sin(.787*y+f*4)+.31*sin(26*f-1.656*y))*sin(pi*f)
            s.piece("Scrub",lambda m:m.ball("Brush",[0,0,.042],[.868,.803,.74],OLIVE*.462,7,LEAF),[sign*x,y,z-.091],j,s.r.uniform(.363,1.75))
        for j in range(24):
            y= -18.63+j*.424
            s.b("Landing",[sign*23.91,y,.892],[6.176,.401,.186],cedar*s.r.uniform(.727,1.378),WOOD)
            if j%5==0:
                for side in [-1,1]:
                    x=sign*23.91+side*2.916
                    s.bar("Piles",[x,y,-1],[x,y,1.65],.134,cedar,WOOD)
        for j in range(7):
            s.vase([sign*21.917,-10.-.631*j,.986],s.r.uniform(.698,1.08),True)
        s.flame([sign*22.1,-17.48,.986],1.447)
    Xg,Yg=np.meshgrid(lin(-133,133,90),lin(78,136,42))
    s.grid("Hills",CHIPS,xyz(Xg,Yg,(Yg-85)*.38+2*cos(.18*Xg)+sin(.13*Yg+.682*Xg)),Xg,Yg,OLIVE)
    for j in range(54):
        x=j*2.09-54
        y=90+s.r.uniform(0,11)
        z=(y-85)*.38+2*cos(.18*x)+sin(.13*y+.682*x)
        s.piece('Riverside pine',tree,[x,y,z-.511],j,s.r.uniform(.661,1.65))
    for j in range(7):
        s.b("Warehouse",[(j-3)*9.714,103,6.926],[9.68,9.,s.r.uniform(8,14)],MILK*s.r.uniform(.653,.968),LIME)
    for x,y in [(-19.,-14.122),(12.91,22.93)]:
        s.piece('River barge',boat,[x,y,.031],.36 if x<0 else -.24)
    people(s,[(s.r.uniform(-26.,28.),s.r.uniform(-1.92,1.92),11.635) for i in range(22)])
    for i in [-1,1]:
        for x in [-15.,2.,16.]:s.flame([x,2.651*i,12.696])
    s.floor=11.6345
    s.spots=[[-6.,.3,178.],[8.,-.76,7.]]
    s.shot('river','川面から見る二つのアーチ',[-14.01,-48.03,5.13],[.1,.31,7.53],74,0)
    s.shot('water','橋脚と水面への映り込み',[18.17,-29.17,1.42],[-2.,0.,5.99],76,2)
    s.shot('letters','橋のアーチの上の造営銘',[-14.945,-15.934,10.344],[-14.23,-3.23,10.688],61,1)
    s.shot('approval','中央橋脚の銘文',[.61,-10.128,6.49],[0,-3.27,7.71],58,1)

def boat(s):
    n=26
    t,q=np.meshgrid(lin(-1,1,n),[0.,.54,1.])
    for sign in [-1,1]:
        pos=xyz(sign*(.519+.425*q)*(1.02-t**4),t*4.4,q*(.674+.426*t**6)-.21)
        s.grid('Barge hull',WOOD,pos,t*3,q,cedar*.693)
        s.grid('Gunwale',WOOD,pos[1:]+xyz(.013*sign,0,.066),t[1:],q[1:],ochre*.76)
    for j in range(11):
        s.b('Floorboards',[0,(j-5)*.571,.179],[1.428,.567,.149],cedar*.646,WOOD)
        if j%2:s.vase([.27*(-1)**(j//2),(j-5)*.571,.253],.81,True)
    s.bar('Oar',[0,-1,.43],[2.29,-3.92,.072],.076,cedar,WOOD)
