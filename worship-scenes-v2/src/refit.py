"""Replace only the surroundings, after the original layout is frozen."""
from rooms import *
import re
from math import sqrt

# Inner half-width, ceiling, count of windows, type of pier.
TYPES={
 'house':(4.412,3.838,2,'timber'),
 'converted':(4.53,4.28,3,'square'),
 'baptistery':(5.322,7.31,8,'marble'),
 'abbey':(5.9,7.84,6,'cluster'),
 'meeting':(5.22,5.493,5,'turned'),
 'current':(6.47,6.732,7,'steel'),
 'family':(4.28,3.74,1,'none')}
PERIODS={
 'house':'supper roll feast','converted':'basin homecup gather',
 'baptistery':'octagon','abbey':'office altar refectory',
 'meeting':'plain prayer pulpit','current':'vows font todaycup pews',
 'family':'family'}
KIND={k:t for t,keys in PERIODS.items() for k in keys.split()}
BASIC='North wall|Side wall|Window pier|Window head|Shutter|Lattice|Window frame|Lower dado|Beams|Ceiling|Wall shelf'
REPLACE=BASIC+'|Columns|Capital|Cross|Hanging|Braid|High pane|Mullion|Tracery|Light well|Sill|Fresco|Painted vine|Painted olives'
ASH=V([.29,.175,.082])
COPPER=V([.232,.281,.245])
STEEL=V([.189,.202,.215])
COBALT=V([.024,.108,.312])
PLAIN=V([.82,.771,.656])
GLAZED=17
def drop(s,labels):
    keys=set(labels.split('|'))
    for p in list(s.parts):
        if p[0] in keys:del s.parts[p]

def vine(s,base,side,width=.878):
    """Leaf relief attached to stone, viewed from negative Y."""
    x,y,z=base
    prev=V([x,y,z])
    for t in np.linspace(.04,1,22):
        p=V([x+side*width*t,y,z+.12*sin(2*pi*t)+.187*t])
        s.bar('Carved stem',prev,p,.019,stone*.763,CUT,8)
        prev=p
    for t in np.linspace(.155,.906,5):
        p=V([x+side*width*t,y,z+.12*sin(2*pi*t)+.187*t])
        for a in [-1,1]:
            q=p+V([.071*side,0,a*.086])
            s.ball('Leaf relief',q,[.076,.039,.11],stone*s.r.uniform(.74,.998),10,CUT)

def porch(s):
    drop(s,BASIC+'|Tympanum|Church door|Cross|Iron bands|Candle holder|Wax|Flame')
    s.lamps=[]
    for side in [-1,1]:
        for i in range(10):
            x=side*(i+.5)*.159
            s.brick('Oak leaf',[x,2.061,1.606],[.155,.179,3.207],cedar*s.r.uniform(.703,1.12),WOOD)
        for j in range(4):
            z=.332+j*.812
            s.brick('Wrought strap',[side*.887,1.94,z],[1.448,.076,.067],void,BRONZE)
            for i in range(8):
                s.ball('Stud',[side*(.25+.18*i),1.892,z],[.021,.014,.022],STEEL,7,BRONZE)
            for t in [-1,1]:
                p=V([side*.311,1.916,z]);q=V([side*.158,1.916,z+t*.124])
                s.bar('Strap branch',p,q,.019,void,BRONZE)
                s.ball('Strap end',q,[.034,.027,.042],STEEL,9)
        s.brick('Stone hinge jamb',[side*1.627,2.071,1.607],[.086,.383,3.214],stone,CUT)
        p=V([side*.275,1.901,1.526])
        s.bar('Boss',p,p+Y*.102,.077,STEEL,BRONZE,16)
        for t in np.arange(18):
            a=t*pi/9;b=(t+1)*pi/9
            s.bar('Pull ring',p+.108*(cos(a)*X+sin(a)*Z-Z),p+.108*(cos(b)*X+sin(b)*Z-Z),.014,gold,BRONZE)
    # Chords of a filled half arch. The bed carries the carving across the joints.
    s.brick('Lintel',[0,1.92,3.257],[3.268,.491,.123],stone,CUT)
    for j in range(17):
        z0=1.54*j/17;z1=1.54*(j+1)/17
        w=sqrt(1.593**2-z0*z0)
        s.brick('Tympanum stone',[0,1.92,3.315+(z0+z1)*.5],[2*w,.337,z1-z0],s.mat(),CUT)
    for j in [-1,1]:
        vine(s,[0,1.746,3.574],j,1.279)
        vine(s,[0,1.746,4.021],j,.978)
    s.bar('Vine trunk',[0,1.735,3.325],[0,1.735,4.542],.039,stone*.814,CUT)
    for t in lin(0,2*pi,12)[:-1]:
        s.ball('Carved flower',[.144*cos(t),1.728,4.418+.144*sin(t)],[.078,.047,.081],stone*.841,9,CUT)
    s.ball('Heart of flower',[0,1.705,4.417],[.085,.058,.085],stone,10,CUT)

def burial(s):
    drop(s,'Cross|Coffin|Lid|Handle|Pall|Pall cross|Floor|Bier')
    for a,b,y,h in [(-28,28,-10.38,15.24),(-28,28,7.351,13.298),
                     (-28,-1.146,-1.029,3.462),(1.146,28,-1.029,3.462),
                     (-1.146,1.146,-1.704,2.112)]:
        s.brick('Floor',[(a+b)*.5,y,-.618],[b-a,h,1.236],SAGE*1.77,SOIL)
    s.brick('Grave bed',[0,.027,-1.233],[2.292,1.35,.128],dark,SOIL)
    for x in (-.798,.798):
        s.brick('Bier',[x,.021,.22],[.113,1.761,.442],cedar,WOOD)
    for i in range(4):
        s.brick('Bier planks',[0,(i-1.5)*.152,.469],[2.099,.147,.057],ASH,WOOD)
    from arrange import Assembly
    # Reuse the closed linen outline with no unwrapped mesh.
    old=Assembly('linen')
    old.burial()
    for (label,k),blocks in old.parts.items():
        if label in ['Shroud','Binding']:
            for v,f in blocks:
                v=v.copy();v[:,2]-=.156
                s.add(label,k,(v,f))
    for i in range(112):
        x=s.r.uniform(-1.456,1.456)
        p=V([x,s.r.uniform(-.847,-.731),.017])
        s.ball('Earth clods',p,s.r.uniform(.016,.076,3),roof*.66,6,SOIL)

def octagon(s):
    drop(s,'High mosaic|High pane|Gold leaf|Cross')
    # The original northern five facets face inwards at r=5.322.
    for i in range(5):
        t=i*pi/4;e=V([cos(t),sin(t),0]);w=V([-sin(t),cos(t),0])
        p=5.292*e+3.139*Z
        s.brick('Mosaic bed',p,[.066,4.441,3.81],COBALT*.749,FLAT,t)
        for j in range(-3,4):
            q=p-.043*e+w*j*.617
            s.brick('Mosaic border',q,[.024,.583,3.687],COBALT*s.r.uniform(.806,1.22),FLAT,t)
            for h in [1.512,4.736]:
                s.brick('Gilt tesserae',q-.014*e+Z*(h-3.139),[.012,.574,.081],gold,GOLD,t)
            if i!=2 or abs(j)>=2:
                for n in range(7):
                    a=.143*cos(n*1.61)
                    s.ball('Gilt buds',q-.009*e+w*a+Z*(n-3)*.306,[.088,.089,.12],gold*.812,8,GOLD)
    s.brick('Cross mount',[0,5.208,3.105],[1.606,.068,2.531],BLUE,FLAT)
    s.cross(0,5.121,3.16,2.081,gold)
    # Complete the two side returns and close the camera end behind both views.
    s.brick('Porch paving',[0,-7.545,-.058],[11.,1.868,.111],stone,CUT)
    # Recess the centre of that wall beyond the fixed wide camera.
    for t in [-1,1]:
        s.brick('Return',[t*5.44,-7.446,2.747],[.32,1.873,5.494],stone)
    s.brick('South wall',[0,-8.268,2.757],[11.141,.28,5.514],stone,CUT)
    s.brick('South ceiling',[0,-5.623,5.49],[11.19,5.64,.241],stone,CUT)
    s.brick('Upper closure',[0,-1.19,7.411],[11.46,14.39,.12],stone,CUT)
    for t in (-1,1):
        s.brick('Drum return',[t*5.714,-1.23,6.375],[.281,14.39,2.07],stone)
        s.brick('Drum closure',[0,-1.23+t*7.08,6.377],[11.62,.258,2.086],stone)
    for j in range(8):
        a=(j+.5)*pi/4
        e=V([cos(a),sin(a),0])
        s.brick('Drum panel',e*4.497+Z*5.414,[.29,3.916,.592],BLUE,FLAT,a)
        s.brick('Drum light',e*4.322+Z*5.372,[.091,.691,.388],PLAIN,FLAT,a)
    s.bar('Crown',[0,0,7.268],[0,0,7.356],1.371,stone,CUT,24)
    # A continuous slab and an annular lining close small corner seams.
    for i in range(8):
        a=(i+.5)*pi/4
        e=V([cos(a),sin(a),0])
        s.brick('Soffit',e*5.074+Z*5.348,[1.266,4.87,.258],stone,FLAT,a)
    s.profile('Crown underside',[0,0,0],[(.001,7.269),(1.439,7.269)],stone,FLAT,24)

def jewel(x,z):
    # Almond-shaped fish, with the eye and tail oriented towards the aisle.
    blue=V([.043,.18,.56])
    aqua=V([.056,.511,.538])
    rub=V([.649,.046,.062])
    fire=V([.933,.494,.039])
    pale=V([.87,.777,.42])
    if abs(x)>.693 or abs(z)>1.237:return fire
    if abs(x)>.613 or abs(z)>1.151:return rub
    if (x-.291)**2+(z-.074)**2<.079**2:return void
    if ((x-.08)/.441)**2+(z/.204)**2<1 or (-.555<x<-.286 and abs(z)<(-x-.277)*.826):
        return pale if z>0 else fire
    r=np.hypot(x,z)
    if .51<r<.612:return rub
    if r<.526:return blue*.67
    if .911<abs(z)<1.02 and abs(x)<.15:return pale
    return aqua if sin(14*x+3.1*z)+cos(z*11+x*3)>.26 else blue

def glass(s,x,y):
    # Each pane has its own perimeter. Gaps reveal the lead bed underneath.
    s.brick('Lead matrix',[x,y+.008,2.676],[1.547,.057,2.718],void*.422,DARK)
    a,b=np.meshgrid(np.linspace(-.762,.762,19),np.linspace(-1.35,1.35,33))
    a[1:-1,1:-1]+=s.r.uniform(-.007,.007,(31,17))
    b[1:-1,1:-1]+=s.r.uniform(-.007,.007,(31,17))
    points=[];faces=[];dyes=[]
    for i in range(32):
        for j in range(18):
            corners=V([[a[I,J],b[I,J]] for I,J in [(i,j),(i,j+1),(i+1,j+1),(i+1,j)]])
            cuts=[[0,1,2],[0,2,3]] if s.r.random()<.5 else [[0,1,3],[3,1,2]]
            for tri in cuts:
                piece=corners[tri]
                mid=piece.mean(0)
                panel=mid+.897*(piece-mid)
                col=jewel(*mid)*s.r.uniform(.81,1.06)
                faces.append([len(points),len(points)+1,len(points)+2])
                for u,v in panel:
                    points.append([x+u,y-.0206,2.676+v])
                    dyes.append(col)
    p=V(points);v=np.column_stack((p,np.broadcast_to(-Y,p.shape),p[:,[0,2]],dyes))
    s.add('Fish lancet',GLAZED,(v,V(faces)))
    for j in (-1,1):
        s.brick('Stone reveal',[x+j*.849,y-.029,2.671],[.168,.279,2.98],marble,CUT)
        s.brick('Transom',[x,y-.027,2.676+j*1.414],[1.835,.314,.131],stone,CUT)
    s.arch('Hood mould',[x,y-.076,4.153],X,.756,.162,.27,stone,CUT,21)
    s.brick('Ledge',[x,y-.117,1.214],[2.039,.492,.132],marble,CUT)

def support(s,style,x,y,h):
    if style=='timber':
        s.brick('Post',[x,y,h*.5],[.186,.174,h],cedar,WOOD)
        for t in [-1,1]:
            s.bar('Knee brace',[x,y,h-.674],[x+t*.761,y,h-.061],.086,cedar,WOOD,6)
    elif style=='square':
        for part in range(10):
            s.brick('Square pier',[x,y,(part+.5)*h/10],[.446,.412,h/10],s.mat(),CUT)
        s.brick('Abacus',[x,y,h-.168],[.618,.574,.247],marble,CUT)
    elif style=='cluster':
        s.profile('Cluster core',[x,y,0],[(.438,0),(.438,.21),(.331,.364),(.271,h-.36),
                  (.41,h-.167),(.425,h)],stone,CUT,12)
        for t in lin(0,2*pi,8)[:-1]:
            p=V([x+.264*cos(t),y+.264*sin(t),0])
            s.bar('Engaged shaft',p+.262*Z,p+(h-.169)*Z,.089,marble,CUT,11)
            s.ball('Crochet',p+(h-.224)*Z,[.157,.158,.169],stone,9)
    elif style=='turned':
        s.profile('Turned post',[x,y,0],[(.22,0),(.22,.626),(.153,.683),(.155,.85),(.098,.91),
               (.14,1.11),(.095,1.37),(.119,h-.37),(.17,h-.29),(.132,h-.214),(.193,h-.092),(.2,h)],cedar,WOOD,16)
    elif style=='steel':
        for j in [-1,1]:s.brick('Flange',[x,y+.112*j,h/2],[.213,.027,h],STEEL)
        s.brick('Steel web',[x,y,h/2],[.028,.225,h],STEEL)

def enclosure(s,kind):
    w,h,n,style=TYPES[kind]
    tone=dict(house=stone,converted=V([.805,.631,.423]),abbey=V([.606,.528,.42]),
         meeting=marble,current=PLAIN,family=V([.907,.836,.744]))[kind]
    drop(s,REPLACE)
    base=3.287
    # Closed backing and recessed glazing. Slabs are wider than the entire room.
    s.brick('North wall',[0,base+.174,h/2],[2*w+.7,.348,h],tone,CUT)
    s.brick('South wall',[0,-8.687,h/2],[2*w+.7,.339,h],tone,CUT)
    s.brick('Ceiling',[0,-2.606,h+.149],[2*w+.6,12.384,.307],tone*.731 if kind!='house' else ASH,CUT)
    if w>5.41:
        for t in (-1,1):s.brick('Aisle pavement',[t*(w+5.41)/2,-2.616,-.082],[w-5.41,11.92,.16],stone,CUT)
    for side in (-1,1):
        s.brick('Side wall',[side*(w+.164),-2.61,h*.5],[.335,12.481,h],tone,CUT)
        if kind in ('abbey','current'):glass(s,side*3.49,3.154)
        if kind in ('abbey','meeting','current'):
            for j in range(13):
                s.brick('Panelled aisle',[side*(w-.033),2.793-.898*j,.721],[.118,.879,1.432],
                        cedar*.747 if kind=='meeting' else tone*.842,WOOD if kind=='meeting' else CUT)
        for y in (2.382,-1.62,-5.78):
            if kind!='family':support(s,style,side*(w-.12 if kind=='house' else w-.457 if kind!='abbey' else 4.248),y,h)
    if kind in ('house','converted','family'):
        if kind=='converted':
            for j in range(13):
                x=(j-6)*.594
                s.brick('Fresco',[x,3.254,1.965],[.589,.079,1.869],roof*s.r.uniform(.69,1.22))
                vine(s,[x-.23,3.218,1.783],1,.443)
            s.arch('Plaster arch',[0,3.211,1.216],X,2.813,.181,.211,stone,CUT,33)
        elif kind=='house':
            s.brick('Lintel',[.618,3.114,2.225],[1.66,.253,.173],cedar,WOOD)
            for i in range(8):
                s.brick('Cupboard',[.048+.163*i,3.227,1.11],[.159,.122,2.22],cedar*s.r.uniform(.72,1.22),WOOD)
        for j in range(8):
            s.brick('Ceiling beams',[0,2.382-1.36*j,h-.114],[2*w,.148,.251],cedar,WOOD)
        if kind=='house':
            for j in range(14):
                s.brick('Lintel tips',[(j-6.5)*.531,3.195,h-.418],[.193,.373,.241],cedar,WOOD)
    if kind=='abbey':
        for y in (2.382,-1.62,-5.78):
            s.arch('Barrel rib',[0,y,3.395],X,4.1,.292,.371,stone,CUT,31)
        for i in range(23):
            a=pi*(i+.5)/23
            radial=V([cos(a),0,sin(a)])
            s.brick('Vault',V([0,-2.612,3.395])+4.353*radial,
                   [.602,11.92,.079],tone*s.r.uniform(.88,1.09),CUT,axes=V([np.cross(Y,radial),Y,radial]))
        for j in range(22):
            for t in (-1,1):
                x=t*(1.976+.417*(j%2))
                s.brick('Dressed stone',[x,3.232,.168+.334*j],[.811,.141,.331],s.mat()*.807,CUT)
        if s.key!='refectory':
            s.brick('Chancel mantle',[0,3.207,2.754],[2.339,.172,5.419],red,FLAX)
            s.cross(0,3.07,3.228,2.281,gold)
            for t in (-1,1):
                s.brick('Border',[t*1.077,3.112,2.734],[.034,.048,5.382],gold,GOLD)
    if kind=='current':
        s.brick('Reredos',[0,3.223,3.13],[3.425,.143,6.133],BLUE)
        s.cross(0,3.093,3.468,2.72,marble)
        for i in range(9):
            s.brick('Acoustic slats',[(i-4)*.201,3.124,1.036],[.119,.074,1.852],cedar,WOOD)
        for j in range(6):
            s.brick('Linear lamp',[0,2.272-1.71*j,h-.11],[7.41,.123,.248],PLAIN,FLAT)
    if kind=='meeting':
        for t in (-1,1):
            s.brick('Gallery',[t*4.707,-1.591,2.794],[1.084,10.548,.223],cedar,WOOD)
            s.brick('Gallery rail',[t*4.259,-1.591,3.504],[.139,10.548,.133],cedar,WOOD)
            for j in range(31):
                s.brick('Gallery baluster',[t*4.259,3.44-.332*j,3.168],[.066,.066,.746],cedar,WOOD)
        for i in range(20):
            s.brick('Wainscot',[(i-9.5)*.517,3.217,.602],[.504,.153,1.212],ASH,WOOD)
        for j in range(6):
            s.brick('Truss',[0,2.585-2.1*j,h-.12],[2*w,.228,.263],cedar,WOOD)
        if s.key=='pulpit':
            for x in [-1.079,1.079]:
                for y in [-.521,1.381]:
                    s.bar('Suspension',[x,y,3.295],[x,y,h+.027],.035,STEEL,BRONZE)
                    s.brick('Anchor',[x,y,3.329],[.176,.184,.068],dark,BRONZE)
    for side in (-1,1):
        # Old lamp coordinates remain on the ledge, now mortised into a wall.
        s.brick('Wall shelf',[side*2.64,2.76,1.196],[.858,1.117,.128],cedar,WOOD)
        for x in (side*2.64-.272,side*2.64+.272):
            s.bar('Bracket',[x,2.434,1.148],[x,3.298,.704],.047,ASH,WOOD)
    windows(s,kind,w,h,n)

def windows(s,kind,w,h,n):
    back={'house':2,'converted':3,'current':2,'abbey':2,'meeting':3,'family':1}[kind]
    for i in range(n):
        if i<back:
            if kind in ('abbey','current'):continue
            x=(i-(back-1)/2)*(2.444 if kind=='converted' else 4.858 if kind=='house' else 3.122)
            p=V([x,3.185,2.314 if kind=='house' else 3.376 if kind=='converted' else 3.14])
            u=X;normal=-Y
        else:
            sign=(-1)**i
            p=V([sign*(w-.087),.463-2.582*((i-back)//2),h*.611])
            u=Y;normal=-sign*X
        a=1.387 if kind=='house' else 1.755 if kind=='meeting' else 1.094
        b=1.325 if kind=='house' else 2.672 if kind=='meeting' else .826 if kind=='converted' else 2.89
        mat=cedar if kind not in ('abbey','current') else STEEL
        d=np.abs(normal);v=np.abs(u)
        s.brick('Window reveal',p,.219*d+a*v+b*Z,
             void if kind in ('house','converted') else PLAIN*.792,FLAT)
        for side in (-1,1):
            s.brick('Sash',p+.069*normal+side*u*(a*.5),.119*d+.093*v+(b+.156)*Z,mat,WOOD)
            s.brick('Sill',p+.085*normal+side*Z*b*.5,.198*d+(a+.222)*v+.094*Z,mat,WOOD)
        if kind in ('house','converted'):
            for j in range(7):
                s.brick('Slats',p+.102*normal+u*(j-3)*a/7,.064*d+.046*v+b*Z,ASH,WOOD)
        else:
            for j in (-1,0,1):
                s.brick('Frame',p+.104*normal+u*j*a/4,.069*d+.035*v+b*Z,mat,WOOD)
                s.brick('Frame',p+.104*normal+Z*j*b/4,.069*d+a*v+.034*Z,mat,WOOD)

def replace(s):
    s.flush()
    s.r=np.random.default_rng(917+s.number)
    trees=[]
    k=s.key
    if k in OUTDOOR:
        for v,_ in s.parts['Bark',WOOD]:
            pts=v[:,:3]
            trees.append([k,*np.mean(pts[:7],axis=0)[:2].round(6),0.,round(float(max(pts[:,2]))/.65,4)])
        drop(s,'Tree|Leaves|Bark|Bough|Understory|Grasses')
    if k in ('linen','niche'):
        s.brick('South wall',[0,-8.515,2.69],[11.,.315,5.42],roof,LEDGE)
        for side in (-1,1):s.brick('Socket',[side*2.64,3.275,1.198],[.862,.137,.132],cedar,WOOD)
        s.brick('Roof seal',[0,-2.52,5.29],[11.4,12.55,.381],stone,LEDGE)
    elif k=='porch':porch(s)
    elif k=='cloister':burial(s)
    elif k=='octagon':octagon(s)
    elif k in KIND:enclosure(s,KIND[k])
    if k in ['supper','homecup','gather','feast','basin','roll','niche','linen']:
        # Hand-pinched red clay lip, broad foot and small loop at the back.
        for x,y,h in s.lamps:
            base=V([x,y,h-.164])
            s.profile('Lamp foot',base,[(.064,0),(.069,.024),(.084,.037)],roof*.602,CLAY,15)
            s.ball('Burner',base+Y*.078+Z*.055,[.056,.086,.034],roof*.76,10,CLAY)
            for j in range(12):
                def loop(a):
                    return base+Y*(.099+.038*cos(a))+Z*(.071+.038*sin(a))
                s.bar('Handle loop',loop(j*pi/6),loop((j+1)*pi/6),.009,roof*.82,CLAY,7)
    s.flush()
    return trees
