"""Pack losslessly from the finished JPEGs. Verify glare and shadow coverage."""
import json,zipfile,sys
from pathlib import Path
import numpy as np
from PIL import Image
from materials import ROOT
from views import SHOTS,HOURS

def package(path):
    target=ROOT/'preview/early-church-v1.zip'
    target.parent.mkdir(exist_ok=True)
    stats={}
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=8) as z:
        def put(name,src):
            info=zipfile.ZipInfo(name)
            info.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(info,src.read_bytes())
        put('compare.html',ROOT/'src/compare.html')
        for key,(loc,_,_,_,light) in SHOTS.items():
            file=path/(key+'.jpg')
            with Image.open(file) as img:
                assert img.size==(1600,900) and not img.getexif()
                y=np.asarray(img.convert('L'))
                fraction=np.mean(y<16)
                if light=='lamp':
                    assert fraction<=.2,(key,fraction)
                    assert not np.any(HOURS[light][1:4])
                stats[key]=dict(model=loc,lighting=light,under16_percent=round(100*fraction,3),
                    y10_50_90=np.percentile(y,[10,50,90]).tolist())
            put(file.name,file)
    print(target.name,target.stat().st_size,'bytes',len(stats),'views')
    assert target.stat().st_size<=25_000_000
    with zipfile.ZipFile(target) as z:
        assert z.testzip() is None
        for key in stats:assert z.read(key+'.jpg')==(path/(key+'.jpg')).read_bytes()
    (target.parent/'luminance.json').write_text(json.dumps(stats,indent=2)+'\n')
    for key,d in stats.items():
        if d['lighting']=='lamp':print(key,d['under16_percent'])
if __name__=='__main__':
    package(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'out')
