from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import sys,json,subprocess as sp
from PIL import Image
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent/'src'))
from show import shots
src=Path(sys.argv[1])
files=[]
for key in shots:
    file=src/(key+'.jpg')
    with Image.open(file) as im:
        if im.size!=(1280,720):raise ValueError(file)
        im.verify()
    files.append(file)
video=src/'pull.mp4'
fields=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(video)]))['streams']
s=fields[0]
if (len(fields),s['width'],s['height'],s['avg_frame_rate'],int(s['nb_frames']),float(s['duration']))!=(1,864,486,'24/1',192,8):raise ValueError(video)
y=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(video),'-pix_fmt','gray','-f','rawvideo','-']),np.uint8).reshape(192,486,864)
light=np.abs(np.diff(y.mean((1,2)))).max()/255
flare=((y[1:-1]>218)&(np.maximum(y[:-2],y[2:])<100)).mean((1,2)).max()
print('peak step %.4f%%, white pulse %.4f%%'%(100*light,100*flare))
if light>.06 or flare>.005:raise ValueError('luminance peak')
out=Path('preview/print.zip')
out.parent.mkdir(exist_ok=True)
with ZipFile(out,'w',ZIP_DEFLATED) as z:
    for p in files+[video]+list(map(Path,['index.html','en.txt','de.txt','motion.csv','grips.csv','README.md','資料.md','直し方.md'])):
        z.write(p,p.name)
with ZipFile(out) as z:
    if z.testzip() or out.stat().st_size>25_000_000:raise ValueError(out)
    print(len(z.namelist()),out.stat().st_size)
