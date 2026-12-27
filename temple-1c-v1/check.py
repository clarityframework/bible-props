from pathlib import Path
import io,json,struct,subprocess,sys
from zipfile import ZipFile
import numpy as np
from PIL import Image
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base/'src'))
from outer import corners
from sanctum import INS
from inside import H,U
lengths=np.linalg.norm(np.roll(corners,-1,axis=0)-corners,axis=1)
assert np.allclose(lengths,[280,470,315,488])
print('SW to SE and around (m)',lengths)
assert (base/'inscription.txt').read_text()==INS+'\n'
assert INS in (base/'碑文.md').read_text()
for name in ('precinct','courts','ridge','portico','sanctuary'):
    data=(base/'scenes'/(name+'.glb')).read_bytes()
    assert data[:4]==b'glTF' and struct.unpack_from('<I',data,8)[0]==len(data)
    assert len(data)<=(15000000 if name=='ridge' else 45000000)
    size=struct.unpack_from('<I',data,12)[0]
    d=json.loads(data[20:20+size])
    def read(i):
        a=d['accessors'][i]
        b=d['bufferViews'][a['bufferView']]
        return np.frombuffer(data,'<f4',b['byteLength']//4,28+size+b['byteOffset']).reshape(a['count'],-1)
    def tops(label):
        ps=[read(m['primitives'][0]['attributes']['POSITION'])[:,1] for m in d['meshes'] if m['name']==label]
        return np.ptp(np.concatenate(ps))
    nodes=d['nodes'];labels={n['name'] for n in nodes}
    if name in ['precinct','portico','courts']:
        assert abs(tops('Scale_170')-1.7)<.00001
    if name=='portico':
        n=len({l for l in labels if l.startswith(('Guest','Scale_170'))});assert n==300
        print('figures',n)
    if name=='courts':
        assert all('Letters_'+str(j) in labels for j in range(1,8))
        assert any(m['pbrMetallicRoughness']['metallicFactor']>.95 for m in d['materials'])
    if name=='sanctuary':
        a=d['animations'][0]
        assert len(a['channels'])==2
        t=read(a['samplers'][0]['input']).ravel()
        assert t[0]==0 and t[-1]==4
        def edges(n):
            p=next(m for m in d['meshes'] if m['name']=='Veil_'+n)['primitives'][0]
            def seam(i):return read(i)[:H.size:U.shape[1]]
            b=seam(p['attributes']['POSITION'])
            return np.stack([b]+[b+seam(f['POSITION']) for f in p['targets']])
        gap=edges('south')[:,:,2]-edges('north')[:,:,2]
        first=np.argmax(gap>.1,axis=0)
        assert gap[0].max()<.0001 and gap[-1].min()>2
        assert np.all(np.diff(first)>=0) and first[-1]>first[0]
        print('first 10 cm at sampled poses, top to bottom (s)',t[first[::45]])
    print(name,'bytes',len(data),'meshes',len(d['meshes']),'nodes',len(nodes))
if '--models' in sys.argv:sys.exit()
archive=base/'preview/temple.zip'
assert archive.stat().st_size<=25000000
with ZipFile(archive) as z:
    assert z.testzip() is None
    pics=[n for n in z.namelist() if n.endswith('.jpg')]
    assert len(pics)==15 and len({z.read(p) for p in pics if p.startswith('0')})==4
    for name in pics:
        im=Image.open(io.BytesIO(z.read(name)));im.load()
        assert im.size==((1920,1080) if name.startswith('0') else (1600,900))
    assert z.read('inscription.txt').decode().strip()==INS
    video=z.read('Top_down.mp4')
    out=subprocess.check_output(['ffmpeg','-v','error','-i','pipe:0','-f','rawvideo','-pix_fmt','gray','-'],input=video)
    a=np.frombuffer(out,np.uint8).reshape(-1,540,960)
    assert len(a)==96
    peak=0.
    for i in range(1,len(a)-1):
        b=a[i].astype(int)
        peak=max(peak,((b-a[i-1]>50)&(b-a[i+1]>50)).mean())
    print('isolated bright pixels, peak fraction',peak)
    assert peak<.005
    print('frames',len(a),'stills',len(pics),'zip bytes',archive.stat().st_size)
