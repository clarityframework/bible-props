"""Geometry, placement, light and reproducibility checks on the exported file."""
import time
from collections import Counter
from itertools import product
from math import degrees, asin
from render import Stage, models, ptr, ct, ROOT, V, np, json, HOURS, VIEWS, HIDE

start=time.perf_counter()
stage=Stage()
nodes=stage.nodes
stage.load('court')
size=(ROOT/'House.glb').stat().st_size
print('bytes',size,'nodes',len(nodes),'triangles',len(stage.f),'vertices',len(stage.v))
assert size<=45_000_000 and HIDE<=nodes.keys()
assert len(stage.textures)==17
for part,mats in nodes.items():
    for key,(v,f) in mats.items():
        assert np.isfinite(v).all() and f.min()>=0 and f.max()<len(v)
        assert np.allclose(np.linalg.norm(v[:,3:6],axis=1),1,atol=.0001)
        assert np.allclose(np.linalg.norm(v[:,6:9],axis=1),1,atol=.0001)
        assert np.all((v[:,12:]>=0)&(v[:,12:]<=1))
print('buffers finite, unit normals and tangents, 17 embedded maps match files')

def point_height(name,x,y):
    # Vertical ray through all top triangles of one part, including worn caps.
    best=-np.inf
    for v,f in nodes[name].values():
        tri=v[f,:3]
        u=tri[:,:,0]
        w=tri[:,:,1]
        keep=(u.min(1)<=x)&(x<=u.max(1))&(w.min(1)<=y)&(y<=w.max(1))
        if not keep.any():
            continue
        a,b,c=tri[keep].astype(float).transpose(1,0,2)
        u,w=b-a,c-a
        du,dw=x-a[:,0],y-a[:,1]
        denom=u[:,0]*w[:,1]-u[:,1]*w[:,0]
        with np.errstate(divide='ignore',invalid='ignore'):
            r=(du*w[:,1]-dw*w[:,0])/denom
            s=(dw*u[:,0]-du*u[:,1])/denom
        hit=(r>=-1.e-6)&(s>=-1.e-6)&(r+s<=1.000001)
        if hit.any():
            z=a[hit,2]+u[hit,2]*r[hit]+w[hit,2]*s[hit]
            best=max(best,z.max())
    return best

def clear(xyz,direction,length=65):
    p,d=np.float32(xyz),np.float32(direction)
    return bool(stage.lib.visible(ptr(p),ptr(d),ct.c_float(length)))

p=nodes['Court']['Paving'][0][:,:3]
dimensions=np.ptp(p,axis=0)[:2]
print('court m',dimensions)
assert np.allclose(dimensions,[9,7],atol=.035)
anchors=json.loads((ROOT/'places.json').read_text())
print('anchors',len(anchors),Counter(a['kind'] for a in anchors))
seats=[a for a in anchors if a['node'].startswith('Seat_')]
assert [sum(a['node'].startswith('Seat_'+str(j)+'_') for a in seats) for j in (1,2,3)]==[8,12,16]
errors=[]
for a in anchors:
    x,y,z=a['point_m']
    name=a['node']
    assert abs(np.linalg.norm(a['forward'])-1)<1.e-5
    surface=point_height(name,x,y)
    if name=='Cut_Gate' and a['kind']=='standing':
        surface=point_height('Threshold',x,y)
    errors.append(abs(surface-z))
    assert abs(surface-z)<.014,(name,surface,z)
    height=1.70 if a['kind']=='standing' else .91
    assert clear((x,y,surface+.009),(0,0,1),height-.009),(name,x,y,'blocked')
print('max anchor error mm',round(max(errors)*1000,2),'vertical headroom clear')
centers=[]
dips=[]
for i in range(17):
    k='Tread_%02d'%(i+1)
    y=-2.43+.29*i
    centers.append(point_height(k,3.58,y+.146))
    z=[point_height(k,x,y+.032) for x in [2.85,3.514,4.31]]
    dips.append((z[0]+z[2])*.5-z[1])
rise=np.diff(centers)
print('first step, successive min/max m',round(centers[0],5),np.round([rise.min(),rise.max()],5))
print('wear min/max mm',np.round([min(dips)*1000,max(dips)*1000],2))
assert min(dips)>.012 and .16<=centers[0]<=.22 and np.all((rise>=.16)&(rise<=.22))
for y in np.arange(-5.51,-3.3,.092):
    for x in [-2.47,-2.11,-1.75]:
        assert clear((x,y,.02),(0,0,1),1.96)
for y in np.arange(3.12,4.11,.05):
    for x in [3.09,3.44,3.79]:
        assert clear((x,y,3.08),(0,0,1),2.16)
print('gate and upper door clear for a 1.70 m proxy')
scale=models('scale')['Wool'][0]
assert np.isclose(scale[:,2].max()-3.06,1.70,atol=.001)
floor=list(product(np.arange(-4.25,4.4,.25),np.arange(-3.25,3.4,.25)))
hearth=list(product(np.arange(-1.23,-.6,.10),np.arange(-.76,-.14,.1)))
for h,elevation in [('night',40),('0630',10),('0800',28)]:
    d=HOURS[h][0]
    assert np.isclose(degrees(asin(d[2])),elevation)
    n=sum(clear((x,y,.038),d) for x,y in floor)
    m=sum(clear((x,y,.25),d) for x,y in hearth)
    print(h,'floor',n,'/',len(floor),'above coals',m,'/',len(hearth))
    if h=='0630':
        assert n==0 and m==0
    elif h=='0800':
        assert clear((-.93,-.46,.25),d) and m>len(hearth)/2
    else:
        assert n>0
assert HOURS['grey'][1]==(0,0,0)
assert {o['part'] for o in json.loads((ROOT/'lamps.json').read_text())}<=nodes.keys()
images=[np.asarray(stage.render('stone_'+h,320,2,4)) for h in HOURS]
again=np.asarray(stage.render('stone_night',320,2,4))
assert np.array_equal(images[0],again)
assert all(not np.array_equal(a,b) for a,b in zip(images,images[1:]))
print('stone camera',VIEWS['stone'],'4 distinct times, repeated night difference 0')
print('check seconds',round(time.perf_counter()-start,2))
