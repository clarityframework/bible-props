"""Small front plot, a path, frost and a compact unbadged car."""
from rooms import *

def car():
    o=V([2.944,-5.543,-.117])
    body=(.135,.218,.247)
    frost=(.659,.717,.744)
    # Continuous section curves along the length, with cut-outs for the tyres.
    s,y=np.meshgrid(np.linspace(-1,1,63),np.linspace(-2.047,2.03,129))
    w=.868-.087*(y/2.084)**6
    h=np.interp(y,[-2.047,-1.982,-1.41,-.974,-.427,.74,1.29,1.832,2.03],[.61,.777,.829,.915,1.378,1.426,1.407,1.105,.802])-.051*s*s
    shoulder=np.interp(y,[-2.06,-1.791,-.912,.89,1.609,2.05],[.614,.744,.829,.887,.941,.778])
    glass=np.maximum(0,h-shoulder)
    offset=w-.311*glass
    roof=np.stack([offset*s,y,h],2)+o
    tint=frost*(.918-.083*s[:,:,None]**2)
    tint[(y>-.927)&(y<-.424)]=(.373,.454,.498)
    tint[(y>1.315)&(y<1.802)]=(.401,.466,.49)
    fabric('BodyTop',roof,'Frost',tint,1.047)
    for i in [4,32,35,51,106,122]:
        tube('CarTrim','Ink',roof[i],.009,body,7)
    for i in [52,95]:
        t=roof[i].copy()
        t[:,2]+=.024
        tube('CarTrim','Ink',t,.014,ink,7)
    for sign in [-1,1]:
        box('WheelWells',o+[sign*.631,0,.421],(.162,3.89,.398),.042,'Ink')
        a,b=np.meshgrid(np.linspace(0,1,21),y[:,0])
        w0=w[:,:1]
        belt=shoulder[:,:1]
        arch=np.maximum(.189,np.where(abs(abs(b)-1.298)<.372,.309+np.sqrt(np.maximum(0,.372**2-(abs(b)-1.298)**2)),.205))
        p=np.stack([sign*(w0-.062*(1-a)**3+.018*np.sin(a*5)),b,arch+(belt-arch)*a],2)+o
        fabric('Panels',p,'Enamel',body)
        for j in [3,18]:
            tube('CarTrim','Ink',p[:,j],.013,ink,6)
        for i in [37,67,96]:
            tube('CarTrim','Ink',p[i],.004,.041,6)
        for i in [63,92]:
            q=p[i,16]+[sign*.016,0,0]
            pole('CarTrim','Steel',q,q+[0,-.154,0],.015,.355)
        hh=h[:,:1]
        z=belt+(hh-belt)*a
        z=np.maximum(belt+.0017*a,z)
        side=np.stack([sign*(w0-.311*np.maximum(0,hh-belt)*a-.018*(1-a)),b,z],2)+o
        c=(.248+.16*a[:,:,None])*V([.56,.671,.741])
        c[(b<-.887)|(b>1.722)|(abs(b-.213)<.062)|(abs(b-1.109)<.049)]=body
        fabric('Windshield',side,'Frost',c)
        for k in [0,-1]:
            tube('CarTrim','Ink',side[:,k],.014,.086,6)
        for i in [39,71,100,116]:
            tube('CarTrim','Ink',side[i],.018,.089,6)
        for j in [-1,1]:
            q=o+[sign*.746,1.299*j,.307]
            m=roll(sign*pi/2)
            pole('Tyres','Ink',q,q+m@[0,0,.141],.301,.081,44)
            lathe('Tyres','Ink',q,[(.195,.128),(.22,.151),(.268,.139),(.302,.119),(.313,.044),(.297,-.076),(.25,-.101),(.197,-.081)],.046,56,m)
            pole('Tyres','Steel',q+m@[0,0,.129],q+m@[0,0,.147],.198,.479,48)
            for a in np.arange(0,2*pi-.01,pi/5):
                v=q+m@[.143*cos(a),.143*sin(a),.148]
                pole('Tyres','Ink',v,v+m@[0,0,.01],.028,.062,18)
            pole('Tyres','Steel',q+m@[0,0,.138],q+m@[0,0,.168],.073,.597,32)
        box('Mirror',o+[sign*.934,-.733,.981],(.218,.107,.095),body,'Enamel',.034,0,.24,3)
    for s in [-1,1]:
        h=.595 if s==1 else .427
        box('Bumpers',o+[0,s*1.972,.199+h*.5],(1.536,.181,h),body,'Enamel',.051,0,.276,5)
        box('Bumpers',o+[0,s*2.045,.329],(1.579,.108,.124),.088,'Ink',.028)
        for x in [-.567,.567]:
            box('Headlights',o+[x,s*2.057,.534],(.31,.05,.128),(.797,.828,.871) if s<0 else (.391,.055,.032),'Enamel',.018)
        for z in [.432,.46,.488,.516,.544]:
            box('Grille',o+[0,s*2.068,z],(.672,.022,.016),.032,'Ink')
        box('Plate',o+[0,s*2.11,.329],(.396,.018,.101),.671,'Frost')
def mailbox():
    pos=V([-.913,-7.707,-.142])
    box('Mailbox',pos+[0,0,.527],(.082,.082,1.079),.776,'Oak')
    box('Mailbox',pos+[0,0,1.114],(.438,.173,.332),(.309,.478,.444),'Enamel',.015)
    box('Mailbox',pos+[0,-.091,1.181],(.319,.025,.037),.063,'Ink',.007)
    box('Mailbox',pos+[0,0,1.295],(.482,.257,.046),.833,'Frost',.008,axis(.084))
    pole('Mailbox','Steel',pos+[.159,-.095,1.079],pos+[.159,-.11,1.079],.016,iron)
def grass():
    # Joined blades with a pale rim. Local patches have different lean.
    pts=[]
    triangles=[]
    uv=[]
    tints=[]
    for i in range(1598):
        x=R(-5.083,-.578) if i<728 else R(.761,1.669)
        y=R(-8.059,-3.185)
        for j in range(6):
            a=R(-pi,pi)
            z=R(.049,.198)
            v=V([cos(a),sin(a),0])
            p=V([x,y,-.156])+v*R(.004,.08)
            w=V([-v[1],v[0],0])*R(.002,.009)
            q=p+v*z*.4+[0,0,.691*z]
            tip=p+v*z*.772+[0,0,z]
            k=len(pts)
            pts.extend([p-w,p+w,q-w*.57,q+w*.57,tip])
            triangles.extend([(k,k+1,k+2),(k+1,k+3,k+2),(k+2,k+3,k+4)])
            tint=R(.45,.89)
            tints.extend([(tint*.24,tint*.298,tint*.136)]*2+[(tint*.58,tint*.681,tint*.593)]*2+[(.832,.901,.927)])
            uv.extend([[x,y],[x+.014,y],[x,y+z*.691],[x+.008,y+z*.691],[x,y+z]])
    add('Rime','Frost',pts,triangles,uv,tints)
def yard():
    box('Garden',(.0,-5.475,-.28),(29.31,23.98,.251),(.546,.581,.501),'Earth',.045)
    box('Skirt',(0,-.187,-.174),(9.66,5.131,.297),.583,'Earth')
    box('Step',(.097,-3.041,-.084),(1.711,.634,.164),.837,'Earth',.012)
    for j in range(10):
        box('Path',(.058,-3.638-j*.539,-.16),(1.286,.529,.089),R(.655,.952),'Earth',.014,R(-.014,.014),.82,3)
    box('Drive',(2.97,-6.111,-.181),(2.437,6.18,.124),.72,'Earth',.008)
    for a,b in [(-6.06,-.696),(.83,1.731),(4.242,6.12)]:
        for x in np.arange(a,b,.207):
            h=R(.706,.895)
            box('Fence',(x,-7.791,h/2-.167),(.112,.038,h),.536,'Oak',.006,R(-.07,.07),.79,2)
            box('Fence',(x,-7.791,h-.168),(.117,.047,.012),.824,'Frost')
        for z in [.104,.46]:
            box('Fence',((a+b)/2,-7.748,z),(b-a,.037,.061),.484,'Oak')
    # Low silhouettes beyond the plot keep the horizon closed.
    for x in [-9.,8.5]:
        for y in np.arange(-11.,7.,3.25):
            h=R(2.14,4.036)
            box('Distant',(x,y,h*.5-.16),(2.048,3.343,h),(.456,.486,.513),'Wall')
            box('Distant',(x,y,h-.112),(2.188,3.516,.147),.659,'Frost')
            for i in (-1,1):
                box('Distant',(x-np.sign(x)*1.031,y+i*.821,1.124),(.063,.894,1.312),(.144,.171,.184),'Ink')
    mailbox()
    car()
    grass()
    exterior()
    mark('Outside','Path',.094,-4.719,pi,-.1155)

def exterior():
    # Two sloping metal roof surfaces with seams, eaves and gutters.
    for s in [-1,1]:
        m=axis(-s*.298)
        p=V([0.,-.15+s*1.52,3.206])
        box('Roof',p,(10.409,3.219,.124),.342,'Steel',.013,m)
        for x in np.arange(-5.07,5.06,.483):
            box('Roof',p+m@[x,0,.079],(.042,3.211,.038),.521,'Steel',.007,m)
        box('Roof',(0,-.15+s*2.835,2.687),(10.348,.37,.226),.409,'Oak',.009)
        for x in np.arange(-4.63,4.8,.471):
            box('Eaves',(x,-.16+s*2.82,2.543),(.081,.521,.127),.449,'Oak',.007)
        pole('Drain','Steel',(-5.167,-.14+s*3.121,2.644),(5.167,-.14+s*3.121,2.644),.071,.497,24)
        tube('Drain','Steel',[(s*4.483,-3.241,2.67),(s*4.483,-3.139,2.454),
             (s*4.483,-2.828,2.296),(s*4.483,-2.828,.076),(s*4.483,-2.987,-.107)],.056,.391,14)
    for a,b in [(-4.752,-.51),(.697,4.69)]:
        box('Footing',((a+b)/2,-2.777,.12),(b-a,.092,.344),.61,'Earth')
        box('BaseBoard',((a+b)/2,-2.833,.312),(b-a,.072,.062),.689,'Earth')
    for x in [-2.61,2.943]:
        # Recessed exterior shutters closed for the night.
        box('Shutters',(x,-2.79,1.502),(1.52,.088,1.307),(.17,.219,.204),'White')
        for s in [-1,1]:
            box('Shutters',(x+s*.746,-2.83,1.502),(.115,.137,1.364),.844,'White')
            box('Shutters',(x,-2.83,1.502+s*.633),(1.64,.157,.096),.81,'White')
            box('Shutters',(x+s*.047,-2.843,1.502),(.083,.09,1.207),(.277,.409,.37),'White')
            for j in range(14):
                box('Shutters',(x+s*.371,-2.858,.944+j*.084),(.567,.047,.095),(.341,.445,.396),'White',.003,axis(.297))
        box('Shutters',(x,-2.891,.841),(1.788,.348,.076),.734,'Earth')
    for x in [-.798,.988]:
        box('Porch',(x,-3.251,1.13),(.096,.096,2.311),.754,'Oak')
        box('Porch',(x,-3.251,.146),(.193,.193,.318),.657,'Earth')
        pole('Porch','Oak',(x,-3.252,1.896),(x,-2.792,2.33),.052,.706,6)
    box('Porch',(.095,-3.114,2.371),(2.171,.941,.105),.454,'Steel',.009,axis(.123))
    box('Porch',(.095,-3.457,2.255),(2.021,.133,.163),.646,'Oak')
    box('Bell',(.756,-2.785,1.21),(.075,.051,.133),.68,'Oak')
    pole('Bell','Steel',(.756,-2.804,1.21),(.756,-2.832,1.21),.023,.592,22)
    for x in np.arange(-10,10,3.322):
        h=R(2.02,4.3)
        box('Distant',(x,-12.863,h/2),(3.378,3.261,h),(.358,.396,.451),'Wall')
        box('Distant',(x,-12.863,h),(3.51,3.431,.196),.441,'Steel')
        for s in [-1,1]:
            box('Distant',(x+s*.847,-11.191,1.41),(.723,.112,1.013),(.174,.214,.233),'Ink')
            box('Distant',(x+s*.847,-11.147,.891),(.84,.271,.084),.479,'Earth')
            box('Distant',(x+s*.847,-11.113,1.411),(.044,.063,1.043),.708,'White')
