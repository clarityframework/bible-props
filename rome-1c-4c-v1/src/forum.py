"""Public end of the square. Looking from the paving towards the hill."""
from tituli import *

def statue(s):
    s.ledges('Pedestal',[0,0,0],.904,.832,[(.091,.126),(0,.691),(.081,.128)],MILK)
    for sign in (-1,1):
        s.ball('Sandals',[.103*sign,-.042,.986],[.077,.173,.061],PATINA,k=BRONZE)
        s.bar('Tunic',[.101*sign,.032,.971],[0,0,1.722],.079,PATINA,BRONZE,11,.143)
    s.profile('Drapery',[0,0,1.21],[(.274,0),(.246,.29),(.216,.74),(.263,1.078),(.198,1.28),(.082,1.347)],PATINA,BRONZE,42,.067)
    s.ball('Head',[0,-.025,2.674],[.139,.154,.189],PATINA,k=BRONZE)
    s.ball('Locks',[0,-.003,2.787],[.148,.151,.102],PATINA*.68,k=BRONZE)
    for sign in [-1,1]:
        p=V([sign*.196,0,2.438])
        for q in (V([sign*.293,-.135,2.09]),V([.206*sign,-.301,2.05+.21*sign])):
            s.bar('Arm',p,q,.077,PATINA,BRONZE)
            s.ball('Arm',q,[.081]*3,PATINA,k=BRONZE)
            p=q

def temple(s):
    s.b('Temple base',[0,7,2.17],[24,15,4.34],MILK,CUT)
    s.ledges('Steps top',[0,7,4.32],24.,15.,[(.25,.19),(.14,.17),(.41,.21)])
    for i in range(22):
        top=4.89*(i+1)/22
        s.b('Marble steps',[0,-9.12+i*.402,.5*top],[16.86,.403,top],WHITE*.91,CUT)
    for sign in (-1,1):
        s.b('Stair wall',[sign*8.97,-4.982,2.44],[1.23,9.061,4.88],MILK,CUT)
        s.ledges('Stair capping',[sign*8.97,-4.982,4.88],1.23,9.061,[(.091,.181),(.025,.053)])
    s.b('Cell',[0,9.42,10.561],[23.54,10.047,11.45],MILK,LIME)
    s.planks([0,4.34,4.88],4.98,7.344,16,BRONZE,PATINA)
    s.opening([0,4.38,4.88],5.04,7.34,.48)
    for x in np.linspace(-10.05,10.05,6):
        s.column([x,.96,4.881],11.4,.733,WHITE,2)
    z=s.ledges('Entablature',[0,7.19,16.265],23.21,14.09,[(0,.44),(.177,.134),(.048,.32),(.14,.172),(.004,.911),(.291,.162),(.341,.317),(.539,.271)])
    for j in range(56):
        s.b('Dentils',[(j-27.5)*.424,-.173,z-.647],[.227,.305,.248],WHITE,CALCITE)
    s.gable([0,7.19,z],24.753,15.321,3.89,WHITE)
    s.b('Shadow line',[0,-.541,z+.161],[24.334,.314,.281],MILK,CALCITE)
    for i in range(-5,6):
        p=[i*1.66,-.516,z+.361]
        s.profile('Pedimental relief',p,[(.36,0),(.224,.56),(.279,.91),(.123,1.17)],MILK,CALCITE,9)
        s.ball('Pedimental relief',V(p)+Z*1.289,[.141,.155,.178],MILK,k=CALCITE)

def curia(s):
    s.tags.add('curia_late' if s.late else 'curia_early')
    x,y=26,20
    w=20.43
    s.b('Curia',[x,y+12,12.14],[w,24,24.25],WHITE if s.late else MILK,BRICK if s.late else LIME)
    for i in range(9):
        s.b('Senate steps',[x,y-4.89+i*.527,(i+1)*.112],[11.72,.534,(i+1)*.224],MILK,CUT)
    s.b('Landing',[x,y-.36,1],[11.76,.721,2.02])
    for sign in [-1,1]:
        s.b('Dado',[x+6.651*sign,y-.123,4.704],[7.19,.289,9.41],WHITE,CALCITE)
        for a in [3.95,9.25]:
            s.b('Wall pier',[x+sign*a,y-.331,6.44],[.77,.377,10.7],MILK)
    s.planks([x,y-.17,2.008],5.97,8,12,BRONZE,PATINA)
    s.opening([x,y-.222,2.008],6.,8,.469)
    for q in (-5.7,0,5.7):
        s.b('Clerestory',[x+q,y-.035,16.635],[2.911,.217,5.63],INK,DARK)
        s.opening([x+q,y-.123,13.743],2.961,5.63,.221)
        for j in range(8):
            s.b('Grille',[x+q+(j-3.5)*.34,y-.213,16.55],[.047,.094,5.61],PATINA,BRONZE)
    for z in [2.,10.42,22.71,24.11]:
        s.b('String course',[x,y+11.89,z],[w+.692,24.729,.306],MILK)
    s.gable([x,y+12,24.326],21.,24.207,3.,MILK)

def victory(s):
    s.tags.add('arch203')
    # Deep wall pierced by three independent passages.
    y=13.93
    for x,r,h in [(-4.97,1.622,4.238),(3.19,3.53,7.51),(11.35,1.622,4.238)]:
        s.barrel('Arch soffit',[x,y,h],r,10.011,c=MILK)
        for f in (-1,1):
            s.portal([x,y+f*5.04,0],r,h,.411,.573,WHITE,CALCITE)
        for i in range(28):
            a=r*((i+.5)/14-1)
            low=h+np.sqrt(r*r-a*a)
            s.b('Arch spandrel',[x+a,y,(low+14.116)*.5],[r/14+.001,10.,14.116-low],MILK,CALCITE)
    for a,b in [(-9.31,-6.592),(-3.348,-.34),(6.72,9.728),(12.972,15.69)]:
        x=(a+b)/2
        s.b('Piers',[x,y,7.07],[b-a,10,14.14],WHITE,CUT)
        for side in [-1,1]:
            s.ledges('Plinth',[x,y+side*5.61,0],1.837,1.963,[(.206,.312),(.002,2.271),(.162,.273)])
            s.piece('Engaged order',lambda t:t.column([0,0,0],10.836,.618,WHITE,2),[x,y+side*5.721,2.856])
        for i in range(7):
            s.b('Relief bands',[x,y-5.192,3.547+i*1.371],[b-a+.183,.456,.144],MILK,CALCITE)
    for x in [-4.97,11.35]:
        for z in [7.89,10.62]:
            s.b('Relief ground',[x,y-5.082,z],[4.114,.25,2.43],TUFA*.814,CUT)
            for i in range(11):
                h=s.r.uniform(.661,1.57)
                q=V([x-1.83+i*.358,y-5.213,z-.97])
                s.bar('Frieze',q,q+h*Z,.16,MILK,CALCITE,8,.125)
                s.ball('Frieze',q+(h+.093)*Z,[.106,.116,.13],MILK,8,CALCITE)
    for z,width,d,t in [(7.122,25.041,10.48,.339),(13.956,25.404,13.273,.565),(14.664,25.526,13.43,.963),(15.399,25.961,13.626,.566),(18.127,24.89,10.157,4.988),(20.908,25.578,10.72,.656)]:
        if z<10: continue
        s.b('Arch attic',[3.19,y,z],[width,d,t],WHITE,CALCITE)
    for i in range(59):
        s.b('Arch cornice',[(i-29)*.43+3.19,y-6.761,15.062],[.29,.216,.279],MILK)
    for i in range(3):
        s.b('Attic moulding',[3.19,y-5.101,17.02+i*1.19],[23.413,.117,.132],MILK)
    legend(s,[3.19,y-5.187,17.64],ATTIC,22.817,.415,True,PATINA*.283)
    for i in (-11.,-8.,-3.,-1.,1.,3.,8.,11.):s.piece('Attic figures',statue,[3.19+i,y-1,21.21],0,1.04)

def forum(s):
    s.tags.update(['tabularium','concord','basilica_late' if s.late else 'basilica_early','rostra'])
    s.pave([0,4,0],86,75,edge=1.63)
    s.b('Square bed',[0,10,-1.09],[175,140,1.98],TUFA,CUT)
    for i in range(15):
        x=-57+6.2*i
        s.b('Archive pier',[x,58,17.92],[1.741,8,35.87],TUFA,CUT)
        if i!=14:
            s.portal([x+3.1,54,21.99],2.16,5.5,.537,.34,MILK)
            s.b('Deep archive',[x+3.1,58.012,25],[5.42,.49,16],INK)
    for z,t in [(11.23,22.36),(33.02,7.61)]:
        s.b('Archive wall',[-13.54,58,z],[93.86,8.06,t],TUFA,CUT)
    for z in (19.21,21.96,30.12,36.68):
        s.b('Archive ledge',[-13.57,58,z],[94.69,8.72,.37],MILK)
    s.piece('Front of Concord',temple,[-13.64,33,.004])
    for x in [-24,-3.28]:s.piece('Roof bronze',statue,[x,33,20.565],0,.86)
    curia(s)
    if s.late:victory(s)
    # Western speaking platform with projecting bronze ship beaks.
    s.ledges('Speaker platform',[-10.61,5.02,0],20.417,7.36,[(.081,.248),(.0,2.255),(.193,.18)])
    for i in range(15):
        p=V([-19.93+i*1.337,1.328,1.196])
        s.b('Oared beak',p,[.57,.33,.85],PATINA,BRONZE)
        for j in range(3):
            s.bar('Oared beak',p+Z*.168*j,p-Y*(.933-.097*j)+Z*.165*j,.174,PATINA,BRONZE,9,.073)
    for x in [-19.29,-13.71,-9.11,-1.86]:s.piece('Honorary figure',statue,[x,2.487,2.681],0,1.35)
    # Near edge of the basilica, cut off by the frame.
    for x,ang in [(-33.4,-pi/2),(39.23,pi/2)]:
        for j in range(10):
            p=[x,-29+j*4.97,0]
            s.piece('Forum arcade',lambda a:(a.portal([0,0,.002],1.84,4.51,2.31,.611),a.column([-2.47,-1.21,0],6.997,.382,MILK,1)),p,ang)
        s.b('Arcade cornice',[x,-6.263,7.337],[4.75,51,.738],WHITE)
        s.b('Gallery wall',[x+np.sign(x)*4.8,-6.32,6.124],[.857,50.27,12.25],MILK,LIME)
        s.b('Upper loggia',[x,-6.326,11.82],[5.44,51.33,.912],WHITE)
        for j in range(20):
            s.piece('Peristyle',lambda a:a.column([0,0,0],3.78,.276),[x,-29+j*2.48,7.68])
    for x,y in [(21,48),(-28,29),(-38,33),(38,37),(-37,21),(38,23)]:
        s.piece('Stone pine',tree,[x,y,1.],0,2.3)
    people(s,[(s.r.uniform(-26,30),s.r.uniform(-16,-3),0) for i in range(49)])
    for x in [-26.56,-21.4,2.17,14.62,22.39]:s.flame([x,-1.13,0],1.64)
    s.haze=[[-26,24,0],[28,10,0],[38,-8,1]]
    s.spots=[[-3,-6,91],[8,-2,108],[-11,-3,90]]
    s.shot('square','広場から丘と演壇を望む',[-3.81,-31.74,4.74],[.66,13.1,9.17],85,1)
    s.shot('side','柱廊から政庁と演壇へ',[-30.15,-11.6,1.735],[3.19,8.56,6.99],82,2)
    if s.late:s.shot('dedication','凱旋門上部の献辞',[1.74,-15.51,17.33],[3.19,8.81,17.71],58)
