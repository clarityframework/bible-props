"""Render the binary assets. The stills and video share the same camera and shaders."""
from view import *
from zipfile import ZipFile,ZIP_DEFLATED
folder=ROOT/'work'/'proof'
folder.mkdir(exist_ok=True)
dest=ROOT/'preview'/'temple.zip'
def still(name,img):
    Image.fromarray(img).save(folder/(name+'.jpg'),quality=95,subsampling=0)
    print(name,flush=True)
def film():
    w=960
    proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','960x540','-r','24','-i','-',
         '-an','-c:v','libx264','-threads','3','-pix_fmt','yuv420p','-crf','15','-movflags','+faststart',str(folder/'Top_down.mp4')],stdin=subprocess.PIPE)
    for j in range(96):
        a=picture('veil',w,aa=3,ao=5,t=j/95)
        proc.stdin.write(a.tobytes())
        if j%16==0:print('frame',j,flush=True)
    proc.stdin.close()
    assert proc.wait()==0
names=['porch','court','steps','room','tablet','women','above','altars','gilding','thread','slope']
times=['01_dawn','02_noon','03_dusk','04_dark']
def stills():
    for j,k in enumerate(times):
        im=picture('ridge',1920,4,9,mode=j) if j==0 else paint(1920,j,4)
        still(k,im)
    for name in names:
        im=picture('hem',1600,4,10,.613) if name=='thread' else picture(name,1600,4,10)
        still(name,im)
def pack():
    with ZipFile(dest,'w',compression=ZIP_DEFLATED) as z:
        for name in times+names:z.write(folder/(name+'.jpg'),name+'.jpg')
        z.write(folder/'Top_down.mp4','Top_down.mp4')
        for n in ('inscription.txt','碑文.md','見方.md'):z.write(ROOT/n,n)
    assert dest.stat().st_size<=25000000
    print(dest.name,dest.stat().st_size)
if __name__=='__main__':
    for arg in sys.argv[1:] or ['film','stills','pack']:
        {'stills':stills,'film':film,'pack':pack}[arg]()
