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
    def mesh(self,i):
        m=self.d["meshes"][i]
        pr=m['primitives'][0]
        assert len(m["primitives"])==1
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

def upright(p):
    # Move knee, garment and all joints along the same continuous field.
    a=p.copy()
    height=p[:,2]
    a[:,1]+=np.interp(height,[.097,.465,.887],[0.,.069,0.])
    a[:,2]+=np.interp(height,[.097,.465,.887],[0.,.013,.020])
    return a

def person(s,folder,label,frame,at,heading,linen,first):
    tag="Low" if "lowered" in label else "High"
    with np.load(folder/(label+"-joints.npz"),allow_pickle=False) as data:
        names=data['names']
        pts=data['points'][frame][:,[0,2,1]]*[1,-1,1]
        triangles=data['tri'].reshape(-1,3)
    # The source faces +Z in Y-up glTF space, which maps to -Y here.
    angle=np.deg2rad(heading+90)
    for n,p in zip(names,upright(pts)):
        s.marks.append((str(n),p@yaw(angle)+at))
    changed=[]
    def add(k,x,f,c):
        key=k+" "+tag
        if first:
            p=upright(x[:,[0,2,1]]*[1,-1,1])
            v=np.ones((len(p),11),'f')
            v[:,:3]=p
            v[:,3:6]=normals(p,f)
            v[:,8:11]=c
            s.add(key,4,(v,f.astype('i')))
        s.at(key,at,angle)
    if first:
        with np.load(folder/(label+'-body.npz'),allow_pickle=False) as data:
            subset,compact=np.unique(triangles,return_inverse=True)
            assert len(subset)<=32520 and subset.max()<32520
            skin=data["body"][frame,subset]
            triangles=compact.reshape(-1,3)
    else:skin=None
    add("Body",skin,triangles,[.24,.109,.052])
    with np.load(folder/(label+".npz"),allow_pickle=False) as data:
        for k in (n[:-9] for n in data.files if n.endswith("_vertices")):
            if first:
                f=data[k+'_faces'][:,[0,1,2,0,2,3]].reshape(-1,3)
                rgb=data[k+'_vertex_rgb']
                if linen and k in ('robe','hood','mantle'):
                    diffuse=rgb.mean(1,keepdims=True)
                    tint=np.clip(.87+.125*diffuse/np.median(diffuse),.63,1.17)
                    rgb=tint*V([.615,.587,.511] if tag=="High" else [.489,.457,.396])
                if not linen and k in ('robe','hood','mantle'):
                    base={'robe':[.223,.084,.034],'hood':[.552,.369,.166],'mantle':[.492,.233,.077]}[k]
                    rgb=np.sqrt(rgb/np.maximum(.003,np.mean(rgb,0)))*base
                p=data[k+'_vertices'][frame]
            else:f=rgb=p=None
            add('Robe '+k if k!='shoes' else 'Footwear',p,f,rgb)

def attendance(s,key,src):
    if key=='cross':
        people=[([1.375,-12.193,11.994],116,0),([3.512,-12.916,11.994],86,1)]
    elif key=='oasis':
        people=[([.492,-10.39,-.006],103,0)]
    else:
        with np.load(src/'stand30.npz',allow_pickle=False) as data:
            p=data['xyz'][0,:6,0,:2]
        people=[([float(.314-y+.291*sin(j*2.534)),float(-24.61+1.91*(x-p[0,0])+.098*sin(j*3)),0],90+float(12*y+9*sin(2.2*j)),j%2) for j,(x,y) in enumerate(p)]
    seen=set()
    for at,heading,k in people:
        label=['monk-stand-168','monk-stand-185-lowered'][k]
        person(s,src,label,[0,19][k],at,heading,key!='oasis',k not in seen)
        seen.add(k)

def scenery(s,key,src):
    if key=='cross':
        v,f=Source(src/'hand.glb').mesh(0)
        v[:,8:11]=[.147,.102,.078]
        s.add('Basalt cobble',7,(v,f))
        for j in range(8):
            s.at('Basalt cobble',[4+j*.339,-12.916+.27*cos(j),11.994],.71*j,.62+.23*sin(j*5))
    if key=='oasis':
        v,f=Source(src/'sinai.glb').mesh(0)
        xyz=v[:,:3]
        g=xyz[f].mean(1)
        active=(abs(g[:,0])<922)&(g[:,1]>1960)&(g[:,1]<2700)
        keep,F=np.unique(f[active],return_inverse=True)
        v=v[keep]
        v[:,2]-=np.min(v[:,2])
        v[:,1]-=v[:,1].min()
        # Join the front of the ridge to the flat valley beyond the gate.
        blend=np.minimum(v[:,1]/261,1.)
        v[:,2]*=.242*blend
        v[:,3:6]=normals(v[:,:3],F.reshape(-1,3))
        if v[:,5].mean()<0:v[:,3:6]*=-1
        v[:,8:11]=v[:,8:11]*[.61,.553,.475]+[.079,.068,.052]
        s.add('Distant hills',7,(v,F.reshape(-1,3)))
        s.at('Distant hills',[3.1,47,-.006],0,.053)

def build(key):
    src=ROOT/'work'/'sources'
    old=Source(src/(key+'.glb'))
    lamps=json.loads((src/(key+'.json')).read_text())
    s=Scene(994)
    from plinth import foundation,lanterns
    rows=[]
    if key=='white':
        rows=[[x+.163*sin(.76*y),y+(.543 if x<0 else 0),0] for x in [-1.897,2.346] for y in [-25.69,-20.565,-17.218,-13.308]]
    for i,m in enumerate(old.d['meshes']):
        name=m["name"]
        if name.startswith(('man ','woman ','Orchard','Straw','Wet')):continue
        if key=='white' and name.startswith(('Chip','Date palm')):continue
        v,f=old.mesh(i)
        mat=NAMES.index(old.d["materials"][m['primitives'][0]['material']]['name'])
        name={'Arm':'Transept','Arm ceiling':'Transept ceiling','Head':'Lintel','Date palm':'Date tree','Cut face':'Cut escarpment'}.get(name,name)
        base=name+' '+str(i)
        nodes=[n for n in old.d["nodes"] if n.get('mesh')==i]
        if name=='Terrain':
            v,f=foundation(v,f,key)
            if key=='cross':
                x,y=v[:,0],v[:,1]
                v[:,8:11]*=np.array([.657,.60,.562])*(1+.161*sin(.573*x+.619*y)*cos(.216*x-.476*y))[:,None]
        if name=='Crossing cap':v[:,:2]*=1.008
        if name=='Gallery roof':v[:,:2]*=[.999,.9987]
        if name=='Oasis' and mat==4:v[:,2]+=.004
        if name.startswith('Chip'):
            nodes=[n for n in nodes if max(abs(n['translation'][j])for j in (0,2))<45]
            if not nodes:continue
        if name in ('Stand','Lamp','Plate','Spout','Flame') and rows:
            v,f=lanterns(v,f,rows,name)
        if name=='Awning':
            t=v.copy()
            phase=np.tile(np.linspace(0,pi,17),len(v)//17)
            t[:,2]+=.068*sin(phase)*cos(.66*v[:,1])
            t[:,3:6]=normals(t[:,:3],f)
            t[:,3:6]*=np.where(np.sum(t[:,3:6]*v[:,3:6],axis=1,keepdims=True)<0,-1,1)
            s.targets[(base,mat)]=[t]
        if name=='Flame' and key!='cross':
            lamps.extend([[x+.131,y,z+1.392] for x,y,z in rows])
            for j,p in enumerate(lamps):
                q=V(p)-[0,0,.055]
                ids=np.linalg.norm(v[:,:3]-p,axis=1)<.17
                sel=f[ids[f].all(1)]
                keep,idx=np.unique(sel,return_inverse=True)
                assert len(keep)
                w=v[keep].copy()
                w[:,:3]-=q
                n='Flame '+str(j)
                s.add(n,mat,(w,idx.reshape(-1,3)))
                s.at(n,q)
            continue
        if name in ("Terrain","Plan","House","Stepped plinth"):base=name
        s.add(base,mat,(v,f))
        for n in nodes:
            x=n['rotation']
            s.at(base,V(n['translation'])[[0,2,1]]*[1,-1,1],2*np.arctan2(x[1],x[3]),V(n['scale'])[[0,2,1]])
    scenery(s,key,src)
    attendance(s,key,src)
    s.save(key)
    d=Source(ROOT/'assets'/(key+'.glb')).d
    items(key,d,lamps)

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("keys",nargs="*")
    for k in ap.parse_args().keys or KEYS:
        assert k in KEYS
        build(k)
