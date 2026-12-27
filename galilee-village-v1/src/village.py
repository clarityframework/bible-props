from common import *

def roofpan(s,x,y,z):
    for i in range(13):
        u=x-5.85+i*.975
        s.bar('Palm_joist',[u,y-.24,z-.08],[u,y+4.26,z-.08],.095,cedar,WOOD,9,.087)
    for j in range(3):
        for i in range(6):
            u=x-5+i*2;v=y+.5+j*1.5
            name='Repair_panel' if (i,j)==(2,1) else 'Clay_roof'
            s.brick(name,[u,v,z+.112],[2,1.5,.174],V([.88,.868,.69]),SOIL)
            for k in range(10):
                a=v-.68+k*.15
                s.bar(name,[u-1,a,z],[u+1,a,z],.033,STRAW,WOOD,5)
            if name=='Repair_panel':
                for k in range(20):
                    r=s.r.uniform(-.48,.48,2)
                    s.bar('Spare_reeds',[u+r[0],v+r[1],z+.225],[u+.99+r[0],v+.21+r[1],z+.232],.013,STRAW)
    for j in range(3):
        s.brick('Low_rim',[x+(-1+j)*4,y+4.16,z+.29],[4,.22,.21],s.rock,CUT)

def shelter(s):
    u=V([4.71,-2.74,0.])
    for dx in [-.86,.86]:
        for dy in [-1.29,1.29]:
            s.bar('Byre',u+[dx,dy,-.1],u+[dx,dy,2.31],.063,cedar,WOOD)
    for j in range(22):
        s.bar('Byre',u+[-1.24,-1.48+j*.141,2.25],u+[1.27,-1.48+j*.141,2.355],.081,STRAW,WOOD,6)
    p=u+[-1.19,-.31,0.]
    # A hollow, hand-cut trough. The rim and bottom are one grid strip.
    a,v=np.meshgrid(lin(0,2*pi,26),np.arange(8))
    def q(t):return np.sign(t)*np.power(abs(t),.47)
    r=V([.12,.82,1,1,.77,.71,.56,.01])[v]
    z=V([.006,.007,.108,.517,.512,.291,.169,.16])[v]
    s.grid('Manger',CUT,xyz(q(cos(a))*.32*r,q(sin(a))*.769*r,z)+p,a*.33,v*.06,LIME*.8)
    for i in range(64):
        b=p+s.r.uniform([-.13,-.41,.318],[.13,.41,.426])
        s.bar('Straw',b,b+s.r.uniform([-.055,-.16,.057],[.055,.16,.157]),.012,STRAW,FLAT,5)

def town(kind):
    s=Land(kind)
    b=s.site()
    for y in [0,4]:
        holes=[opening(-3.9),vent(-2.47),opening(0,1.14),vent(1.33),opening(3.84)] if y==0 else [vent(-3.7),vent(.48),vent(3.7)]
        b.wall(-6,6,y,0,2.7,holes,d=.46,role='Rooms')
    for x in [-5.77,-1.98,1.98,5.77]:b.wall(.23,3.77,x,0,2.7,along=True,d=.46,role='Divisions')
    for x1,x2 in [(-6,-1.02),(1.02,6)]:b.wall(x1,x2,-5.75,0,1.11,d=.38,role='Gate')
    for x in [-5.77,5.77]:b.wall(-5.56,-.23,x,0,1.41,d=.46,along=True,role='Yard')
    stair(b,-5.014,-5.1,0,1.02,16,.18,.309)
    s.fit(b,'House',True)
    roofpan(s,0,0,2.68)
    for x in (-4,0,4):s.brick('Flag_floor',[x,2,-.092],[3.98,3.87,.181],V([.9,.871,.827]),SOIL)
    s.brick('Court',[0,-2.88,-.092],[11.69,5.62,.177],V([.844,.81,.72]),SOIL)
    for i in range(9):
        s.brick('Entry',[0,-6.4-i*.82,-.057],[1.5,.826,.104],LIME*.79,CUT)
    for k in [-1,1]:
        for j in range(12):
            s.boulder('Lane_edge',[.918*k,-6.18-j*.618,.015],[.338,.58,.151],c=s.rock*.86)
    s.jar('Water_jar')
    before=set(s.parts)
    well(s)
    for n in set(key[0] for key in set(s.parts)-before):s.at(n,[1.,-2.62,0])
    s.place['Water_jar']=[(V(p)+[.41,-2.62,0],a,b) for p,a,b in s.place['Water_jar']]
    shelter(s)
    s.tree()
    for x,y in [(6.9,3),(7.57,-4),(-8.7,-7.6),(-8.35,4.32),(-9.57,-2.97),(3.8,5.27)]:
        s.at('Olive',[x,y,-.15],x,.69+.34*(abs(x)>6))
    for j in range(3):
        village=dwelling(where='galilee' if s.dark else 'jerusalem',rooms=2+j%2,seed=9+j,lod='far')
        name='Neighbour_'+str(j)
        s.fit(village,name)
        for k in range(5):
            x=-24+k*12;y=10+j*11
            s.at(name,[x,y,-.15],pi*(j%2),.89)
        for k in [-1,1]:
            s.at(name,[k*13.8,-2-j*11,-.15],pi*.5*k,.87)
    s.scatter(494);s.horizon()
    figure(s)
    s.at('Scale_170',[.11,-5.93,0],-pi/2)
    s.at('Scale_170',[-4.2,1.1,2.88],pi/2)
    s.at('Scale_170',[3.8,.17,0],pi/2)
    for x in (-3.06,1.92):
        s.brick('Sill',[x,-.35,1.125],[.33,.27,.092],cedar,WOOD)
        s.lamp('Oil',[x,-.409,1.17])
    s.lamp('Oil',[-1.51,-5.754,1.121])
    return s
