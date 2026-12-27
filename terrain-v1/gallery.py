"""Build all views from source, plus a compact set of examples."""
from terrain import *
import time,subprocess
from PIL import Image
from hashlib import sha256
VIEW=Path('out/gallery')
PERIODS={'judean_desert','galilee','alps'}
HOURS=(7.,12.,17.)
SETTINGS={
    'judean_desert':('spring',17.),'dead_sea':('summer',9.),
    'jericho':('spring',15.5),'galilee':('spring',11.),
    'carmel':('winter',15.5),'jordan':('summer',10.5),
    'samaria':('spring',16.1),'sinai':('summer',16.7),
    'nile':('spring',8.3),'babylon':('summer',16.7),
    'asia_minor':('autumn',12.4),'rome':('autumn',16.8),
    'alps':('spring',9.1),'north_germany':('autumn',9.5)}
def world(name):
    season,hour=SETTINGS[name]
    return build(name,6,season,hour,4)
def close(w):
    w.eye=w.road[np.argmin(abs(w.road[:,1]))]+[.71,0,1.692]
    w.focus=w.road[np.argmin(abs(w.road[:,1]-8))]+[.23,0,-.69]
def frame(w,r,file,hour):
    start=time.perf_counter()
    im=r.frame(width=1600,height=900,spp=5,hour=hour)
    elapsed=time.perf_counter()-start
    im.save(file,quality=93,subsampling=0)
    return round(elapsed,4)
def stills():
    VIEW.mkdir(exist_ok=True,parents=True)
    diary={}
    for name in PLACES:
        start=time.perf_counter()
        w=world(name)
        setup=time.perf_counter()-start
        if name in SAMPLES:
            export(w,Path('examples')/(name+'.glb'))
        r=Renderer(w)
        seconds=frame(w,r,VIEW/(name+'.jpg'),w.hour)
        if name in PERIODS:
            for moment in HOURS:
                frame(w,r,VIEW/(name+f'_{int(moment):02d}.jpg'),moment)
        if name=='judean_desert':
            close(w)
            frame(w,r,VIEW/'tracks.jpg',14.9)
        grades=abs(np.diff(w.road[:,2]))/np.diff(w.chain)
        data=dict(build_s=round(setup,4),frame_s=seconds,max_grade=round(float(grade_max(grades)),5),
                  house_count=len(w.homes),stones=w.pebbles,
                  max_house_to_road_m=round(float(w.homes[:,3].max()),3),
                  max_house_to_well_m=round(float(np.linalg.norm(w.homes[:,:2]-w.well[:2],axis=1).max()),3),
                  planting={k:len(p) for k,p in w.spots.items()},drainage=w.drain)
        diary[name]=data
        print(name,seconds,data['max_grade'],len(w.homes),data['planting'],flush=True)
        Path('timings.json').write_text(json.dumps(diary,indent=1)+'\n')
def grade_max(g):
    return np.max(g)

def dolly(name):
    w=world(name)
    if name=='judean_desert':
        close(w)
        length=1.82
        hour=14.9
    else:
        length=14.5
        hour=w.hour
    r=Renderer(w)
    # Reuse the exact same mesh, acceleration structure, noise and light in every frame.
    stamp=sha256(r.v.tobytes()+r.f.tobytes()).hexdigest()
    cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','960x540',
        '-r','24','-i','-','-an','-map_metadata','-1','-vcodec','libx264','-threads','2',
        '-preset','fast','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',str(VIEW/(name+'.mp4'))]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for i,dx in enumerate(np.linspace(-length*.5,length*.5,96)):
            image=r.frame(960,540,6,hour,float(dx))
            proc.stdin.write(image.tobytes())
        proc.stdin.close()
        assert proc.wait()==0
    assert sha256(r.v.tobytes()+r.f.tobytes()).hexdigest()==stamp
    print(name,'video',flush=True)

if __name__=='__main__':
    import sys
    p=argparse.ArgumentParser()
    p.add_argument('part',nargs='?',default='all',choices=['all','stills','video'])
    part=p.parse_args().part
    VIEW.mkdir(exist_ok=True,parents=True)
    if part!='video':stills()
    if part!='stills':
        for name in ('judean_desert','galilee'):dolly(name)
