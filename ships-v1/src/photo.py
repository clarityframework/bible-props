"""Views rendered from the public GLBs, including the animated targets."""
from view import *
from concurrent.futures import ThreadPoolExecutor

IDS=dict(zip(('trader','box','lake','carrack','coaster','grain','cog'),'ABCDEFG'))
CLOSE={
    'joinery':('lake',[.32,-2.61,1.214],[.083,-1.1,.467],52.,1),
    'hold':('grain',[-8.91,-3.812,8.65],[-6.77,0.,1.07],75.,1),
    'anchors':('grain',[-9.55,-14.62,4.99],[-9.18,-4.1,2.46],71.,1),
    'sweeps':('grain',[-32.,-3.3,16.81],[-11.32,0,2.9],51.,1),
    'anchors-port':('grain',[-9.55,14.62,4.99],[-9.18,4.1,2.46],71.,1),
    'forepost':('trader',[11.71,-5.31,3.31],[8.,-.72,2.52],59.,0),
    'rope':('quay',[5.33,-.64,2.46],[3.57,2.16,1.834],68.,0),
    'cargo':('quay',[2.72,.685,2.87],[.122,3.32,1.935],76.,1),
    'mooring':('quay',[7.61,-19.21,6.85],[1.3,1.56,3.637],66.,0),
    'section':('box',[17.,-47.18,7.61],[0.,-.96,1.46],59.,1),
    'floors':('box',[.024,-184.,22.4],[0.,0.,1.68],48.,1)
}

def plate(label,w=1168,aa=3):
    key,eye,target,fov,k=CLOSE[label]
    cut=('open-side','cover') if label in ('section','floors') else ()
    scene(key,k,0,171,cut)
    return Image.fromarray(paint(eye,target,fov,k,0,w,aa,7))

def shot(label,i,w=800,aa=2):
    t=i/95
    if label=='storm':
        theta=-55+36*t
        scene('grain',2,i,167)
        cam=angle_view('grain',theta,11.44,74.7,51,4+5*t)
        return paint(*cam,2,i,w,aa,3)
    if label=='net':
        scene('lake',1,i,157)
        return paint([4.63-3.08*t,-9.31,8.93],[.79,-2.65,.37],60.,1,i,w,aa,3)
    if label=='sail':
        scene('trader',0,i,137)
        cam=angle_view('trader',-112+48*t,6.87,26.64,54,4.6+4*t)
        return paint(*cam,0,i,w,aa,3)
    if label=='port':
        scene('quay',1,i,160)
        return paint([13.-13*t,-17.97,8.1-3.78*t],[6.2-10*t,1.46,3.1],68,1,i,w,aa,3)
    raise KeyError(label)

def photos(out):
    out.mkdir(parents=True,exist_ok=True)
    for key,letter in IDS.items():
        for mode,name in enumerate(CLIPS):
            for front,look in enumerate(['side','front']):
                dst=out/f'{letter}-{look}-{name}.jpg'
                fr=0 if key=='lake' else 42
                still(key,mode,front,w=1280,aa=3,frame=fr).save(dst,quality=91)
        print(letter,key,flush=True)
    for name in CLOSE:
        plate(name,w=1280).save(out/(name+'.jpg'),quality=93)
        print(name,flush=True)

def movie(out,label):
    out.mkdir(parents=True,exist_ok=True)
    w=800;h=450
    file=out/(label+'.mp4')
    with subprocess.Popen(['ffmpeg','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24',
                           '-s',f'{w}x{h}','-framerate','24','-i','-','-an','-c:v','libx264',
                           '-threads','2','-preset','fast','-crf','17','-pix_fmt','yuv420p',
                           '-movflags','+faststart','-n',str(file)],stdin=subprocess.PIPE) as pipe:
        for i in range(96):pipe.stdin.write(shot(label,i,w).tobytes())
        pipe.stdin.close()
    if pipe.returncode:raise RuntimeError('video encoding failed')
    print(label,file.stat().st_size,flush=True)

if __name__=='__main__':
    out=Path(sys.argv[1])
    for task in sys.argv[2:] or ['plates','sail','net','storm','port']:
        if task=='plates':photos(out)
        else:movie(out,task)
