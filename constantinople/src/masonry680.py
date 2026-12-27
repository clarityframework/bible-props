"""Metered erosion, plaster losses and independent bedding courses."""
from atelier import *

def masonry(m,tag,origin,direction,width,ht,res,aperture=None,pave=False):
    w,h=round(width*res)+1,round(ht*res)+1
    y,x=np.mgrid[:h,:w].astype('f')
    y/=res;x/=res
    def band(metres,vertical=None):
        return field((h,w),(vertical or metres)*res,metres*res)
    broad=band(.32)
    scab=band(.067)
    chips=band(.016)
    grain=band(.0044)
    sand=band(.0017)
    silt=band(.037,.235)
    grit=.68*grain+.54*sand
    parting=.009*scab+.004*chips+.0017*grit
    u=x+.005*broad+parting*(.42 if pave else 1.15)
    v=y+.008*broad+(.003 if pave else .007)*scab+.0017*chips
    joint=np.zeros_like(x)
    colors=np.zeros((h,w,3),'f')
    datum=np.zeros_like(x)
    porosity=np.zeros_like(x)
    top=0
    n=0
    while top<ht+.1:
        brick=not pave and n%8 in (3,4,5)
        a=top
        top+=rand(.36,.58) if pave else (rand(.067,.087) if brick else rand(.155,.263))
        n+=1
        l=-rand(.08,.44)
        while l<width+.12:
            r=l+(rand(.43,.86) if pave else (rand(.21,.38) if brick else rand(.26,.57)))
            mask=np.s_[max(0,int((a-.12)*res)):int((top+.12)*res),max(0,int((l-.09)*res)):int((r+.09)*res)]
            X,Y=u[mask],v[mask]
            reg=(X>=l)&(X<r)&(Y>=a)&(Y<top)
            if a==0:reg|=(Y<0)&(X>=l)&(X<r)
            dx=np.minimum(X-l,r-X)
            dy=np.minimum(Y-a,top-Y)
            d=np.minimum(dx,dy)
            loss=rand(.003,.025) if not brick else rand(.004,.011)
            d=np.minimum(d,(dx+dy-loss)*.71)
            joint[mask][reg]=d[reg]
            if brick:c=rng.choice(['ac5b3e','934d34','bd7653','ae694e','a75a47'])
            elif pave:c=rng.choice(['927c63','958570','a49175','97826b','988675'])
            else:c=rng.choice(['948570','959087','a69880','998063','b7a287','8e8474'])
            colors[mask][reg]=tint(c)*rand(.9,1.07)
            datum[mask][reg]=rand(-.002,.002) if pave else rand(-.009,.006)
            porosity[mask][reg]=rand(.32,1.25)
            l=r
    joint+=.0014*grit+.0026*chips
    pores=smooth((grit+.55*chips-1.03)*1.38)*porosity
    edge=smooth((joint-.001)/(.009 if pave else .017))
    lip=smooth((joint-.0003)/(.0036 if pave else .007))
    rgb=colors*(1+.041*broad+.056*chips+.043*scab+.051*grit-.18*pores)[...,None]
    rgb=rgb*lip[...,None]+tint('645442' if pave else 'b3a18b')*((1-lip)*(.94+.092*grit))[...,None]
    rough=.00069*chips+.00046*grit-.0019*pores
    open_idx=None
    if pave:
        depth=.0045*(edge-1)+.005*(lip-1)+.0012*scab+datum+rough*.77
        dist=np.minimum(np.minimum(x,width-x),np.minimum(y,ht-y))
        dust=smooth((.24+.055*broad+.045*scab+.018*grit-dist)/.25)
        rgb*= (1-.24*dust-.08*(1-edge)+.032*grain)[...,None]
        p=np.dstack([origin[0]+x,origin[1]+y,depth])
    else:
        rock=datum+.0036*scab+.0017*chips+rough-.011*(1-edge)-.007*(1-lip)
        # Damp at the foot, a few higher isolated losses and crumbling reveals.
        water=(.47-y)*1.5+.21*silt
        exposure=water+.68*broad+.37*scab+.24*chips+.125*grit
        if aperture:
            left,right,bottom,top=aperture
            open_idx=tuple(round(q*res) for q in aperture)
            d=np.maximum(np.maximum(left-x,x-right),np.maximum(bottom-y,y-top))
            exposure+=smooth(1-d/.22)*1.55
            exposure+=.39*smooth(1-(abs(left-x)+abs(y-bottom))/.62)
        scar=1.04*(.51*broad+.34*scab+.23*chips+.13*grit)+water*.17
        exposure=np.maximum(exposure,scar+.16)
        if tag=='North':
            exposure+=.9*smooth(1-np.hypot((x-.48)/.56,(y-1.02)/.77))
            exposure+=1.02*smooth(1-np.hypot((x-2.81)/.74,(y-1.42)/.62))
        lime=smooth((.93-exposure)*6)
        fray=smooth((1.23-exposure)*4)
        dirt=smooth((.59-y+.16*silt+.19*scab+.061*grain)*1.8)
        coat=tint('e1d6bb')*(1+.036*broad+.029*scab+.022*chips+.027*grit+.013*silt
               -.06*smooth((silt+chips*.3-.54))-.134*dirt-.062*(1-lime))[...,None]
        rgb=rgb*(1-fray[...,None])+tint('bcab97')*(fray*(1+.09*grit+.066*chips))[...,None]
        rgb=rgb*(1-lime[...,None])+coat*lime[...,None]
        rgb*= (1-.07*dirt-.12*smooth(1-y/.23)-.11*smooth(1-np.minimum(x,width-x)/.13))[...,None]
        plaster=.020+.0043*broad+.00175*scab+.00074*chips+.00051*grit+.00017*sand
        depth=rock*(1-fray)+fray*(plaster-.009*(1-lime)+.0014*grit*(1-lime))
        dirx,diry=direction
        p=np.dstack([origin[0]+dirx*x+diry*depth,origin[1]+diry*x-dirx*depth,y-.012])
    m.relief(tag,p,rgb,step=7,opening=open_idx)
    print('Built',tag,flush=True)

def envelope(m):
    m.part='Wall'
    masonry(m,'North',(-1.92,1.55),(1,0),3.84,2.74,500,(1,2.08,.914,2.094))
    masonry(m,'East',(1.92,1.55),(0,-1),3.56,2.74,300)
    masonry(m,'West',(-1.92,-2.01),(0,1),3.56,2.74,300)
    masonry(m,'South',(1.92,-2.01),(-1,0),3.84,2.74,225,(.82,1.96,0,2.12))
    # Continuous backup masonry returns close hairline seams behind the displaced faces.
    for x in [-1.98,1.98]:m.box((x,-.23,1.36),(.068,3.85,2.79),'Limestone',.52)
    for x,w in [(-1.476,1.108),(1.094,1.872)]:m.box((x,1.79,1.34),(w,.39,2.8),'Limestone',.62)
    for z,h in [(.415,.93),(2.425,.699)]:m.box((-.38,1.797,z),(1.09,.41,h),'Limestone',.61)
    for x,w in [(-1.027,1.977),(1.55,.922)]:m.box((x,-2.17,1.34),(w,.21,2.8),'Limestone',.62)
    m.box((.53,-2.17,2.44),(1.22,.21,.71),'Limestone',.62)
    m.box((0,-.23,-.062),(4.14,3.91,.09),'Limestone',.48)
    m.part='Floor'
    masonry(m,'Flagstones',(-1.92,-2.01),(1,0),3.84,3.56,395,pave=True)
    m.box((.53,-2.16,-.038),(1.2,.44,.075),'Limestone',.65,.013)
    m.part='Ceiling'
    m.box((0,-.22,2.775),(3.89,3.62,.132),'Limestone',.84)
    for y in np.linspace(-1.85,1.35,6):
        m.box((0,y,2.625),(3.9,.147,.19),'Timber',rand(.35,.62),.017)
    m.part='Door_frame'
    for x in [-.04,1.10]:
        m.box((x,-2.13,1.05),(.107,.39,2.16),'Timber',.51,.012)
    m.box((.53,-2.13,2.1),(1.39,.4,.162),'Timber',.55,.009)
    m.part='Window'
    m.box((-.38,1.716,.868),(1.38,.536,.105),'Limestone',.94,.014)
    m.box((-.38,1.727,2.119),(1.43,.497,.13),'Timber',.565,.014)
    for j,x in enumerate([-.92,.16]):
        for k in range(6):
            m.box((x,1.749,1.008+k*.189),(.107,.49,.187),'Limestone',rand(.59,.96),rand(.006,.014))
        m.box((x,1.591,1.485),(.152,.113,1.142),'Timber',.63,.008)
        m.part=('Window_shutter_L','Window_shutter_R')[j]
        sign=1-2*j
        m.pose((x+sign*.026,1.504,1.48),-sign*(2.76 if j==0 else 2.53))
        for l in range(4):
            m.box(((l+.5)*.116*sign,0,0),(.115,.035,1.074),'Timber',rand(.52,.87),.0038)
        for k in (-1,1):
            z=k*.374
            m.box((.237*sign,.026,z),(.43,.031,.083),'Timber',.57,.003)
            m.box((.113*sign,.048,z),(.26,.009,.034),'Iron',.81,.002)
            for l in [1,3,6]:
                m.rod((.058*l*sign,.04,z),(.058*l*sign,.055,z),.007,'Iron',.95,.005)
            m.turn((0,.015,z),[(.014,-.073),(.014,.073)],'Iron')
        m.pose()
        m.part='Window'
    m.part='Dust'
    # Triangular grit, accumulated at thresholds, feet of walls and on sill.
    for k in range(1250):
        x=rand(-1.888,1.888);y=rand(-1.97,1.514)
        z=.001
        if k<520:y=1.509-rng.exponential(.135)
        elif k<810:x=rng.choice([1,-1])*(1.882-rng.exponential(.126))
        elif k<1000:x,y,z=rand(-1.01,.22),rand(1.46,1.514),.921
        elif k<1150:x,y=rand(-1.79,1.79),-1.97+rng.exponential(.147)
        s=.001+rng.exponential(.003)
        p=vec([[x-s,y+s*.3,z],[x+s,y,z],[x+.5*s,y-s*.9,z],[x,y,z+s*.83]])
        m.add('Charcoal',p,[(0,2,1),(0,3,2),(0,1,3),(1,2,3)],c=vec([.42,.30,.18])*rand(.25,1.2))
