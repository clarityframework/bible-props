"""Dimension, file and animation checks on real exported data."""
import json
import subprocess
from render import Stage,ptr,ct,ROOT,V,np,time,reference

t0=time.perf_counter()
stage=Stage()
nodes=stage.nodes
stage.load('bed')
for name in ['Bedroom','Hall','Kitchen','Outside']:
    n=(ROOT/(name+'.glb')).stat().st_size
    assert n<=45_000_000
    print(name,n)
for m in nodes.values():
    for v,f in m.values():
        assert np.isfinite(v).all() and f.min()>=0 and f.max()<len(v)
        assert np.allclose(np.linalg.norm(v[:,3:6],axis=1),1,atol=.0001)
        assert np.allclose(np.linalg.norm(v[:,6:9],axis=1),1,atol=.0001)
assert len(stage.textures)==14
print('nodes, vertices, triangles, maps',len(nodes),len(stage.v),len(stage.f),len(stage.textures))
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

def verify_anchors():
    anchors=json.loads((ROOT/'places.json').read_text())
    for item in anchors:
        name=item['part']
        x,y,z=item['point_m']
        actual=point_height(name,x,y)
        print(name,'height',round(actual,5))
        assert abs(z-actual)<.014,(name,z,actual)
        h=1.7 if item['kind']=='stand' else .915
        assert clear((x,y,z+.014),(0,0,1),h-.014),(name,'obstruction')
verify_anchors()
assert abs(reference()[0][:,2].max()-1.70)<.0001
assert .53<point_height('Sheet',-2.96,.852)<.59
assert .877<point_height('Counter',3.497,1.794)<.937
assert .894<point_height('Sink',2.581,1.739)<.934
assert not clear((.05,-2.213,.792),(0,-1,0),1.307)
stage.load('door')
for x in (-.207,.085,.388):
    assert clear((x,-2.655,.035),(0,0,1),2.041)
    for z in [.08,.59,1.017,1.697,2.02]:
        assert clear((x,-2.182,z),(0,-1,0),1.133)
print('door, 1.70m reference, mattress, sink pass')
stage.load('bed')
a=np.array(stage.render('bed_night',320,3,5))
b=np.array(stage.render('bed_night',320,3,5))
assert np.array_equal(a,b)
print('steady light, pixel difference 0')
movie=ROOT/'out/leaves.mp4'
meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(movie)]))['streams']
assert len(meta)==1
m=meta[0]
assert m['codec_name']=='h264' and m['width']==1280 and m['height']==720
assert float(m['duration'])==4 and m['avg_frame_rate']=='24/1' and m['nb_frames']=='96'
# Decode the encoded luma values, including the seam between frames 96 and 1.
stream=subprocess.check_output(['ffmpeg','-loglevel','error','-threads','2','-i',str(movie),
                                  '-f','rawvideo','-pix_fmt','gray','-'])
x=np.frombuffer(stream,dtype='u1').reshape(96,720,1280)[:,::4,::4].astype('f')
avg=x.mean((1,2))
step=np.abs(np.roll(x,-1,axis=0)-x).mean((1,2))
print('movie, min/max brightness',avg.min(),avg.max(),'step',step.min(),step.max())
assert avg.max()/avg.min()<1.06 and step.min()>.001
for name,area in [('bed',x[:,47:108,112:182]),('floor',x[:,150:175,29:92])]:
    span=np.ptp(area,axis=0)
    print(name,'percent varying > 8 levels',round(100*float((span>8).mean()),2))
    assert (span>8).mean()>.025
print('seconds',round(time.perf_counter()-t0,2))
