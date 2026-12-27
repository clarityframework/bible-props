"""Read the five exported meshes, trace placement probes, and test pivots."""
import ast,csv,json,struct
from pathlib import Path
import numpy as np
import places
from build import PARTS,card
from view import trace
from mesh import X,Y,Z,rx,rz,V,unit

def read(k):
    b=Path('assets',k+'.glb').read_bytes()
    assert b[:4]==b'glTF' and len(b)<=30000000
    L=struct.unpack_from('<I',b,12)[0]
    d=json.loads(b[20:20+L])
    def xyz(p):return V(p)[...,[0,2,1]]*[1,-1,1]
    def values(i):
        a=d['accessors'][i];view=d['bufferViews'][a['bufferView']]
        v=np.frombuffer(b,dtype={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']],
           count=a['count']*(3 if a['type']=='VEC3' else 1),offset=28+L+view['byteOffset'])
        return v.reshape(-1,3)
    nodes={};points=[];tris=[];index=0
    def visit(i,base):
        nonlocal index
        n=d['nodes'][i]
        assert 'rotation' not in n and 'scale' not in n
        o=base+xyz(n['translation'])
        local=[]
        if 'mesh' in n:
            for pr in d['meshes'][n['mesh']]['primitives']:
                p=xyz(values(pr['attributes']['POSITION']))+o
                points.append(p);local.append(p)
                tris.append(values(pr['indices']).astype('i')+index)
                index+=len(p)
        nodes[n['name']]=(o,np.vstack(local) if local else None,[d['nodes'][j]['name'] for j in n.get('children',[])])
        for j in n.get('children',[]):visit(j,o)
    for i in d['scenes'][0]['nodes']:visit(i,np.zeros(3))
    assert len(nodes)==len(d['nodes'])
    v=np.zeros((index,8),'f')
    v[:,:3]=np.vstack(points)
    return (v,np.vstack(tris),None),nodes

def pivots(k,nodes,s):
    for m,o in s.pivots.items():
        centre,points,children=nodes[m]
        assert np.allclose(centre,o)
        if m.startswith('Lamp-'):
            j=m.split('-')[1]
            assert set(children)=={'wick-'+j,'flame-'+j}
            assert np.allclose(nodes['wick-'+j][0],s.lights[int(j)-1])
            assert np.linalg.norm(nodes['flame-'+j][1].mean(0)-s.lights[int(j)-1])<.012
        if m=='Wheel':
            assert np.allclose(np.ptp(points,axis=0),[.3,1.5,1.5])
            assert np.hypot(.65,.315)<.727
            assert np.linalg.norm(centre-places.STONE)<1.e-6
            moved=(points-o)@rx(1.36/.75).T+centre-1.36*Y
            assert np.isclose(moved[:,1].mean(),-1.36,atol=.006)
            assert np.isclose(moved[:,2].min(),-.10,atol=.002)
        if m=='barred':
            moved=(points-o)@rz(-.67).T+centre
            assert np.max(abs(moved-points))>.73 and np.isclose(centre[0],-.615)
        if m=='bolt':assert np.isclose(np.ptp(points[:,0]),1.744,atol=.008)
        if m=='Seal':assert centre[0]>.30 and max(points[:,0])<.34
        yield k,m,'pivot',*np.round(centre,6)

def mannequin(x,y,z,a,slope):
    # Static 1.70 m proxy with two separate feet, shins, hips, shoulders and crown.
    feet=V([[i,t*.096+j,0] for t in (-1,1) for i in [-.106,0,.106] for j in [-.038,.038]])
    p=feet@rz(np.deg2rad(a)).T
    p[:,2]=p[:,1]*slope
    body=V([[0,-.102,.44],[0,.102,.44],[0,0,.926],[0,-.197,1.393],[0,.197,1.393],[0,0,1.7]])
    return np.vstack([p,body@rz(np.deg2rad(a)).T])+[x,y,z]

def verify(k,rows,parts):
    doc=json.loads(Path(k+'.part.json').read_text())
    c=ast.parse(doc['call'],mode='eval').body
    assert doc['module']=='places.py' and isinstance(c,ast.Call) and isinstance(c.func,ast.Name)
    assert c.func.id==k and k in PARTS and not c.args
    s=getattr(places,k)(**{a.arg:ast.literal_eval(a.value) for a in c.keywords})
    assert doc==json.loads(json.dumps(card(k,s)))
    geo,nodes=read(k)
    assert np.allclose(np.ptp(geo[0][:,:3],axis=0),doc['size_m'],atol=.001)
    parts.extend(pivots(k,nodes,s))
    for field in ('stand','seat'):
        for i,r in enumerate(doc[field]):
            x,y,*values=r
            z=places.ground(k,x,y) if field=='stand' else values[0]
            if field=='stand':assert abs(z-s.levels[i])<.001
            m=mannequin(x,y,z,values[-1],.104 if k=='lane' else 0)
            assert abs(m[-1,2]-z-1.7)<1.e-5
            segments=[(p+.084*Z,p-.084*Z) for p in m[:12]]
            segments.extend((p+.014*Z,p+1.7*Z) for p in m[:12])
            segments.extend([(m[12],m[13]),(m[15],m[16]),(m[14],m[17])])
            out=trace(geo,segments)
            err=max(abs(out[:12,0]-.084))
            assert err<=.01 and max(out[12:,1])<0,(k,i,field,err,out[12:,1].max())
            rows.append([k,field,i,'sole_error_mm',round(1000*float(err),5)])
    for v in doc['views']:
        eye=V(v['eye']);d=unit(V(v['look'])-eye)
        right=unit(np.cross(d,Z));up=np.cross(right,d)
        minimum=min(.235,.36*np.linalg.norm(eye-v['look']))
        lines=[(eye,eye+2600*unit(d+(x*right+y*.5625*up)*18/v['lens'])) for x in [-1,0,1] for y in [-1,0,1]]
        dist=trace(geo,lines)[:,0]
        assert min(dist)>minimum and dist[4]>=np.linalg.norm(eye-v['look'])*.411,(k,v['says'],dist)
        rows.append([k,'view',v['says'],'centre_m',round(float(dist[4]),5)])
    print(k,len(geo[1]),len(s.stand)+len(s.seat),len(doc['views']),flush=True)

if __name__=='__main__':
    rows=[];parts=[]
    for k in PARTS:verify(k,rows,parts)
    for f,head,data in [('tests','place check target metric value',rows),('origins','place node type x y z',parts)]:
        with open(f+'.csv','w',encoding='utf-8',newline='') as fp:
            w=csv.writer(fp,lineterminator='\n');w.writerow(head.split());w.writerows(data)
