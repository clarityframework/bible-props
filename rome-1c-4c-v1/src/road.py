"""The eastern approach. The water channels predate the enclosing wall."""
from quarter import *
from tituli import BAKER,legend

def memorial(s):
    # Paired lower drums and rows of cylindrical hollows on a tufa footing.
    s.ledges('Tufa podium',[0,0,0],8.648,4.7,[(.19,.461),(.034,.317),(.106,.233)],TUFA,CUT)
    s.b('Concrete core',[0,0,3.61],[7.724,3.847,5.88],TUFA,CUT)
    for sign in [-1,1]:
        s.b('Return',[sign*4.002,0,3.834],[.511,4.238,5.793],MILK,CUT)
    for i in range(8):
        x=(i-3.5)*.962
        for a in [-1,1]:
            s.profile('Upright drums',[x+a*.226,-2.,1.001],[(.217,0),(.219,1.906),(.239,2.01)],MILK,CALCITE,21)
    s.ledges('Band',[0,0,3.],8.424,4.371,[(.061,.081),(0,.614),(.095,.087)])
    legend(s,[0,-2.213,3.384],BAKER,7.519,.319,False)
    s.b('Hollows backing',[0,-1.946,5.195],[8.427,.141,2.933],MILK,CUT)
    for i in range(9):
        for j in range(3):
            x=(i-4)*.899;z=4.256+j*.929
            p=V([x,-2.017,z])
            s.ball('Shadow in recess',p,[.386,.012,.386],INK,k=DARK)
            a,b=np.meshgrid(lin(0,2*pi,26),[.319,.327,.365,.431,.439])
            depth=V([0,.154,.199,.187,-.018])[:,None]
            s.grid('Horizontal drums',CALCITE,p+xyz(cos(a)*b,-depth,sin(a)*b),a*.337,b,MILK)
    s.ledges('Bakery frieze',[0,0,6.612],8.49,4.32,[(.16,.159),(.044,.497),(.19,.141),(.22,.1)])
    for i in range(19):
        p=V([(i-9)*.431,-2.229,6.796])
        q=p+Z*.332+X*(.083*cos(i))
        s.bar('Relief body',p,q,.083,MILK,CALCITE,8,.069)
        s.ball('Relief head',q+.068*Z,[.051,.057,.061],MILK,8,CALCITE)
        s.bar('Relief arm',q-.072*Z,p+.198*X+Z*(.16+.063*sin(i)),.03,MILK,CALCITE)

def cypress(s):
    s.bar('Cypress bole',[0,0,-.207],[0,0,6.11],.173,cedar,WOOD,11,.061)
    for j in range(31):
        a=j*2.39
        z=1.411+j*.184
        r=.848*(1.-(j/32)**2)**.658
        s.ball('Cypress foliage',[r*.49*cos(a),r*.49*sin(a),z],[r*.626,r*.657,1.118],PINE*s.r.uniform(.29,1.),8,LEAF)

def waterway(s):
    s.tags.add('aqueduct')
    # The paired openings carry the channels of two aqueducts.
    for x in [-7.411,7.411]:
        s.portal([x,17.23,.014],4.091,7.58,5.2,.847,MILK)
        s.barrel('Road arch',[x,17.22,7.58],4.094,5.13,38,MILK)
        for i in range(20):
            a=(i-9.5)*.416
            low=7.58+np.sqrt(4.11**2-a*a)
            s.b('Arch core',[x+a,17.23,(low+13.27)*.5],[.418,4.77,13.27-low],MILK,CUT)
    for x in [-14.82,0,14.82]:
        s.b('Pier core',[x,17.23,6.629],[6.71,5.028,13.251],MILK,CUT)
        for i in range(2):
            p=V([x+(-1 if i==0 else 1)*2.02,14.682,0])
            for j in range(14):
                s.b('Projecting rustic blocks',p+Z*(.462+.913*j),[1.548+(.121 if j%2 else 0),.942,.894],MILK*s.r.uniform(.81,.995),CUT)
            s.b('Cap',p+Z*12.951,[1.9,1.14,.444],WHITE)
        s.b('Slot',[x,14.676,6.83],[1.853,.197,5.659],INK)
        s.portal([x,14.386,4.278],.878,4.671,.63,.226)
    s.ledges('Conduits',[0,17.23,13.147],36.119,5.12,[(.229,.333),(0,1.757),(.209,.251),(0,1.946),(.188,.337),(0,2.177),(.24,.308)])
    for side in [-1,1]:
        for j in range(9):
            x=side*(22.662+j*8.936)
            s.portal([x,17.26,0],3.219,8.647,4.791,1.27,TUFA)
            s.b('Conduit',[x,17.26,15.63],[8.928,4.93,7.06],MILK,BRICK)
        if s.late:
            s.tags.add('outerwall')
            s.b('City wall',[side*48.914,13.469,4.04],[62.55,3.761,8.123],MILK,BRICK)
            s.b('Wall coping',[side*48.914,13.46,8.213],[62.61,3.912,.231],MILK,CUT)
            for j in range(32):
                s.b('Parapet',[side*(18.349+j*1.87),11.98,8.921],[1.013,.769,1.371],WHITE,BRICK)

def road(s):
    s.tags.update(['baker','road'])
    waterway(s)
    s.b('Track bed',[0,2,-.213],[330,260,.346],TUFA,CHIPS)
    s.piece('Monument',memorial,[0,3.86,-.041])
    for sign in [-1,1]:
        s.piece('Lava road',lambda t:paving(t,[0,0,0],5.042,43,True),[7.32*sign,-.3,0])
        for j in range(31):
            for other in [-1,1]:
                s.b('Road edge',[7.32*sign+other*2.654,j*1.344-21,.012],[.26,1.337,.205],TUFA,CUT)
        for i in range(4):
            x=sign*s.r.uniform(13,19)
            y=-i*8.313+3
            s.ledges('Tomb',[x,y,-.036],3.71,4.206,[(.311,.263),(.204,.411),(.031,2.312+.397*i),(.187,.217)],MILK,CUT)
            s.piece('Cypress',cypress,[x+sign*1.91,y-3.66,0],i,1.428)
        for i in range(28):
            s.piece('Stone pine',tree,[s.r.uniform(-80,80),s.r.uniform(24,49),-.061],i,s.r.uniform(1.22,2.19))
        for i in range(128):
            x=sign*s.r.uniform(10,26)
            y=s.r.uniform(-19,13)
            s.ball('Wild herbs',[x,y,.002],s.r.uniform([.128,.13,.109],[.539,.521,.49]),OLIVE*s.r.uniform(.461,1.14),6,LEAF)
        s.flame([sign*3.81,1.194,-.04],1.248)
    s.spots=[[7.81,-.77,80],[-7.46,-3.02,85]]
    people(s,[[6.42,4.,.001],[7.49,3.821,0],[-7,12.7,0]])
    s.haze=[[5.45,18,0],[-8.16,22.8,0],[18,13,3]]
    s.shot('road','街道の分岐と水道の二連アーチ',[9.513,-19.879,2.237],[-2.744,10,6.077],75,2)
    s.shot('memorial','パン職人の墓と街道',[-7.019,-8.727,2.12],[.12,3.97,3.06],68,1)
    s.shot('text','石帯に刻まれた冒頭の文',[.18,-5.68,3.121],[0,1.704,3.469],62,1)
