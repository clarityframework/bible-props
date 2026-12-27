"""Import the supplied glTF scenes and posed garments. See SOURCES.md for input revisions."""
from form import *
from layout import items,KEYS
import argparse

class Source:
    def __init__(self,file):
        raw=file.read_bytes()
        n=struct.unpack_from('<I',raw,12)[0]
        self.d=json.loads(raw[20:20+n])
        self.blob=memoryview(raw)[28+n:]
    def read(self,index):
        a=self.d['accessors'][index]
        v=self.d['bufferViews'][a['bufferView']]
        assert 'byteStride' not in v
        x=np.frombuffer(self.blob,offset=v.get("byteOffset",0)+a.get("byteOffset",0),
          count=a["count"]*dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4)[a["type"]],
          dtype={5126:"<f4",5123:"<u2",5125:"<u4",5121:"B"}[a["componentType"]])
        return x.reshape(a["count"],-1)
    def mesh(self,i,j=0):
        m=self.d["meshes"][i]
        pr=m['primitives'][j]
        a=pr['attributes']
        v=np.ones((self.d['accessors'][a['POSITION']]['count'],11),'f')
        for start,k in [(0,"POSITION"),(3,"NORMAL")]:
            v[:,start:start+3]=self.read(a[k])[:,[0,2,1]]*[1,-1,1]
        if 'COLOR_0' in a:
            c=self.read(a['COLOR_0'])[:,:3]
            v[:,8:11]=c/(np.iinfo(c.dtype).max if c.dtype.kind=='u' else 1)
        if 'TEXCOORD_0' in a:v[:,6:8]=self.read(a['TEXCOORD_0'])
        return v,self.read(pr['indices']).reshape(-1,3).astype('i')

def normals(p,f):
    a,b,c=p[f].transpose(1,0,2)
    n=np.zeros_like(p)
    d=np.cross(b-a,c-a)
    for j in range(3):np.add.at(n,f[:,j],d)
    n=unit(n)
    n[np.linalg.norm(n,axis=1)<.8]=[0,0,1]
    return n

src=ROOT/'work'/'sources'
room_key=dict(knead='house',pour='meal',stitch='tent')

def surface_mesh(p,f,c):
    n=normals(p,f)
    v=np.ones((len(p),11),'f')
    v[:,:3]=p
    v[:,3:6]=n
    v[:,8:]=c
    return v,f

def subset(v,f,mask):
    idx,inv=np.unique(f[mask[f].all(1)],return_inverse=True)
    return v[idx],inv.reshape(-1,3)

def architecture(s,key):
    k=room_key[key]
    source=Source(src/(k+'.glb'))
    maps={}
    for i,im in enumerate(source.d['images']):
        family,end=im['name'].split('_')
        slot=['stone','lime','wood','metal'].index(family)
        maps[i]=slot
        name=MAPS[slot]+('_normal' if end=='normal' else '_base')
        buf=source.d['bufferViews'][im['bufferView']]
        off=buf.get('byteOffset',0)
        (ROOT/'work'/'textures'/(name+'.png')).write_bytes(source.blob[off:off+buf['byteLength']])
    lamps=json.loads((src/(k+'.json')).read_text())['lamps']
    local=[]
    for i,m in enumerate(source.d['meshes']):
        name=m['name']
        if name in ('Reader','Listener.Mats','Table','Couches','Garden','Neighbour','Olive','Outside','Skyline'):continue
        for j,q in enumerate(m['primitives']):
            v,f=source.mesh(i,j)
            mat=source.d['materials'][q['material']]
            pbr=mat['pbrMetallicRoughness']
            v[:,8:11]*=V(pbr['baseColorFactor'][:3])
            slot=maps[source.d['textures'][pbr['baseColorTexture']['index']]['source']] if 'baseColorTexture' in pbr else 4
            if name=='Light.Oil':
                mask=np.linalg.norm(v[:,:3]-lamps[0],axis=1)<.335
                local.append(subset(v,f,mask))
                continue
            if name=='Light.Stand':continue
            if name=='Timber' and mat['name'] not in ('board','oak'):continue
            base='Floor' if name=='Paving' and j==1 else name+' '+str(j)
            if base=='Floor' and len(v)>24:
                # Fill the joints to walking height with the existing mortar bed.
                z=s.parts['Paving 0',0][0][0]
                z[z[:,2]>-.1,2]=-.0013
            if name=='Tent.Cloth' and mat['name'] in ('board','oak','reed'):base='Weaving frame '+str(j)
            if name=='Tent.Cloth':v[:,8:]*=V([.483,.534,.702])
            s.add(base,slot,(v,f))
    return merge(local),lamps[0]

def accessory(s,key):
    def add(file,name,at,turn=0,size=1,meshname=None):
        g=Source(src/(file+'.glb'))
        chunks=[]
        for j,m in enumerate(g.d['meshes']):
            if not meshname or m['name']==meshname:chunks.append(g.mesh(j))
        v,f=merge(chunks)
        v[:,2]-=v[:,2].min()
        s.add(name,10,(v,f))
        s.at(name,at,turn,size)
    if key=='knead':
        add("12","Finished loaf",[-.29,-.299,.77371],.91,.703)
        add("basalt","Ceramic storage",[.826,-.621,0],.79,1.12,"Water_jar")
    if key=='pour':
        add("05","Oil bottle",[.071,-.953,.755],.614,1.0)
        add("basalt","Ceramic storage",[.884,.158,0],.93,1.27,"Water_jar")
    if key=='stitch':
        add("08","Reed basket",[-.558,-1.822,0],.713,1.83)

def seated(s,key):
    with np.load(src/'chair.npz',allow_pickle=False) as d:
        for n in d.files:
            if '_' in n:continue
            v=d[n].copy()
            v[:,2]*=(.445 if key=='pour' else .4201)/.428209
            if key=='pour':v+=V([-.425,-.389,0])
            else:v+=V([0,-1.474,0])
            s.add(n,9,surface_mesh(v,d[n+'_f'],d[n+'_c']))

def load_cast(s,key):
    at=V([0,-1.474,0] if key=='stitch' else [.991,-1.742,-.00223] if key=='child' else [0.,0.,0.])
    a=-2.193 if key=='child' else 0.
    with np.load(src/(key+'.npz'),allow_pickle=False) as d:
        for k in d.files:
            if '_' in k:continue
            p,c,f=d[k],d[k+'_c'],d[k+'_f']
            if k.startswith('Trestle'):p[:,2]=np.maximum(p[:,2],0)
            if k.startswith("Board"):p[:,1]=np.minimum(p[:,1],-.193)
            if k.startswith("Trestle"):p[:,2]=np.minimum(p[:,2],.714765)
            if k.startswith("Dough"):
                # Two different contact heights where the palms bear on the dough.
                p[:,2]=.773708+(p[:,2]-p[:,2].min())*np.interp(p[:,0],[-.07,.066],[1.049,.448])
                c*=np.array([.87,.773,.62])
            if k.startswith('Thread'):
                if k=='Thread104':
                    grid=p.reshape(-1,6,3)
                    steps=np.linspace(0,1,len(grid))[:,None]
                    ends=np.array([[-.0119,-.168,.578],[.0127,-.11327,.646]])
                    centers=ends[:1]+(ends[1]-ends[0])*steps
                    centers[:,2]-=.057*sin(pi*steps[:,0])
                    grid+=centers[:,None,:]-grid.mean(1,keepdims=True)
                    # Carry one more length of the same yarn to the support pin.
                    curve=np.array([.198,-.1246,.6367])+steps*np.array([.00316,.087,.045])
                    curve[:,2]-=.012*sin(pi*steps[:,0])
                    link=grid+curve[:,None,:]-grid.mean(1,keepdims=True)
                    s.add('Thread',7,surface_mesh(link.reshape(-1,3),f,c))
                else:
                    p[:,1]=-.172+.393*(p[:,1]-.196)
                    p[:,2]+=.035
                    c*=np.array([.572,.535,.458])
            if k.startswith('Child robe robe'):c*=np.array([.421,.55,.746])
            if key=='stitch' and k.startswith('Robe'):c*=np.array([.821,.75,.654])
            if k=='Cup':p[:,2]+=.00006
            if k=='Needle102':p[:,1]+=.00173
            if k=='Needle103':p[:,0]-=.00084
            if k=='Jug':
                p[:,2]-=.00141
                # Light slip over red clay, leave the bands as contrasting inlay.
                slip=c[:,1]<.32
                c[slip]=.49*c[slip]+V([.265,.277,.174])
                c[~slip]*=V([.36,.203,.131])
            if key=='knead' and k.startswith('Robe'):
                c*=np.array([.769,.831,1.37])
            if key=='pour' and k=='Dining table':c*=np.array([.768,.804,.91])
            tag=k.rstrip('0123456789')
            if tag=='Child robe robe':tag='Child robe'
            if tag=='Needle':
                # Join the two 10-micron tip rings to their actual centres.
                assert len(p)==44
                p[:11]=p[:10].mean(0)
                p[-11:]=p[-11:-1].mean(0)
                mat=11
            elif tag in ('Dining table','Board','Trestle'):mat=9
            elif tag in ('Cup','Jug'):mat=10
            else:mat=13 if 'robe' in tag.lower() else 7
            s.add(tag,mat,surface_mesh(p,f,c))
        for name in sorted({n.rstrip('0123456789').replace('Child robe robe','Child robe')for n in d.files if '_' not in n}):s.at(name,at,a)
        for name,x in zip(d['joint_names'],d['joint_points']):s.marks.append((str(name),x@yaw(a)+at))

def ignition(s,key,light):
    if key=='stitch':return []
    (v,f),wick=light
    dest=V([-.276,-.509,.77371]) if key=='knead' else V([-.017,-.843,.755])
    anchor=np.r_[(v[:,:2].min(0)+v[:,:2].max(0))*.5,v[:,2].min()]
    v[:,:3]-=anchor
    w=dest+wick-anchor
    s.add("Burner",10,(v,f))
    s.at("Burner",dest)
    t,r=np.meshgrid(np.linspace(0,2*pi,27),np.linspace(0,1,15))
    rad=.0117*sin(pi*r)**.735*(1.34-.89*r)
    flame=xyz(rad*cos(t)+.007*r*r,rad*sin(t),r*.066)
    s.grid("Flame",6,flame,t,r,[1,.684,.152],False)
    s.at("Flame",w-[0,0,.031])
    return [w]

def trickle(s):
    start,end=np.load(src/'water.npy')
    start[2]-=.00141
    t,phi=np.meshgrid(np.linspace(0,1,47),np.linspace(0,2*pi,21),indexing='ij')
    radius=(.0068-.002*t)*(.946+.045*cos(29*t+phi))
    p=start+(end-start)*t[...,None]+xyz(radius*cos(phi)+.0107*t*(1-t),radius*sin(phi),-.009*t)
    s.grid("Water stream",15,p,t,phi,[.472,.678,.772],False)
    v,f=s.parts['Water stream',15][0]
    w=v.copy()
    w[:,0]+=(.0014*sin(pi*t)*sin(19*t+phi)).ravel()
    w[:,3:6]=normals(w[:,:3],f)
    w[:,3:6]*=np.where(np.sum(w[:,3:6]*v[:,3:6],axis=1,keepdims=True)<0,-1,1)
    s.targets['Water stream',15]=[w]

def build(key):
    s=Scene(37)
    lamp=architecture(s,key)
    accessory(s,key)
    load_cast(s,key)
    if key!='knead':seated(s,key)
    if key=='stitch':load_cast(s,'child')
    if key=='pour':trickle(s)
    lamps=ignition(s,key,lamp)
    s.save(key)
    d=Source(ROOT/'assets'/(key+'.glb')).d
    items(key,d,lamps)

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("keys",nargs="*")
    for k in ap.parse_args().keys or KEYS:
        assert k in KEYS
        build(k)
