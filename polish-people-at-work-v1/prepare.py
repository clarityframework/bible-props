"""Source adapters. Invoke one subcommand in each original package as described in the guide."""
from pathlib import Path
import argparse, json, csv, ctypes as C
import numpy as np
from itertools import islice

ROOT=Path(__file__).resolve().parent
out=ROOT/'work'/'sources'
def up(p):
    return p[:,[0,2,1]]*[1,-1,1]
class Parts:
    def __init__(self):
        self.data={}
    def add(self,key,v,f,c,rotate=True):
        used,idx=np.unique(f,return_inverse=True)
        p=(up(v) if rotate else v)[used]
        assert np.isfinite(p).all()
        # Underscores are reserved for attributes.
        assert '_' not in key and key not in self.data
        self.data[key]=np.asarray(p,'f')
        self.data[key+'_f']=idx.reshape(-1,3).astype('i')
        self.data[key+'_c']=np.asarray(np.broadcast_to(c,v.shape)[used],'f')
    def save(self,key,names=(),points=None):
        if points is not None:
            self.data.update(joint_names=np.array(names),joint_points=points)
        np.savez(out/(key+'.npz'),**self.data)
        print(key,len(self.data)//3)

def knead(i):
    from motion import Take,Profile
    from wardrobe import dressed, Scene, setpiece
    take=Take('knead',5,Profile(25,'woman',None))
    row=next(islice(iter(take),i,i+1))
    a=Parts()
    actor=dressed(take.tracks[0],row[0],0)
    with np.load('work/dough.npz',allow_pickle=False) as f:
        assert np.allclose(f['joints'][i],row[0].joints,atol=1e-6)
    prop=Scene()
    setpiece(prop,take,row)
    for group in (actor,prop):
        n=0
        for j,(p,t,c) in enumerate(group.parts):
            label=(('Body' if j<2 else 'Hair' if j==2 else 'Robe') if group is actor else
                ('Board' if j==0 else 'Dough' if j==5 else 'Trestle'))
            if j==0 and group is actor:assert t.max()<32520
            a.add(label+str(j),p,t-n,(np.asarray(c)/255.)**2.2)
            n+=len(p)
    import os
    names=json.loads((Path(os.environ['GNM_DIR'])/'body.json').read_text())['jointNames']
    a.save('knead',names,up(row[0].joints))

def child():
    from dress.motions import actor,pose
    from dress.run import frame_parts
    w=actor("child")
    m=pose(w,'child',0)
    p=frame_parts(m)['body'][0]
    a=Parts()
    f=w.a['parts']['skin'].reshape(-1,3)
    assert not np.intersect1d(f,w.a['parts']['tongue']).size
    c=np.tile([.413,.191,.082],(len(p),1))
    c[p[:,1]<.068]=[.117,.048,.021]
    # Dye the scalp above the original brow.
    hairline=.097 + .059/(1+np.exp(60*(p[:,2]-.018))) + .008*np.sin(83*p[:,0]) + .009*np.cos(75*p[:,2])
    crown=p[:,1]>p[:,1].max()-hairline
    c[crown]=[.028,.012,.009]*(1+.23*np.sin(p[crown,0:1]*182+p[crown,2:3]*43))
    a.add("Child",p,f,c)
    with np.load("work/child/child.npz",allow_pickle=False) as z:
        for k in ("robe","belt","tail"):
            f=z[k+"_faces"][:,[0,1,2,0,2,3]].reshape(-1,3)
            a.add("Child robe "+k,z[k+"_vertices"][0],f,z[k+"_rgb"])
    a.save("child",w.a["manifest"]["jointNames"],up(m.p*m.scale))

def stitch(i):
    from export import scene,furnished
    g=furnished(scene("mend"))
    a=Parts()
    with np.load('motion/mend.npz',allow_pickle=False) as z:
        for j,key in enumerate(g.g):
            if key=='chair':continue
            p,f,c,materials=g.merged(key)
            if key in g.dynamic:
                p=g.dynamic[key][i]
            else:
                if isinstance(key,int):q,r=z['p'][i,key],z['r'][i,key]
                else:q,r=z[key+'_p'][i],z[key+'_r'][i]
                p=p@r.T+q
            if isinstance(key,int):
                role='Body' if (4<=key<=7 or 11<=key<32 or 35<=key<56) else 'Robe'
            elif key=="shoulders":role="Robe"
            elif key.startswith("handle"):role="Needle"
            else:role="Thread"
            a.add(role+str(j),p,f,c)
        a.save('stitch',z['names'],up(z['p'][i]))

def chair():
    from dress import outfit,contacts
    items,_=outfit("first","chair")
    assert not any(i or j for n,i,j in contacts(items))
    a=Parts()
    for j,key in enumerate(k for k in items if k.group=='seat'):
        a.add("Seat "+str(j),key.p,key.f,key.c)
    a.save("chair")

def pour(i):
    from program import Plan
    from render import init
    p=Plan('decant')
    init(p)
    lib=C.CDLL(str(ROOT/'work'/'meal.so'))
    ptr=lambda a:C.c_void_p(a.ctypes.data)
    a=Parts()
    with np.load('points/decant/meal.npz',allow_pickle=False) as z:
        keys=['pose','cue','places','objects']
        arrays=[np.ascontiguousarray(z[k] if k=='places' else z[k][i],'f')for k in keys]
        # Rotate the elbow around the fixed shoulder-to-wrist line.
        # The jug and every fingertip remain on the original tracks.
        for j,angle in enumerate((64.,-71.)):
            points=arrays[0][0]
            shoulder,wrist=points[7+j],points[16+25*j]
            elbow=points[66+j]
            axis=(shoulder-wrist)/np.linalg.norm(shoulder-wrist)
            pivot=wrist+axis*((elbow-wrist)@axis)
            delta=elbow-pivot
            turn=np.deg2rad(angle)
            points[66+j]=pivot+np.cos(turn)*delta+np.sin(turn)*np.cross(axis,delta)
        for group in range(4):
            sizes=np.zeros(2,'i')
            args=[group,C.byref(p.cast),*map(ptr,arrays),ptr(sizes)]
            lib.meshes(*args,None,None)
            v=np.empty((sizes[0],7),'f')
            f=np.empty((sizes[1],4),'i')
            lib.meshes(*args,ptr(v),ptr(f))
            if group==0:
                masks={'Body':np.isin(f[:,3],[14,15,24])}
                masks["Robe"]=~masks["Body"]
            elif group==3:masks={'Dining table':(v[f[:,0],6]==501)}
            else:masks={['','Cup','Jug'][group]:np.ones(len(f),bool)}
            for label,mask in masks.items():
                assert mask.any(),label
                a.add(label,v[:,:3],f[mask,:3],v[:,3:6],False)
        names=[]
        points=[]
        for label,pos in zip(z['joint_names'],arrays[0][0]):
            if label.endswith(('R','L')):
                side='right_' if label[-1]=='R' else 'left_'
                digit=label[:-1].replace('little','pinky')
                if digit.startswith(('outward','rear','up','palm')):continue
                if digit[-1].isdigit():digit=digit[:-1]+'_'+str(int(digit[-1])+1)
                label=side+digit
            elif label=='chest_axis':continue
            names.append(str(label))
            points.append(pos)
        a.save("pour",names,np.asarray(points))
    lines=list(csv.DictReader(open('points/decant/liquid.csv')))
    line=next(q for q in lines if int(q['frame'])==i)
    np.save(out/'water.npy',np.array([[float(line[k+'_'+r])for r in 'xyz']for k in ('source','target')]))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    jobs=dict(knead=lambda:knead(18),stitch=lambda:stitch(68),child=child,chair=chair,pour=lambda:pour(80))
    parser.add_argument('job',choices=jobs)
    out.mkdir(parents=True,exist_ok=True)
    jobs[parser.parse_args().job]()
