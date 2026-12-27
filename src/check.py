"""Build a placement file from the actual floor triangles, then run delivery checks."""
from pathlib import Path
import json,struct,subprocess,math,sys
from PIL import Image
import numpy as np
from form import ROOT
class SceneFile:
    def __init__(self,name):
        raw=(ROOT/'scenes'/(name+'.glb')).read_bytes()
        assert len(raw)<=45_000_000
        magic,version,size,n,kind=struct.unpack_from('<4s4I',raw)
        assert (magic,version,size,kind)==(b'glTF',2,len(raw),0x4e4f534a)
        self.data=json.loads(raw[20:20+n]);self.buf=memoryview(raw)[28+n:]
        assert len(self.buf)==self.data['buffers'][0]['byteLength']
        for im in self.data['images']:
            assert self.view(im['bufferView'])==(ROOT/'textures'/(im['name']+'.jpg')).read_bytes()
        for m in self.data['meshes']:
            p=m['primitives'][0]
            v=self.read(p['attributes']['POSITION'])
            assert np.isfinite(v).all() and self.read(p['indices']).max()<len(v)
        print(name,len(raw),len(self.data['nodes']),'nodes')
    def view(self,i):
        a=self.data['bufferViews'][i]
        return self.buf[a['byteOffset']:a['byteOffset']+a['byteLength']]
    def read(self,i):
        a=self.data['accessors'][i]
        return np.frombuffer(self.view(a['bufferView']),dtype={5126:'f',5125:'I',5123:'H',5121:'B'}[a['componentType']]).reshape(a['count'],-1)
    def tri(self,name):
        p=next(m for m in self.data['meshes'] if m['name']==name)['primitives'][0]
        return self.read(p['attributes']['POSITION'])[self.read(p['indices']).reshape(-1,3)].astype(float)
    def level(self,name,x,z):
        t=self.tri(name)
        a=t[:,0];u=t[:,1]-a;v=t[:,2]-a
        det=u[:,0]*v[:,2]-u[:,2]*v[:,0]
        ok=abs(det)>1.e-9
        det[~ok]=1
        f=((x-a[:,0])*v[:,2]-(z-a[:,2])*v[:,0])/det
        g=((z-a[:,2])*u[:,0]-(x-a[:,0])*u[:,2])/det
        ok&=(f>=-1.e-6)&(g>=-1.e-6)&(f+g<=1.000001)
        return float((a[:,1]+f*u[:,1]+g*v[:,1])[ok].max())
def check():
    garden,room,hill=[SceneFile(k) for k in ['garden','chamber','hill']]
    wheel=garden.tri('Wheel').reshape(-1,3)
    assert np.allclose(np.ptp(wheel,axis=0),[.30,1.50,1.50],atol=.003)
    assert np.max(abs(wheel.max(0)+wheel.min(0)))<.003
    assert np.hypot(.315,.65)<.727
    assert 1.36-.75>.315
    assert all(m['name'] not in ('Scale','Wick','Lamp','Wheel','Linen') for m in hill.data['meshes'])
    for clip in garden.data['animations']:
        pos,rot=clip['samplers'];t=garden.read(pos['input']).flatten()
        a=garden.read(pos['output']);q=garden.read(rot['output'])
        assert t[0]==0 and t[-1]==4 and len(t)==97 and np.all(np.diff(t)>0)
        assert np.max(abs(a[:,2]-1.36-1.50*np.arctan2(q[:,0],q[:,3])))<1.e-6
        assert np.allclose(np.linalg.norm(q,axis=1),1)
        assert np.allclose(a[[0,-1],2],[1.36,0] if clip['name']=='Close' else [.246,1.36])
        assert np.allclose(a[:,1],.65)
    ref=[]
    for id,assembly,s,m,x,z,view,pose in [
        ('path','garden',garden,'Path',3.19,.12,[-1,0,0],'stand'),
        ('landing','garden',garden,'Apron',1.37,-.53,[-1,0,0],'stand'),
        ('inspect','garden',garden,'Apron',.677,0,[-1,0,0],'stoop'),
        ('inside','chamber',room,'Floor',-1.162,.68,[0,0,-1],'stand'),
        ('west','chamber',room,'Floor',-2.78,1.16,[1,0,0],'stand'),
        ('crest','hill',hill,'Rise',.18,.23,[-1,0,0],'stand')]:
        h=s.level(m,x,z)
        if assembly=='hill':
            rock=hill.tri('Strata')
            try:top=hill.level('Strata',x,z)
            except ValueError:top=h
            assert top<=h+.004
        ref.append(dict(id=id,model=assembly,feet=[x,round(h,5),z],forward=view,pose=pose))
    out=dict(unit='m',space='glTF',east=[1,0,0],north=[0,0,-1],up=[0,1,0],anchors=ref,
             datum={'sill':[0,0,0],'shelf':[-1.84,.375,-.5],'oil_light':[-2.64,.468,-.171]},
             opening=dict(width=.630,height=1.30,step=.18),
             wheel=dict(mesh='Wheel',axis=[1,0,0],radius=.75,thickness=.30,
                 states={key:dict(center=[.1505,.650,z],rotationX_rad=round((z-1.36)/.75,9)) for key,z in [('open',1.36),('half',.68),('closed',0)]}),
             clips=[dict(name=c['name'],seconds=4,frames=96,fps=24) for c in garden.data['animations']])
    (ROOT/'positions.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
    print('poses, geometry, maps and rolling kinematics OK')
def movie_checks(folder):
    for file in ['close','dawn']:
        p=folder/(file+'.mp4')
        d=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-of','json',str(p)]))['streams']
        assert len(d)==1
        info=d[0]
        assert info['r_frame_rate']=='24/1' and int(info['nb_read_frames'])==96 and float(info['duration'])==4
        frames=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-pix_fmt','gray','-f','rawvideo','-']),dtype='uint8').reshape(96,576,1024)
        y=frames.mean((1,2));delta=np.diff(y)
        print(file,'mean luma',np.round(y[::16],2),'end',round(y[-1],3),
              'max step',round(abs(delta).max(),3))
        assert abs(delta).max()<6
        if file=='close':
            assert y[-1]<12 and delta.max()<.28 and frames[-1,100:370,380:526].max()<26
        else:
            assert delta.min()>-.3 and y[-1]>2*y[0]
            lit=(frames[:,260:434,230:510]>155).sum((1,2))
            print('lit fabric pixels',lit[::16],lit[-1])
            assert lit[0]<20 and lit[-1]>850
    for f in folder.glob('*.jpg'):
        with Image.open(f) as im:assert im.size==(1280,720);im.verify()
if __name__=='__main__':
    check()
    if '--movies' in sys.argv:movie_checks(ROOT/'work/show')
