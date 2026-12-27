import ctypes as C,sys,time,subprocess,io,os
from PIL import Image
from form import *

from math import radians

lib=C.CDLL(str(ROOT/'work/light.so'))
def ptr(a):return C.c_void_p(a.ctypes.data)
bank=[]
def send(k,v,f):
    v=np.ascontiguousarray(v,dtype='f');f=np.ascontiguousarray(f,dtype='i')
    bank.extend((v,f));lib.geometry(len(v),len(f),k,ptr(v),ptr(f))

def load(file,pose=0,omit=()):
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
    for im in d.get('images',[]):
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
        if 'targets' in pr:
            seq=pr['targets']
            t=pose*len(seq)
            for j in [int(t),int(t)+1]:
                if j>0 and j<=len(seq):
                    for field,b in [('POSITION',0),('NORMAL',3)]:
                        v[:,b:b+3]+=ungl(read(seq[j-1][field]))*(1-abs(j-t))
            v[:,3:6]=unit(v[:,3:6])
        v[:,8:11]=read(a['COLOR_0'])[:,:3]/255.
        if k<4:
            v[:,6:8]=read(a['TEXCOORD_0']);t=read(a['TANGENT'])
            v[:,11:14]=ungl(t);v[:,14]=t[:,3]
        f=read(pr['indices']).reshape(-1,3)
        vv=[]
        for n in allnodes[i]:
            b=v.copy()
            a=2*np.arctan2(n['rotation'][1],n['rotation'][3]);R=yaw(a)
            scale=V(n['scale'])[[0,2,1]]
            b[:,:3]=(v[:,:3]*scale)@R+ungl(V([n['translation']]))
            b[:,3:6]=unit(v[:,3:6]/scale)@R;b[:,11:14]=v[:,11:14]@R
            vv.append(b)
        faces=(f.astype('i')[None,:,:]+nv*np.arange(len(vv),dtype='i')[:,None,None]).reshape(-1,3)
        send(k,np.vstack(vv),faces)

L=[
  [[.84,-.59,.328],[3.35,1.74,.631],[.441,.49,.68],[.141,.291,.49],[1.27,.856,.572],.77,.00076],
  [[.62,-.98,1.53],[1.79,1.56,1.294],[.462,.547,.673],[.062,.201,.479],[.66,.79,.959],.52,.00063],
  [[-.87,-.482,.29],[3.71,1.626,.499],[.45,.41,.58],[.109,.111,.319],[1.703,.651,.248],.69,.00092],
  [[.215,-.76,1.83],[.324,.376,.487],[.076,.099,.169],[.007,.012,.053],[.125,.16,.233],.823,.00053],
  [[1,-.19,.41],[1.7,1.31,.989],[.22,.187,.173],[.064,.154,.287],[.658,.68,.736],.463,.000704],
  [[.974,-.41,.456],[2.43,1.983,1.43],[.341,.414,.584],[.072,.193,.425],[.74,.868,.943],.672,.000498]
]
shots={}
active=None
def setshot(names,t=0):
    global active
    if (names,t)==active:return
    lib.start();bank.clear()
    for file in names:load(file,t)
    lib.commit();active=names,t
    sources=V(json.loads((ROOT/'lamps'/(names[0]+'.json')).read_text()),'f')
    lib.lamps(len(sources),ptr(sources))
    lib.gallery(int(names[0]=="hall"))

def picture(key,w=768,aa=1,ao=5,t=0,mode=None):
    files,eye,target,fov,k=shots[key]
    setshot(files,t)
    if mode is not None:k=mode
    h=w*9//16
    camera=V([*eye,*target,fov],'f')
    lib.prepare(w,h,ao,aa,int(k==4),ptr(camera))
    return paint(w,k,aa)
def paint(w,k,aa):
    h=w*9//16
    # Minimize air in the foreground, preserve aerial perspective beyond it.
    sun,solar,ambient,zen,horizon,exposure,haze=L[k]
    data=V([*unit(V(sun)),*solar,*ambient,*zen,*horizon,exposure,haze,k,0,18,.013],'f')
    out=np.empty((h,w,3),'B')
    lib.render(ptr(data),2 if aa<3 else 4,ptr(out))
    return out
if __name__=='__main__':
    for key in sys.argv[1:]:
        im=picture(key)
        Image.fromarray(im).save(ROOT/'work'/(key+'.jpg'),quality=95)
        print(key,flush=True)
