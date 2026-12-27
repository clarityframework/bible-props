"""Basketry, figs, dates, pomegranates, onions and hearth breads."""

from forms import *

KINDS=["Fig","Date","Pomegranate","Onion","Bread"]
GOLDEN=V([.793,.402,.113])


def trays(s):
    old=s.r
    r=s.r=np.random.default_rng(9091)
    for kind,name in enumerate(KINDS):
        c=V([.483,.256,.094])
        s.profile(name,[0,0,0],[(.002,.002),(.177,-.001),(.201,.037),(.233,.124),(.223,.139),(.214,.116),(.173,.087),(.004,.092)],c,FLAT,38)
        for band in range(9):
            z=band*.013+.014
            a=lin(0,2*pi,92)
            u=lin(0,2*pi,5)
            v,q=np.meshgrid(a,u)
            rr=.193+z*.327+(-1)**band*.00381*cos(23*v)+.0061*cos(q)
            s.grid(name,FLAT,xyz(rr*cos(v),rr*sin(v),z+.006*sin(q)),v,q,c*(.811+.231*(band%3)))
        for a in lin(0,2*pi,23)[:-1]:
            e=V([cos(a),sin(a),0])
            s.bar(name,.183*e+.002*Z,e*.232+.122*Z,.0054,c*.712,FLAT,5)
        for j in range(2):
            s.band(name,[0,0,0],.233+.005*j,.117+.01*j,.012,c*1.338,FLAT,42)
        if kind==4:
            for i in range(5):
                a,b=np.meshgrid(lin(0,2*pi,33),lin(-pi/2+.004,pi/2-.004,9))
                radius=r.uniform(.139,.202)*np.sign(cos(b))*abs(cos(b))**.42*(1+.035*sin(4*a+i)+.018*cos(9*a))
                z=.103+i*.023+.014*sin(b)+.0021*sin(a*8+.68*i)*cos(b)
                xy=xyz(radius*cos(a),radius*sin(a)*.831,z)+[.012*cos(i*3),.014*sin(i),0]
                s.grid(name,FLAT,xy,a,b,GOLDEN*(.77+.20*sin(5*a)*cos(b*8)+.123*r.random(a.shape))[...,None])
                if i==4:
                    for j in range(48):
                        theta=2.4*j
                        radius=.022*np.sqrt(j)
                        s.ball(name,[radius*cos(theta)+.01,radius*.81*sin(theta)-.011,z.max()-.002], [.009,.006,.0017],cedar*1.23,6)
            continue
        layers=[
            [(14,.168),(9,.100),(2,.028),(10,.133),(4,.054),(1,0)],
            [(20,.172),(13,.105),(5,.04),(15,.145),(9,.078),(2,.012),(8,.10),(3,.03)],
            [(10,.159),(4,.064),(6,.105),(1,0)],
            [(13,.166),(7,.093),(1,0),(9,.119),(3,.044),(1,0)]
        ][kind]
        for level,(count,radius) in enumerate(layers):
            for j in range(count):
                th=j*2*pi/count+level*1.67+r.uniform(-.033,.033)
                size=r.uniform(.863,1.085)
                width=[.036,.024,.052,.039][kind]*size
                h=[.039,.032,.051,.044][kind]*size
                cz=[.124,.118,.134,.126][kind]+[.054,.036,.071,.057][kind]*(level//3 if kind!=2 else level//2)
                p=V([radius*cos(th),radius*sin(th),cz+r.uniform(-.004,.005)])
                a,t=np.meshgrid(lin(0,2*pi,15 if kind!=1 else 12),lin(-1.566,1.566,11))
                rib=sin(9*a+sin(t))
                rad=width*cos(t)*(1+.033*rib)
                shape=sin(t)
                if kind==0:rad*=1-.36*shape
                if kind==3:rad*=1-.202*shape
                if kind==1:rad*=1+.147*shape**2
                q=xyz(rad*cos(a),rad*sin(a)*(.797 if kind==1 else .963),h*shape)
                phi=r.uniform(-.364,.386) if kind!=1 else r.uniform(.82,1.67)
                R=V([[cos(phi),0,-sin(phi)],[0,1,0],[sin(phi),0,cos(phi)]])@yaw(th+.7)
                tone=[V([.171,.061,.143]) if j%3 else V([.281,.344,.066]),V([.302,.075,.012]),V([.584,.042,.017]),V([.931,.629,.268])][kind]
                color=tone*r.uniform(.731,1.36)*(.914+.118*rib+.229*shape)[...,None]
                s.grid(name,FLAT,p+q@R,a,t,color)
                tip=V([0,0,h])@R
                if kind==2:
                    v,w=np.meshgrid(lin(0,2*pi,20),lin(0,1,3))
                    crown=xyz(.014*cos(v)*(.61+.51*w),.014*sin(v)*(.61+.51*w),-.006+(.017+.006*sin(v*5))*w)
                    s.grid(name,FLAT,p+tip+crown@R,v,w,V([.49,.131,.032]))
                if kind in (0,3):
                    s.bar(name,p+tip*.81,p+tip*(1.14 if kind==0 else 1.44),width*.212,verd if kind==0 else GOLDEN,FLAT,7,.0028)
    s.r=old
    # Keep the original sequence for unaffected stalls and street geometry.
    for j in range(3):
        old.random(10)
        for i in range(51):
            old.normal()
            old.random(3)
