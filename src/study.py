"""Stills and two four-second movement tests. Run from the package root."""
import ctypes as C,sys,time,subprocess,io,os
from PIL import Image
from form import *
from build import CY,CX,CZ
from math import radians

lib=C.CDLL(str(ROOT/'work/light.so'))
def ptr(a):return C.c_void_p(a.ctypes.data)
bank=[]
def send(k,v,f):
    v=np.ascontiguousarray(v,dtype='f');f=np.ascontiguousarray(f,dtype='i')
    bank.extend((v,f));lib.geometry(len(v),len(f),k,ptr(v),ptr(f))

def load(file,omit=()):
    raw=(ROOT/'scenes'/(file+'.glb')).read_bytes()
    L=struct.unpack_from('<I',raw,12)[0]
    d=json.loads(raw[20:20+L])
    def view(i):
        b=d['bufferViews'][i]
        off=28+L+b['byteOffset']
        return memoryview(raw)[off:off+b['byteLength']]
    def read(i):
        a=d['accessors'][i]
        b=np.frombuffer(view(a['bufferView']),dtype={5126:'f',5123:'H',5125:'I',5121:'B'}[a['componentType']])
        return b.reshape(a['count'],-1)
    for im in d['images']:
        a=np.asarray(Image.open(io.BytesIO(view(im['bufferView']))))
        bank.append(a)
        typ,end=im['name'].split('_')
        lib.texture(MAPS.index(typ)*2+(end=='normal'),len(a),ptr(a))
    allnodes=defaultdict(list)
    for n in d['nodes']:allnodes[n['mesh']].append(n)
    for i,m in enumerate(d['meshes']):
        if m['name'] in omit:continue
        pr=m['primitives'][0];a=pr['attributes']
        k=NAMES.index(d['materials'][pr['material']]['name'])
        p=read(a['POSITION']);nv=len(p)
        v=np.zeros((nv,15),'f')
        def ungl(q):return q[:,[0,2,1]]*[1,-1,1]
        v[:,:3]=ungl(p);v[:,3:6]=ungl(read(a['NORMAL']))
        v[:,8:11]=read(a['COLOR_0'])[:,:3]/255.
        if k<4:
            v[:,6:8]=read(a['TEXCOORD_0']);t=read(a['TANGENT'])
            v[:,11:14]=ungl(t);v[:,14]=t[:,3]
        f=read(pr['indices']).reshape(-1,3)
        vv=[]
        for n in allnodes[i]:
            b=v.copy()
            a=2*np.arctan2(n['rotation'][1],n['rotation'][3]);R=yaw(a)
            b[:,:3]=v[:,:3]@R*n['scale'][0]+ungl(V([n['translation']]))
            b[:,3:6]=v[:,3:6]@R;b[:,11:14]=v[:,11:14]@R
            vv.append(b)
        faces=(f.astype('i')[None,:,:]+nv*np.arange(len(vv),dtype='i')[:,None,None]).reshape(-1,3)
        send(k,np.vstack(vv),faces)

def pose():
    s=Scene(1)
    def bone(a,b,width,c):
        a=V(a);b=V(b);n=unit(b-a);e=unit(np.cross(n,[0,1,0]))
        s.ball('Scale',7,(b+a)/2,[width,width,length(a-b)/2+width*.54],c,V([e,np.cross(n,e),n]))
    length=np.linalg.norm
    c=[.30,.38,.425];cloth=[.073,.148,.20]
    for y in [-.123,.123]:
        dy=.108 if y<0 else -.108
        foot=V([.89+dy,y,.070]);hip=V([.978,y,.813])
        d=hip-foot;h=length(d)
        a=(.422**2-.419**2+h*h)/(2*h)
        knee=foot+unit(d)*a+unit(V([-d[2],0,d[0]]))*np.sqrt(.422**2-a*a)
        s.ball('Scale',7,V(foot)-[.072,0,.023],[.14,.069,.052],c)
        bone(foot,knee,.059,cloth);bone(knee,hip,.084,cloth)
        arm=[.51882,y*1.53,1.028];elbow=[.525,y*1.69,.745];hand=[.354,y*1.81,.555]
        bone(arm,elbow,.05,c);bone(elbow,hand,.044,c)
        s.ball('Scale',7,hand,[.052,.038,.074],c)
    s.ball('Scale',7,[.94,0,.824],[.161,.193,.14],cloth)
    s.ball('Scale',7,[.716,0,.936],[.323,.21,.139],cloth,[[.89,0,-.456],[0,1,0],[.456,0,.89]])
    bone([.51882,0,1.028],[.38,0,1.117],.068,c)
    s.ball('Scale',7,[.38,0,1.117],[.108,.087,.117],c)
    s.ball('Scale',7,[.277,0,1.104],[.022,.018,.027],c)
    for _,k,v,f,_ in s.items():
        v[:,0]-=.213
        send(k,np.pad(v,[(0,0),(0,4)]),f)

def load_set(code):
    lib.start();bank.clear()
    if code=='hill':load('hill')
    else:
        load('garden',('Wheel',) if code in ('inside','lamp') else ())
        load('chamber',() if code=='lamp' else ('Flame','Wick','Oil','Lamp'))
        if code=='scale':pose()
    lib.commit()
def daylight(az,alt,sun,sky,zen,hor,exp,haze=.011,mode=0,cy=CY,op=1,soft=.008):
    a,h=map(radians,(az,alt))
    return V([sin(a)*cos(h),cos(a)*cos(h),sin(h),*sun,*sky,*zen,*hor,exp,haze,mode,cy,op,soft],'f')
def outdoor(t):
    params={
     'evening':(273,7.7,[2.84,1.32,.56],[.39,.46,.58],[.38,.54,.75],[1.7,.91,.47],1.04,.017),
     'noon':(180,64,[.74,.709,.672],[.83,.90,.98],[.72,.86,.99],[1.47,1.45,1.37],.84,.014),
     'sunrise':(90,5.8,[2.91,1.52,.642],[.333,.406,.58],[.204,.344,.58],[1.35,1.02,.75],.84,.017),
     '0900':(111,40,[2.12,1.82,1.42],[.416,.54,.747],[.15,.346,.674],[1.28,1.226,1.12],.84,.012),
     '1200':(180,64,[2.82,2.48,2.06],[.53,.667,.85],[.11,.278,.573],[1.22,1.26,1.25],.69,.009),
     'dim':(180,64,[.109,.125,.14],[.218,.256,.31],[.055,.087,.148],[.44,.512,.62],.72,.026),
     '1500':(249,40,[2.43,1.93,1.21],[.482,.556,.703],[.13,.27,.57],[1.481,1.289,.966],.76,.014),
     '1720':(272,10.1,[2.49,1.18,.373],[.33,.404,.52],[.237,.349,.563],[1.53,.754,.329],.79,.018)}
    p=list(params[t])
    if t in ('0900','1200','dim','1500','1720'):
        p[5]=(V(p[5])*.67).tolist()
        p[7]*=.43
        p[6]*=.64 if t!='dim' else 1.25
    elif t=='noon':
        p[6]*=.73
    elif t=='sunrise':p[6]*=.71
    return daylight(*p,mode=5 if t in ('0900','1200','dim','1500','1720') else 0,soft=.035 if t=='noon' else .006)
def inside(k,t):
    v=t*t*(3-2*t)
    if k in ['closed','lamp']:
        return daylight(90,4,[0]*3,[.72,.73,.8],[0]*3,[0]*3,.48 if k=='closed' else .57,0,3 if k=='closed' else 2,0,0)
    if k=='close':
        return daylight(270,8,[1.35,.75,.37],[.56,.575,.614],[.37,.62,.89],[1.3,.99,.58],
                         1.06,.013,1,CY*(1-v),sat((-CY*(1-v)-.1)/.88))
    return daylight(84.55+5.45*v,.55+8.25*v,V([4.4,2.33,.933])*(.11+.89*v),
                V([.535,.581,.693])*(.59+.41*v),[.36,.49,.68],[1.37,.88,.57],.93,.015,1,
                -.246-1.114*(.70*t+.30*v),.19+.81*v)
def sat(x):return max(0,min(1,x))
FRAMES={
 'outside':('garden',(6.46,-1.37,1.21),(.22,-.04,1.21),72,['evening','noon','sunrise']),
 'rise':('hill',(7.26,-3.27,3.682),(-1.96,-.065,2.89),70,['0900','1200','dim','1500','1720']),
 'lit':('lamp',(-.673,-1.391,.985),(-1.899,.447,.675),79,['lamp']),
 'light':('inside',(-.673,-1.391,.985),(-1.899,.447,.675),79,['closed','morning']),
 'shut':('inside',(-3.05,-.789,.92),(-.29,-.14,.651),78,['close']),
 'beam':('inside',(-3.089,-.949,1.174),(-1.423,.303,.523),81,['dawn']),
 'scale':('scale',(2.63,1.77,1.12),(.432,-.32,.684),65,['scale']),
 'detail1':('garden',(1.04,.74,1.112),(-.033,.425,1.176),41,['jamb']),
 'detail2':('garden',(1.16,-.349,.442),(.154,-.843,.321),57,['rim']),
 'detail3':('inside',(-1.05,-.319,.636),(-2.195,.35,.438),50,['weave']),
 'detail4':('garden',(2.515,.995,.33),(1.846,1.544,.161),51,['flowers']),
 'detail5':('hill',(3.08,-1.63,3.6),(1.11,-1.32,2.723),46,['strata']),
}
def run(name,width=640,n=5,aa=1,target='trial',movie=False):
    code,eye,at,fov,lights=FRAMES[name]
    height=round(width*9/16)
    load_set(code);cam=V([*eye,*at,fov],'f')
    lib.prepare(width,height,n,aa,int(code in ('inside','lamp')),ptr(cam))
    folder=ROOT/'work'/target;folder.mkdir(parents=True,exist_ok=True)
    im=np.empty((height,width,3),'B')
    for k in lights:
        if movie:
            ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-s',f'{width}x{height}','-pix_fmt','rgb24','-r','24','-i','-','-an','-vcodec','libx264','-crf','16','-preset','fast','-threads','3','-movflags','+faststart','-pix_fmt','yuv420p',str(folder/(k+'.mp4'))],stdin=subprocess.PIPE)
        for i in range(96 if movie else 1):
            t=i/95 if movie else (.44 if k=='close' else 1)
            if code in ('inside','lamp'):l=inside(k,t)
            else:l=outdoor(dict(jamb='noon',rim='evening',flowers='noon',strata='1500',scale='noon').get(k,k))
            lib.render(ptr(l),1 if movie or n<9 else 3,ptr(im))
            if movie:ff.stdin.write(im.tobytes())
            else:Image.fromarray(im).save(folder/(k+'.jpg'),quality=94,subsampling=0)
        if movie:
            ff.stdin.close()
            assert ff.wait()==0
        print(k,round(time.monotonic()-start,1),flush=True)
if __name__=='__main__':
    start=time.monotonic()
    if sys.argv[1]=='test':
        for name in sys.argv[2:] or FRAMES:run(name)
    if sys.argv[1]=='stills':
        for name in sys.argv[2:] or FRAMES:
            if name not in ('shut','beam'):run(name,1280,17,4,'show')
    if sys.argv[1]=='movies':
        for name in sys.argv[2:] or ['shut','beam']:run(name,1024,15,4,'show',True)
