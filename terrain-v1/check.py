"""Independent GLB readback, placement and frame checks. Run after gallery.py."""
from gallery import VIEW,PERIODS,HOURS,SETTINGS,PLACES,SAMPLES
from pathlib import Path
import struct,json,subprocess
from PIL import Image
from zipfile import ZipFile,ZIP_STORED
import numpy as np
from scipy.spatial import cKDTree
from basin import grid
from landforms import World
V=np.asarray
def read(file):
    data=file.read_bytes()
    magic,version,length,n,t=struct.unpack_from('<4sIII4s',data)
    assert (magic,version,length,t)==(b'glTF',2,len(data),b'JSON') and length<=30_000_000
    doc=json.loads(data[20:20+n])
    size,h=struct.unpack_from('<I4s',data,20+n)
    assert h==b'BIN\0' and size==len(data)-28-n
    base_offset=28+n
    def array(i):
        a=doc['accessors'][i]
        v=doc['bufferViews'][a['bufferView']]
        dtype={5125:'<u4',5126:'<f4',5123:'<u2'}[a['componentType']]
        dim={'VEC3':3,'SCALAR':1,'VEC4':4}[a['type']]
        k=a['count']
        y=np.frombuffer(data,dtype=dtype,count=dim*k,offset=base_offset+v['byteOffset'])
        assert y.nbytes==v['byteLength'] and np.isfinite(y).all()
        return y.reshape(k,dim)
    names=[m['name'] for m in doc['meshes']]
    assert set(names)<=set(['Land','Water','LooseStone','Footprints','Clods','Hamlet'])
    counts={}
    for m in doc['meshes']:
        name=m['name']
        prim=m['primitives'][0]
        f=array(prim['indices'])
        p,n,c=[array(prim['attributes'][k]) for k in ('POSITION','NORMAL','COLOR_0')]
        assert f.max()<len(p) and len(f)%3==0 and len(c)==len(n)==len(p)
        assert np.abs(np.linalg.norm(n,axis=1)-1).max()<.0001
        counts[name]=len(f)//3
        if name=='Land':
            ground=p[:,[0,2,1]]*V([1,-1,1])
    return doc,ground,counts

def geometry(name):
    path=Path('examples')/(name+'.glb')
    meta=json.loads(path.with_suffix('.json').read_text())
    doc,land,counts=read(path)
    assert meta['type']==doc['extras']['type']==name
    xx,yy=grid(World(name,km=meta['km']))
    p=land.reshape(len(yy),len(xx),3)
    x,y=p[0,:,0],p[:,0,1]
    assert np.allclose(x,xx) and np.allclose(y,yy)
    assert min(np.diff(y)).item()<.4 and max(np.diff(y))>25.
    assert np.allclose([np.ptp(x),np.ptp(y)],meta['km']*1000)
    def z_at(coords):
        q=V(coords)
        a,b=q[...,0],q[...,1]
        i=np.clip(x.searchsorted(a)-1,0,len(x)-2)
        j=np.clip(y.searchsorted(b)-1,0,len(y)-2)
        u=(a-x[i])/(x[i+1]-x[i])
        v=(b-y[j])/(y[j+1]-y[j])
        z=p[:,:,2]
        return (1-np.maximum(u,v))*z[j,i]+np.maximum(u-v,0)*z[j,i+1]+np.maximum(v-u,0)*z[j+1,i]+np.minimum(u,v)*z[j+1,i+1]
    stage=meta['standing_disk']
    rad=stage['radius']
    a,b,c=stage['center']
    u,t=np.meshgrid(np.linspace(0,rad,17),np.arange(80)*np.pi/40)
    ring=np.stack([a+u*np.cos(t),b+u*np.sin(t)],2)
    deviation=float(np.max(np.abs(z_at(ring)-c)))
    assert deviation<.0001
    nodes={n['name']:n for n in doc['nodes']}
    assert np.allclose(nodes['Stand']['translation'],[a,c,-b])
    route=V(meta['route'])
    error=float(np.max(abs(z_at(route)-route[:,2])))
    assert error<.001 and np.allclose(route[-1],meta['well'],atol=.001)
    if meta['water_plane'] is not None:assert route[:,2].min()>0
    tree=cKDTree(route[:,:2])
    homes=V(meta['houses'])
    assert len(homes)>=3 and tree.query(homes[:,:2])[0].max()<35
    assert np.linalg.norm(homes[:,:2]-route[-1,:2],axis=1).max()<40
    for kind,points in meta['planting'].items():
        if not points: continue
        q=V(points)
        assert np.linalg.norm(q[:,:2]-[a,b],axis=1).min()>rad
        assert np.max(abs(z_at(q)-q[:,2]))<.003
        if meta['water_plane'] is not None:assert q[:,2].min()>.2
    return dict(bytes=path.stat().st_size,triangles=counts,
        stage_max_error_mm=round(deviation*1000,6),road_max_error_mm=round(error*1000,6),
        near_step_m=round(np.min(np.diff(x)).item(),4),far_step_m=round(np.max(np.diff(y)).item(),4))

def check_stills():
    output={}
    for k in SAMPLES:
        output[k]=geometry(k)
        print(k,output[k]['bytes'],flush=True)
    timings=json.loads(Path('timings.json').read_text())
    assert set(timings)==set(PLACES)
    for name in PLACES:
        m=timings[name]
        assert m['max_grade']<=.22 and m['house_count']>=3 and m['max_house_to_road_m']<35
        assert m['max_house_to_well_m']<40 and m['drainage']['min_drop_m']>0
    names=list(PLACES)+['tracks']+[name+f'_{int(h):02d}' for name in PERIODS for h in HOURS]
    for k in names:
        with Image.open(VIEW/(k+'.jpg')) as im:
            assert im.size==(1600,900)
            im.verify()
    # Normalized image separation is a duplicate check, not a human classification test.
    arrays=np.stack([np.asarray(Image.open(VIEW/(k+'.jpg')),dtype='f')[::8,::8] for k in PLACES])
    diffs=[(float(np.mean(abs(a-b))),i,j) for i,a in enumerate(arrays) for j,b in enumerate(arrays[:i])]
    low,i,j=min(diffs)
    assert low>8
    return {'models':output,'mean_abs_difference_255_min':round(low,4),
            'most_similar':[list(PLACES)[i],list(PLACES)[j]]}

def check_movies():
    out={}
    for k in ('judean_desert','galilee'):
        path=VIEW/(k+'.mp4')
        data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries',
            'stream=width,height,nb_frames,duration,r_frame_rate','-of','json',str(path)]))['streams'][0]
        assert data['width']==960 and data['height']==540 and data['r_frame_rate']=='24/1'
        assert int(data['nb_frames'])==96 and float(data['duration'])==4
        raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-pix_fmt','gray','-f','rawvideo','-'])
        grey=np.frombuffer(raw,dtype=np.uint8).reshape(96,540,960)
        delta=np.diff(grey.astype(np.int16),axis=0)
        assert np.max(abs(delta),axis=(1,2)).min()>0
        step=np.max(np.abs(np.diff(grey.mean(axis=(1,2)))))
        assert step<3.
        q=grey[:,18:522,:].reshape(96,14,36,24,40).mean(axis=(2,4))
        flash=(np.abs(np.diff(q,n=2,axis=0))).max()
        assert flash<15
        data.update(max_mean_step=round(float(step),5),max_patch_second_difference=round(float(flash),5))
        out[k]=data
    return out
def package():
    group=['jordan','alps','dead_sea','sinai','nile','judean_desert','galilee','samaria']
    group+=sorted(set(PLACES)-set(group))
    path=Path('preview/terrain-v1.zip')
    path.parent.mkdir(exist_ok=True)
    files={f'views/{i:02d}.jpg':VIEW/(k+'.jpg') for i,k in enumerate(group,1)}
    for k in sorted(PERIODS):
        for h in HOURS:
            name=k+f'_{int(h):02d}.jpg'
            files['light/'+name]=VIEW/name
    for name in ['judean_desert.mp4','galilee.mp4','tracks.jpg']:
        files[name]=VIEW/name
    lines=['views の01〜08を先に見て、乾燥地、湖、山、平野のどれに見えるか比べてください。','']
    for i,k in enumerate(group,1):
        r=PLACES[k]
        family={'lake':'湖・海岸','desert':'乾燥地','mountain':'山','plain':'平野'}[r.family]
        lines.append(f'{i:02d}  {r.label}  /  {family}  /  {k}')
    lines+=['','light の末尾は時刻。07は朝、12は正午、17は夕方。','tracks は道の細部。動画は4秒ずつの横移動。']
    with ZipFile(path,'w',compression=ZIP_STORED) as z:
        for name,src in files.items():z.write(src,name)
        z.writestr('answers.txt','\n'.join(lines)+'\n')
    with ZipFile(path) as z:
        assert z.testzip() is None
        for name,src in files.items():assert z.read(name)==src.read_bytes()
    assert path.stat().st_size<=25000000
    return path.stat().st_size

if __name__=='__main__':
    data=check_stills()
    data['movies']=check_movies()
    data['preview_bytes']=package()
    Path('checks.json').write_text(json.dumps(data,indent=1)+'\n')
    print(data['movies'],data['preview_bytes'])
