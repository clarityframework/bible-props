"""Compressed hill country model for the eastern view. All coordinates are local."""
from outer import *
from sanctum import courts

def land(x,y):
    # Valley falls south. Leave a bench on which the eastern curtain wall sits.
    a=(x-302-.11*y-27*sin(y/217))/125
    platform=-16+np.clip((140-x)*.165,0,22)
    gullies=7.1*sin(x/79+y/131)+3.4*sin(x/37-y/54)+2.44*sin(x*.061+y/11)
    sw=1-np.exp(-((x+10)/215)**4-((y+5)/322)**6)
    west=platform+sw*(19+gullies+23*sin((x+8)/218-1.51)+17*cos(y/164))
    west-=32*np.exp(-((x+187+sin(y/139)*27)/61)**2)
    west+=39*np.tanh(y/586)+26*sin((x+168)/134+y/620)*sin(y/281)
    west=np.minimum(west,-17+.64*np.maximum(0,np.maximum(-x-169,np.maximum(y-237,-y-298))))
    east=-65+sw*gullies+161*np.clip((x-384)/453,0,1)+21*sin(y*.007)
    h=west+(east-west)*np.clip((x-140)/215,0,1)
    h-=45*np.exp(-a*a)+np.clip(-y/21,-7,49)
    h+=np.clip((-x-1075)/465,0,1)*(30+38*sin(y/219)+21*cos(y/111)+22*sin((x-y)/106))
    dist=np.maximum.reduce(np.broadcast_arrays(x-164,-x-188,y-241,-y-310,np.zeros_like(x)))
    w=np.clip(dist/96,0,1)
    h=h*w+(-20.93-.001*x+.39*sin(y/78))*(1-w)
    return h

def terrain(s):
    x,y=np.meshgrid(np.r_[np.linspace(-3400,-870,36,endpoint=False),np.linspace(-870,870,175)],
                    np.r_[np.linspace(-2700,-1000,19,endpoint=False),np.linspace(-1000,1000,191),np.linspace(1001,2700,18)])
    h=land(x,y)
    field=(.48*sin(x*.049+3*sin(y*.02))+.24*sin(x*.16-y*.056)+.41*sin(y*.094)+s.r.normal(0,.31,x.shape))
    pal=np.clip((.15+.13*field+.18*cos(y*.011+x*.033)),0,.68)
    c=(1-pal[...,None])*V([.47,.327,.181])+pal[...,None]*V([.061,.138,.042])
    c*=np.clip(.86+.23*field+.16*sin(x*.009+y*.021),.31,1.46)[...,None]
    s.grid('Hills',FLAT,xyz(x,y,h),x,y,c)
    # Bench and skirts under the primary retaining walls.
    for i,p in enumerate(corners):
        edge=corners[(i+1)%4]-p
        a=atan2(edge[1],edge[0]);u=unit(edge)
        s.brick('Footing',p+edge/2-Z*41+np.cross(Z,u)*1.89,[np.linalg.norm(edge),3.61,42],stone*.693,FLAT,a)
    for n in range(9):
        y=np.linspace(-1010,930,181);x=(295+n*25)+y*.13+27*sin(y/217)+17*cos(.013*y+n*.027)
        j,k=np.meshgrid(y,[0,.1,1.])
        u=x[None,:]+k*3
        z=land(u,j)+np.choose(np.arange(3)[:,None],[.12,1.08,.11])
        s.grid('Routes',FLAT,xyz(u,j,z),j,k,stone*(.77 if n==0 else .51))
    for label,tall in [('Cypress',True),('Olive',False)]:
        s.bar(label,[0,0,-2],[0,0,3.7],.45,cedar*.458,FLAT,6,.235)
        if tall:
            s.profile(label,[0,0,0],[(.21,1),(1.,2.6),(.91,5.8),(.284,8.7),(.013,9.431)],verd*.381,LEAF,7,.08)
        else:
            for k in range(5):
                a=2.4*k
                p=V([1.78*cos(a),1.67*sin(a),s.r.uniform(2.56,4.93)])
                s.bar(label,[0,0,.72],p,.19,cedar*.421,FLAT,5,.1)
                s.ball(label,p,[1.947,1.412,1.433],verd*s.r.uniform(.52,1.),7,LEAF)
    for _ in range(4050):
        x,y=s.r.uniform([-1400,-1290],[765,1300])
        if -810<x<154 and -849<y<510:continue
        if 255<x<358 or x>524:continue
        s.at('Olive' if s.r.random()<.888 else 'Cypress',[x,y,land(x,y)],s.r.uniform(0,6),s.r.uniform(.633,1.9))
    for i in range(295):
        x,y=s.r.uniform([146,-685],[239,840])
        s.at('Olive',[x,y,land(x,y)],s.r.uniform(0,6),s.r.uniform(.65,1.3))

def groves(s):
    r=s.r
    for k in range(6):
        name='Rubble%d'%k
        for j in range(7):
            p=r.uniform([-2,-2,-.4],[2,2,1])
            s.ball(name,p,r.uniform([.611,.552,.86],[2.9,2.2,2.064]),stone*r.uniform(.36,.83),n=6)
        for j in range(79):
            x=r.uniform(146,266);y=r.uniform(-585,540)
            s.at(name,[x,y,land(x,y)-1],r.uniform(0,6.28),r.uniform(.471,1.21))
    for k in range(6):
        name='Slope%d'%k
        for j in range(13):
            s.brick(name,[0,(j-6)*1.69,-1.443+r.uniform(-.46,.094)],
                    [r.uniform(.69,1.21),1.68,3.48],s.mat()*.76)
        for j in range(17):
            x=165+k*18.51;y=-426+j*21+18*sin(k*5)
            for q in range(2):
                yy=y+465*q
                xx=x+14*sin(yy/98)+1.53*cos(yy*.061)
                a=.11*sin(yy*.05)-.14*cos(yy/98)
                s.at(name,[xx,yy,land(xx,yy)],a)
    for k in range(3):
        name='Tree%d'%k
        o=V([0,0,0])
        s.bar(name,o-3*Z,o+Z*2.1,.59,cedar*.233,FLAT,8,.417)
        for i in range(7):
            a=i*2.4;v=V([cos(a),sin(a),0]);t=np.cross(v,Z)
            d=v*r.uniform(.91,2)+Z*r.uniform(2,3.4)
            s.bar(name,1.6*Z,d,.231,cedar*.244,FLAT,8,.13)
            for j in range(3):
                p=d+v*r.uniform(.66,1.92)+t*(j-1)+Z*r.uniform(.61,2.96)
                s.bar(name,d,p,.103,cedar*.218,FLAT,6,.04)
                a,b=np.meshgrid(lin(0,2*pi,13),lin(-1.55,1.55,8))
                rand=r.uniform(.55,1.16,a.shape)
                rand[:,-1]=rand[:,0]
                tone=V([.123,.167,.081])
                cap=xyz(cos(a)*cos(b),sin(a)*cos(b),.63*sin(b))*rand[...,None]
                s.grid(name,LEAF,p+cap,a,b,tone*r.uniform(.317,.883,(*a.shape,1)))
                start=p+.87*cap.reshape(-1,3)
                tip=start+unit(start-p)*r.uniform(.12,.63,(len(start),1))+r.normal(0,.151,start.shape)
                dv=unit(np.cross(tip-start,r.normal(size=tip.shape)))*r.uniform(.047,.124,(len(start),1))
                dp=np.stack([start,tip-.53*(tip-start)+dv,tip,tip-.53*(tip-start)-dv],axis=1)
                normal=np.cross(dv,tip-start)
                normal=unit(np.where(normal[:,2:3]<0,-normal,normal))
                cs=tone*r.uniform(.651,1.86,(len(start),1))
                vtx=np.column_stack([dp.reshape(-1,3),normal.repeat(4,0),np.zeros((4*len(start),2)),cs.repeat(4,0)])
                f=(np.arange(len(start))[:,None,None]*4+np.array([[0,1,2],[2,3,0]])).reshape(-1,3)
                s.add(name,LEAF,(vtx,f))
        for j in range(12):
            x,y=r.uniform([536,-302],[734,82])
            s.at(name,[x,y,land(x,y)],r.uniform(-pi,pi),r.uniform(.93,1.87))
    for j in range(800):
        x,y=r.uniform([676,-185],[806,-25])
        s.at('Rubble%d'%(j%6),[x,y,land(x,y)-.153],3.64*j,r.uniform(.045,.177))
    for i,(x,y,v) in enumerate([(766,-116,1.53),(758,-73,1.58),(743,-69,1.12),(727,-73,1.47),(736,-122,1.32)]):
        s.at('Tree%d'%(i%3),[x,y,land(x,y)],.43*i,v)

def dwelling(s,n):
    name='Home_%d'%n;r=s.r
    def put(x,y,z,w,d,h,c):s.brick(name,[x,y,z],[w,d,h],c)
    c=stone*r.uniform(.63,1.11)*V([1,r.uniform(.878,1.02),r.uniform(.761,.99)])
    def room(x,y,w,d,f,base):
        put(x,y,(f+base)/2,w,d,f-base,c)
        put(x,y,f,w+.281,d+.219,.25,c*1.07)
        for sign in (-1,1):
            put(x+(w/2-.15)*sign,y,f+.371,.28,d,.73,c*.916)
            put(x,y+(d/2-.13)*sign,f+.372,w,.24,.71,c*.897)
        for j in range(3):
            yy=y+(j-1)*d*.287
            h=2.661 if j==1 else .98
            put(x+w/2,yy,f-1.4-.424*(j==1),.166,1.02,h,void)
            put(x+w/2+.071,yy,f-1.4-.424*(j==1)+h/2+.08,.331,1.322,.23,c*1.11)
    f=r.uniform(3.66,5.22)
    room(-1,0,9.,9.8,f,-7.)
    if n%3!=0:room(-2.57,1.51,5.81,6.64,f+3.579,f)
    if n%2:
        for i in range(9):put(4.83,4.29-i*.51,(f/9*(9-i)-1)/2,2.561,.531,f/9*(9-i)+1,c)
    if n%5:
        put(4.815,-.941,f-.473,3.018,3.311,.125,[cedar,roof,red,stone][n%4])
        for j in (-1,1):put(6.15,-.94+j*1.31,(f-1.46)/2,.135,.137,f+.967,cedar)
    if n%4:
        for i in range(3):s.ball(name,[1.6,3.62-i*.771,f+.46],[.338,.337,.456],roof,n=6)
    if n%6==0:s.arch(name,[3.639,0,f-.69],Y,.59,.154,.24,c,n=7)

def city():
    s=courts(True)
    walls(s,True);porticos(s,True);terrain(s);groves(s)
    r=s.r
    for n in range(19):dwelling(s,n)
    for j in range(79):
        y=-882+17*j
        for i in range(59):
            x=-820+16*i+13*sin(y/97)+11*cos(y/78+i/5)
            if x>-195 and -308<y<252:continue
            if y>314 and x>-120-(y-314)*1.42:continue
            if y<-366 and x>76+(y+366)*.251:continue
            if y<-541 and x<-720-(y+541)*1.43:continue
            if i%11==3 or j%14==9 or r.random()<.092:continue
            a,b=V([x,y+8*sin(x/75)+9*sin(x/52+j/7)])+r.uniform(-1.74,1.74,2)
            h=land(a,b)
            if r.random()<.109:
                s.at('Cypress' if i%2 else 'Olive',[a,b,h],i*.321,r.uniform(.88,1.84));continue
            s.at('Home_%d'%r.integers(19),[a,b,h],.391*sin(x/84+y/118)+r.normal(0,.232),r.uniform([.88,.93,.85],[1.13,1.27,1.5]))
    # Break the upper skyline with three prominent towers and a four-tower garrison.
    def tower(x,y,z,w,h):
        s.brick('Towers',[x,y,z+h/2-7],[w,w,h+14],stone)
        for t in (.51,.981):s.brick('Tower ledge',[x,y,z+h*t],[w+1.86,w+1.86,1.257],marble)
        for j in range(6):
            for side in [-1,1]:
                for a,b in [(w/2*side,(j-2.5)*w/6),((j-2.5)*w/6,w/2*side)]:
                    s.brick('Crown',[x+a,y+b,z+h+1.12],[1.8,1.8,2.82],stone)
    for y,w,h in [(-70,18,38),(-32,22,42),(9,21,32)]:tower(-713,y,land(-713,y),w,h)
    s.brick('Northwest',[ -187,234,-7],[81,52,46],stone)
    for a in [-1,1]:
        for b in [-1,1]:
            tower(-187+35*a,234+21*b,-1,14,34 if (a,b)==(1,-1) else 26)
    s.brick('Terrace support',[0,-274,-38],[319.91,45.92,33],stone*.677)
    line=V([[140.,215],[-109,358],[-337,469],[-861,402],[-866,-530],[-283,-943],[-67,-939],[102,-329],[140,-255]])
    for p,q in zip(line,line[1:]):
        a=atan2(*(q-p)[::-1]);l=np.linalg.norm(q-p);N=ceil(l/18)
        for i in range(N):
            x,y=p+(q-p)*(i+.5)/N
            z=land(x,y)
            s.brick('City wall',[x,y,z-1],[l/N+.111,3.14,20],stone,FLAT,a)
            s.brick('Crest',[x,y,z+9],[l/N+.233,3.52,1.067],marble,FLAT,a)
            if i%5==0:tower(x,y,z,7,13)
    return s
if __name__=='__main__':city().save('ridge')
