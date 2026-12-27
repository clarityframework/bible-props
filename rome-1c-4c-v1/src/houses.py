"""A high rented chamber, the shop, a domus and two forms of custody."""
from quarter import *

def painted(s,x,y,z,w,h,c):
    p=V([x,y,z])
    s.b('Wall pigment',p,[w,.044,h],c,LIME)
    for q in [-1,1]:
        for col,offset,t in [(INK,.017,.064),(YELLOW,.112,.019),(WHITE,.179,.013)]:
            s.b('Painted vertical',p+[q*(w/2-offset),-.026,0],[t,.013,h-2*offset],col,LIME)
            s.b('Painted band',p+[0,-.026,q*(h/2-offset)],[w-2*offset,.013,t],col,LIME)
        s.b('Stalk',p+[q*(w*.5-.242),-.027,0],[.015,.011,h-.526],ochre)
        for i in range(9):
            point=p+[q*(w*.5-.247),-.041,h*(i-4)/12]
            s.bar('Vine',point,point+V([-.098*q,-.013,.114]),.011,YELLOW,LIME,6)
            s.ball('Leaf',point+V([-.091*q,-.013,.102]),[.028,.011,.053],ochre,8,LIME)
    for i in range(8):
        a=2*pi*i/8
        s.ball('Rosette',p+V([.073*cos(a),-.031,.073*sin(a)]),[.043,.012,.043],YELLOW,9,CALCITE)
    s.ball('Rosette',p-Y*.04,[.047,.015,.047],WHITE,10,CALCITE)

def screen(s,x,y,z,w,h):
    for t in np.arange(-w/2+.083,w/2,.16):
        s.b('Bars',[x+t,y,z+h*.5],[.026,.039,h],cedar*.438,WOOD)
    for t in np.arange(.138,h,.227):
        s.b('Bars',[x,y-.018,z+t],[w,.034,.029],cedar*.52,WOOD)

def table(s,p,w=1.62,d=.938,h=.79):
    P=V(p)
    for i in [-1,1]:
        for j in [-1,1]:
            q=P+V([i*(w*.5-.134),j*(d*.5-.119),0])
            s.profile('Turned leg',q,[(.055,0),(.069,.04),(.042,.089),(.036,h*.58),(.064,h*.639),(.066,h*.78),(.051,h*.95)],cedar*.813,WOOD,12)
        s.b('Table rail',P+[0,i*(d*.5-.118),h-.138],[w-.217,.069,.117],cedar*.669,WOOD)
    for i in range(5):
        s.b('Table boards',P+[0,(i-2)*d/5,h-.034],[w,d/5-.004,.068],cedar*s.r.uniform(.79,1.17),WOOD)
    return P+h*Z

def stool(s,x,y):
    for j in range(3):
        a=j*2*pi/3
        v=V([cos(a),sin(a),0])
        s.bar('Stool legs',V([x,y,0])+v*.234,V([x,y,.441])+v*.153,.034,cedar,WOOD)
    s.profile('Stool seat',[x,y,.431],[(.011,0),(.261,0),(.263,.062),(.008,.059)],cedar,WOOD,24)

def writing(s,p):
    # Roman writing kit. Blank reed sheet, wooden wax diptych and bronze stylus.
    P=V(p)
    for j in range(2):
        a=P+V([-.331+j*.211,-.053,.017])
        s.b('Tablet rim',a,[.206,.332,.027],ochre,WOOD)
        s.b('Tablet wax',a+Z*.014,[.171,.287,.0039],INK,DARK)
    s.bar('Stylus',P+V([-.329,-.144,.038]),P+[.135,-.026,.041],.0064,BRASS,BRONZE,11,.003)
    s.b('Blank sheet',P+[.226,.019,.004],[.243,.352,.005],MILK,FLAX)
    for sign in [-1,1]:
        a=P+V([.229+sign*.119,-.156,.042])
        s.bar('Rolled sheet',a,a+Y*.354,.041,YELLOW*1.217,FLAX,21)
        s.bar('Inner curl',a-Y*.001,a+.355*Y,.021,cedar,WOOD,12)
    s.vase(P+[.48,.144,0],.163,False,INK)
    s.flame(P+V([-.48,.169,0]))

def bed(s,p,c=TERRA):
    x,y,z=p
    table(s,p,2.117,.903,.489)
    s.b('Bed board',[x-.984,y,z+.574],[.139,.938,.551],cedar,WOOD)
    s.solid('Stuffed pad',FLAX,[x,y,z+.575],[2.037,.873,.163],c=MILK*.881,n=4,rough=.024)
    s.solid('Pillow',FLAX,[x-.717,y,z+.693],[.451,.743,.144],c=MILK,rough=.029,n=6)
    a,b=np.meshgrid(lin(-.603,.603,54),lin(-.724,.724,44))
    drop=np.maximum(abs(b)-.364,0)
    h=.716+.027*sin(a*24+b*1.854)+.013*cos(13*b+7*a)-drop
    w=.516*np.tanh(4.638*b)+drop*.065*cos(31*a)
    tone=np.where(((a<-.427)&(a>-.476))|((a>.427)&(a<.468)),1.,0.)
    s.grid('Coverlet',FLAX,xyz(x+.343+a,y+w,z+h),a,b,c+(MILK-c)*tone[...,None])

def shell(s,w,d,h,rental=False,shop=False):
    # South entrance at -d/2. The opposite window is a true hole.
    r=s.r
    for side in [-1,1]:
        x=side*(w/2+.156)
        s.b('Party wall',[x,0,h*.5],[.318,d+.413,h],MILK*.958,LIME)
        s.b('Skirting',[x-side*.064,0,.539],[.228,d+.002,1.081],POMPEII if rental else TUFA,LIME)
        s.b('Stringer',[x-.067*side,0,1.143],[.237,d+.03,.064],cedar,WOOD)
        if s.late:
            for y in np.linspace(-d/2+.153,d/2-.151,4):
                s.b('Brick ribs',[side*(w/2-.081),y,h*.5],[.198,.272,h],MILK,BRICK)
    y=d*.5
    if shop:
        s.b('Back room',[0,y+.103,h*.5],[w,.25,h],MILK,BRICK if s.late else LIME)
    else:
        ww=1.37 if rental else 1.07
        sill=1.093
        for side in [-1,1]:
            s.b('Back wall',[side*(ww+w)*.25,y+.101,h*.5],[(w-ww)/2,.268,h],MILK,LIME)
        for base,t in [(0,sill),(h-.453,.453)]:
            s.b('Under window',[0,y+.106,base+t*.5],[ww,.27,t],MILK,LIME)
        s.opening([0,y-.129,sill],ww+.013,h-sill-.45,.091)
        s.b('Sill',[0,y-.118,sill-.06],[ww+.31,.49,.122],MILK,CUT)
        for side in [-1,1]:
            s.b('Window shutter',[side*(ww/2+.256),y-.313,(h+sill-.453)*.5],[.43,.059,h-sill-.48],cedar,WOOD,-side*.459)
        if rental:screen(s,0,y+.135,sill,ww,h-.453-sill)
        s.piece('Upper street',lambda m:frontage(m,1,12.7,4),[0,y+6.,-9.37 if not rental else -3.667])
    # An opening towards the street, closed with timber outside shop hours.
    opening=3.611 if shop else 1.15
    for side in [-1,1]:
        s.b('Street return',[side*(w+opening)*.25,-d/2,h*.5],[(w-opening)/2,.317,h],MILK,LIME)
    s.b('Entrance head',[0,-d/2,h-.255],[opening,.313,.51],MILK,LIME)
    s.b('Ceiling',[0,0,h+.05],[w+.63,d+.591,.124],cedar*.873,WOOD)
    for j in np.arange(-d/2+.326,d/2,.669):
        s.b('Joists',[0,j,h-.11],[w+.131,.162,.221],cedar*r.uniform(.62,1.12),WOOD)
    if not shop and not rental:
        for j in range(18):
            s.b('Plank floor',[(j-8.5)*w/18,0,-.065],[w/18-.003,d,.131],cedar*r.uniform(.63,1.476),WOOD)
        s.b('Attic landing',[0,-d*.5-1,-.112],[w,2.,.219],cedar,WOOD)
    else:
        s.b('Paved floor',[0,0,-.089],[w+.292,d+.431,.178],MILK,CHIPS)
    s.haze=[[.081,y+1.,-1.446],[-.932,-d*.5-.541,0]]

def attic(s):
    s.tags.add('attic')
    shell(s,3.74,4.62,2.941)
    bed(s,[-.532,1.573,0],TEAL)
    writing(s,table(s,[.791,-.094,0]))
    stool(s,.69,-1.011)
    s.vase([-1.549,.736,.002],.724)
    s.b('Chest',[-1.342,-.364,.31],[.67,1.096,.62],cedar*.631,WOOD)
    s.b('Chest lid',[-1.342,-.364,.634],[.713,1.14,.071],cedar,WOOD)
    s.flame([-.634,2.093,1.096])
    s.spots=[[-.616,.163,83],[-.511,-1.443,108]]
    s.shot('chamber','上階の小部屋と寝台',[-.146,-2.166,1.531],[-.117,1.52,1.158],85,0,True)
    s.shot('table','窓際の蝋板と灯皿',[.442,-1.316,1.716],[.832,-.011,.807],67,3,True)

def rental(s):
    s.tags.add('rental')
    shell(s,5.76,6.43,3.467,True)
    bed(s,[-1.397,2.43,0],PURPLE)
    for sign in [-1,1]:
        painted(s,sign*1.796,3.141,1.769,1.824,2.473,ochre if not s.late else POMPEII)
    writing(s,table(s,[-1.287,.302,0],1.941,1.067))
    stool(s,-1.71,1.371)
    for i in range(3):stool(s,1.897,.722-1.13*i)
    s.vase([2.243,2.436,0],.96)
    s.vase([1.648,2.556,0],.756,True)
    s.flame([-.864,2.107,0],1.437)
    # Open interior door with a fixed bronze ring, adjoining the landing.
    s.planks([-1.272,-2.926,0],1.302,2.737,8,c=cedar*.78)
    s.bar('Ring lug',[-.824,-2.896,1.087],[-.824,-2.796,1.087],.051,BRASS,BRONZE)
    for i in range(16):
        t=V([i,i+1])*pi/8
        a,b=V([-.824,-2.779,1.])+.092*xyz(cos(t),0,sin(t))
        s.bar('Ring',a,b,.012,BRASS,BRONZE)
    s.spots=[[.365,.335,100],[.227,-1.308,123],[.583,1.697,203]]
    s.shot('lodging','借家の窓と書き物の卓',[.531,-2.966,1.472],[-.273,1.598,1.128],84,1,True)
    s.shot('writing','卓の上の筆記具と灯火',[-.831,-1.228,1.446],[-1.32,.371,.896],62,3,True)

def shop(s):
    s.tags.add('taberna')
    shell(s,5.01,6.,3.83,False,True)
    s.b('Rendered counter',[-.477,-.883,.471],[3.123,.818,.952],POMPEII if not s.late else WHITE,LIME if not s.late else BRICK)
    s.b('Stone counter',[-.477,-.883,.971],[3.216,.889,.114],MILK,CALCITE)
    for j in range(3):
        p=V([-1.228+.844*j,-.91,1.021])
        s.profile('Dolia',p,[(.253,0),(.262,.047),(.193,.081),(.179,.003)],TERRA,CUT,36)
        s.ball('Fruit bottom',p+[0,0,.013],[.186,.186,.019],INK,14)
        for k in range(28):
            a=k*2.4
            radius=np.sqrt(k/29)*.163
            c=[PURPLE,OLIVE,YELLOW][j]
            s.ball('Produce',p+V([radius*cos(a),radius*sin(a),.154-.418*radius]),[.042,.044,.046],c*s.r.uniform(.409,1.26),8,CUT)
    for j in range(3):
        z=.784+j*.807
        s.b('Shelf',[0,2.629,z],[4.243,.594,.094],cedar*.861,WOOD)
        for i in range(8):
            x=1.837-i*.525
            s.vase([x,2.623,z+.047],s.r.uniform(.312,.651),i%3==1,[TERRA,MILK*.748,ochre,TEAL][(i+j)%4])
        for sign in (-1,1):
            s.bar('Bracket',[sign*1.62,2.96,z-.444],[sign*1.62,2.363,z-.051],.047,cedar,WOOD)
    for i in range(4):s.vase([2.073,1.98-i*.657,0],1.063,True,TERRA*s.r.uniform(.69,1.078))
    table(s,[-1.835,1.137,0],1.,1.087,.834)
    s.flame([-1.839,1.137,.835])
    s.flame([.85,-.885,1.032])
    s.spots=[[.688,.456,255],[-.328,-2.22,90],[.137,1.489,85]]
    s.shot('counter','一階の店と埋め込みの大壺',[.138,-2.926,1.436],[-.314,1.367,1.189],82,1,True)
    s.shot('wares','店の棚と陶器',[.696,.486,1.492],[.164,2.641,1.692],73,0,True)

def chamber(s):
    s.tags.add('cistern')
    s.pave([0,0,0],5.423,6.261,edge=.833)
    for sign in [-1,1]:
        for i in range(5):
            left=-3.34
            while left<3.39:
                right=min(left+s.r.uniform(.791,1.666),3.43)
                if right>3.03:right=3.43
                s.solid('Wall stone',CUT,[2.926*sign,(left+right)*.5,.241+.462*i],[.641,right-left-.009,.459],
                        c=TUFA*s.r.uniform(.68,1.181),rounding=.109,rough=.023,n=3)
                left=right
        s.b("Tufa core",[sign*3.213,0,1.163],[.326,7.361,2.461],TUFA*.46,CUT)
    # Shallow corbelled barrel with a small opening for light from above.
    for i in range(18):
        a=(i+.5)*pi/18
        for j in range(6):
            y=(j-2.5)*1.13
            R=V([[sin(a),0,-cos(a)],Y,[cos(a),0,sin(a)]])
            if j==3 and i in [8,9]:continue
            s.b('Vault stones',[2.884*cos(a),y,2.283+2.884*sin(a)],[.489,1.123,.53],TUFA*s.r.uniform(.572,1.17),CUT,R=R)
    for x in [-.417,-.139,.139,.417]:
        s.b('Roof grate',[x,.564,5.062],[.028,1.136,.091],cedar*.542,WOOD)
    # End wall. The closed shutter sits below the high grille.
    for side in [-1,1]:
        for i in range(10):
            if i in (5,6):
                for j in [-1,1]:
                    s.b('Transom surround',[j*1.704,3.253*side,i*.511+.247],[2.212,.412,.501],TUFA*.73,CUT)
            else:
                for j in range(4):
                    s.b('End blocks',[(j-1.5)*1.405,3.253*side,i*.511+.247],[1.4,.423,.503],TUFA*s.r.uniform(.618,1.047),CUT)
        for cap,top in [(0,2.551),(3.558,5.294)]:
            s.b("Mortar bed",[0,side*3.546,(cap+top)*.5],[5.719,.237,top-cap],TUFA*.569,CUT)
        screen(s,0,3.177*side,2.531,1.239,1.061)
    s.opening([.302,2.973,0],1.181,1.936,.213)
    s.planks([.302,2.912,.027],1.176,1.919,8,c=cedar*.661)
    s.b('Bolt',[.741,2.807,1.079],[.712,.091,.093],PATINA*.54,BRONZE)
    for i in range(13):
        s.b('Rush mat',[-1.652,.116*i-.742,.021],[1.502,.112,.039],ochre*s.r.uniform(.427,.783),FLAX)
    s.vase([-2.089,1.665,.001],.584)
    s.b('Ledge',[-1.463,2.31,.195],[.772,.663,.391],TUFA,CUT)
    s.flame([-1.523,2.19,.391])
    s.spots=[[.35,1.013,90],[1.317,-.836,131]]
    s.shot('cell','石室の鉄格子と灯皿',[1.648,-2.609,1.461],[-.136,2.37,1.676],81,3,True)
    s.shot('grate','天井の採光口と石積み',[-1.59,-2.831,1.086],[.207,.951,2.979],88,1,True)
    s.haze=[[0,-3.628,2.432]]

def hall(s):
    s.tags.add('hall_late' if s.late else 'hall_early')
    # A sunken pool and a rectangular opening on the same axis.
    W,D=12.84,17.9
    for j in [-1,1]:
        s.b('Floor side',[j*4.017,0,-.101],[4.83,D,.202],WHITE,CALCITE)
        s.b('Floor end',[0,j*5.601,-.101],[3.205,6.717,.202],WHITE,CALCITE)
        for h in [1.849,1.937,2.394]:
            s.b('Tessellated border',[h*j,0,.002],[.052,h*2+1.19,.01],INK,DARK)
            s.b('Tessellated border',[0,(h+.57)*j,.0025],[h*2+.025,.054,.011],INK,DARK)
        for i in range(-16,17):
            s.b('Porphyry lozenge',[j*2.158,i*.166,.004],[.104,.104,.014],TERRA if i%2 else AZURE,CALCITE,pi/4)
        s.ledges('Pool edge',[j*1.628,0,-.347],.188,4.68,[(0,.377),(.026,.077)])
        s.ledges('Pool edge',[0,j*2.274,-.347],3.178,.18,[(0,.377),(.026,.077)])
    s.b('Pool bed',[0,0,-.331],[3.324,4.614,.128],TEAL,CUT)
    s.b('Rain pool',[0,0,-.191],[3.171,4.419,.231],TEAL,WATER)
    for side in [-1,1]:
        s.b('Side of hall',[6.523*side,0,3.421],[.262,18.16,6.881],MILK,LIME)
        for j in range(6):
            s.piece('Painted wall '+str(j%2),lambda m:painted(m,0,0,0,2.784,4.71,POMPEII if j%2 else (AZURE if s.late else ochre)),[side*6.367,(j-2.5)*2.89,3.351],-side*pi/2)
        s.b('Stone skirting',[6.358*side,0,.47],[.149,17.897,.961],AZURE,CALCITE)
        for y in [-3.118,3.118]:
            s.piece('Hall columns',lambda t:t.column([0,0,0],5.671,.301,WHITE if not s.late else V([.574,.32,.188]),1),[side*2.676,y,.001])
        s.b('Architrave',[side*2.676,0,5.752],[.539,17.99,.416],cedar*.639,WOOD)
        s.b('Rafters',[0,side*3.118,6.091],[12.84,.687,.416],cedar,WOOD)
        s.b('Roof wings',[side*4.522,0,6.423],[4.201,18.528,.373],cedar*.634,WOOD)
        s.b('Roof front',[0,side*5.976,6.423],[4.893,6.459,.377],cedar,WOOD)
        for j in range(17):
            s.b('Under-roof',[side*4.576,j-8,6.207],[3.884,.242,.18],cedar*.931,WOOD)
        s.b('Front wall',[0,side*8.97,3.144],[12.838,.267,6.362],TERRA*.943,LIME)
        for sign in [-1,1]:
            painted(s,sign*4.213,side*8.731,3.093,3.376,4.479,AZURE)
        s.b('Doorway',[0,side*8.747,2.018],[4.415,.116,4.031],INK)
        s.opening([0,side*8.571,0],4.638,4.148,.399)
        s.planks([0,side*8.63,0],4.472,4.063,16,WOOD,cedar*.678)
        for j in range(3):
            y=-3.61+j*3.18
            x=side*4.429
            s.b('Bench seat',[x,y,.476],[.647,2.66,.14],cedar*.857,WOOD)
            for t in [-1,1]:
                s.b('Bench supports',[x,y+t*1.081,.214],[.44,.155,.431],cedar,WOOD)
            s.flame([x+side*1.331,y,0],1.582)
        for j in range(3):s.vase([side*(3.472+j*.681),7.947,0],1.58-.317*j,True)
        s.flame([side*2.799,5.61,0],1.684)
    writing(s,table(s,[0,5.782,0],2.642,1.279,.861))
    s.spots=[[-.49,-4.41,90],[3.372,-.263,120],[-.28,4.05,90],[3.641,5.77,180]]
    s.shot('hall','広間と雨水を受ける浅い池',[-.742,-7.966,1.657],[.358,2.627,1.929],82,1,True)
    s.shot('bench','漆喰の飾り壁と長い腰掛け',[3.524,-5.635,1.62],[-.524,3.416,1.134],74,3,True)
    s.shot('wall','壁画と列柱',[.232,1.652,1.531],[6.414,1.292,2.473],77,2,True)
    s.haze=[[0,0,4.131],[1.39,-2,4.89]]
