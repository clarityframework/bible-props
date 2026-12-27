"""Write one camera and light preset to a portable GLB. Python stdlib only."""
import argparse
import json
import math
from pathlib import Path
import struct
from views import HOURS, SHOTS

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

def export(shot):
    place,eye,target,lens,hour=SHOTS[shot]
    direction,key,fill,sky,oil,_,_,exposure=HOURS[hour]
    data=(ROOT/'models'/(place+'.glb')).read_bytes()
    n=struct.unpack_from('<I',data,12)[0]
    doc=json.loads(data[20:20+n])
    scene=doc['scenes'][doc['scene']]
    tail=bytearray(data[20+n:])
    ext='KHR_lights_punctual'
    lights=doc['extensions'][ext]['lights']
    for i,lamp in enumerate(lights):
        lamp['intensity']*=oil*math.pi/2
        if shot=='l1' and i+1<len(lights):
            lamp['intensity']=0
    for mat in doc['materials']:
        if mat['name']=='WickLight':
            mat['extensions']['KHR_materials_emissive_strength']['emissiveStrength']=12*oil
    if shot=='l1':
        # Retain only the burning wick closest to the selected oil light.
        anchor=next(x['translation'] for x in doc['nodes'] if x['name']=='Point_%03d'%(len(lights)-1))
        for mesh in doc['meshes']:
            for p in list(mesh['primitives']):
                if doc['materials'][p['material']]['name']!='WickLight':continue
                v=doc['accessors'][p['attributes']['POSITION']]
                f=doc['accessors'][p['indices']]
                pos=doc['bufferViews'][v['bufferView']]['byteOffset']+8
                base=doc['bufferViews'][f['bufferView']]['byteOffset']+8
                fmt='H' if f['componentType']==5123 else 'I'
                tri=struct.unpack_from('<'+str(f['count'])+fmt,tail,base)
                keep=[]
                for j in range(0,len(tri),3):
                    pt=struct.unpack_from('<3f',tail,pos+12*tri[j])
                    if math.dist(pt,anchor)<.15:
                        keep.extend(tri[j:j+3])
                if keep:
                    f['count']=len(keep)
                    struct.pack_into('<'+str(len(keep))+fmt,tail,base,*keep)
                else:
                    mesh['primitives'].remove(p)
    scene['extras']={'preset':shot,'ambientLinearRGB':fill,'skyLinearRGB':sky,'exposureScale':exposure}
    def node(name,**fields):
        scene['nodes'].append(len(doc['nodes']))
        doc['nodes'].append(dict(name=name,**fields))
    doc['cameras']=[dict(name=shot,type='perspective',perspective=dict(aspectRatio=16/9,
                      yfov=2*math.atan(36*9/32/lens),znear=.015,zfar=125))]
    node('Camera_'+shot,camera=0,matrix=matrix(eye,[a-b for a,b in zip(target,eye)]))
    def light(name,color,energy,**pose):
        k=max(color)
        if k*energy<=0:
            return
        index=len(lights)
        lights.append(dict(name=name,type='directional' if 'matrix' in pose else 'point',
                           color=[c/k for c in color],intensity=k*energy*math.pi))
        node(name,extensions={ext:{'light':index}},**pose)
    light('Key',key,1,matrix=matrix([0,0,10],[-v for v in direction]))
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
