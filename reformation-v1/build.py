"""Generate models and views from this folder. Use a fresh destination for each movie."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'src'))
from street import *
from press import press
from support import plain
import subprocess
def make():
    (ROOT/'scenes').mkdir(exist_ok=True)
    plain()
    for key in ITEMS:object_model(key).save(key)
    m=Model(53);press(m);m.save('press')
    for key in ROOMS:setup(key).save(key)
    for key,fn in zip(EXT,[portal,square,wharf]):
        m=Model(349);fn(m);m.save(key)

if __name__=='__main__':
    if len(sys.argv)==1:make()
    else:
        from show import shots,plates
        target=Path(sys.argv[1])
        plates(target,shots,1280,4,8)
        subprocess.run([sys.executable,'src/movie.py',str(target)],check=True)
