"""Portable glTF 2.0 with metre units, eight movable parts and embedded PBR maps.

Sample the detailed relief onto a lighter grid. Encode the omitted slopes in
tangent space, without any lighting in the maps. The Cycles source stays dense.
Run with the same Python and bpy as render.py. Pillow writes the external maps.
"""
import json
import struct
from pathlib import Path
import sys
import io
import time
from collections import defaultdict
import numpy as np
from scipy.ndimage import map_coordinates, gaussian_filter
from PIL import Image, ImageFile
import bpy

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import render
from studio import groups, grids

PARTS = {'Wall':'Wall','Stone gate':'Gate_Frame','East door':'Door_L',
         'West door':'Door_R','Inner lane':'City_and_Steps','Ground':'Ground',
         'Stones':'Stones','Wayside':'Trees_and_Grass'}
MAPS = {'Bonded curtain':'Curtain', 'Flanking wall':'Right', 'Flanking wall.001':'Left',
        'Arch ring':'Arch', 'Gate pier':'Pier_L','Gate pier.001':'Pier_R',
        'Dirt road':'Road','Barrel vault':'Vault',
        'Passage':'Reveal_L','Passage.001':'Reveal_R'}


def unit(a):
    return a / np.maximum(1.e-10,np.linalg.norm(a,axis=-1,keepdims=True))


def as_gltf(p):
    return np.stack((p[...,0],p[...,2],-p[...,1]),axis=-1)


def srgb(q):
    x = np.clip(q,0,1)
    return np.where(x<.0031308,12.92*x,1.055*x**(1/2.4)-.055)


def pixels(x):
    return (np.clip(x,0,1)*255+.5).astype('u1')


def geometry(ob,graph,local):
    obj = ob.evaluated_get(graph)
    me = obj.data
    p = np.empty(3*len(me.vertices),'f')
    me.vertices.foreach_get("co",p)
    transform = np.asarray(local @ obj.matrix_world,'f')
    p = p.reshape(-1,3)@transform[:3,:3].T+transform[:3,3]
    assert np.isfinite(p).all()
    prop = me.color_attributes.get("Mineral")
    rgb = None
    if prop:
        rgb = np.empty(len(p)*4,'f')
        prop.data.foreach_get("color",rgb)
        rgb = rgb.reshape(-1,4)[:,:3]
    return p,me,rgb


def grid_normals(p,flip):
    forward = np.gradient(p,axis=1)
    up = np.gradient(p,axis=0)
    return unit(np.cross(forward,up) if flip else np.cross(up,forward))


def grid_uv(h,w):
    v,u = np.indices((h,w),dtype='f')
    return np.stack(((u+.5)/w,1-(v+.5)/h),-1)


def residual(full,coarse,normals,rows,cols,flip):
    """Tangent-space difference from the sampled surface at every original texel."""
    h,w = full.shape[:2]
    xy = np.meshgrid(np.interp(np.arange(h),rows,np.arange(len(rows))),
                     np.interp(np.arange(w),cols,np.arange(len(cols))),indexing='ij')
    def enlarge(data):
        return np.stack([map_coordinates(t,xy,order=1) for t in data.transpose(2,0,1)],-1)
    n = unit(enlarge(normals))
    tangent = enlarge(unit(np.gradient(coarse,axis=1)))
    t = unit(tangent-n*(tangent*n).sum(-1,keepdims=True))
    b = np.cross(n,t)*(1 if flip else -1)
    high = grid_normals(full,flip)
    components = [(high*axis).sum(-1) for axis in (t,b,n)]
    components[-1] = np.maximum(.075,components[-1])
    return unit(np.stack(components,-1))


def cuts(n,step):
    return np.unique(np.r_[0,1,np.arange(0,n,step),n-2,n-1]).astype('i')


def sheet(p,rgb,grid,step):
    h,w,flip,mask = grid
    full = p.reshape(h,w,3)
    rows,cols = cuts(h,step),cuts(w,step)
    which = np.ix_(rows,cols)
    coarse = full[which]
    xyz = coarse.reshape(-1,3)
    colors = rgb.reshape(h,w,3)[which].reshape(-1,3) if rgb is not None else None
    normals = grid_normals(coarse,flip)
    i = np.arange(len(xyz),dtype='i').reshape(coarse.shape[:2])[:-1,:-1]
    if mask is not None:
        keep = mask[which]
        i = i[keep[:-1,:-1]&keep[1:,:-1]&keep[1:,1:]&keep[:-1,1:]]
    i = i.ravel()
    j = i + len(cols)
    f = np.stack([i,j,j+1,i,j+1,i+1],axis=-1).reshape(-1,3)
    if flip:
        f = f[:,::-1]
    return xyz,colors,normals,f,rows,cols


def grain_maps(kind):
    """Seamless timber, forged iron and limestone variation in physical units."""
    rng = np.random.default_rng(42)
    size = 1024
    def noise(a,b):
        z = gaussian_filter(rng.standard_normal((size,size)).astype('f'),(a,b),mode='wrap')
        return z/max(z.std(),.00001)
    if kind=='Cedar':
        streak = noise(59,2)*.46+noise(19,.62)*.35+noise(113,8)*.24
        colour = np.array([.206,.159,.114])*(1+.415*streak[...,None])
        colour += .039*noise(38,4)[...,None]
        height = streak*.39+noise(6,.71)*.22
    elif kind=='Bronze':
        scale = noise(10,15)*.16+noise(2,3)*.084
        colour = np.array([.15,.086,.047])*(1+scale[...,None])
        height = noise(.89,.89)*.075+scale*.4
    elif kind=='Iron':
        rust = np.clip(noise(6,6)*.37+noise(2,2)*.17-.18,0,1)
        colour = np.array([.034,.028,.022])+rust[...,None]*[.134,.041,.012]
        height = noise(.6,.6)*.14+rust
    else:
        strata = .17*noise(21,53)+.11*noise(3,4)+.069*noise(.83,.8)
        colour = np.array([.491,.405,.298])*(1+strata[...,None])
        height = noise(1,1)*.17+strata
    v,u = np.gradient(height)
    return colour,unit(np.stack((-u,-v,np.ones_like(u)),-1))


class Asset:
    def __init__(self,folder):
        self.folder = folder
        self.data = bytearray()
        self.doc = dict(asset={'version':'2.0','generator':'Jerusalem limestone study'},
                        scene=0,scenes=[{'nodes':[]}],nodes=[],meshes=[],materials=[],
                        buffers=[],bufferViews=[],accessors=[],images=[],textures=[])
        self.mats = {}

    def buffer(self,raw,target=None):
        entry = dict(buffer=0,byteOffset=len(self.data),byteLength=len(raw))
        if target:
            entry['target'] = target
        self.doc['bufferViews'].append(entry)
        self.data.extend(raw)
        self.data.extend(b'\0'*(-len(self.data)%4))
        return len(self.doc['bufferViews'])-1

    def accessor(self,a,name):
        indices = name=='index'
        a = np.ascontiguousarray(a)
        entry = dict(bufferView=self.buffer(a.tobytes(),34963 if indices else 34962),
                     componentType={'f':5126,'B':5121,'H':5123}[a.dtype.char],
                     count=len(a),type='SCALAR' if indices else 'VEC'+str(a.shape[1]))
        if a.dtype.kind == 'u' and not indices:
            entry['normalized'] = True
        if name=='POSITION':
            entry.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        self.doc['accessors'].append(entry)
        return len(self.doc['accessors'])-1

    def texture(self,name,rgb,norm=False):
        image = Image.fromarray(pixels(rgb[::-1]))
        out = io.BytesIO()
        ImageFile.MAXBLOCK = max(ImageFile.MAXBLOCK,4*image.width*image.height)
        image.save(out,format='JPEG',quality=94 if norm else 91,subsampling=0,optimize=False)
        raw = out.getvalue()
        (self.folder/(name+'.jpg')).write_bytes(raw)
        self.doc['images'].append(dict(name=name,mimeType='image/jpeg',bufferView=self.buffer(raw)))
        index = len(self.doc['textures'])
        self.doc['textures'].append(dict(source=index))
        return {'index':index}

    def material(self,name,rough=.83,metal=0.,maps=None):
        if name in self.mats:
            return self.mats[name]
        pbr = dict(metallicFactor=metal,roughnessFactor=rough)
        entry = dict(name=name,doubleSided=True,pbrMetallicRoughness=pbr)
        if maps is not None:
            color,normal = maps
            pbr['baseColorTexture'] = self.texture(name+'_color',srgb(color))
            entry['normalTexture'] = self.texture(name+'_normal',normal*.5+.5,True)
        index = self.mats[name] = len(self.doc['materials'])
        self.doc['materials'].append(entry)
        return index

    def primitive(self,attributes,faces,material):
        # Keep unsigned-short indices throughout, including large single sheets.
        pos = attributes['POSITION']
        if len(pos)>65534:
            for i in range(0,len(faces),20000):
                use,inverse = np.unique(faces[i:i+20000].ravel(),return_inverse=True)
                yield from self.primitive({k:v[use] for k,v in attributes.items()},
                                          inverse.reshape(-1,3),material)
            return
        attrs = {k:self.accessor(v,k) for k,v in attributes.items()}
        yield dict(attributes=attrs,indices=self.accessor(faces.ravel().astype('<u2'),'index'),
                   material=material)

    def append(self,part,parent,primitives):
        idx = len(self.doc['meshes'])
        self.doc['meshes'].append(dict(name=part,primitives=primitives))
        node = dict(name=part,mesh=idx)
        if parent:
            a = parent.rotation_euler.z/2
            node.update(translation=as_gltf(np.asarray(parent.location)).tolist(),
                        rotation=[0,float(np.sin(a)),0,float(np.cos(a))])
        self.doc['scenes'][0]['nodes'].append(len(self.doc['nodes']))
        self.doc['nodes'].append(node)

    def write(self,filename):
        self.doc['buffers'] = [dict(byteLength=len(self.data))]
        info = json.dumps(self.doc,separators=(',',':'),allow_nan=False).encode()
        info += b' '*(-len(info)%4)
        size = 28+len(info)+len(self.data)
        print('Total bytes:',size)
        with filename.open('wb') as f:
            f.write(struct.pack('<4sII',b'glTF',2,size))
            f.write(struct.pack('<I4s',len(info),b'JSON')+info)
            f.write(struct.pack('<I4s',len(self.data),b'BIN\0'))
            f.write(self.data)

def foliage_lod(ob,p,faces):
    # Retain every curved leaf silhouette and stalk, omitting the sub-mm vein.
    if ob.name.startswith('Caper leaves'):
        v = p.reshape(-1,10,7,3)[:,[0,3,5,7,9]][:,:,[0,3,6]]
        i = np.arange(len(v)*15).reshape(-1,5,3)[:,:-1,:-1].ravel()
        f = np.stack((i,i+3,i+4,i,i+4,i+1),-1).reshape(-1,3)
        return v.reshape(-1,3),f
    if ob.name.startswith('Leaf stems'):
        v = p.reshape(-1,58,3)[:,:10]
        i = np.arange(len(v))[:,None,None]*10
        f = np.array([(a,(a+1)%5,a+5) for a in range(5)]+
                     [((a+1)%5,(a+1)%5+5,a+5) for a in range(5)])
        return v.reshape(-1,3),(f+i).reshape(-1,3)
    return p,faces


def mesh_data(asset,part,ob,graph,local):
    p,me,rgb = geometry(ob,graph,local)
    mat = me.materials[0]
    base = np.array(mat['pigment'])
    kind = mat['surface']
    rough,metal = mat['finish']
    attr = {}
    grid = grids.get(ob.name)
    name = MAPS.get(ob.name)
    if grid and min(grid[:2])>3:
        step = {'Road':5,'Right':4,'Left':4,'Curtain':4,'Arch':3,
                'Pier_L':3,'Pier_R':3,'Reveal_L':4,'Reveal_R':4,'Vault':4}.get(name,3)
        xyz,c,normals,faces,rows,cols = sheet(p,rgb,grid,step)
        if name:
            h,w,flip,_ = grid
            norm = residual(p.reshape(h,w,3),xyz.reshape(len(rows),len(cols),3),
                            normals,rows,cols,flip)
            color = rgb.reshape(h,w,3)
            index = asset.material(name,rough,metal,(color,norm))
            uv = grid_uv(h,w)[np.ix_(rows,cols)]
            attr['TEXCOORD_0'] = np.round(65535*uv.reshape(-1,2)).astype('<u2')
        else:
            # The small coping pieces share a fine limestone texture. Their
            # silhouettes, relief and pigments come from the individual blocks.
            index = asset.material('Coping')
            coarse = xyz.reshape(len(rows),len(cols),3)
            stone = asset.doc['materials'][asset.mats['Stone']]
            asset.doc['materials'][index]['normalTexture'] = dict(stone['normalTexture'],scale=.79)
            width = np.linalg.norm(coarse[0,-1]-coarse[0,0])
            height = np.linalg.norm(coarse[-1,0]-coarse[0,0])
            uv = grid_uv(grid[0],grid[1])[np.ix_(rows,cols)]
            uv *= np.minimum(1.,np.array([width,height])/1.62)
            attr['TEXCOORD_0'] = np.round(65535*uv.reshape(-1,2)).astype('<u2')
            attr['COLOR_0'] = pixels(np.column_stack((c,np.ones(len(c)))))
        attr['NORMAL'] = as_gltf(normals.reshape(-1,3)).astype('<f4')
        attr['POSITION'] = as_gltf(xyz).astype('<f4')
        return index,attr,faces
    faces = np.empty(3*len(me.loop_triangles),'i')
    me.loop_triangles.foreach_get('vertices',faces)
    faces = faces.reshape(-1,3)
    if part=='Trees_and_Grass':
        p,faces = foliage_lod(ob,p,faces)
    attr['POSITION'] = as_gltf(p).astype('<f4')
    if kind in ('cedar','wood','iron','metal') or (kind in ('rock','plaster') and rgb is None):
        tile,unit_size,origin = {
            'cedar':('Cedar',1.54,[.206,.159,.114]),'wood':('Cedar',1.54,[.206,.159,.114]),
            'iron':('Iron',.53,[.034,.028,.022]),'metal':('Bronze',.53,[.15,.086,.047]),
            'rock':('Stone',1.4,[.491,.405,.298]),'plaster':('Stone',2.75,[.491,.405,.298])
        }[kind]
        index = asset.material(tile,rough,metal,grain_maps(tile) if tile not in asset.mats else None)
        uv = np.stack((p[:,0]+.47*p[:,1],-p[:,2]+.24*p[:,1]),-1)/unit_size
        attr['TEXCOORD_0'] = uv.astype('<f4')
        rgb = np.tile(base/np.array(origin),(len(p),1))
        if kind=='cedar':
            soil = np.clip(1.04-p[:,2],0,1)
            rgb *= (1-soil[:,None]*np.array([.44,.56,.68]))
    else:
        index = asset.material('Lime chips' if part=='Stones' else 'Natural pigments')
    if rgb is None:
        rgb = np.tile(base,(len(p),1))
    attr['COLOR_0'] = pixels(np.column_stack((rgb,np.ones(len(p)))))
    return index,attr,faces


def export(folder,filename):
    from mathutils import Matrix
    folder.mkdir(exist_ok=True,parents=True)
    asset = Asset(folder)
    graph = bpy.context.evaluated_depsgraph_get()
    for source,part in PARTS.items():
        size = len(asset.data)
        parent = bpy.data.objects.get(part) if part in render.HINGES else None
        local = parent.matrix_world.inverted() if parent else Matrix.Identity(4)
        entries = defaultdict(list)
        for ob in groups[source].objects:
            if ob.type!='MESH':
                continue
            index,attr,faces = mesh_data(asset,part,ob,graph,local)
            entries[(index,tuple(attr))].append((attr,faces))
        primitives = []
        for (index,keys),batch in entries.items():
            attr = {k:np.concatenate([a[k] for a,f in batch]) for k in keys}
            offsets = np.cumsum([0]+[len(a['POSITION']) for a,f in batch])
            faces = np.concatenate([f+offset for (a,f),offset in zip(batch,offsets)])
            primitives.extend(asset.primitive(attr,faces,index))
        asset.append(part,parent,primitives)
        print(part,len(primitives),'primitives, bytes',len(asset.data)-size,flush=True)
    asset.write(filename)


if __name__=='__main__':
    start = time.perf_counter()
    render.build()
    export(ROOT/'maps',ROOT/'Jerusalem.glb')
    print('Seconds',round(time.perf_counter()-start,1))
