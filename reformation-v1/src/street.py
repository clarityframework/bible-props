from inside import *
EXT=['steps','market','wharf']

def pave(m,x,y,w,d,z=0):
    B=m.brick
    B('base',[x,y,z-.112],[w,d,.12],dark,CUT)
    n=round(d/.378)
    for j in range(n):
        xx=x-w/2
        while xx<x+w/2:
            right=min(x+w/2,xx+m.r.uniform(.37,.78))
            if right>x+w/2-.24:right=x+w/2
            B('flag',[(xx+right)/2,y-d/2+(j+.5)*d/n,z-.045+m.r.uniform(-.007,.006)],
              [right-xx-.014,d/n-.014,.09],stone*m.r.uniform(.42,.78),CUT,m.r.uniform(-.017,.017))
            xx=right

def portal(m):
    B=m.brick;pave(m,0,-4.3,25,11)
    radius=1.279
    for j in range(7):
        z=.168*(j+1)
        B('stair-base',[0,-2.09+j*.329,z-.095],[5.25-.142*j,2.454,.188],stone*.52,CUT)
        for i in range(6):
            w=(5.42-.147*j)/6
            B('tread',[(i-2.5)*w,-3.117+j*.329,z-.038],[w-.008,.357,.076],stone*m.r.uniform(.58,.92),CUT)
    B('landing',[0,-.392,z-.081],[4.471,1.724,.162],stone*.7,CUT)
    top=3.721
    for j in range(29):
        for i in range(-11,12):
            w=1.146
            a0=i*w if j%2 else (i-.5)*w
            B('ashlar',[a0+w/2,.389,.173+j*.351],[w-.014,.45,.34],stone*m.r.uniform(.64,.98),CUT)
    B('mortar',[0,.578,4.95],[25,.294,10.33],dark,CUT)
    def height(x,r):return top+np.sqrt(max(0,(1.5*r)**2-(abs(x)+.5*r)**2))
    for j in range(22):
        w=2*radius/22;x=(j-10.5)*w
        h=height(max(0,abs(x)+w*.36),radius)
        B('leaves',[x,.061,(z+h)*.5],[w-.003,.133,h-z],oak*m.r.uniform(.247,.57),OAK)
    B('meeting',[0,-.018,3.321],[.049,.063,4.304],walnut,OAK)
    for s in [-1,1]:
        x=s*.642
        for z0 in [1.57,2.13,3.204,3.71]:
            B('strap',[x+.164*s,-.024,z0],[.953,.046,.059],iron*.29,BRONZE)
            for a in [0,.098,-.098]:
                m.beam('finial',[s*.602,-.036,z0],[s*.337,-.036,z0+a],.026,.026,black,BRONZE)
                m.ball('tip',[s*.337,-.042,z0+a],[.047,.016,.026],iron,10,BRONZE)
            for i in range(6):m.ball('stud',[s*(.512+i*.127),-.053,z0],[.021,.014,.021],lead*.62,10,BRONZE)
        m.loop('knocker',[s*.256,-.114,2.284],X*.101,Z*.101,.018,iron,BRONZE)
        m.ball('boss',[s*.256,-.072,2.366],[.072,.06,.072],gold,14,BRONZE)
        for x1 in np.arange(.114,1.26,.147):
            for z1 in np.arange(3.952,height(x1,radius)-.071,.185):
                m.ball('stud',[s*x1,-.011,z1],[.016,.013,.016],iron,10,BRONZE)
        for j,d in enumerate([.137,.081,.166,.112,.26]):
            r=radius+sum([.137,.081,.166,.112,.26][:j])
            y=-.017-.074*j
            c=stone*[.64,.84,.58,.875,.71][j]
            for l in range(8):
                B('jamb',[s*(r+d/2),y,z+(top-z)*(l+.5)/8],[d,.281,(top-z)/8-.006],c*m.r.uniform(.81,.993),CUT)
            a=.5*radius
            for l in range(16):
                wedge=np.arccos(a/(a+r+d/2))/16
                t=(l+.5)*wedge
                u=V([cos(t),0,s*sin(t)])
                B('arch',[-s*a, y,top]+s*u*(r+d/2+a),[d,.281,wedge*(r+a+d/2)],c*m.r.uniform(.82,1.03),CUT,axes=V([u,Y,np.cross(u,Y)]))
        for z0 in [1.28,1.49,3.6,3.791]:
            B('moulding',[s*1.692,-.171,z0],[.88,.718,.119],stone*.736,CUT)
        B('buttress',[s*3.154,.047,4.02],[.723,1.175,8.04],stone*.863,CUT)
        for z0 in [1.11,4.485,7.291]:B('weathering',[s*3.154,.047,z0],[.813,1.28,.187],stone*.642,CUT)
    m.loop('oculus',[0,.043,7.778],X*1.17,Z*1.17,.161,stone,CUT,56)
    m.ball('shadow',[0,.101,7.778],[1.105,.079,1.105],black,52)
    for a in np.arange(8)*pi/4:
        u=X*cos(a)+Z*sin(a)
        m.loop('tracery',u*.714+V([0,-.033,7.778]),X*.312,Z*.312,.044,stone,CUT,22)
    u,v=np.meshgrid(lin(0,1,12),lin(0,1,22))
    m.grid('posted',16,xyz(-.936+.411*u,-.028-.028*v**3+.006*sin(6*u+v),3.033-.566*v),u,v,1,False)
    for x0 in [-.907,-.556]:
        m.ball('fastener',[x0,-.037,3.012],[.013,.009,.013],black,10,BRONZE)

def facade(m,x,y,z,w,floors,kind):
    B=m.brick;H=floors*2.687;h=w*.602
    c=[stone,vellum,V([.685,.458,.298]),V([.875,.733,.506]),V([.693,.721,.689])][kind%5]
    color=[cedar,walnut,burg*.61,moss*.63,black][kind%5]
    def block(o,d,col=color,k=OAK):B('facade',V(o)+[x,y,z],d,col,k)
    step=.112
    for j in range(floors):
        py=-j*step;pz=j*2.687
        block([0,py+1.79,pz+1.34],[w-.026,3.59,2.69],c,CUT)
        block([0,py-.092,pz+.094],[w+.04,.232,.188])
        n=round(w/1.612)
        for i in range(n):
            xx=w*((i+.5)/n-.5)
            for b in [-1,1]:
                block([xx+b*w/(2*n),py-.022,pz+1.346],[.107,.108,2.692])
            if not j and i==0:
                for l in range(7):
                    block([xx+.153*(l-3),py-.061,1.031],[.146,.101,2.067],oak*m.r.uniform(.41,.79))
                block([xx,py-.096,2.132],[1.292,.175,.151])
                m.ball('knob',[x+xx+.314,y+py-.132,z+1.011],[.044]*3,gold,9,GOLD)
                continue
            block([xx,py-.083,pz+1.567],[.858,.08,1.192],black,FLAT)
            for a in [-.374,0,.374]:
                block([xx+a,py-.145,pz+1.567],[.049,.065,1.161])
                block([xx,py-.142,pz+1.697+a*1.347],[.891,.065,.047])
            block([xx,py-.11,pz+.978],[.981,.23,.108])
            for s in [-1,1]:
                block([xx+s*.558,py-.099,pz+1.567],[.259,.076,1.074],color*1.73,OAK)
                m.beam('diagonals',[x+xx,y+py-.058,z+pz+.136],[x+xx+s*.734,y+py-.058,z+pz+.871],.069,.089,color)
    py=-(floors-1)*step
    for b in range(13):
        width=w*(1-b/13)
        block([0,py+.866,H+h*(b+.5)/13],[width,1.75,h/13+.001],c,CUT)
        if b in [0,5,9]:block([0,py-.031,H+h*b/13],[width+.145,.162,.113])
    block([0,py-.049,H+h*.476],[.123,.154,h*.948])
    for s in [-1,1]:
        m.beam('fascia',[x,y+py-.328,z+H+h+.16],[x+s*(.5*w+.178),y+py-.328,z+H-.231],.18,.196,color)
        for q in range(18):
            t=(q+.5)/18
            m.beam('tiles',[x+s*t*w*.542,y+py-.205,z+H+h*(1-t)+.175-.296*t],
                   [x+s*t*w*.542,y+3.821,z+H+h*(1-t)+.175-.296*t],w*.071,h/11,roof*m.r.uniform(.55,.952),TAR)
        m.beam('ridge-board',[x,y+py-.364,z+H+h+.279],[x+s*(.5*w+.211),y+py-.364,z+H-.172],.148,.238,color)
    block([w*.231,1.163,H+h*.726],[.483,.51,h*.705],roof,CUT)
    block([w*.231,1.163,H+h*1.086],[.607,.632,.172],cedar,CUT)

def barrel(m,o,s=1):
    o=V(o)
    for j in range(19):
        a,b=np.meshgrid(lin(j,j+.977,2)*2*pi/19,lin(0,.899,9))
        r=.302+.066*sin(b*pi/.899)
        m.grid('staves',OAK,o+xyz(r*cos(a),r*sin(a),b)*s,a*.363,b,oak*m.r.uniform(.56,1.11))
    for z in [.073,.29,.631,.834]:
        r=.303+.066*sin(z*pi/.899)
        m.profile('hoops',o,[(r*s,s*(z-.012)),(r*s,s*(z+.012))],iron*.48,BRONZE,27)
    m.profile('head',o,[(.302*s,.898*s),(.001*s,.898*s)],cedar,OAK,30)

def square(m):
    pave(m,0,-.72,26,16)
    for i,x in enumerate([-10.839,-6.552,-1.91,3.031,7.718,12.706]):
        facade(m,x,4.775+.176*sin(i),0,[4.23,4.29,4.94,4.87,4.468,5.14][i],2+(i%3==1),i)
    for s in [-1,1]:
        q=Model(88);facade(q,0,0,0,5.478,3,int(2+s));paste(m,q,[s*8.91,1.099,0],-s*pi/2)
        paste(m,q,[s*8.91,-4.38,0],-s*pi/2)
    for i,x in enumerate([-4.626,4.671]):
        for j in [-1,1]:
            m.brick('stall',[x+j*1.496,1.84,1.23],[.094,.094,2.461],cedar,OAK)
        for j in range(11):
            u,v=np.meshgrid(lin(-1,1,7),lin(-1,1,10))
            m.grid('awning',FLAX,xyz(x+(j-5)*.313+.1565*u,1.831+v,2.51-.361*abs(v)-.137*cos(j*.31-1.56)+.017*sin(u*5)),u*.155,v,
               [burg,moss][i] if j%2 else vellum)
        table(m,x,1.824,2.945,1.101)
        for j in [-1,1]:
            barrel(m,[x+j*1.316,.762,0],.84)
        if i:
            for j in range(5):books(m,x+(j-2)*.456,1.728,.81,j%3+1)
        else:
            for j in range(8):
                m.profile('pot',[x+.321*(j-3),1.687,.81],[(.082,0),(.14,.17),(.065,.264),(.061,.354),(.052,.354),(.052,.238)],roof*m.r.uniform(.45,1.2),CLAY,16)
    for j in range(15):
        a=2*pi*j/15
        m.brick('fountain',[1.299+1.112*cos(a),-.176+1.112*sin(a),.389],[.201,.479,.772],stone*m.r.uniform(.68,1.),CUT,a)
    m.profile('well',[1.299,-.176,0],[(1.044,.587),(.001,.587)],moss,BRONZE,36)
    m.profile('shaft',[1.299,-.176,0],[(.389,.2),(.328,.853),(.183,.92),(.156,2.262),(.25,2.4),(.176,2.52)],stone,CUT,18,flute=.069)
    m.ball('orb',[1.299,-.176,2.65],[.191]*3,gold,22,GOLD)

def wharf(m):
    pave(m,2,3.677,37,7.3)
    for j in range(28):
        m.brick('edge',[(j-8)*1.146,0,-.449],[1.136,.36,.979],stone*m.r.uniform(.55,.81),CUT)
    for i in range(7):facade(m,-7.432+i*4.821,6.579,0,4.78,2,i)
    u,v=np.meshgrid(lin(-1,1,281),lin(0,1,236))
    t=.033*sin(26*u-22*v)+.061*sin(u*49+v*68)+.023*cos(v*148-u*51)+.009*cos(u*115+v*218)
    m.grid('river',DARK,xyz(25*u,-18*v,-.81+.51*t),u,v,V([.057,.164,.169])*(.849+1.81*t+.08*sin(v*448+u*65))[...,None])
    for s in [-1,1]:
        m.profile('bollard',[s*3.14,-.216,-1.1],[(.198,0),(.176,1.71),(.208,1.77),(.001,1.77)],walnut,TAR,14)
        for j in range(5):m.loop('rope',[s*3.14,-.216,.24+j*.037],X*.191,Y*.191,.021,pine,FLAX)
        m.bar('rope',[s*3.14,-.216,.34],[s*3.688,-1.761,-.183],.02,pine,FLAX)
        for j in range(8):
            a,b=np.meshgrid(lin(-1,1,52),[j/8,(j+1)/8])
            m.grid('barge',OAK,xyz((4.022+.333*b)*a,-1.723+s*(1-a**6)*(.694+.462*b),
                    -.96+.872*b+.411*a**4),a*4,b,oak*m.r.uniform(.44,.81))
    for x in np.arange(-3.889,4,.441):
        y=(1-(x/4.363)**6)*.869
        m.brick('thwarts',[x,-1.723,-.31+.329*(x/4.29)**4],[.386,y*2,.048],cedar,OAK)
    for i in range(5):barrel(m,[i*.788-1.67,-1.756,-.281],.754)
    for i in range(5):barrel(m,[-3.8+i*.87,2.976,.006],.981)
    table(m,.49,1.308,2.442,1.091)
    for j in range(3):
        for i in range(4):
            m.solid('bolt',FLAX,[2.419+.739*j,1.083,.153+.257*i],[.726,.679,.261],c=[moss,burg,stone][i%3],n=4)
    m.brick('linen',[.48,1.266,.847],[1.089,.728,.074],stone,FLAX)
    for i in range(3):books(m,.155+.274*i,1.316,.887,2+i%2)
    # The yellow outer folds conceal the spines from the street but leave the corner open.
    u,v=np.meshgrid(lin(-1,1,49),lin(-1,1,37))
    m.grid('flap',FLAX,xyz(.479+.564*u,1.38+v*.262-.181*u,
          1.124-.188*u**28-.112*((v+1)/2)**22+.011*sin(19*u-2*v)+.057*((1-v)/2)**6),u,v,V([.84,.666,.308]))
    for sign in [-1,1]:
        t,r=np.meshgrid(lin(-1,1,37),lin(0,1,14))
        top=1.124-.188-.112*((t+1)/2)**22+.011*sin(19*sign-2*t)+.057*((1-t)/2)**6
        m.grid('crease',FLAX,xyz(.479+sign*(.564+.034*sin(3*r)),1.38+.262*t-.181*sign,top*(1-r)+.812*r),
            t,r,V([.84,.666,.308]))
    m.grid('selvage',FLAX,xyz(.48+.581*u,1.018+.096*v+.087*sin(u*2.74),.891+.04*(v+1)+.023*sin(19*u-2*v)),
            u,v,V([.622,.337,.151]))
    for i in range(3):
        m.profile('bolt',[1.168+i*.141,1.457,.813],[(.066,0),(.068,.466),(.001,.466)],[burg,moss,stone][i],FLAX)
    barrel(m,[-1.471,1.174,0])
if __name__=='__main__':
    import sys
    for key in sys.argv[1:] or EXT:
        m=Model(349)
        dict(steps=portal,market=square,wharf=wharf)[key](m)
        m.save(key)
