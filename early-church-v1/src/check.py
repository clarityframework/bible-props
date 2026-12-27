"""Check loaded GLBs and a moving, upright 1.70 m clearance profile."""
from render import Stage, ptr, ROOT, V, np, json, ct
from build import PLACES
import sys

def check(loc):
    meta=json.loads((ROOT/'models'/(loc+'.json')).read_text())
    size=(ROOT/'models'/(loc+'.glb')).stat().st_size
    assert 0<size<=45_000_000
    a=Stage(loc)
    a.lib.floorHeight.restype=ct.c_float
    for part,mats in a.nodes.items():
        for key,(v,f) in mats.items():
            assert np.isfinite(v).all() and f.min()>=0 and f.max()<len(v)
            assert np.allclose(np.linalg.norm(v[:,3:6],axis=1),1,atol=.0001)
            assert np.allclose(np.linalg.norm(v[:,6:9],axis=1),1,atol=.0001)
            assert np.all((v[:,12:]>=0)&(v[:,12:]<=1))
    up=np.float32([0,0,1])
    count=0
    # Rings of points within feet, forearms, shoulders and head, swept every 45 mm.
    offsets=[(0,0,.022,1.7)]
    for w,d,lo,hi in [(.116,.094,.026,1.669),(.172,.134,.237,1.476),(.26,.139,.781,1.442),(.096,.115,1.39,1.701)]:
        for t in np.arange(16)*np.pi/8:
            offsets.append((w*np.cos(t),d*np.sin(t),lo,hi))
    for i,route in enumerate(meta['routes']):
        prev=None
        for p,q in zip(route,route[1:]):
            line=V(q)-p
            x,y=line[:2]/np.linalg.norm(line[:2])
            for u in np.linspace(0,1,int(np.ceil(np.linalg.norm(line)/.045))+1):
                px,py,z=p+line*u
                point=np.float32([px,py,z+.269])
                floor=a.lib.floorHeight(ptr(point))
                assert abs(floor-z)<.246,(loc,i,point,'floor',floor)
                if prev is not None:
                    assert abs(floor-prev)<.224,(loc,i,point,prev,floor)
                prev=floor
                count+=1
                for w,d,b,h in offsets:
                    xx,yy=px-y*w+x*d,py+x*w+y*d
                    if b<.03 and w!=0:
                        # A foot that straddles a riser bends up onto the higher tread.
                        here=np.float32([xx,yy,floor+.224])
                        z1=a.lib.floorHeight(ptr(here))
                        assert abs(z1-floor)<.224,(loc,i,here,z1,floor)
                        b+=max(0,z1-floor)
                    base=np.float32([xx,yy,floor+b])
                    assert a.lib.visible(ptr(base),ptr(up),ct.c_float(h-b)),(loc,i,base,h,'body')
    print(loc,size,'bytes',len(a.nodes),'meshes',len(a.f),'triangles',len(meta['routes']),'paths',count,'stations')
if __name__=='__main__':
    fails=[]
    for x in sys.argv[1:] or PLACES:
        try:check(x)
        except AssertionError as e:
            fails.append((x,str(e)))
    assert not fails, fails
