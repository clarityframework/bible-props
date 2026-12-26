"""Timber doors and a glimpse of the ascending lane on the city side. Sizes ours."""
from math import pi, sin, cos, sqrt, atan2, radians
import numpy as np
from studio import paint, box, solid, Batch
from masonry import SPRING, trim, FRAME

rng = np.random.default_rng(354)
random = rng.uniform


def timber(i):
    a = [.66,.93,.77,1.09,.84,.72,1.21][i%7]
    return paint('Cedar '+str(i%7),(.203*a,.086*a,.032*a),'wood',.67)


def door_board(i):
    tone = [.78,1.05,.87,1.12,.88,.74,1.07][i%7]
    return paint('Sun-bleached cedar '+str(i%7),(.202*tone,.157*tone,.113*tone),'cedar',.83)


def stave(col,at,l,r,top,side):
    # Build the split ends into the profile before extruding the plank.
    f = random(-.006,.006)
    l,r = l+random(.003,.009),r-random(.003,.007)
    heel = random(.124,.164)
    edge = [(l,heel)]
    count = rng.integers(0,3)
    for i in range(count):
        x = l+(r-l)*(i+random(.28,.72))/count
        reach = random(.21,1.29)
        w = random(.004,.013)
        start = len(edge)
        for t in [0,.26,.54,.61,.87]:
            u = x+random(-.005,.005)+t*.011
            edge.append((u-w*(1-t),heel+t*reach))
        edge.append((x+.011,heel+reach))
        for a,h in edge[start:-1][::-1]:
            edge.append((a+2*w*(1-(h-heel)/reach),h))
    edge.extend([(r,heel+random(-.016,.024)), (r,top(r)),(l,top(l))])
    n = len(edge)
    points = [at(u,f+b,h) for b in (-.076,.076) for u,h in edge]
    faces = [tuple(range(n)),tuple(reversed(range(n,2*n)))]
    for i in range(n):
        j = (i+1)%n
        faces.append((i,i+n,j+n,j))
    if side==1:
        faces = [face[::-1] for face in faces]
    solid('Cleft stave',col,points,faces,door_board(int(rng.integers(7))),.004)


def leaf(side, angle):
    col = 'West door' if side < 0 else 'East door'
    metal = paint('Forged iron',(.039,.033,.028),'iron',.63,.67)
    stud = paint('Burnished bronze',(.139,.086,.047),'metal',.57,.71)
    axis = Batch()
    nails = Batch()
    hinge = np.array((side*1.947,-.555,0.))
    a = radians(angle)
    along = np.array((-side*cos(a),-sin(a),0.))
    front = np.array((-side*sin(a),cos(a),0.))
    yaw = atan2(along[1],along[0])
    def at(u,f,h):
        return tuple(hinge+u*along+f*front+[0.,0.,h])
    def beam(title,u,f,h,w,t,b,m,e):
        box(title,col,at(u,f,h),(w,t,b),m,e,yaw)
    def top(u):
        return SPRING+sqrt(max(.02,1.985**2-(1.947-u)**2))-.022
    axis.rod(at(0,0,.08),at(0,0,3.74),.125,.116,18)
    for z in (.14,3.65):
        axis.rod(at(0,0,z-.07),at(0,0,z+.07),.148,n=20)

    joints = np.array([.016,.235,.435,.703,.898,1.115,1.36,1.563,1.765,1.935])
    for i,(l,r) in enumerate(zip(joints,joints[1:])):
        stave(col,at,l,r,top,side)
    for x in (.14,1.828):
        h = top(x-.095)-.18
        beam('Stile',x,.10,.14+h/2,.152,.086,h,door_board(4),.011)
    for k,z in enumerate((.325,1.03,2.115,3.176,4.016,4.752)):
        left = .02 if k<4 else (.144 if k==4 else .55)
        mid = (1.931+left)*.5
        length = 1.931-left
        beam('Rail',mid,.102,z,length,.108,.198,door_board(k),.013)
        beam('Clasp',mid,.168,z,length+.015,.034,.116,metal,.011)
        for u in np.linspace(left+.065,1.846,max(2,round(length/.229))):
            nails.rod(at(u,.183,z),at(u,.205,z),.035,.022,10)
        if k < 4:
            axis.rod(at(0,0,z-.077),at(0,0,z+.077),.166,n=18)
    for x in (1.62,):
        z = 1.55
        axis.rod(at(x,.075,z),at(x,.135,z),.165,.131,18)
        nails.rod(at(x,.13,z),at(x,.213,z),.064,.049,14)
        def ring(t):
            return at(x+.128*sin(t),.223,z-.117+.128*cos(t))
        for i in range(24):
            nails.rod(ring(i*pi/12),ring((i+1)*pi/12),.019,n=8)
    axis.finish('Sockets and straps',col,metal)
    nails.finish('Ring and studs',col,stud)


def lane():
    # Passage floor, sloped approach to a stair, and a sunlit turn behind the gate.
    col = 'Inner lane'
    for k in range(7):
        y = .18-.774*k
        x = -2.11
        while x < 2.10:
            w = min(random(.52,1.43),2.13-x)
            box('Paving',FRAME,(x+w/2,y,-.085+random(-.008,.008)),
                (w-.006,.771,.279),trim(int(rng.integers(5))),.026)
            x += w
    for i in range(10):
        for j in range(3):
            x = -1.7+j*1.8
            box('Worn steps',col,(x,-5.14-i*.419,.075+i*.127),
                (1.797,.433,.22),trim(i+j),.026)
    box('Upper lane',col,(0,-16,.555),(26,14.1,1.54),trim(2))
    plaster = paint('Lime wash',(.58,.468,.333),'plaster')
    shade = paint('Shutter',(.06,.037,.019),'wood')
    beam = Batch()
    for x,y,width,h in [(-4.7,-8.52,4.72,5.32),(5.59,-7.19,5.94,5.66),
                         (6.98,-10.5,6.44,7.1),(4.125,-15.22,6.12,6.8),
                         (-2.74,-17.25,4.43,7.2),(.85,-20,4.5,6.15)]:
        box('House',col,(x,y,h/2),(width,3.62,h),plaster,.056)
        box('Roof edge',col,(x,y,h+.13),(width+.1,3.79,.314),trim(3),.033)
        for u in np.arange(x-width*.5+.213,x+width*.5,.48):
            beam.rod((u,y+1.765,h-.201),(u,y+2.165,h-.201),.072)
        for u in (x-.81,x+.81):
            box('Recess',col,(u,y+1.817,h-1.5),(.584,.023,.896),shade,.005)
            box('Lintel',col,(u,y+1.836,h-1.02),(.788,.18,.155),trim(3),.012)
            for g in range(3):
                box('Screen',col,(u-.18+.18*g,y+1.88,h-1.5),(.026,.085,.909),timber(1))
    for i in range(9):
        box('Inner door',col,(1.62+i*.15,-13.396,2.46),(.143,.034,2.3),timber(i))
    box('Inner door lintel',col,(2.23,-13.305,3.718),(1.774,.36,.303),trim(2),.015)
    for u in (1.43,3.033):
        box('Jamb',col,(u,-13.37,2.47),(.22,.255,2.3),trim(2),.018)
    for u in (1.34,3.1):
        beam.rod((u,-12.4,1.31),(u,-12.4,3.98),.055)
    for u in np.arange(1.095,3.39,.091):
        beam.rod((u,-13.601,4.151),(u,-12.155,3.89+random(-.06,.035)),.046,n=6)
    beam.finish('Pole shade',col,timber(0),False)
