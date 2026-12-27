import ctypes as C,sys,io
from PIL import Image
from form import *

from math import radians

lib=C.CDLL(str(ROOT/'work/light.so'))
def ptr(a):return C.c_void_p(a.ctypes.data)
bank=[]
def send(k,v,f):
    v=np.ascontiguousarray(v,dtype='f');f=np.ascontiguousarray(f,dtype='i')
    bank.extend((v,f));lib.geometry(len(v),len(f),k,ptr(v),ptr(f))

from motion import Rotation,CLIPS,flow,matrix
from vessels import FLEET
lib.ocean_grid.argtypes=(C.c_int,C.c_float,C.c_float,C.c_int)
lib.ocean_grid.restype=None

@lru_cache(10)
def reader(file):
    raw=(ROOT/'models'/(file+'.glb')).read_bytes()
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
    return d,read,view


def load(file,frame=0,mode=1,offset=(0,0,0),angle=0,hide=(),landing=False,rest=False):
    d,read,view=reader(file)
    dd=np.zeros(3);rot=np.eye(3);wt=[]
    if 'animations' in d and not rest:
        clip=d['animations'][mode]
        assert clip['name']==CLIPS[mode]
        def step(i):
            return read(clip['samplers'][i]['output']).reshape(97,-1)[frame]
        dd=step(0)[[0,2,1]]*[1,-1,1]
        r=Rotation.from_quat(step(1)).as_rotvec()
        rot=Rotation.from_rotvec(r[[0,2,1]]*[1,-1,1]).as_matrix().T
        if len(clip['samplers'])>2:wt=step(2)
    if offset[:2]!=(0,0) and file in FLEET:
        spec=FLEET[file]
        plane=flow(spec.length,spec.beam,mode,*offset[:2],angle,16)[frame]
        dd=V([0,0,plane[1]])
        rot=matrix([plane[2],plane[3],0])
    for im in d.get('images',[]):
        a=np.asarray(Image.open(io.BytesIO(view(im['bufferView']))))
        bank.append(a)
        typ,end=im['name'].split('_')
        lib.texture(MAPS.index(typ)*2+(end=='normal'),len(a),ptr(a))
    allnodes=defaultdict(list)
    for n in d['nodes']:
        if 'mesh' in n:allnodes[n['mesh']].append(n)
    for i,m in enumerate(d['meshes']):

        if m['name'] in hide:continue
        pr=m['primitives'][0];a=pr['attributes']
        k=NAMES.index(d['materials'][pr['material']]['name'])
        p=read(a['POSITION']);nv=len(p)
        v=np.zeros((nv,15),'f')
        def ungl(q):return q[:,[0,2,1]]*[1,-1,1]
        v[:,:3]=ungl(p);v[:,3:6]=ungl(read(a['NORMAL']))
        if 'targets' in pr:
            seq=pr['targets']
            for j,weight in enumerate(wt):
                if abs(weight)>1.e-7:
                    for field,b in [('POSITION',0),('NORMAL',3)]:
                        v[:,b:b+3]+=ungl(read(seq[j][field]))*weight
            v[:,3:6]=unit(v[:,3:6])
        v[:,8:11]=read(a['COLOR_0'])[:,:3]/255.
        if k<4:
            v[:,6:8]=read(a['TEXCOORD_0']);t=read(a['TANGENT'])
            v[:,11:14]=ungl(t);v[:,14]=t[:,3]
        if landing and file=='box' and m['name']=='gangplank':
            hinge=V([18.5,-11.055,.86])
            R=Rotation.from_euler("x",97.5,degrees=True).as_matrix().T
            v[:,:3]=(v[:,:3]-hinge)@R+hinge
            for j in (3,11):v[:,j:j+3]=v[:,j:j+3]@R
        f=read(pr['indices']).reshape(-1,3)
        vv=[]
        for n in allnodes[i]:
            b=v.copy()
            a=2*np.arctan2(n['rotation'][1],n['rotation'][3]);R=yaw(a)
            scale=V(n['scale'])[[0,2,1]]
            b[:,:3]=(v[:,:3]*scale)@R+ungl(V([n['translation']]))
            b[:,3:6]=unit(v[:,3:6]/scale)@R;b[:,11:14]=v[:,11:14]@R
            b[:,:3]=(b[:,:3]@rot+dd)@yaw(angle)+offset
            b[:,3:6]=b[:,3:6]@rot@yaw(angle)
            b[:,11:14]=b[:,11:14]@rot@yaw(angle)
            vv.append(b)
        faces=(f.astype('i')[None,:,:]+nv*np.arange(len(vv),dtype='i')[:,None,None]).reshape(-1,3)
        send(k,np.vstack(vv),faces)
    return rot@yaw(angle),dd+offset

# Sun direction, direct colour, sky fill, zenith, horizon, exposure, extinction.
L=[
  [[.92,-.64,.215],[3.351,1.79,.77],[.34,.398,.546],[.172,.359,.532],[1.368,.948,.592],.643,.00273],
  [[.68,-1.19,1.08],[1.936,1.771,1.49],[.496,.551,.692],[.048,.166,.393],[.645,.798,1.015],.572,.00163],
  [[-.833,-.422,.641],[.481,.619,.897],[.141,.166,.251],[.007,.017,.042],[.072,.129,.219],.47,.00674]
]
def scene(key,mode,frame,grid=144,hide=()):
    lib.start();bank.clear()
    if key=='quay':
        size=16
        load(key,frame,mode)
        first=load('coaster',frame,mode,(.25,-1.49,0))
        load('trader',frame,mode,(-13.,-11.,0),.11)
        second=load('lake',frame,mode,(11.76,-1.12,0),
                    hide=('mesh','radial','weights','haul-rope'))
        from vessels import Craft,HEMP
        pier=Craft('quay')
        for boat,transform,posts in [('coaster',first,[-4.,3.6]),('lake',second,[8.7,14.2])]:
            m=Craft(boat)
            R,o=transform
            for side,x in zip((-.645,.63),posts):
                a=m.point(side,1)@R+o
                pier.line('warp',a,[x,1.73,1.78],.041,.157+.049*sin(.17*frame),HEMP)
        for _,mat,v,f,_ in pier.items():
            send(mat,np.pad(v,((0,0),(0,4))),f)
    else:
        size=FLEET[key].length
        load(key,frame,mode,hide=hide)
    if not hide:lib.ocean_grid(mode,size,frame/24.,grid)
    lib.commit()

def paint(eye,target,fov,k,frame=0,w=896,aa=2,ao=4):
    h=w*9//16
    camera=V([*eye,*target,fov],'f')
    lib.prepare(w,h,ao,aa,0,ptr(camera))
    sun,solar,ambient,zen,horizon,exposure,haze=L[k]
    data=V([*unit(V(sun)),*solar,*ambient,*zen,*horizon,exposure,haze,k,frame/24,16,.012],'f')
    out=np.empty((h,w,3),'B')
    lib.render(ptr(data),2 if aa<3 else 4,ptr(out))
    return out

def angle_view(key,theta,mid,dist,fov=42,elev=10):
    a=radians(theta);e=radians(elev)
    target=[0,0,mid]
    return (V(target)+dist*V([cos(a)*cos(e),sin(a)*cos(e),sin(e)]),target,fov)

def camera(key,front=False):
    # Absolute dimensions for each rig, consistent perspective within a plate.
    f=FLEET[key]
    top=dict(lake=1.18,grain=25.5,trader=13.6,coaster=8.5,cog=23.4,carrack=34.,box=8.4)[key]
    mid=top*(.47 if key!='box' else .424)
    dist=max(f.length*(1.24 if front else 1.56),top*(3.56 if front else 2.87))
    if key=='box' and front:dist=143.
    if front and key!='box':mid+=.044*f.length
    if not front and key=='grain':dist*=1.042
    return angle_view(key,-3 if front else -89,mid,dist,46,
                      (8 if front else 9) if key=='lake' else 4.25 if key!='box' else 4)

def still(key,k,front=False,w=864,aa=1,frame=0):
    scene(key,k,frame)
    return Image.fromarray(paint(*camera(key,front),k,frame,w,aa,6))

if __name__=='__main__':
    for key in sys.argv[1:]:
        for i in range(2):
            still(key,1,i).save(ROOT/'work'/f'{key}{i}.jpg',quality=94)
