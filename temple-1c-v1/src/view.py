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

def load(file,pose=0):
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
    for im in d.get('images',[]):
        a=np.asarray(Image.open(io.BytesIO(view(im['bufferView']))))
        bank.append(a)
        typ,end=im['name'].split('_')
        lib.texture(MAPS.index(typ)*2+(end=='normal'),len(a),ptr(a))
    allnodes=defaultdict(list)
    for n in d['nodes']:allnodes[n['mesh']].append(n)
    for i,m in enumerate(d['meshes']):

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
  [[.972,-.39,.16],[3.35,1.74,.631],[.326,.362,.528],[.141,.291,.49],[1.27,.856,.572],.619,.000149],
  [[.62,-.98,1.53],[1.79,1.56,1.294],[.375,.475,.631],[.062,.201,.479],[.66,.79,.959],.52,.000146],
  [[-1,.314,.153],[3.71,1.626,.499],[.277,.276,.449],[.109,.111,.319],[1.703,.651,.248],.69,.000191],
  [[.215,-.76,1.83],[.217,.245,.29],[.049,.069,.132],[.007,.012,.053],[.125,.16,.233],.624,.000331],
  [[1,-.19,.41],[1.7,1.31,.989],[.22,.187,.173],[.064,.154,.287],[.658,.68,.736],.463,.000704],
  [[.974,-.41,.456],[2.43,1.983,1.43],[.341,.414,.584],[.072,.193,.425],[.74,.868,.943],.672,.000498]
]
shots={
 'gilding':(['courts'],[-36.15,4.017,22.124],[-41.6,9.041,22.27],75,5),
 'slope':(['courts'],[-12.1,-19.083,9.93],[-26,-8.88,11.32],82,5),
 'ridge':(['ridge'],[801,-102,75],[-68,7,4],55,0),
 'room':(['sanctuary'],[-55.26,-.713,12.74],[-64,-.25,13.44],76,4),
 'veil':(['sanctuary'],[-53.6,.06,20.7],[-73,0,21.],91,4),
 'hem':(['sanctuary'],[-70.14,.13,18.2],[-73,0,18.2],88,4),
 'steps':(['precinct'],[-56.7,-286,-18.97],[-42.9,-255.7,-12.35],64,5),
 'porch':(['portico','courts'],[132.09,-92.46,2.31],[94.,-41,6.55],81,5),
 'tablet':(['courts'],[75.73,4.18,.839],[74.34,4.18,.835],48,5),
 'soreg':(['courts','precinct'],[81.71,-9.31,2.12],[51.283,1.19,6.763],69,5),
 'court':(['courts'],[-7.38,-28.63,10.081],[-39.1,0,30.197],105,5),
 'above':(['precinct','courts'],[386,-419,368],[-6,0,-5],59,1),
 'altars':(['courts'],[-3.5,-27,41],[-30,-1,13],82,5),
 'women':(['courts'],[49.,-8.22,4.6],[-3,1,14],68,5)
}
active=None
def setshot(names,t=0):
    global active
    if (names,t)==active:return
    lib.start();bank.clear()
    for file in names:load(file,t)
    lib.commit();active=names,t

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
    data=V([*unit(V(sun)),*solar,*ambient,*zen,*horizon,exposure,haze,k,0,124 if k<4 else 7,.013],'f')
    out=np.empty((h,w,3),'B')
    lib.render(ptr(data),2 if aa<3 else 4,ptr(out))
    return out
if __name__=='__main__':
    for key in sys.argv[1:]:
        im=picture(key)
        Image.fromarray(im).save(ROOT/'work'/(key+'.jpg'),quality=95)
        print(key,flush=True)
