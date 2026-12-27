import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'src'))
from village import *
for d in ('work','preview','models','textures','lamps'):(ROOT/d).mkdir(exist_ok=True)
def create(k):
    if k in ('basalt','chalk'):return town(k)
    from locations import fields,fold
    from waterside import shore,hall
    return {'farm':fields,'fold':fold,'quay':shore,'hall':hall}[k]()
def save(k):
    s=create(k)
    s.save(k)
    (ROOT/'lamps'/(k+'.json')).write_text(json.dumps(s.lights))
    x,y,z=s.survey
    np.savez(ROOT/'work'/(k+'.npz'),x=x,y=y,z=z)
if __name__=='__main__':
    for k in sys.argv[1:] or ['basalt','chalk','farm','fold','quay','hall']:save(k)
