"""Four seconds at 24 fps. Refit the actual moving canopy for every frame."""
import subprocess
from render import *

def run(w,h,frames,dest):
    t=time.perf_counter()
    stage=Stage()
    stage.render('sway_night',w,5,7,True)
    cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24',
         '-s',f'{w}x{h}','-r','24','-i','-','-an','-map_metadata','-1','-c:v','libx264',
         '-pix_fmt','yuv420p','-threads','3','-crf','17','-preset','fast','-movflags','+faststart',str(dest)]
    stream=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    pixels=stage.pixels
    lum=[]
    change=[]
    for k in range(frames+1):
        stage.lib.frame(ct.c_float(k/24),ptr(pixels))
        frame=grade(pixels)
        thumb=np.asarray(frame,dtype='f')[::4,::4].mean(axis=2)
        if not k:
            first=thumb
        if k==frames:
            print('loop mean error',round(float(abs(first-thumb).mean()),5))
            assert abs(first-thumb).mean()<.1
            break
        lum.append(float(thumb.mean()))
        if k:
            change.append(float(abs(thumb-prev).mean()))
        prev=thumb
        if k in [0,24,48,72]:
            frame.save(dest.parent/('leaf%02d.jpg'%k),quality=94,subsampling=0)
        stream.stdin.write(frame.tobytes())
    stream.stdin.close()
    assert stream.wait()==0 and dest.exists()
    print('mean brightness',min(lum),max(lum),'frame to frame',np.max(np.abs(np.diff(lum))))
    print('mean pixel change',np.mean(change),'seconds',round(time.perf_counter()-t,2))
    assert min(lum)>0 and max(lum)/min(lum)<1.06 and min(change)>.002
if __name__=='__main__':
    (ROOT/'out').mkdir(exist_ok=True)
    run(1280,720,96,ROOT/'out'/'leaves.mp4')
