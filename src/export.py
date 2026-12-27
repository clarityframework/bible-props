"""Write one camera, cut and light preset to a portable GLB. Python stdlib only."""
import argparse
import json
import math
from pathlib import Path
import struct
from views import HIDE, HOURS, VIEWS

ROOT=Path(__file__).resolve().parent.parent

def gltf(v):
    x,y,z=v
    return [x,z,-y]

def unit(v):
    length=math.hypot(*v)
    return [x/length for x in v]

def cross(a,b):
    return [a[i-2]*b[i-1]-a[i-1]*b[i-2] for i in range(3)]

def matrix(origin,forward):
    # glTF camera and directional light both look down the local -Z axis.
    f=unit(forward)
    r=unit(cross(f,[0,0,1]))
    u=cross(r,f)
    return [*gltf(r),0,*gltf(u),0,*gltf([-t for t in f]),0,*gltf(origin),1]

def compact(doc,source):
    """Keep only referenced mesh data, including in importers that load every node."""
    def keep(key,refs):
        refs=list(refs)
        indexes=sorted({obj[k] for obj,k in refs})
        remap={v:i for i,v in enumerate(indexes)}
        doc[key]=[doc[key][i] for i in indexes]
        for obj,k in refs:
            obj[k]=remap[obj[k]]
    ids=doc['scenes'][0]['nodes']
    keep('nodes',((ids,i) for i in range(len(ids))))
    keep('meshes',((node,'mesh') for node in doc['nodes'] if 'mesh' in node))
    primitives=[p for m in doc['meshes'] for p in m['primitives']]
    keep('materials',((p,'material') for p in primitives))
    refs=[]
    for m in doc['materials']:
        for obj in (m,m['pbrMetallicRoughness']):
            refs.extend((t,'index') for key,t in obj.items() if key.endswith('Texture'))
    keep('textures',refs)
    keep('images',((t,'source') for t in doc['textures']))
    refs=[(p,'indices') for p in primitives]
    for p in primitives:
        attrs=p['attributes']
        refs.extend((attrs,k) for k in attrs)
    keep('accessors',refs)
    keep('bufferViews',((o,'bufferView') for o in doc['accessors']+doc['images']))
    dest=bytearray()
    for view in doc['bufferViews']:
        offset=view['byteOffset']
        view['byteOffset']=len(dest)
        dest.extend(source[offset:offset+view['byteLength']])
        dest.extend(b'\0'*(-len(dest)%4))
    doc['buffers'][0]['byteLength']=len(dest)
    return struct.pack('<I4s',len(dest),b'BIN\0')+dest

def export(shot):
    view,hour=shot.split('_')
    eye,target,lens=VIEWS[view]
    direction,key,fill,sky,oil,heat,glow,exposure=HOURS[hour]
    data=(ROOT/'House.glb').read_bytes()
    n=struct.unpack_from('<I',data,12)[0]
    doc=json.loads(data[20:20+n])
    scene=doc['scenes'][doc['scene']]
    meshes=doc['meshes']
    idx={m['name']:i for i,m in enumerate(doc['materials'])}
    if hour!='night':
        for mesh in meshes:
            ps=mesh['primitives']
            if mesh['name']=='Coals':
                for primitive in ps:
                    if primitive['material']==idx['Ember']:
                        primitive['material']=idx['Ash']
            if not oil:
                ps[:]=[p for p in ps if p['material']!=idx['WickLight']]
        factor=doc['materials'][idx['WickLight']]['extensions']['KHR_materials_emissive_strength']
        factor['emissiveStrength']=12*oil/HOURS['night'][4]
    if view=='section':
        scene['nodes']=[i for i in scene['nodes'] if doc['nodes'][i]['name'] not in HIDE]
    scene['extras']={'preset':shot,'ambientLinearRGB':fill,'skyLinearRGB':sky,'exposureScale':exposure}
    def node(name,**fields):
        scene['nodes'].append(len(doc['nodes']))
        doc['nodes'].append(dict(name=name,**fields))
    doc['cameras']=[dict(name=view,type='perspective',perspective=dict(aspectRatio=16/9,
                      yfov=2*math.atan(36*9/32/lens),znear=.015,zfar=125))]
    node('Camera_'+shot,camera=0,matrix=matrix(eye,[a-b for a,b in zip(target,eye)]))
    ext='KHR_lights_punctual'
    lights=[]
    doc['extensionsUsed'].append(ext)
    doc['extensions']={ext:{'lights':lights}}
    def light(name,color,energy,**pose):
        k=max(color)
        if k*energy<=0:
            return
        index=len(lights)
        lights.append(dict(name=name,type='directional' if 'matrix' in pose else 'point',
                           color=[c/k for c in color],intensity=k*energy*math.pi))
        node(name,extensions={ext:{'light':index}},**pose)
    light('Key',key,1,matrix=matrix([0,0,10],[-v for v in direction]))
    for item in json.loads((ROOT/'lamps.json').read_text()):
        light(item['part']+'_Point',[1,.41,.117],oil*item['power'],translation=gltf(item['xyz']))
    for i,(x,y) in enumerate([(-.151,-.12),(-.151,.12),(.151,-.12),(.151,.12)]):
        light('EmberLight_'+str(i),[1,.216,.049],heat/4,translation=gltf([-.93+x,-.46+y,.251]))
    tail=compact(doc,memoryview(data)[28+n:])
    raw=json.dumps(doc,separators=(',',':'),allow_nan=False).encode()
    raw+=b' '*(-len(raw)%4)
    total=20+len(raw)+len(tail)
    assert total<45_000_000
    dest=ROOT/'out'/(shot+'.glb')
    dest.parent.mkdir(exist_ok=True)
    dest.write_bytes(struct.pack('<4sIII4s',b'glTF',2,total,len(raw),b'JSON')+raw+tail)
    print(dest.name,total,'bytes',len(lights),'lights')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('shots',nargs='+')
    for shot in parser.parse_args().shots:
        export(shot)
