"""Read GLB records, compare embedded maps, and reproject a 1.70 m scale figure."""
import sys,struct,json,math
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parent

def unpack(room):
    p=ROOT/room/(room.title()+'.glb')
    raw=p.read_bytes()
    magic,version,length,count,typ=struct.unpack('<4sIII4s',raw[:20])
    assert magic==b'glTF' and version==2 and len(raw)==length<60_000_000 and typ==b'JSON'
    doc=json.loads(raw[20:20+count])
    data=memoryview(raw)[28+count:]
    def buffer(i):
        v=doc['bufferViews'][i]
        a=v.get('byteOffset',0)
        return data[a:a+v['byteLength']]
    def decode(i):
        a=doc['accessors'][i]
        b=np.frombuffer(buffer(a['bufferView']),{5126:'<f4',5123:'<u2',5121:'u1'}[a['componentType']]).reshape(a['count'],-1)
        assert np.isfinite(b).all()
        return b
    for img in doc['images']:
        assert buffer(img['bufferView'])==(p.parent/'maps'/(img['name']+'.jpg')).read_bytes()
    objects={}
    for node in doc['nodes']:
        part=node['name']
        assert part not in objects
        verts=[];tris=[];base=0
        for item in doc['meshes'][node['mesh']]['primitives']:
            attr={k:decode(v) for k,v in item['attributes'].items()}
            xyz=attr['POSITION'][:,[0,2,1]].copy()
            xyz[:,1]*=-1
            f=decode(item['indices']).reshape(-1,3).astype('i')
            assert f.min()>=0 and f.max()<len(xyz)
            if 'normalTexture' in doc['materials'][item['material']]:
                assert 'TANGENT' in attr and 'TEXCOORD_0' in attr
                assert abs(np.linalg.norm(attr['NORMAL'],axis=1)-1).max()<.0001
            verts.append(xyz);tris.append(f+base);base+=len(xyz)
        objects[part]=(np.concatenate(verts),np.concatenate(tris))
    print(room,length,'bytes',len(doc['images']),'textures',len(objects),'meshes',sum(len(f) for p,f in objects.values()),'triangles')
    return objects

def camera(eye,target,lens):
    eye=np.array(eye)
    forward=np.array(target)-eye
    forward/=np.linalg.norm(forward)
    right=np.cross(forward,[0,0,1]);right/=np.linalg.norm(right)
    return eye,np.array([right,np.cross(right,forward),forward]),lens*1920/36
def scale(room,filename,target):
    from render import CELL
    if room=='cell':
        view=CELL['door']
        foot=(.924,.278,0)
    else:
        from hall_light import VIEWS
        view=VIEWS['entry']
        foot=(1.52,-2.51,0)
    origin,axes,lens=camera(*view)
    def project(x,z):
        v=np.array(foot)+x*axes[0]+[0,0,z]-origin
        a,b,d=axes@v
        assert d>.1
        return (round(960+lens*a/d),round(540-lens*b/d))
    half=[(.079,1.688),(.093,1.618),(.078,1.566),(.057,1.506),(.053,1.462),
          (.186,1.40),(.218,1.344),(.239,1.136),(.255,.948),(.271,.856),(.243,.776),
          (.215,.79),(.204,.907),(.187,1.025),(.155,1.186),(.129,1.079),(.158,.962),(.162,.817),
          (.126,.552),(.128,.364),(.105,.105),(.158,.031),(.155,0),(.045,0),(.047,.083),(.024,.46),(.006,.781)]
    pts=[(0,1.7)]+half+[(-x,z) for x,z in half[::-1]]
    image=Image.open(filename).convert('RGB')
    assert image.size==(1920,1080)
    draw=ImageDraw.Draw(image,'RGBA')
    draw.polygon([project(x,z) for x,z in pts],fill=(17,24,30,216),outline=(243,220,165,200),width=2)
    for a,b in [((.35,0),(.35,1.70)),((.31,0),(.389,0)),((.31,1.7),(.389,1.7))]:
        draw.line([project(*a),project(*b)],fill='#f9dfac',width=3)
    x,y=project(.379,1.55)
    # Seven-segment style measurement, drawn solely with line segments.
    for path in [[(0,1),(1,0),(1,4)],[(2,3.7),(2,4)],[(3,0),(5,0),(3.5,4)],
                 [(6,0),(8,0),(8,4),(6,4),(6,0)],[(10,4),(10,1),(11.4,1),(11.4,4)],
                 [(11.4,1),(12.8,1),(12.8,4)]]:
        pts=[(x+6*i,y+6*j) for i,j in path]
        draw.line(pts,fill='#181817',width=6)
        draw.line(pts,fill='#ffeac1',width=3)
    print('Projected height in px:',project(0,0)[1]-project(0,1.7)[1])
    image.save(target,quality=94,subsampling=0)
if __name__=='__main__':
    room=sys.argv[1]
    mesh=unpack(room)
    assert {'Wall','Floor','Ceiling','Window'}<=mesh.keys()
    if room=='cell':
        for k in ['Desk','Stool','Reed_pen','Clay_lamp','Book','Water_jug','Book_cupboard','Inkwell','Olive_leaves']:
            assert k in mesh
        assert abs(mesh['Stool'][0][:,2].max()-.44)<1.e-5
        assert abs(mesh['Desk'][0][:,2].max()-.757)<.001
        p=mesh['Reed_pen'][0]
        d=np.ptp(p@np.array([math.cos(.274),math.sin(.274),0]))
        print('Pen length',d,'diameter',np.ptp(p[:,2]))
        assert abs(d-.115)<.0001
    else:
        assert 'Gospel' in mesh and 'Imperial_seat' in mesh
        seats=json.loads((ROOT/'hall'/'seats.json').read_text())
        assert {s['node'] for s in seats}=={k for k in mesh if k.startswith('Seat_')}
        assert len(seats)==len({s['node'] for s in seats})==80
        centers=np.array([s['seat_center_m'] for s in seats])
        distance=np.linalg.norm(centers[None,:,:]-centers[:,None,:],axis=-1)
        spacing=distance[np.triu_indices(len(seats),1)].min()
        print('Minimum spacing between seat anchors (m):',round(spacing,5))
        assert spacing>.7
        for seat in seats:
            p=mesh[seat['node']][0]
            center=np.array(seat['seat_center_m'])
            facing=np.array(seat['forward'])
            yaw=seat['rotation_z_radians']
            assert np.allclose(facing,[math.sin(yaw),-math.cos(yaw),0],atol=2e-6)
            assert np.dot(facing,-center)/np.linalg.norm(center[:2])>.997
            rim=p[abs(p[:,2]-center[2])<1.e-5]
            assert len(rim)>2 and abs(p[:,2].min())<.01
            # Upholstery is offset 9 mm towards the front from the sitting anchor.
            assert np.linalg.norm((rim.max(0)+rim.min(0))/2-center)<.012
    if len(sys.argv)>2:scale(room,sys.argv[2],sys.argv[3])
