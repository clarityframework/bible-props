"""Verify the offline contact sheets and movies, then bundle them."""
from zipfile import ZipFile,ZIP_DEFLATED
from pathlib import Path
import subprocess as sp
from PIL import Image
import numpy as np
import sys,json
folder=Path(sys.argv[1])
files=[]
for letter in 'ABCDEFG':
    files.extend(f'{letter}-{a}-{b}' for a in ['side','front'] for b in ['morning','day','storm'])
files+='joinery hold anchors anchors-port sweeps forepost rope cargo mooring section floors'.split()
paths=[]
for name in files:
    p=folder/(name+'.jpg')
    with Image.open(p) as im:
        if im.size!=(1280,720):raise ValueError(p,im.size)
        im.verify()
    paths.append(p)
for n in ['sail','net','storm','port']:
    p=folder/(n+'.mp4')
    fields=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(p)]))['streams']
    s=fields[0]
    if (len(fields),s['width'],s['height'],s['avg_frame_rate'],int(s['nb_frames']),float(s['duration']))!=(1,800,450,'24/1',96,4):
        raise ValueError(p,fields)
    y=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(p),'-pix_fmt','gray','-f','rawvideo','-']),np.uint8).reshape(96,450,800)
    light=np.abs(np.diff(y.mean((1,2)))).max()/255
    flare=((y[1:-1]>218)&(np.maximum(y[:-2],y[2:])<100)).mean((1,2)).max()
    print(n,'peak step %.4f%%, white pulse %.4f%%'%(100*light,100*flare))
    if light>.06 or flare>.005:raise ValueError('luminance peak',p)
    paths.append(p)
out=Path('preview/ships.zip')
out.parent.mkdir(exist_ok=True)
with ZipFile(out,'w',ZIP_DEFLATED) as z:
    for p in paths+list(map(Path,['index.html','stations.json','配置.md','inspection.csv','response.csv','README.md','資料.md','直し方.md'])):
        z.write(p,p.name)
with ZipFile(out) as z:
    if z.testzip() or out.stat().st_size>25_000_000:raise ValueError(out)
    print(len(z.namelist()),out.stat().st_size)
