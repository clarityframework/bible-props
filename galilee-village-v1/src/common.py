from place import *

def bucket(s,name,p):
    s.profile(name,p,[(.01,.01),(.129,.01),(.168,.266),(.145,.27),(.112,.052),(.01,.046)],cedar,WOOD,16)
    for z in [.05,.211]:s.band(name,p,.134+.156*z,z,.018,dark,FLAT,16)
    for i in [-1,1]:s.bar(name,V(p)+[.151*i,0,.23],V(p)+[0,0,.44],.011,STRAW)

def well(s):
    for j in range(3):
        for i in range(13):
            t=2*pi*(i+.5*(j%2))/13
            s.boulder('Well_coping',V([cos(t)*.806,sin(t)*.806,.108+j*.217]),[.409,.36,.228],t+pi/2,s.rock,3)
    s.ball('Well_water',[0,0,.078],[.655,.655,.028],V([.032,.134,.161]),20)
    for side in [-1,1]:
        s.bar('Frame',[side*1.12,0,-.18],[side*1.12,.023,2.41],.079,cedar,WOOD,10,.06)
        s.bar('Brace',[side*1.12,0,1.765],[side*.57,0,2.31],.045,cedar,WOOD)
        for j in range(4):s.band('Binding',[side*1.12,0,0],.079,2.134+j*.033,.024,STRAW,FLAT)
    s.bar('Crossbeam',[-1.34,0,2.32],[1.34,0,2.32],.086,cedar,WOOD,12)
    for j in range(7):
        v=np.linspace(0,2*pi,17)
        ps=xyz(.025*j-.087,.092*cos(v),2.32+.092*sin(v))
        for a,b in zip(ps,ps[1:]):s.bar('Rope',a,b,.014,STRAW,FLAT,5)
    s.bar('Line',[0,-.091,2.32],[0,-.31,1.302],.012,STRAW)
    bucket(s,'Pail',[0,-.31,.862])
    s.bar('Pull',[0,.091,2.32],V([0,-.961,1.103])-.149*unit(V([0,1.052,1.217])),.013,STRAW)
    for i in range(4):
        a=i*.14*pi-.7
        s.at('Water_jar',[1.64+.56*cos(a),-.85+.89*sin(a),-.018],a,.86+.057*i)
    # 1.70 m standing figure facing +Y. The palms meet the return line.
    name='Draw_170'
    p=V([0,-1.38,0.])
    c=V([.059,.154,.176])
    s.profile(name,p,[(.226,.079),(.213,.49),(.166,.98),(.199,1.31),(.125,1.413),(.074,1.461)],c,CLOTH,15,.047)
    s.ball(name,p+[0,0,1.556],[.103,.118,.144],cedar,12)
    s.profile(name,p,[(.118,1.549),(.133,1.621),(.074,1.689),(.016,1.7)],LIME,CLOTH,12)
    for j in [-1,1]:
        s.ball(name,p+[.114*j,.034,.056],[.069,.123,.056],dark,10)
        elbow=p+[.211*j,.167,1.10+j*.052]
        hand=V([0,-.961,1.103])+j*.061*unit(V([0,1.052,1.217]))
        s.bar(name,p+[.158*j,0,1.34],elbow,.083,c,CLOTH)
        s.bar(name,elbow,hand,.052,cedar,FLAT,10,.033)
        s.ball(name,hand,[.047,.045,.054],cedar,10)
