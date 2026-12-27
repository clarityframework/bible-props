"""Check measurements and triangle contacts directly on the exported files."""
import ast, csv, ctypes as C
from build import enter, lib, ptr
from layout import *
import layout
from assemble import Source, yaw

def cuts(parts):
    names = list(parts)
    T = np.ascontiguousarray(np.concatenate(list(parts.values())), "d")
    offsets = np.array([0] + list(np.cumsum([len(v) for v in parts.values()])), "i")
    n = len(parts)
    hits = np.zeros((n, n), "i")
    fn = lib.pairs
    fn.argtypes = [C.c_void_p, C.c_void_p, C.c_int, C.c_void_p]
    fn.restype = None
    fn(T.ctypes.data, offsets.ctypes.data, n, hits.ctypes.data)
    return [(names[i], names[j]) for i, j in zip(*np.nonzero(hits))]

def rays(p,d):
    p=np.ascontiguousarray(p,'f')
    d=np.ascontiguousarray(np.broadcast_to(d,p.shape),'f')
    out=np.empty(len(p),'f')
    lib.distances(len(p),ptr(p),ptr(d),ptr(out))
    return out

def check(key):
    d=json.loads((ROOT/(key+'.part.json')).read_text())
    call=ast.parse(d["call"],mode="eval").body
    assert d["module"]=="layout.py" and call.func.id=="make"
    filename=make(*map(ast.literal_eval,call.args))
    assert filename.name==key+'.glb' and filename.stat().st_size<30000000
    spec=enter(key)
    raw=Source(filename)
    assert spec['stand']==d['stand'] and len(spec['items'])==sum('mesh'in n for n in raw.d['nodes'])
    feet=[]
    people={}
    objects=[]
    spans=[]
    for row in spec['items']:
        n=next(n for n in raw.d['nodes'] if n['name']==row['name'])
        v,f=raw.mesh(n['mesh'])
        p=(v[:,:3]*row['scale'])@yaw(np.deg2rad(row['yaw_deg']))+row['at']
        spans.append([p.min(0),p.max(0)])
        t=p[f]
        if row['name'].startswith(('Body ','Footwear ','Robe ')):
            group=tuple(row['at'])
            people.setdefault(group,[]).append(t)
            if row['name'].startswith('Footwear'):
                for mask in (v[:,0]>0,v[:,0]<0):
                    shoe=p[mask]
                    x,y,z=shoe[shoe[:,2].argmin()]
                    feet.append(abs(ground(key,x,y)-z))
        else:
            objects.append(t)
    assert len(people)==dict(cross=2,oasis=1,white=6)[key]
    count=len(people)
    pieces={str(i):np.vstack(p) for i,p in enumerate(people.values())}
    pieces['architecture']=np.vstack(objects)
    hits=cuts(pieces)
    assert not hits,hits
    size=np.ptp(np.vstack(spans),axis=0)
    assert np.allclose(size,d["size_m"],atol=.0001)
    g=getattr(layout,key+'_ground')
    assert d["ground"].startswith(g.__name__+"(")
    for x,y,a in d['stand']:
        z=g(x,y)
        figure=np.array([[u,v,0]for u in [-.08,.144]for v in [-.104,.104]]+[[0,0,0],[0,0,1.7]])
        q=figure@yaw(np.deg2rad(a))+[x,y,z]
        feet.extend(np.abs(rays(q[:4]+[0,0,.21],[0,0,-1])-.21).tolist())
        heights=rays(q[:-1]+[0,0,.01],[0,0,1])
        assert min(heights)>1.69,heights
    for cam in d['views']:
        eye=np.array(cam['eye'])
        assert all(cam[k]==spec['camera'][k] for k in ('eye','look','lens'))
        depth=rays([eye],unit(cam['look']-eye))[0]
        assert .3<depth<4900, depth
    assert max(feet)<.01,feet
    return [key,len(spans),len(objects),count,count*(count+1)//2,len(hits),len(d['stand']),round(max(feet)*1000,5),round(float(depth),4)]

if __name__=='__main__':
    one=np.array([[[0,0,0],[2,0,0],[0,2,0]]],float)
    two=np.array([[[.3,.6,-1],[.3,.6,1],[.1,.1,0]]],float)
    assert cuts(dict(a=one,b=two))==[('a','b')]
    assert not cuts(dict(a=one,b=two+3))
    rows=[]
    for k in KEYS:
        rows.append(check(k))
        print(rows[-1],flush=True)
    with open('assembly.csv','w') as stream:
        w=csv.writer(stream,lineterminator="\n")
        w.writerow('place nodes objects people group_pairs intersections stands max_foot_error_mm view_m'.split())
        w.writerows(rows)
