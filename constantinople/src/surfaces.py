"""Proconnesian-grey bedding, coloured veins, laid floor and tesserae."""
from atelier import *

def marble(m):
    size=1392
    sh=(size,size)
    y,x=np.indices(sh,dtype='f')/size
    def n(s):return field(sh,s,wrap=True)
    medium=n(62)
    little=n(13)
    fine=n(2)
    fault=.45*n(270)+.195*medium+.061*little+.019*n(3)+.009*fine
    # Offset ribbons of different widths. A second family of fractures crosses them.
    ribbon=2*pi*(2*x+y+fault)
    line=abs(np.sin(ribbon))
    line2=abs(np.sin(2*pi*(3*x-y-.43*fault+.09*n(77))))
    veins=.31*np.exp(-18*line)+.12*np.exp(-6*line)+.13*np.exp(-24*line2)
    wash=.057*np.sin(ribbon)+.041*medium+.027*little+.018*fine+.038*n(160)-veins
    surface=.032*little+.053*fine+.033*n(1)-veins*.6
    rgb=tint('e1d8c6')+wash[...,None]*[1.,.91,.79]
    m.map('Pale_marble',.36,packed(rgb,surface))
    green=tint('435753')+(.69*veins+.075*medium+.051*little+.028*fine+
        .17*np.exp(-6*line2))[...,None]*[1.05,.98,.79]
    m.map('Verde',.31,packed(green,surface))
    porph=tint('83483f')+(.079*n(107)+.052*little+.033*fine+.26*smooth(fine+little*.56-1.25))[...,None]
    m.map('Porphyry',.45,packed(porph,surface))
    # A small strip of glass tesserae at the arches. Each stone catches light differently.
    sh=(536,536)
    y,x=np.indices(sh,dtype='f')
    u=x+.54*field(sh,13,wrap=True);v=y+.48*field(sh,10,wrap=True)
    seam=smooth((np.minimum(abs(u%8-4),abs(v%8-4))-2.72)*1.32)
    grains=rand(-.1,.1,(67,67))[np.int32(v//8)%67,np.int32(u//8)%67]
    m.map('Tesserae',.48,packed(tint('ddb46a')+(grains-.15*seam)[...,None],grains*3-seam*.29),.29)

def pavement(m):
    m.part='Floor'
    w=2200
    y,x=np.indices((w,w),dtype='f')
    x=(x-w*.5)*(25/w);y=(y-w*.5)*(25/w)
    r=np.hypot(x,y)
    a=np.arctan2(y,x)
    def n(s):return field(x.shape,s)
    fine=n(1)
    polish=n(36)
    mottled=n(9)
    rugged=n(3)
    # A single field across the entire hall. Slab-dependent shifts and bedding direction.
    u=x+.0022*mottled+.0015*fine
    v=y+.0032*polish+.0013*rugged
    grid=rand(-1,1,(42,42,4)).astype('f')[np.int32(np.floor(u/1.1)),np.int32(np.floor(v/.91))]
    z,b,d,e=grid.transpose(2,0,1)
    du=np.abs(u%1.1-.55)
    dv=np.abs(v%.91-.455)
    joint=np.minimum(.55-du,.455-dv)
    bed=6.5*(v*(.65+.17*d)+u*(.44+.45*b))+z*4.6+.67*polish+.23*mottled+.073*rugged
    vein=np.exp(-12*abs(np.sin(bed)))*.166
    variation=.045*z+.041*np.sin(bed)+.029*mottled+.015*fine-.85*vein+.028*polish
    color=tint('cfc4ae')+variation[...,None]*vec([1,1,.94])+e[...,None]*vec([.02,0,-.013])
    detail=np.minimum(abs(joint),.18)
    # A few rings of cut stone leave a wide, empty axis and mark only the gathering area.
    R=r+.002*mottled+.0017*fine
    off=np.full_like(r,5.)
    for radius,width,col,count in [(1.37,.12,'735445',32),(1.62,.066,'455650',40),(2.28,.043,'78503a',48),
                   (2.47,.114,'374d49',48),(2.65,.055,'a4764d',48),(2.82,.053,'733f39',50),
                   (6.90,.09,'64403d',72),(7.14,.105,'394d4a',72),(7.33,.032,'8f7041',72),
                   (9.14,.168,'685c4c',84)]:
        mask=abs(R-radius)<width
        off=np.minimum(off,abs(abs(R-radius)-width))
        rad=abs((a*count/(2*pi)+.5)%1-.5)*radius*2*pi/count
        vol=.049*polish[mask]+.032*mottled[mask]+.034*rugged[mask]+.029*fine[mask]+.026*np.sin(a[mask]*count)
        color[mask]=tint(col)+vol[:,None]
        detail[mask]=rad[mask]
    mask=(R>2.36)&(R<2.58)&(abs((a*48/(2*pi)+.5)%1-.5)*.205+abs(R-2.47)<.074)
    color[mask]=tint('dbbf89')+.034*rugged[mask,None]
    # Local pits, faint fringes of dust by the bases and shortened joins.
    edge=smooth(1-np.minimum(detail,off)/(.013+.005*smooth(.84*rugged)))
    pits=smooth((rugged*.71+fine+.45*mottled-1.48)*1.23)
    feet=(abs((a*8/(2*pi))%1-.5))*.23+abs(R-8.57)*.18
    soil=smooth((.156-feet+.012*mottled)/.15)+smooth((r-9.12+.09*mottled)/1.75)
    color*=(1-.326*edge-.15*soil-.126*pits)[...,None]
    relief=-.003*edge-.00091*pits+.00025*fine+.0011*z+.00032*mottled+.00058*polish
    m.relief('Paving',np.dstack([x,y,relief]),color,.35,step=13)

def vault(m):
    """Mapped directly in plan without a UV pole at the cross."""
    w=1820
    y,x=(np.indices((w,w),dtype='f')-w/2)/(w*.5)
    r=np.hypot(x,y);theta=np.arctan2(y,x)
    def n(s):return field(r.shape,s)
    grain=n(1)
    fleck=n(4)
    yellow=n(25)
    wash=n(142)
    # Concentric courses of mosaic. Vary stone length and the starting point of each ring.
    row=np.floor(r*186+.105*fleck).astype('i')
    freq=np.maximum(1,np.round(row*6.28))
    u=theta*freq/(2*pi)+.09*grain+rand(0,1,300)[row]
    v=r*186+.091*fleck
    grout=smooth((np.maximum(abs(u%1-.5),abs(v%1-.5))-.34)*6.7)
    stone=rand(-1,1,(300,1800)).astype('f')[row,np.int32(np.floor(u))%1800]
    tone=.083*stone+.031*grain+.046*wash+.033*yellow+.028*fleck
    patina=smooth((fleck*.5+yellow+wash*.39-1.18))*.23
    rgb=np.empty(r.shape+(3,),'f')
    rgb[:]=tint('c09351')
    def paint(mask,col):rgb[mask]=tint(col)
    def ring(rad,w,col):paint(abs(r-rad)<w,col)
    # Shallow divisions register with the windows, with a single Greek cross at the crown.
    stripe=np.abs(np.sin(8*theta))*r/8
    paint((r>.27)&(stripe<.012),'674731')
    paint((r>.27)&(stripe<.0068),'e9c277')
    ring(.975,.026,'434843')
    ring(.936,.011,'723f2c')
    ring(.991,.004,'ebc783')
    ring(.914,.004,'f5daa1')
    ring(.24,.035,'783f29')
    ring(.24,.027,'e2b564')
    ring(.246,.008,'fbdf9a')
    paint(r<.218,'223949')
    ring(.209,.003,'eac171')
    d=np.minimum(abs(x),abs(y));length=np.maximum(abs(x),abs(y))
    for extra,col in [(.006,'945c33'),(0,'f6d381')]:
        paint((length<.166+extra)&(d<.019+extra+.019*smooth((length-.119)/.048)),col)
    rgb*=(1+tone-.148*grout-patina)[...,None]
    m.map('Cupola_gold',.53,packed(rgb,.266*stone+.061*grain-.27*grout),.26)
    a,d=np.meshgrid(np.linspace(0,2*pi,225,dtype='f'),np.linspace(.00002,pi/2,58,dtype='f'))
    R=8.37*np.sin(d)
    z=12.17+5.24*np.cos(d)
    z+=.233*np.sin(d)**2*(np.cos(16*a)-1)*np.sin(2*d)
    p=np.stack([R*np.cos(a),R*np.sin(a),z],2)
    m.part='Ceiling'
    t=.498*(.39*np.sin(d)+.61*d/(pi/2))
    m.skin('Cupola_gold',p,np.stack([.5+np.cos(a)*t,.5-np.sin(a)*t],2))
