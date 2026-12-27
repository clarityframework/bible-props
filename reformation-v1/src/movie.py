from show import *
def shot(i,w=864,aa=3,ao=4):
    t=i/24
    def phase(x):
        v=np.clip(x,0,1)
        return v*v*(3-2*v)
    pull=phase((t-1.42)/1.71)-phase((t-4.92)/1.77)
    close=phase((t-5.84)/1.59)
    eye=V([-1.256,-2.71,1.85])+V([-.219,.412,-.265])*pull+V([.508,.928,-.292])*close
    aim('action',eye,[-.055,-.772+.667*pull-.176*close,1.186+.31*pull+.067*close],56+5*pull-6*close,4,['shop','press'])
    return picture('action',w,aa,ao,i)
if __name__=='__main__':
    path=Path(sys.argv[1]);path.mkdir(exist_ok=True,parents=True)
    if len(sys.argv)>2:
        for i in [0,19,35,58,83,99,129,158,173,191]:
            Image.fromarray(shot(i,576,2)).save(path/(str(i)+'.jpg'),quality=95)
    else:
        with subprocess.Popen(['ffmpeg','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24',
           '-s','864x486','-framerate','24','-i','-','-an','-vcodec','libx264',
           '-preset','fast','-threads','2','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart','-n',str(path/'pull.mp4')],stdin=subprocess.PIPE) as f:
            for i in range(192):
                f.stdin.write(shot(i).tobytes())
                if i%24==23:print(i+1,flush=True)
            f.stdin.close()
        if f.returncode:raise RuntimeError('encoding')
