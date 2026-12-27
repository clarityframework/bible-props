"""Bake the two animated glTF channels at five sampled frames for geometry checks."""
from assemble import Source, ROOT, KEYS, json, struct, np, unit

def frozen(key, frame, out):
    src=Source(ROOT/'assets'/(key+'.glb'))
    d=src.d
    data=bytearray(src.blob)
    src.blob=memoryview(data)
    anim=d.pop("animations")[0]
    for ch in anim['channels']:
        s=anim['samplers'][ch['sampler']]
        assert abs(src.read(s['input'])[frame,0]-frame/24)<1e-6
        value=src.read(s['output'])[frame]
        node=d['nodes'][ch['target']['node']]
        if ch['target']['path']=='scale':
            node['scale']=value.tolist()
            continue
        assert ch['target']['path']=='weights'
        m=d['meshes'][node['mesh']]
        m.pop('weights')
        p=m['primitives'][0]
        target,=p.pop('targets')
        for field,index in target.items():
            base=p['attributes'][field]
            v=src.read(base)
            v+=src.read(index)*value[0]
            if field=='NORMAL':v[:]=unit(v)
            if field=='POSITION':
                d['accessors'][base].update(min=v.min(0).tolist(),max=v.max(0).tolist())
    meta=json.dumps(d,separators=(',',':'),allow_nan=False).encode()
    meta+=b' '*(-len(meta)%4)
    path=out/(key+f'-{frame:03}.glb')
    path.write_bytes(struct.pack('<4s4I',b'glTF',2,28+len(meta)+len(data),len(meta),0x4E4F534A)+meta+
        struct.pack('<2I',len(data),0x004E4942)+data)

if __name__=='__main__':
    out=ROOT/'work'/'baked'
    out.mkdir(exist_ok=True,parents=True)
    for key in KEYS[:2]:
        for frame in (0,23,45,73,104):
            frozen(key,frame,out)
