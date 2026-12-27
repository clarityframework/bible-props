"""Small repeatable colour/normal pairs. No image inputs."""
from pathlib import Path
import time
import numpy as np
from scipy.ndimage import map_coordinates
from PIL import Image
ROOT=Path(__file__).resolve().parent.parent
MATS={
 'Wall':('plaster',2.8,.86,0),'White':('plaster',1.7,.55,0),
 'Oak':('wood',1.58,.62,0),'Pine':('wood',1.22,.44,0),
 'Cotton':('linen',.72,.97,0),'Knit':('rib',.52,.93,0),'Coat':('linen',.38,.85,0),
 'Enamel':('enamel',.68,.285,0),'Steel':('enamel',.217,.28,.72),
 'Ink':('enamel',.310,.419,.15),'Leaf':('linen',.25,.74,0),
 'Earth':('pitted',1.68,.91,0),'Frost':('ice',.96,.63,0),
 'Pane':('ice',1.,.38,0),'Glass':(None,1,.14,0),'Veil':('linen',.357,.88,0),
 'Screen':(None,1,.33,0),'Lamp':(None,1,.43,0),
}
def tile(key,n,seed):
    rand=np.random.default_rng(seed)
    y,x=np.indices((n,n),dtype='f')
    def field(r,h=None,X=x,Y=y):
        a,b=max(2,round(n/r)),max(2,round(n/(h or r)))
        src=rand.standard_normal((b,a),dtype='f')
        return map_coordinates(src,[Y*b/n,X*a/n],mode='grid-wrap',order=3)
    def ramp(v):
        return np.clip(v,0,1)
    p,q,r,s=field(218),field(62),field(19),field(5.7)
    g=field(2.5)
    f=rand.standard_normal(x.shape,dtype='f')
    base=[219,215,205]
    warmth=0
    if key=='wood':
        base=[177,125,84]
        v=y+12*q+2*r+.32*s
        rings=np.zeros_like(v)
        for i in range(8):
            a,b=[(d-c+n*.5)%n-n*.5 for c,d in zip(rand.random(2)*n,(x,y))]
            radius=np.hypot(a*.39,b)
            k=rand.uniform(8,24)
            v+=b*np.exp(-.38*(radius/k)**2)
            rings+=np.exp(-.43*(radius/k)**2)*(.65+np.sin(radius*.702))
        fib=field(193,3,x,v)+.42*field(69,1.7,x,v)
        grain=np.cos(6.28318*26*v/n+.45*fib+.25*s)
        streak=ramp((field(128,1.4,x,v)+fib*.63-1.45)*3.7)
        k=10*p+8*q+4*s+6*f+7*grain+9*fib-37*streak-28*rings
        z=.21*fib+.064*f+.13*grain-.38*streak
        warmth=4*q
    elif key in ('linen','rib'):
        base=[228,223,212]
        a=x*2*np.pi*137/n+.15*s+.19*r+.24*g
        b=y*2*np.pi*142/n+.112*s+.24*r+.15*g
        weave=np.sin(a)*np.sin(b)
        k=12*weave+6*np.cos(2*a)+3*np.sin(2*b)+8*f+3*s+4*r+5*p
        z=.16*weave+.089*f+.06*g+.06*np.cos(2*a)
        if key=='rib':
            v=np.sin(x*2*np.pi*42/n+.47*np.sin(y*2*np.pi*58/n)+.137*s)
            k+=20*v
            z+=.52*v
    elif key=='ice':
        base=[193,209,214]
        # Radiating, feathered spicules. Wind the secondary branches along
        # each rib and accumulate many small crystals over a mottled pane.
        grain=np.zeros_like(x)
        from PIL import ImageDraw
        canvas=Image.new('L',(n,n))
        draw=ImageDraw.Draw(canvas)
        for _ in range(520):
            ox,oy=rand.uniform(0,n,2)
            angle=rand.uniform(0,6.283)
            length=rand.uniform(6,66)
            for t in range(5):
                b=angle+t*1.047
                l=length*rand.uniform(.45,1.2)
                def xy(u,v):
                    return (ox+u*np.cos(b)-v*np.sin(b),oy+u*np.sin(b)+v*np.cos(b))
                draw.line([xy(0,0),xy(l,0)],int(rand.integers(120,246)),2)
                for u in np.arange(4,l,3.6):
                    for sign in [-1,1]:
                        v=(l-u)*rand.uniform(.2,.5)
                        draw.line([xy(u,0),xy(u+v*.72,v*sign)],int(rand.integers(81,240)))
        crystal=np.array(canvas,dtype='f')/255
        mass=ramp(.68+.35*q+.36*r+.25*s+.125*f)
        k=8*p+14*q+14*r+18*mass+49*crystal-54+9*f+6*g
        z=.17*f+.22*g+.41*mass+.77*crystal
    elif key=='plaster':
        pit=ramp((s+.7*g+.38*f-1.75)*2.3)
        stain=ramp(field(63,128)*.55+.65*p+.11*s-.51)
        k=6*p+5*q+4*r+4*s+4*f-26*pit-22*stain
        z=.34*r+.142*s+.06*g+.081*f-.43*pit
        warmth=3*p+6*stain
    elif key=='pitted':
        base=[169,159,148]
        k=12*p+12*q+14*r+14*s+17*g+16*f-28*ramp((-s-g-1.42)*3)
        z=.8*r+.55*s+.4*g+.28*f
    else:
        base=[247,247,243]
        scratch=ramp((field(41,1.6)-2.16)*3)
        k=2.1*p+r+1.9*f+1.35*g-11*scratch
        z=.019*r+.013*g+.011*f-.086*scratch
    dx=(np.roll(z,1,1)-np.roll(z,-1,1))*.5
    dy=(np.roll(z,-1,0)-np.roll(z,1,0))*.5
    normal=np.stack([dx,dy,np.ones_like(z)],2)
    normal/=np.linalg.norm(normal,axis=2,keepdims=True)
    for suffix,im in [('color',base+k[:,:,None]+np.asarray(warmth)[...,None]*[1,0,-1]),
                       ('normal',127.5*(normal+1))]:
        Image.fromarray(np.uint8(np.clip(im,0,255))).save(ROOT/'maps'/(key+'_'+suffix+'.jpg'),quality=91,subsampling=0)
if __name__=='__main__':
    t=time.perf_counter()
    (ROOT/'maps').mkdir(exist_ok=True)
    for i,(name,n) in enumerate([('wood',1024),('linen',512),('rib',512),('enamel',512),('ice',1024),('plaster',1024),('pitted',512)]):
        tile(name,n,872+i)
        print(name,round(time.perf_counter()-t,3))
