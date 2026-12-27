"""Minimal indexed glTF 2.0 with linear vertex colours, a survey camera and sun."""
import json,struct
from pathlib import Path
import numpy as np
from render import unit,sun
V=np.asarray
def convert(x):
    return V(x)[...,[0,2,1]]*V([1.,1.,-1.])
def matrix(origin,direction):
    m=np.eye(4)
    forward=unit(direction)
    right=unit(np.cross(forward,[0.,0.,1.]))
    up=np.cross(right,forward)
    m[:3,:3]=convert([right,up,-forward]).T
    m[:3,3]=convert(origin)
    return m.T.ravel().tolist()
def write(w,path):
    gltf={'asset':{'version':'2.0','generator':'terrain.py'},'scene':0,'scenes':[{'nodes':[]}],
          'nodes':[],'meshes':[],'accessors':[],'bufferViews':[],'materials':[]}
    data=bytearray()
    def node(d):
        gltf['scenes'][0]['nodes'].append(len(gltf['nodes']))
        gltf['nodes'].append(d)
    def accessor(a,kind,target,typ,bounds=False):
        while len(data)%4:data.append(0)
        view={'buffer':0,'byteOffset':len(data),'byteLength':a.nbytes,'target':target}
        data.extend(a.tobytes())
        acc={'bufferView':len(gltf['bufferViews']),'componentType':kind,'type':typ,'count':len(a)}
        if bounds:
            acc['min']=a.min(axis=0).tolist()
            acc['max']=a.max(axis=0).tolist()
        if kind==5123 and typ=='VEC4':acc['normalized']=True
        gltf['bufferViews'].append(view)
        gltf['accessors'].append(acc)
        return len(gltf['accessors'])-1
    for label,v,f in w.parts:
        pos=accessor(np.asarray(convert(v[:,:3]),dtype='<f4'),5126,34962,'VEC3',True)
        normal=accessor(np.asarray(convert(v[:,3:6]),dtype='<f4'),5126,34962,'VEC3')
        colour=np.c_[np.clip(v[:,6:9],0,1),np.ones(len(v))]
        rgb=accessor(np.uint16(np.rint(colour*65535)).astype('<u2'),5123,34962,'VEC4')
        index=accessor(np.asarray(f.ravel(),dtype='<u4'),5125,34963,'SCALAR')
        attr={'POSITION':pos,'NORMAL':normal,'COLOR_0':rgb}
        mesh={'name':label,'primitives':[{'attributes':attr,'indices':index,'material':len(gltf['materials'])}]}
        gltf['materials'].append({'name':label,'doubleSided':True,
           'pbrMetallicRoughness':{'roughnessFactor':.28 if label=='Water' else .937,'metallicFactor':0.}})
        node({'name':label,'mesh':len(gltf['meshes'])})
        gltf['meshes'].append(mesh)
    for label,p in [('Stand',w.stage),('Well',w.well),('Trailhead',w.road[0])]:
        node({'name':label,'translation':convert(p).tolist()})
    gltf['cameras']=[{'name':'Survey','type':'perspective','perspective':{'aspectRatio':16/9,
                      'yfov':float(2*np.arctan(1.466*9/32)),'znear':.1,'zfar':48000.}}]
    node({'name':'Survey','camera':0,'matrix':matrix(w.eye,w.focus-w.eye)})
    direction,key,low=sun(w.hour)
    ext='KHR_lights_punctual'
    gltf['extensionsUsed']=[ext]
    gltf['extensions']={ext:{'lights':[{'name':'Sun','type':'directional',
             'color':(key/key.max()).tolist(),'intensity':float(16000*key.max())}]}}
    node({'name':'Sun','extensions':{ext:{'light':0}},'matrix':matrix(direction*2500,-direction)})
    gltf['extras']={'type':w.name,'km':w.km,'seed':w.seed,'hour':w.hour,'season':w.season,
                    'coordinates':path.with_suffix('.json').name}
    gltf['buffers']=[{'byteLength':len(data)}]
    while len(data)%4:data.append(0)
    body=json.dumps(gltf,separators=(',',':'),allow_nan=False).encode('utf8')
    body+=b' '*((-len(body))%4)
    size=28+len(body)+len(data)
    if size>30_000_000:raise ValueError(f'GLB exceeds 30 MB: {size}')
    with path.open('wb') as fp:
        fp.write(struct.pack('<4sIII4s',b'glTF',2,size,len(body),b'JSON'))
        fp.write(body)
        fp.write(struct.pack('<I4s',len(data),b'BIN\0'))
        fp.write(data)
